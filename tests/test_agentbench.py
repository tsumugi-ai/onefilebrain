import hashlib
import json
import os

import pytest

from onefilebrain import agentbench
from onefilebrain import benchmark as bench
from onefilebrain import ingest

ROOT = os.path.join(os.path.dirname(__file__), "..")
TASKS = os.path.join(ROOT, "benchmark", "agent_tasks.json")


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("store") / "memory.rl")
    ingest.build(path)
    return path


@pytest.fixture(scope="module")
def tasks():
    return json.load(open(TASKS))["tasks"]


def test_task_set_is_wellformed(tasks):
    assert len(tasks) == 7
    for t in tasks:
        assert t["require"]
        for step in t["graph_steps"]:
            assert step["fn"] in bench.GRAPH_FNS
        assert t["flat_steps"]


def test_agent_graph_beats_flat(store, tasks):
    results = agentbench.run(store, tasks)
    g, b = agentbench.summarize(results)
    assert g["success"] == len(tasks), "graph condition must complete every task"
    assert g["stale"] == 0, "graph condition must never use a stale fact"
    assert b["success"] < g["success"]
    assert b["stale"] > 0, "flat condition is expected to misuse stale facts"
    assert g["tokens"] < b["tokens"]


def test_agent_bench_is_reproducible(store, tasks):
    r1 = agentbench.run(store, tasks)
    r2 = agentbench.run(store, tasks)
    key = lambda rs: [(r["id"], r["graph_ok"], r["flat_ok"], r["graph_stale"],
                       r["flat_stale"], r["graph_tokens"], r["flat_tokens"]) for r in rs]
    assert key(r1) == key(r2)


def test_agent_sealed_hash_matches_committed_file():
    digest = hashlib.sha256(open(TASKS, "rb").read()).hexdigest()
    readme = open(os.path.join(ROOT, "README.md")).read()
    assert digest in readme, "README must record the sealed agent-task-set hash"
