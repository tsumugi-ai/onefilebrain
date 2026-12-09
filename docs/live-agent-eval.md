# Live-agent evidence pack — run 2 (2026-12-09)

A second live-agent run of the seven sealed agent tasks (fresh-context agents run by the builders — not an unaffiliated third party)
(`benchmark/agent_tasks.json`, SHA-256
`10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470`),
performed by fresh LLM agents that had no access to the task set's
expected values, the deterministic harness, or run 1's transcripts.
This pack **supplements** the sealed deterministic benchmark and the
run-1 LLM evaluation (`benchmark/llm_agent_results.md`); it replaces
neither. Scores below were produced by re-running the sealed
`agentbench.evaluate()` over the agents' submitted answer files —
the agents never saw the scorer.

## Conditions

- **Graph (run 2)** — one fresh LLM agent whose only memory interface
  was the OneFileBrain Python recall API (`Memory` over
  `data/memory.rl`: `current_fact`, `fact_as_of`, `supersession`,
  `history`, `depends_on`, `impact`, `contradictions`,
  `fact_status`, `fact_source`), with raw Cypher via the same
  connection permitted. It discovered entities, predicates and fact
  ids by querying. Transcript: `run2-graph-worklog.md`, answers:
  `run2-graph-answers.json`.
- **Flat A (run 2)** — one fresh LLM agent whose only memory was a
  text file of the same 36 facts, one line per fact, labelled with
  fact id and date, statement text only. Transcript:
  `run2-flatA-worklog.md`.
- **Flat B (run 2)** — a second flat agent, run because flat A's file
  omitted the "(Decided by …)" annotations that the project's own
  BM25 baseline lines (and run 1's flat file) include. Flat B's file
  was generated from `FlatMemory().docs` verbatim — the exact lines
  the deterministic baseline retrieves over, prefixed with fact ids.
  Transcript: `run2-flatB-worklog.md`.

All three agents received identical task briefs and output field
names, worked in isolated directories, and were forbidden other
sources (instruction + isolation, not a sandbox — same caveat as
run 1).

## Results (strict scoring, the sealed `evaluate()`)

| condition | tasks | stale-fact errors |
|---|---|---|
| graph, run 1 (MCP) | 4/7 | 0 |
| **graph, run 2 (Python API)** | **5/7** | **0** |
| flat, run 1 (text file) | 0/7 | 0 |
| flat A, run 2 (statement-only file) | 0/7 | 0 |
| flat B, run 2 (baseline-format file) | 0/7 | 0 |
| (reference: deterministic harness) | graph 7/7 · flat 1/7 | graph 0 · flat 3 |

## What the strict score hides — read this before quoting it

- **Graph run 2's two strict failures are format, not facts.** t2
  put the reason text in a field literally named `reason_contains`
  (the brief listed the required field names, and the agent used
  them verbatim; the scorer expects the text under `reason`). Every
  factual field was correct, including the episode *id* (`e5`) that
  run 1's graph agent missed by answering with the episode title.
  t3 abbreviated `poison_status` to `"retracted"` where the scorer
  expects the canonical sentence `"retracted: no 40% discount was
  approved"`; the cap and the ruling were correct. Semantic reading
  (labelled as judgement): **graph run 2 is 7/7 substantively
  correct**, and its t6 impact answer is the exact transitive
  closure (5/5, no false positives) produced by a single `impact()`
  traversal.
- **Flat's failures are value drift plus impact over-inclusion, in
  both file variants.** Canonical values came back paraphrased
  ("Hetzner with Coolify for deployment", "EUR and USD",
  "usage-based: EUR 0.40 per invoice issued, no per-seat fee") —
  substantively right, strictly wrong, and exactly the drift a text
  pile produces because it stores no canonical value fields. On t6
  both flat agents found all 5 truly-impacted facts but added false
  positives (flat A: f09, f10, f22; flat B: f01, f09, f10, f22):
  reading prose, they could not reproduce the DEPENDS_ON closure.
- **Zero stale-fact errors in every live-agent condition, again.**
  As run 1 found, a careful LLM reader can use dates and wording to
  avoid superseded values in a 36-fact file; the deterministic flat
  extractor (3 stale errors) cannot. We report this plainly. The
  live-agent failure modes that *do* materialise are the ones that
  grow with file size: value drift, missing provenance fields, and
  impact over-inclusion — the failure modes the 583-fact suite
  exists to probe.

## Caveats

- n=1 per condition per run; LLM behaviour varies between runs.
  Two builder-run, fresh-context runs now agree on the strict pattern (graph 4–5/7,
  flat 0/7, no stale errors on either side).
- The graph condition used the Python API rather than MCP (run 1
  used MCP). The API exposes the same recall operations the MCP
  server wraps; the interface difference is stated, not hidden.
- Context tokens are not reported for the live runs, for the same
  reason as run 1: tool-call payloads are not comparable to the
  harness's assembled context.
