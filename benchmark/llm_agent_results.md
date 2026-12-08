# Fourth evaluation — real LLM agents on the agent tasks (2026-12-09)

The deterministic agent benchmark (`agent_results.md`) runs a fixed
policy with no LLM in the loop. This evaluation runs the **same seven
tasks** (same sealed task set, SHA-256
`10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470`)
with a real LLM agent in each condition:

- **Graph condition** — a fresh LLM agent whose only memory interface
  was Relate's own MCP server (`relate serve --database <store>
  --mcp stdio --read-only`, tools `read_cypher` / `get_schema`),
  driven through a minimal MCP client. The agent wrote its own
  Cypher.
- **Flat condition** — a fresh LLM agent whose only memory was the
  same 36 facts as a text file (one line per fact, labelled with its
  fact id so id-referencing tasks are attemptable at all; the
  deterministic baseline keeps ids internally instead).

Both agents received identical task briefs and output field names,
worked in isolated directories, and were instructed to use no other
source. Scoring reuses the sealed runner's `evaluate()` unchanged —
exact field matches, forbidden (stale) values checked. Full worklogs
and answer files: `docs/llm-agent-transcripts/`.

## Results (strict scoring, the sealed `evaluate()`)

| condition | tasks | stale-fact errors |
|---|---|---|
| graph (LLM agent over MCP) | **4/7** | **0** |
| flat (LLM agent over text file) | **0/7** | **0** |
| (reference: deterministic harness) | graph 7/7 · flat 1/7 | graph 0 · flat 3 |

## What the strict score hides — read this before quoting it

The strict scorer compares strings exactly, and most failures on
both sides are **format, not facts**:

- Graph t2/t7 "failed" only because the agent named episodes by
  their titles ("Load-test fallout", "Pricing pivot") instead of
  their ids (`e5`, `e4`). Every factual field was correct.
- Graph t3 "failed" only because the ruling sentence was fuller than
  the expected string; cap, poison status and conclusion matched.
- Flat's failures are mostly **paraphrase drift**: "EUR and USD" for
  `EUR + USD`, "Hetzner with Coolify", "PostgreSQL" for
  `PostgreSQL 16`, whole sentences where the memory's canonical value
  was expected. A text pile does not hand an agent canonical values;
  the graph's value fields do.
- Flat's one substantive error is **t6 (impact analysis)**: it listed
  7 impacted facts including 3 false positives (f10, f22, f30). The
  graph agent returned the exact transitive closure (4/4). Reading
  prose and guessing what depends on what does not reproduce a
  `DEPENDS_ON` closure.
- **Zero stale-fact errors in both LLM conditions.** Unlike the
  deterministic flat extractor (3 stale errors), a careful LLM reader
  can use dates and wording to avoid superseded values in a 36-fact
  file. We report this plainly: on a small, readable file, the flat
  condition's stale-fact risk did not materialise for the LLM reader.
  What did materialise is value drift and impact over-inclusion —
  the failure modes that grow with file size, and the ones the
  397-fact suite exists to probe.

Semantic reading (human judgement, labelled as such): graph 7/7
substantively correct; flat 5/7 fully correct, t2 partially
(incomplete replaced value), t6 wrong.

## Caveats

- One run per condition (n=1); LLM behaviour varies between runs.
  Treat this as an existence proof with transcripts, not a rate.
- The agents were Muse subagents in the author's environment; tool
  restriction was by instruction plus directory isolation, not by a
  sandbox.
- The committed `data/memory.rl` snapshot (format v9, written by
  relate-db 1.6.0) cannot be opened by the Relate CLI v1.5.0, so the
  MCP server was pointed at a store rebuilt from the shipped
  `data/world.cypher` through the CLI — the documented rebuild path.
  Contents verified identical (74 nodes / 166 relationships); the
  graph the agent queried is the same graph.
  **Addendum (2026-12-09):** that manual rebuild is now a tool —
  `python -m onefilebrain.compat` detects the snapshot version from
  the engine's error, ports a store from its Cypher export with the
  installed relate, and verifies the result against a shipped
  content fingerprint (`data/*.digest.json`). The full loop was
  re-run under relate-db 1.5.0: detection, port, manifest PASS, and
  the ported store opens under 1.5.0. Record:
  `docs/compat-verification.md`.
- Context tokens are not reported for the LLM runs: MCP responses
  and file reads are not comparable to the harness's assembled
  context, and inventing a conversion would be worse than omitting
  the column.
