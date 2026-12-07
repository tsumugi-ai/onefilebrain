import pytest

from onefilebrain import ingest
from onefilebrain.recall import Memory


@pytest.fixture(scope="module")
def mem(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("store") / "memory.rl")
    ingest.build(path)
    m = Memory(path)
    yield m
    m.close()


def test_current_fact_with_provenance(mem):
    a = mem.current_fact("database", "engine")
    assert a.fields["value"] == "CockroachDB"
    assert a.fields["fact_id"] == "f16"
    assert a.fields["episode"] == "e5"
    assert a.fields["agent"] == "atlas"
    assert a.fields["decided_by"] == "Ken Watanabe"
    assert a.paths and a.context_tokens > 0


def test_current_fact_recorded_by_second_agent(mem):
    a = mem.current_fact("hosting", "platform")
    assert a.fields["value"] == "Hetzner + Coolify"
    assert a.fields["agent"] == "beacon"


def test_fact_as_of(mem):
    assert mem.fact_as_of("database", "engine", "2026-02-01").fields["value"] == "PostgreSQL 16"
    assert mem.fact_as_of("database", "engine", "2026-03-03").fields["value"] == "CockroachDB"
    assert mem.fact_as_of("auth", "method", "2026-03-01").fields["value"] == "email + password"
    assert mem.fact_as_of("pricing", "model", "2026-03-15").fields["value"] == "per-seat EUR 12/month"


def test_history_chain(mem):
    h = mem.history("pricing", "model")
    assert h.fields["chain"] == ["f22", "f10"]
    assert h.fields["values"][0] == "usage-based EUR 0.40 per invoice"


def test_depends_on_direct_and_transitive(mem):
    assert mem.depends_on("f16").fields["depends_on"] == ["f01", "f15"]
    assert mem.depends_on("f20").fields["depends_on"] == ["f19"]
    assert mem.depends_on("f20", transitive=True).fields["depends_on"] == ["f18", "f19"]


def test_impact_closure(mem):
    assert mem.impact("f05").fields["impacted"] == ["f07", "f08", "f14", "f36"]
    assert mem.impact("f13").fields["impacted"] == ["f27"]


def test_graph_context_is_smaller_than_full_dump(mem):
    a = mem.current_fact("database", "engine")
    # the whole memory serialized would be thousands of tokens; a recall
    # must return only the relevant subgraph
    assert a.context_tokens < 150
