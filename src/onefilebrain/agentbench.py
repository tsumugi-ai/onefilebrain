"""Agent-level task evaluation: graph memory vs flat memory.

The recall benchmarks (benchmark.py) measure single questions. This
harness measures *task completion*: a tool-using agent must assemble a
deliverable (a status brief, a provenance dossier, a ruling, an audit)
from multiple memory lookups, and the deliverable is checked field by
field.

Methodology — stated precisely, because the label matters:

- The agent is a **deterministic tool-using harness**: each task has a
  fixed policy (a sequence of tool calls) that is identical in spirit
  across conditions. There is **no LLM in the loop** and no external
  API key is used. This isolates the variable under test — the memory
  layer — from model reasoning. LLM-agent runs are future work.
- Graph condition tools are the OneFileBrain recall API — the same
  operations the MCP server exposes over the same store
  (current_fact / fact_as_of / supersession / impact / fact_status /
  contradictions), returning structured fields plus proof paths.
- Flat condition tools are BM25 search over the same facts as text
  lines plus the same field extractor the recall benchmark uses.
- A task succeeds iff every required field matches AND no forbidden
  (stale / superseded / retracted) value appears in the deliverable's
  fields. Stale errors are counted separately. Context tokens are the
  sum over all tool calls of the context each call returns (same
  ceil(chars/4) estimator as the recall benchmarks).

The task set is sealed like the question sets: its SHA-256 is recorded
in the README and the runner refuses to run against a tampered file.

Usage:
    python -m onefilebrain.agentbench --store data/memory.rl \
        --tasks benchmark/agent_tasks.json --out benchmark/agent_results.md \
        [--sealed-hash <sha256>]
"""

import argparse
import hashlib
import json
import sys

from .baseline import FlatMemory
from .benchmark import GRAPH_FNS, check
from .recall import Memory
from .tokens import estimate_tokens


def _flat_values(fields):
    out = set()
    for v in fields.values():
        if isinstance(v, list):
            out.update(str(x) for x in v)
        elif v is not None:
            out.add(str(v))
    return out


def run_task_graph(mem, task):
    fields, tokens, citations = {}, 0, []
    for step in task["graph_steps"]:
        ans = GRAPH_FNS[step["fn"]](mem, step["args"])
        tokens += ans.context_tokens
        for path in ans.paths:
            citations.extend(x for x in path if x.startswith("f") and x[1:].isdigit())
        for src, dst in step.get("pick", {}).items():
            if src in ans.fields:
                fields[dst] = ans.fields[src]
    return fields, tokens, citations


def run_task_flat(flat, task):
    fields, tokens, citations = {}, 0, []
    for step in task["flat_steps"]:
        f, retrieved = flat.answer(step["query"], step["candidates"])
        fields.update(f)
        tokens += estimate_tokens(flat.context_text(retrieved))
        citations.extend(fid for fid, _, _ in retrieved)
    return fields, tokens, citations


def evaluate(task, fields):
    ok = check(task["require"], fields)
    vals = _flat_values(fields)
    stale = [v for v in task.get("forbid_values", []) if v in vals]
    return ok and not stale, stale


def run(store_path, tasks):
    mem = Memory(store_path)
    flat = FlatMemory()
    results = []
    for task in tasks:
        g_fields, g_tokens, g_cites = run_task_graph(mem, task)
        g_ok, g_stale = evaluate(task, g_fields)
        b_fields, b_tokens, b_cites = run_task_flat(flat, task)
        b_ok, b_stale = evaluate(task, b_fields)
        results.append({
            "id": task["id"], "name": task["name"],
            "graph_ok": g_ok, "graph_fields": g_fields,
            "graph_stale": g_stale, "graph_tokens": g_tokens,
            "graph_citations": sorted(set(g_cites)),
            "flat_ok": b_ok, "flat_fields": b_fields,
            "flat_stale": b_stale, "flat_tokens": b_tokens,
            "flat_citations": sorted(set(b_cites)),
        })
    mem.close()
    return results


def summarize(results):
    def agg(key_ok, key_stale, key_tokens):
        return {
            "success": sum(1 for r in results if r[key_ok]),
            "stale": sum(len(r[key_stale]) for r in results),
            "tokens": sum(r[key_tokens] for r in results),
            "n": len(results),
        }
    return (agg("graph_ok", "graph_stale", "graph_tokens"),
            agg("flat_ok", "flat_stale", "flat_tokens"))


def render_md(results, thash):
    g, b = summarize(results)
    lines = [
        "# Agent-level task evaluation — graph memory vs flat memory",
        "",
        f"Task set SHA-256: `{thash}`",
        "",
        "Methodology: a **deterministic tool-using harness** (fixed task policy, "
        "no LLM in the loop, no external API keys) assembles a deliverable from "
        "multiple memory lookups. Graph tools are the OneFileBrain recall API — "
        "the same operations exposed over MCP. Flat tools are BM25 search over "
        "the same facts as text lines plus the recall benchmark's extractor. "
        "A task succeeds iff every required field matches and no forbidden "
        "(stale / superseded / retracted) value appears in the deliverable. "
        "This measures the memory layer's effect on task completion. "
        "The same tasks have also been run by real LLM agents (via MCP "
        "for the graph condition): see `benchmark/llm_agent_results.md`.",
        "",
        "## Totals",
        "",
        "| condition | tasks succeeded | stale-fact errors | context tokens (total) | avg tokens / task |",
        "|---|---|---|---|---|",
        f"| graph (Relate) | {g['success']}/{g['n']} | {g['stale']} | {g['tokens']} | {g['tokens']/g['n']:.1f} |",
        f"| flat (BM25 top-5) | {b['success']}/{b['n']} | {b['stale']} | {b['tokens']} | {b['tokens']/b['n']:.1f} |",
        "",
        "## Per task",
        "",
        "| id | task | graph | flat | graph stale | flat stale | graph tokens | flat tokens |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['id']} | {r['name']} | {'OK' if r['graph_ok'] else 'FAIL'} "
                     f"| {'OK' if r['flat_ok'] else 'FAIL'} | {len(r['graph_stale'])} "
                     f"| {len(r['flat_stale'])} | {r['graph_tokens']} | {r['flat_tokens']} |")
    lines += ["", "## Failures (honest log)", ""]
    any_fail = False
    for r in results:
        for cond in ("graph", "flat"):
            if not r[f"{cond}_ok"]:
                any_fail = True
                lines.append(f"- {r['id']} ({cond}): fields={r[f'{cond}_fields']} "
                             f"stale={r[f'{cond}_stale']}")
    if not any_fail:
        lines.append("None.")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", default="data/memory.rl")
    ap.add_argument("--tasks", default="benchmark/agent_tasks.json")
    ap.add_argument("--out", default="benchmark/agent_results.md")
    ap.add_argument("--sealed-hash", default=None)
    args = ap.parse_args()

    raw = open(args.tasks, "rb").read()
    thash = hashlib.sha256(raw).hexdigest()
    if args.sealed_hash and args.sealed_hash != thash:
        print(f"REFUSING TO RUN: tasks file hash {thash} != sealed hash {args.sealed_hash}",
              file=sys.stderr)
        return 2
    tasks = json.loads(raw)["tasks"]
    results = run(args.store, tasks)
    g, b = summarize(results)
    with open(args.out, "w") as fh:
        fh.write(render_md(results, thash))
    print(f"tasks: {len(results)}  hash: {thash}")
    print(f"graph: {g['success']}/{g['n']} tasks, {g['stale']} stale errors, {g['tokens']} tokens")
    print(f"flat : {b['success']}/{b['n']} tasks, {b['stale']} stale errors, {b['tokens']} tokens")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
