"""Multi-hop recall benchmark: graph memory vs flat-text (BM25) memory.

The question set lives in benchmark/questions.json and is SEALED before
the official run: its SHA-256 is recorded in the README and in git
history, and the runner refuses to run if the file no longer matches
the hash passed with --sealed-hash (so results cannot be produced by
quietly editing questions after the fact).

Both conditions see the same underlying facts. The graph condition
answers with the recall API in recall.py; the flat condition retrieves
the top-5 text lines with BM25 and extracts answers from that context
only. A question is correct only if *every* expected field matches.
Context size (estimated tokens of the context each condition must hand
to a model) is reported per question and in aggregate.

Usage:
    python -m onefilebrain.benchmark --store data/memory.rl \
        --questions benchmark/questions.json --out benchmark/results.md \
        [--sealed-hash <sha256>]
"""

import argparse
import hashlib
import json
import sys

from .baseline import FlatMemory
from .recall import Answer, Memory
from .tokens import estimate_tokens


def _contradiction_open(mem, args):
    ans = mem.contradictions(on_date=args["date"])
    ans.fields = {"open_contradiction": "yes" if ans.fields["pairs"] else "no",
                  "pairs": ans.fields["pairs"]}
    return ans


GRAPH_FNS = {
    "current_fact": lambda mem, a: mem.current_fact(a["entity"], a["predicate"]),
    "fact_as_of": lambda mem, a: mem.fact_as_of(a["entity"], a["predicate"], a["date"]),
    "supersession": lambda mem, a: mem.supersession(a["entity"], a["predicate"]),
    "history": lambda mem, a: mem.history(a["entity"], a["predicate"]),
    "depends_on": lambda mem, a: mem.depends_on(a["fact_id"], a.get("transitive", False)),
    "impact": lambda mem, a: mem.impact(a["fact_id"]),
    "contradiction_open": _contradiction_open,
    "fact_status": lambda mem, a: mem.fact_status(a["fact_id"]),
    "fact_source": lambda mem, a: mem.fact_source(a["fact_id"]),
}


def check(expect, fields):
    """All expected fields must match. '<key>_contains' does a substring
    check against fields[<key>]. Lists compare as sets."""
    for key, want in expect.items():
        if key.endswith("_contains"):
            got = fields.get(key[: -len("_contains")])
            if got is None or str(want) not in str(got):
                return False
            continue
        got = fields.get(key)
        if isinstance(want, list):
            if not isinstance(got, list) or sorted(map(str, got)) != sorted(map(str, want)):
                return False
        elif got != want:
            return False
    return True


def run(store_path, questions, flat_facts=None, flat_people=None):
    mem = Memory(store_path)
    flat = FlatMemory(flat_facts, flat_people)
    results = []
    for q in questions:
        g_ans = GRAPH_FNS[q["graph"]["fn"]](mem, q["graph"]["args"])
        g_ok = check(q["expect"], g_ans.fields)
        b_fields, retrieved = flat.answer(q["question"], q["baseline_candidates"])
        b_ok = check(q["expect"], b_fields)
        b_ctx = flat.context_text(retrieved)
        results.append({
            "id": q["id"], "category": q["category"], "question": q["question"],
            "graph_ok": g_ok, "graph_fields": g_ans.fields,
            "graph_tokens": g_ans.context_tokens, "graph_paths": g_ans.paths,
            "flat_ok": b_ok, "flat_fields": b_fields,
            "flat_tokens": estimate_tokens(b_ctx),
            "flat_retrieved": [fid for fid, _, _ in retrieved],
        })
    mem.close()
    return results


def summarize(results):
    def agg(rs):
        return {
            "correct": sum(1 for r in rs if r["graph_ok"]),
            "flat_correct": sum(1 for r in rs if r["flat_ok"]),
            "n": len(rs),
            "graph_tokens": sum(r["graph_tokens"] for r in rs),
            "flat_tokens": sum(r["flat_tokens"] for r in rs),
        }
    total = agg(results)
    by_cat = {}
    for r in results:
        by_cat.setdefault(r["category"], []).append(r)
    return total, {c: agg(rs) for c, rs in by_cat.items()}


def render_md(results, qhash, title=None, note=None):
    total, by_cat = summarize(results)
    lines = [
        title or "# Benchmark results — graph memory vs flat-text memory",
        "",
        f"Question set SHA-256: `{qhash}`",
        "",
        note or ("Conditions: **graph** = OneFileBrain recall over the Relate store; "
                 "**flat** = BM25 top-5 over the same facts as text lines. "
                 "A question is correct only if every expected field matches. "
                 "Context tokens are estimated as ceil(chars/4) for both conditions."),
        "",
        "## Totals",
        "",
        "| condition | correct | context tokens (total) | avg tokens / question |",
        "|---|---|---|---|",
        f"| graph (Relate) | {total['correct']}/{total['n']} | {total['graph_tokens']} | {total['graph_tokens']/total['n']:.1f} |",
        f"| flat (BM25 top-5) | {total['flat_correct']}/{total['n']} | {total['flat_tokens']} | {total['flat_tokens']/total['n']:.1f} |",
        "",
        "## By category",
        "",
        "| category | n | graph | flat |",
        "|---|---|---|---|",
    ]
    for cat, a in by_cat.items():
        lines.append(f"| {cat} | {a['n']} | {a['correct']} | {a['flat_correct']} |")
    lines += ["", "## Per question", "",
              "| id | category | graph | flat | graph tokens | flat tokens |",
              "|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['id']} | {r['category']} | {'OK' if r['graph_ok'] else 'MISS'} "
                     f"| {'OK' if r['flat_ok'] else 'MISS'} | {r['graph_tokens']} | {r['flat_tokens']} |")
    lines += ["", "## Graph misses (honest log)", ""]
    misses = [r for r in results if not r["graph_ok"]]
    if not misses:
        lines.append("None.")
    for r in misses:
        lines.append(f"- {r['id']} ({r['category']}): {r['question']} -> got {r['graph_fields']}")
    lines += ["", "## Flat-baseline misses", ""]
    for r in [r for r in results if not r["flat_ok"]]:
        lines.append(f"- {r['id']} ({r['category']}): {r['question']} -> got {r['flat_fields']} "
                     f"from lines {[x for x in r['flat_retrieved']]}")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", default="data/memory.rl")
    ap.add_argument("--questions", default="benchmark/questions.json")
    ap.add_argument("--out", default="benchmark/results.md")
    ap.add_argument("--sealed-hash", default=None)
    ap.add_argument("--world", choices=["lantern", "real"], default="lantern",
                    help="which fact set the flat baseline sees")
    ap.add_argument("--title", default=None)
    ap.add_argument("--note", default=None)
    args = ap.parse_args()

    raw = open(args.questions, "rb").read()
    qhash = hashlib.sha256(raw).hexdigest()
    if args.sealed_hash and args.sealed_hash != qhash:
        print(f"REFUSING TO RUN: questions file hash {qhash} != sealed hash {args.sealed_hash}",
              file=sys.stderr)
        return 2
    questions = json.loads(raw)["questions"]
    if args.world == "real":
        from . import realworld
        results = run(args.store, questions, realworld.FACTS,
                      {p["id"]: p["name"] for p in realworld.PEOPLE})
    else:
        results = run(args.store, questions)
    total, _ = summarize(results)
    md = render_md(results, qhash, title=args.title, note=args.note)
    with open(args.out, "w") as fh:
        fh.write(md)
    print(f"questions: {len(results)}  hash: {qhash}")
    print(f"graph: {total['correct']}/{total['n']} correct, {total['graph_tokens']} context tokens")
    print(f"flat : {total['flat_correct']}/{total['n']} correct, {total['flat_tokens']} context tokens")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
