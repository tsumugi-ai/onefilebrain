import os

import pytest

from onefilebrain import ingest
from onefilebrain.model import connect, rows


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("store") / "memory.rl")
    ingest.build(path)
    return path


def test_node_and_relationship_counts(store):
    conn = connect(store)
    cur = conn.cursor()
    assert rows(cur, "MATCH (n) RETURN count(n) AS c")[0]["c"] == 74
    assert rows(cur, "MATCH ()-[r]->() RETURN count(r) AS c")[0]["c"] == 166
    conn.close()


def test_fact_population(store):
    conn = connect(store)
    cur = conn.cursor()
    assert rows(cur, "MATCH (f:Fact) RETURN count(f) AS c")[0]["c"] == 36
    assert rows(cur, "MATCH (f:Fact) WHERE f.valid_to IS NULL RETURN count(f) AS c")[0]["c"] == 30
    assert rows(cur, "MATCH (e:Episode) RETURN count(e) AS c")[0]["c"] == 11
    conn.close()


def test_store_is_a_single_file(store):
    assert os.path.isfile(store)
    assert 0 < os.path.getsize(store) < 1_000_000


def test_cypher_export_matches(tmp_path):
    out = str(tmp_path / "world.cypher")
    ingest.export_cypher(out)
    text = open(out).read()
    assert "CockroachDB" in text
    assert text.count("CREATE (n:Fact") == 36
    assert "CONTRADICTS" in text
