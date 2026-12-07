import hashlib
import json
import os

import pytest

from onefilebrain import benchmark as bench
from onefilebrain import ingest

ROOT = os.path.join(os.path.dirname(__file__), "..")
QUESTIONS = os.path.join(ROOT, "benchmark", "questions.json")


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("store") / "memory.rl")
    ingest.build(path)
    return path


@pytest.fixture(scope="module")
def questions():
    return json.load(open(QUESTIONS))["questions"]


def test_question_set_is_wellformed(questions):
    assert len(questions) == 25
    cats = {q["category"] for q in questions}
    assert cats == {"current", "provenance", "dependency", "supersession",
                    "as-of", "impact", "contradiction"}
    for q in questions:
        assert q["graph"]["fn"] in bench.GRAPH_FNS
        assert q["expect"]


def test_benchmark_graph_beats_flat(store, questions):
    results = bench.run(store, questions)
    total, _ = bench.summarize(results)
    assert total["correct"] >= 24, "graph recall must be near-perfect on deterministic traversals"
    assert total["flat_correct"] < total["correct"]
    # graph context must be smaller in aggregate than the flat top-5 context
    assert total["graph_tokens"] < total["flat_tokens"]


def test_benchmark_is_reproducible(store, questions):
    r1 = bench.run(store, questions)
    r2 = bench.run(store, questions)
    assert [(r["id"], r["graph_ok"], r["flat_ok"], r["graph_tokens"], r["flat_tokens"])
            for r in r1] == \
           [(r["id"], r["graph_ok"], r["flat_ok"], r["graph_tokens"], r["flat_tokens"])
            for r in r2]


def test_sealed_hash_matches_committed_file():
    digest = hashlib.sha256(open(QUESTIONS, "rb").read()).hexdigest()
    readme = open(os.path.join(ROOT, "README.md")).read()
    assert digest in readme, "README must record the sealed question-set hash"
