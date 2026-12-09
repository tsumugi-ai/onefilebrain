"""Damage Report and Belief Diff (onefilebrain.audit) — the two
operations built on the bi-temporal core that a flat memory cannot
perform. Assertions are against the shipped Lantern store's known
contents (36 facts, 6 dead, 1 retracted) and the real-world store's
known history (UK premiership across 2023 → 2026)."""

import os

import pytest

from onefilebrain.audit import belief_diff, damage_report

ROOT = os.path.join(os.path.dirname(__file__), "..")
LANTERN = os.path.join(ROOT, "data", "memory.rl")
REAL = os.path.join(ROOT, "data", "real_memory.rl")


@pytest.fixture(scope="module")
def lantern_damage():
    return damage_report(LANTERN)


def test_damage_report_covers_every_dead_fact(lantern_damage):
    rep = lantern_damage
    assert rep["facts"] == 36
    assert rep["dead"] == 6
    assert rep["retracted"] == 1
    by_id = {e["id"]: e for e in rep["entries"]}
    assert set(by_id) == {"f02", "f03", "f06", "f07", "f10", "f31"}


def test_damage_report_retraction_is_the_poisoned_fact(lantern_damage):
    by_id = {e["id"]: e for e in lantern_damage["entries"]}
    poison = by_id["f31"]
    assert poison["retracted"] is True
    assert poison["closed_by"] == "f32"
    assert "misreading" in poison["reason"]


def test_damage_report_blast_radius_finds_live_exposure(lantern_damage):
    by_id = {e["id"]: e for e in lantern_damage["entries"]}
    # f03 (Fly.io hosting) is dead, but the storage decision f13 and
    # the backup policy f27 were recorded as depending on it and are
    # still current — exactly the exposure the report exists to name.
    assert by_id["f03"]["blast_radius"] == ["f13", "f27"]
    assert by_id["f03"]["live_dependents"] == ["f13", "f27"]
    # f07 (EUR only) is dead; billing f08 and settlement f36 were
    # built on it and are still current.
    assert by_id["f07"]["blast_radius"] == ["f08", "f36"]
    assert by_id["f07"]["live_dependents"] == ["f08", "f36"]
    assert lantern_damage["exposed"] == 2
    assert lantern_damage["total_blast"] == 4


def test_belief_diff_lantern_window():
    d = belief_diff(LANTERN, "2026-03-01", "2026-05-19")
    changed = {(c["entity"], c["predicate"]): c for c in d["changed"]}
    assert changed[("database", "engine")]["from_value"] == "PostgreSQL 16"
    assert changed[("database", "engine")]["to_value"] == "CockroachDB"
    assert changed[("pricing", "model")]["to_value"] == \
        "usage-based EUR 0.40 per invoice"
    assert len(d["changed"]) == 5
    assert d["lost"] == []
    # the retraction is itself a belief gained inside the window
    gained = {(g["entity"], g["predicate"]) for g in d["gained"]}
    assert ("discount-policy", "approved_discount") in gained


def test_belief_diff_same_date_is_empty():
    d = belief_diff(LANTERN, "2026-05-19", "2026-05-19")
    assert d["changed"] == [] and d["gained"] == [] and d["lost"] == []


def test_belief_diff_real_world_history():
    d = belief_diff(REAL, "2023-06-01", "2026-01-01")
    changed = {(c["entity"], c["predicate"]): c for c in d["changed"]}
    uk = changed[("uk", "prime_minister")]
    assert uk["from_value"] == "Rishi Sunak"
    assert uk["to_value"] == "Keir Starmer"
    pope = changed[("vatican", "pope")]
    assert pope["from_value"] == "Pope Francis"
    assert pope["to_value"] == "Pope Leo XIV"
    # nothing was believed in 2023 that simply vanished by 2026:
    # every slot that existed kept a value (the world only replaced)
    assert d["beliefs_at_b"] >= d["beliefs_at_a"]


def test_damage_report_real_store_scales():
    from onefilebrain import realworld as rw
    rep = damage_report(REAL)
    assert rep["facts"] == len(rw.FACTS) >= 500
    # exactly one fact per chain is current; the rest are dead
    assert rep["dead"] == rep["facts"] - len(rw.CHAINS)
    # every dead real fact was closed by the next fact in its chain
    for e in rep["entries"]:
        assert e["closed_by"], e["id"]
        assert e["retracted"] is False  # the real world has no corrections
