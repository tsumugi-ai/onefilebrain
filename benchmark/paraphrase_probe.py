#!/usr/bin/env python3
"""Paraphrase probe (NOT sealed, NOT part of the benchmark).

Runs the hybrid entry point and the retrieval-only ablation over
author-written rewordings of sealed-suite questions
(benchmark/paraphrase_probe.json). The sealed question files are
read only for nothing — the probe carries its own expected values,
copied from the sealed questions it rewords.

Purpose: the hybrid ranking was revised by error analysis on the
sealed-wording subset (see hybrid_results.md). This probe checks
the front door on phrasings that subset never contained, as a
guard against having tuned the ranker to the eval's exact wording.
It is a smoke test written by the author, who knew the answers —
reported as such, with every failure listed.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from onefilebrain.hybrid import TfidfIndex, hybrid_answer, load_facts
from onefilebrain.recall import Memory

ROOT = Path(__file__).resolve().parent.parent
STORES = {"Lantern": "data/memory.rl", "Real-world": "data/real_memory.rl"}


def main():
    probe = json.loads((ROOT / "benchmark" / "paraphrase_probe.json").read_text())
    by_suite = {}
    for q in probe["questions"]:
        by_suite.setdefault(q["suite"], []).append(q)

    rows = []
    for suite, questions in by_suite.items():
        mem = Memory(str(ROOT / STORES[suite]))
        facts = load_facts(mem)
        index = TfidfIndex(facts)
        for q in questions:
            h = hybrid_answer(mem, facts, index, q["question"])
            h_value = h["verified"]["value"] if h["verified"] else None
            r_value = h["candidates"][0]["value"] if h["candidates"] else None
            rows.append({
                **q,
                "hybrid_value": h_value,
                "hybrid_ok": h_value == q["expect_value"],
                "retrieval_value": r_value,
                "retrieval_ok": r_value == q["expect_value"],
                "overruled": len(h["overruled"]),
            })
        mem.close()

    n = len(rows)
    h_ok = sum(r["hybrid_ok"] for r in rows)
    r_ok = sum(r["retrieval_ok"] for r in rows)
    lines = [
        "# Paraphrase probe — the front door on phrasings the eval never showed it",
        "",
        "Author-written rewordings of sealed-suite questions",
        "(`benchmark/paraphrase_probe.json`; the sealed files are",
        "untouched). **Not sealed, not independent**: the author wrote",
        "the rewordings knowing the expected values. Its job is narrow",
        "— the hybrid slot ranking was revised by error analysis on",
        "the sealed wording, and this checks that the revision did not",
        "just memorise that wording. Value accuracy only.",
        "",
        f"**Hybrid: {h_ok}/{n} — retrieval-only: {r_ok}/{n}** on the reworded questions.",
        "",
        "| id | based on | reworded question | expected | hybrid | retrieval-only |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['based_on']} | {r['question']} | {r['expect_value']} | "
            f"{'✓ ' if r['hybrid_ok'] else '✗ '}{r['hybrid_value']} | "
            f"{'✓ ' if r['retrieval_ok'] else '✗ '}{r['retrieval_value']} |")
    fails = [r for r in rows if not r["hybrid_ok"]]
    lines += ["", "## Probe failures (honest log)", ""]
    if fails:
        for r in fails:
            lines.append(f"- {r['id']} (rewords {r['based_on']}): \"{r['question']}\" "
                         f"— expected '{r['expect_value']}', hybrid answered '{r['hybrid_value']}'")
    else:
        lines.append("None.")
    lines.append("")
    out = ROOT / "benchmark" / "paraphrase_results.md"
    out.write_text("\n".join(lines))
    print(f"paraphrase probe: hybrid {h_ok}/{n}, retrieval-only {r_ok}/{n}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
