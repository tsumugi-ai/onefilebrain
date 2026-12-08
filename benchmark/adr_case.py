#!/usr/bin/env python3
"""Case study (NOT part of the sealed benchmark): a real, overturned
open-source decision — the removal of Python's distutils.

PEPs are Python's architecture decision records. PEP 632 deprecated
distutils in Python 3.10 and removed it in 3.12 — a decision that
overturned two decades of "distutils is how you build Python
packages". Any team wiki, runbook or LLM context that still carries
the pre-2021 lines will answer today's questions with yesterday's
decision. This script encodes the decision chain as a OneFileBrain
graph and as flat text lines, then asks both the same questions.

Sources (checked 2026-12-09): PEP 632 (peps.python.org/pep-0632,
Steve Dower, created 2020-09-03): "In Python 3.10 and 3.11,
distutils will be formally marked as deprecated... In Python 3.12,
distutils will no longer be installed... Code that imports
distutils will no longer work from Python 3.12", migration advice:
setuptools; "setuptools version 48 includes the complete copy of
distutils". Python 3.10 released 2021-10-04, Python 3.12 released
2023-10-02 (python.org release pages).

Writes docs/adr-case-study.md. The store is built in a temp file;
nothing here touches the sealed suites.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from onefilebrain.baseline import FlatMemory
from onefilebrain.benchmark import check
from onefilebrain.model import connect, run
from onefilebrain.recall import Memory

FACTS = [
    {"id": "a1", "date": "2020-09-03", "entity": "distutils", "predicate": "stdlib_status",
     "value": "standard library (setuptools recommended)",
     "statement": "distutils is a standard library module for building and distributing "
                  "Python packages; its documentation has long recommended setuptools instead.",
     "valid_from": "2020-09-03", "supersedes": None, "decided_by": None, "depends_on": []},
    {"id": "a2", "date": "2021-10-04", "entity": "distutils", "predicate": "stdlib_status",
     "value": "deprecated",
     "statement": "Python 3.10 formally deprecates distutils under PEP 632: importing "
                  "distutils raises a DeprecationWarning.",
     "valid_from": "2021-10-04", "supersedes": "a1", "decided_by": "steve-dower",
     "depends_on": ["a5"]},
    {"id": "a3", "date": "2023-10-02", "entity": "distutils", "predicate": "stdlib_status",
     "value": "removed from the standard library",
     "statement": "Python 3.12 removes distutils from the standard library (PEP 632): "
                  "code that imports distutils no longer works.",
     "valid_from": "2023-10-02", "supersedes": "a2", "decided_by": None, "depends_on": []},
    {"id": "a4", "date": "2020-09-03", "entity": "distutils", "predicate": "migration_target",
     "value": "setuptools",
     "statement": "PEP 632 migration advice: use setuptools, which vendors its own copy "
                  "of distutils, or an alternative PEP 517 build backend.",
     "valid_from": "2020-09-03", "supersedes": None, "decided_by": None, "depends_on": []},
    {"id": "a5", "date": "2020-09-03", "entity": "setuptools", "predicate": "distutils_dependency",
     "value": "independent since setuptools 48",
     "statement": "setuptools 48 includes a complete copy of distutils and is no longer "
                  "dependent on the standard library's copy.",
     "valid_from": "2020-09-03", "supersedes": None, "decided_by": None, "depends_on": []},
]
PEOPLE = [{"id": "steve-dower", "name": "Steve Dower"}]

QUESTIONS = [
    {"id": "c1", "q": "What is the status of distutils in the standard library now?",
     "fn": "current_fact", "args": {"entity": "distutils", "predicate": "stdlib_status"},
     "expect": {"value": "removed from the standard library"}},
    {"id": "c2", "q": "What was the status of distutils on 2021-01-01?",
     "fn": "fact_as_of", "args": {"entity": "distutils", "predicate": "stdlib_status", "date": "2021-01-01"},
     "expect": {"value": "standard library (setuptools recommended)"}},
    {"id": "c3", "q": "What was the status of distutils on 2022-06-01?",
     "fn": "fact_as_of", "args": {"entity": "distutils", "predicate": "stdlib_status", "date": "2022-06-01"},
     "expect": {"value": "deprecated"}},
    {"id": "c4", "q": "How did the distutils decision evolve?",
     "fn": "history", "args": {"entity": "distutils", "predicate": "stdlib_status"},
     "expect": {"chain": ["a3", "a2", "a1"]}},
    {"id": "c5", "q": "What should projects use instead of distutils?",
     "fn": "current_fact", "args": {"entity": "distutils", "predicate": "migration_target"},
     "expect": {"value": "setuptools"}},
    {"id": "c6", "q": "What made the deprecation of distutils possible?",
     "fn": "depends_on", "args": {"fact_id": "a2"},
     "expect": {"depends_on": ["a5"]}},
]

CANDIDATES = {"value": {"candidates": [
    ["standard library module for building and distributing", "standard library (setuptools recommended)"],
    ["formally deprecates distutils", "deprecated"],
    ["removes distutils from the standard library", "removed from the standard library"],
    ["use setuptools, which vendors its own copy", "setuptools"],
]}}


def build_store(path):
    conn = connect(path)
    cur = conn.cursor()
    run(cur, "CREATE (e:Episode {id: 'pep632', title: 'PEP 632 — Deprecate distutils', "
             "date: date('2020-09-03')})")
    run(cur, "CREATE (a:Agent {id: 'python-community'})")
    run(cur, "MATCH (e:Episode {id:'pep632'}), (a:Agent {id:'python-community'}) "
             "CREATE (e)-[:BY_AGENT]->(a)")
    run(cur, "CREATE (p:Person {id: 'steve-dower', name: 'Steve Dower'})")
    vt = {}
    for f in FACTS:
        if f["supersedes"]:
            vt[f["supersedes"]] = f["valid_from"]
    for f in FACTS:
        run(cur, "MERGE (e:Entity {id: $eid})", {"eid": f["entity"]})
        stmt = ("CREATE (f:Fact {id: $id, kind: 'decision', predicate: $pred, value: $val, "
                "statement: $st, valid_from: date($vf)"
                + (", valid_to: date($vt)" if f["id"] in vt else "") + "})")
        params = {"id": f["id"], "pred": f["predicate"], "val": f["value"],
                  "st": f["statement"], "vf": f["valid_from"]}
        if f["id"] in vt:
            params["vt"] = vt[f["id"]]
        run(cur, stmt, params)
        run(cur, "MATCH (f:Fact {id:$id}), (e:Entity {id:$eid}) CREATE (f)-[:ABOUT]->(e)",
            {"id": f["id"], "eid": f["entity"]})
        run(cur, "MATCH (f:Fact {id:$id}), (e:Episode {id:'pep632'}) "
                 "CREATE (f)-[:RECORDED_IN]->(e)", {"id": f["id"]})
        if f["decided_by"]:
            run(cur, "MATCH (f:Fact {id:$id}), (p:Person {id:'steve-dower'}) "
                     "CREATE (f)-[:DECIDED_BY]->(p)", {"id": f["id"]})
    for f in FACTS:
        if f["supersedes"]:
            run(cur, "MATCH (n:Fact {id:$n}), (o:Fact {id:$o}) CREATE (n)-[:SUPERSEDES]->(o)",
                {"n": f["id"], "o": f["supersedes"]})
        for d in f["depends_on"]:
            run(cur, "MATCH (n:Fact {id:$n}), (o:Fact {id:$o}) CREATE (n)-[:DEPENDS_ON]->(o)",
                {"n": f["id"], "o": d})
    conn.commit()
    conn.close()


def main():
    from onefilebrain.benchmark import GRAPH_FNS
    tmp = tempfile.mkdtemp()
    store = f"{tmp}/adr.rl"
    build_store(store)
    mem = Memory(store)
    flat = FlatMemory(FACTS, {p["id"]: p["name"] for p in PEOPLE})
    rows = []
    for q in QUESTIONS:
        g = GRAPH_FNS[q["fn"]](mem, q["args"])
        g_ok = check(q["expect"], g.fields)
        b_fields, _ = flat.answer(q["q"], CANDIDATES)
        b_ok = check(q["expect"], b_fields) if q["fn"] in ("current_fact", "fact_as_of") else False
        rows.append((q, g_ok, b_ok, g.fields, b_fields))
    mem.close()
    g_n = sum(1 for _, ok, _, _, _ in rows if ok)
    b_n = sum(1 for _, _, ok, _, _ in rows if ok)
    lines = [
        "# Case study — a real overturned decision: PEP 632 and the removal of distutils",
        "",
        "OneFileBrain's shipped suites are a fictional project and a",
        "public-record corpus. This case study is the third shape of",
        "evidence: a **real engineering decision record** — a Python",
        "Enhancement Proposal, the Python ecosystem's ADR equivalent —",
        "whose decision was later overturned, encoded both as a graph",
        "and as flat text, and asked the same questions. It is a case",
        "study, not a benchmark: six questions, hand-built, unsealed.",
        "",
        "The decision chain (PEP 632, Steve Dower, created 2020-09-03;",
        "sources: peps.python.org/pep-0632, checked 2026-12-09;",
        "Python 3.10 released 2021-10-04, 3.12 released 2023-10-02):",
        "",
        "- **a1** — distutils is a standard-library module (its docs",
        "  already recommend setuptools).",
        "- **a5** — setuptools 48 vendors a complete copy of distutils",
        "  and no longer depends on the standard library's copy — the",
        "  fact that made removal possible (a2 DEPENDS_ON a5).",
        "- **a2** — Python 3.10 (2021-10-04): distutils formally",
        "  deprecated; `import distutils` warns. Supersedes a1.",
        "- **a3** — Python 3.12 (2023-10-02): distutils removed; code",
        "  importing it no longer works. Supersedes a2.",
        "- **a4** — migration target: setuptools (or a PEP 517 backend).",
        "",
        "## Results",
        "",
        f"Graph: **{g_n}/6**. Flat (BM25 + extractor over the same facts",
        f"as text lines): **{b_n}/6** — the flat condition is only scored",
        "on the value questions (c1–c3, c5); it has no operation for",
        "history (c4) or rationale (c6) at all, which is itself part of",
        "the finding.",
        "",
        "| id | question | graph | flat |",
        "|---|---|---|---|",
    ]
    for q, g_ok, b_ok, _, _ in rows:
        flat_cell = ("OK" if b_ok else "FAIL") if q["fn"] in ("current_fact", "fact_as_of") else "no operation"
        lines.append(f"| {q['id']} | {q['q']} | {'OK' if g_ok else 'FAIL'} | {flat_cell} |")
    lines += [
        "",
        "Where flat fails is time: it has no as-of operation, so the",
        "two dated questions get whichever line matches best today —",
        "c2 (status in January 2021) is answered 'deprecated' (a status",
        "that only began in October 2021) and c3 (June 2022) is",
        "answered 'removed' (an event of October 2023). Both wrong, in",
        "opposite directions. The graph answers from the validity",
        "windows, and can also show the whole chain (c4) and the fact",
        "that made the overturn possible (c6) — the two questions a",
        "team actually asks when a decision record is reopened.",
        "",
        "Reproduce: `.venv/bin/python benchmark/adr_case.py`",
        "(builds the mini-store in a temp dir; writes this file).",
        "",
    ]
    out = Path(__file__).resolve().parent.parent / "docs" / "adr-case-study.md"
    out.write_text("\n".join(lines))
    print(f"ADR case: graph {g_n}/6, flat {b_n}/4 scored value questions")
    for q, g_ok, b_ok, gf, bf in rows:
        print(f"  {q['id']}: graph={'OK' if g_ok else 'FAIL'} flat={'OK' if b_ok else 'FAIL'} "
              f"g={gf} b={bf}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
