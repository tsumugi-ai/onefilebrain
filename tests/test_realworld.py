import hashlib
import json
import os

import pytest

from onefilebrain import benchmark as bench
from onefilebrain import ingest
from onefilebrain import realworld as rw

ROOT = os.path.join(os.path.dirname(__file__), "..")
QUESTIONS = os.path.join(ROOT, "benchmark", "real_questions.json")


def test_real_facts_are_wellformed():
    assert len(rw.FACTS) >= 300
    assert len(rw.CHAINS) >= 130
    by_id = {f["id"]: f for f in rw.FACTS}
    for f in rw.FACTS:
        # every fact is verifiable: it carries a source note, and the
        # statement contains the value verbatim (the flat baseline sees
        # exactly the same statement)
        assert f["source"], f["id"]
        assert f["value"] in f["statement"], f["id"]
        if f["supersedes"]:
            prev = by_id[f["supersedes"]]
            assert prev["date"] < f["date"], f["id"]
            assert prev["entity"] == f["entity"] and prev["predicate"] == f["predicate"]
            assert f["reason"], f["id"]


def test_real_chains_are_chronological():
    for c in rw.CHAINS:
        fs = rw.chain(c[0], c[3])
        dates = [f["date"] for f in fs]
        assert dates == sorted(dates) and len(set(dates)) == len(dates), c[0]


@pytest.fixture(scope="module")
def real_store(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("realstore") / "real_memory.rl")
    ingest.build(path, wm=rw)
    return path


@pytest.fixture(scope="module")
def real_questions():
    return json.load(open(QUESTIONS))["questions"]


def test_real_question_set_is_wellformed(real_questions):
    assert len(real_questions) >= 150
    cats = {q["category"] for q in real_questions}
    assert cats == {"current", "as-of", "supersession", "provenance",
                    "dependency", "impact"}
    for q in real_questions:
        assert q["graph"]["fn"] in bench.GRAPH_FNS
        assert q["expect"]


def test_real_benchmark_graph_beats_flat(real_store, real_questions):
    results = bench.run(real_store, real_questions, rw.FACTS,
                        {p["id"]: p["name"] for p in rw.PEOPLE})
    total, _ = bench.summarize(results)
    assert total["correct"] >= int(0.98 * total["n"]), \
        "graph recall must be near-perfect on real facts"
    assert total["flat_correct"] < total["correct"]
    assert total["graph_tokens"] < total["flat_tokens"]


def test_real_dependencies_survive_ingest(real_store):
    """DEPENDS_ON edges include forward references (a fact depending on
    a fact that sorts later in the fact list) — regression test for the
    two-pass linking in ingest.build."""
    from onefilebrain.recall import Memory
    mem = Memory(real_store)
    android = rw.chain("android", "latest_version")[-1]
    ans = mem.depends_on(android["id"])
    kernel = rw.chain("linux-kernel", "current_longterm")[-1]
    assert ans.fields["depends_on"] == [kernel["id"]]
    imp = mem.impact(kernel["id"])
    assert android["id"] in imp.fields["impacted"]
    mem.close()


def test_real_sealed_hash_matches_committed_file():
    digest = hashlib.sha256(open(QUESTIONS, "rb").read()).hexdigest()
    readme = open(os.path.join(ROOT, "README.md")).read()
    assert digest in readme, "README must record the sealed real-world question-set hash"
