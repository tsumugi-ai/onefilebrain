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
    assert len(rw.FACTS) >= 80
    assert len(rw.CHAINS) >= 25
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
    assert len(real_questions) >= 40
    cats = {q["category"] for q in real_questions}
    assert cats == {"current", "as-of", "supersession", "provenance"}
    for q in real_questions:
        assert q["graph"]["fn"] in bench.GRAPH_FNS
        assert q["expect"]


def test_real_benchmark_graph_beats_flat(real_store, real_questions):
    results = bench.run(real_store, real_questions, rw.FACTS,
                        {p["id"]: p["name"] for p in rw.PEOPLE})
    total, _ = bench.summarize(results)
    assert total["correct"] >= 44, "graph recall must be near-perfect on real facts"
    assert total["flat_correct"] < total["correct"]
    assert total["graph_tokens"] < total["flat_tokens"]


def test_real_sealed_hash_matches_committed_file():
    digest = hashlib.sha256(open(QUESTIONS, "rb").read()).hexdigest()
    readme = open(os.path.join(ROOT, "README.md")).read()
    assert digest in readme, "README must record the sealed real-world question-set hash"
