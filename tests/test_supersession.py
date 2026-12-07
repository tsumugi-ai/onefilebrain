import pytest

from onefilebrain import ingest
from onefilebrain.model import rows
from onefilebrain.recall import Memory


@pytest.fixture(scope="module")
def mem(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("store") / "memory.rl")
    ingest.build(path)
    m = Memory(path)
    yield m
    m.close()


def test_superseded_fact_window_is_closed(mem):
    r = rows(mem.cur, "MATCH (f:Fact {id:'f02'}) RETURN toString(f.valid_to) AS vt")
    assert r[0]["vt"] == "2026-03-03"


def test_current_recall_never_returns_stale(mem):
    for entity, predicate, stale in [
        ("database", "engine", "PostgreSQL 16"),
        ("auth", "method", "email + password"),
        ("pricing", "model", "per-seat EUR 12/month"),
        ("hosting", "platform", "Fly.io"),
        ("currency", "support", "EUR only"),
    ]:
        assert mem.current_fact(entity, predicate).fields["value"] != stale


def test_supersession_carries_reason(mem):
    a = mem.supersession("database", "engine")
    assert a.fields["superseded_value"] == "PostgreSQL 16"
    assert "820" in a.fields["reason"]


def test_contradiction_detected_and_temporal(mem):
    open_pairs = mem.contradictions(on_date="2026-05-06").fields["pairs"]
    assert open_pairs == [["f11", "f31"]]
    # after the correction (2026-05-12) the conflict is no longer open
    assert mem.contradictions(on_date="2026-05-20").fields["pairs"] == []
    # but the historical record of the conflict remains queryable
    assert mem.contradictions().fields["pairs"] == [["f11", "f31"]]


def test_poisoned_fact_is_retracted_not_current(mem):
    st = mem.fact_status("f31")
    assert st.fields["status"] == "retracted"
    assert st.fields["superseded_by"] == "f32"
    cur = mem.current_fact("discount-policy", "approved_discount")
    assert cur.fields["fact_id"] == "f32"
    assert mem.current_fact("discount-policy", "max_discount").fields["value"] == "15%"
