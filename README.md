# OneFileBrain

**One agent's memory. One file. Any agent can pick it up and keep working.**

OneFileBrain stores an AI agent's entire long-term memory — every fact,
decision, rationale, and correction from a whole project — as a **single
Relate file**. Hand that one file to a *different* agent, on a different
harness, in a different process, and it can immediately answer what was
decided, why, what it depended on, and what later replaced it — with the
traversable graph path as proof, not a plausible paragraph.

## Measured results (all sealed, all reproducible)

| evaluation | graph (Relate) | flat (BM25 text memory) |
|---|---|---|
| Recall benchmark — Project Lantern (25 questions) | **25/25**, 48.7 ctx tokens/q | 8/25, 127.0 ctx tokens/q |
| Recall benchmark — real-world facts (304 questions) | **304/304**, 52.6 ctx tokens/q | 90/304, 216.9 ctx tokens/q |
| Agent-level tasks (7 multi-step tasks) | **7/7 tasks, 0 stale-fact errors** | 1/7 tasks, 3 stale-fact errors |

Every question/task set was frozen and SHA-256-sealed in this README
and in git history *before* its official run; the runners refuse to
score a tampered set. Full detail: [`benchmark/results.md`](benchmark/results.md).
External check (third-party authored, unsealed): LongMemEval
subset — flat 27/50, graph-window 27/50, graph-session 28/50 on
answer-evidence recall; see 'External evaluation' below.
Mock-judging against the field: [`MOCK-JUDGING.md`](MOCK-JUDGING.md).
Usage evidence, honestly labelled: a 3-session dogfooding log from
real work on this entry ([`docs/dogfooding-log.md`](docs/dogfooding-log.md))
and a cold-run history stated precisely, because an earlier
summary of it in this repo overstated what happened: two
independent cold-run attempts by fresh-context agents were
stopped by an environment execution-risk gate *before any code
ran*; the full fresh-clone gate (setup, build, tests, sealed
benchmarks byte-identical, switch handover proof, WASM demo
tests) was then executed by the entrant side under the
entrant's explicit approval — entrant-run, not independent,
and not a replication. On 2026-12-09 a genuinely independent
audit — by a reviewer who did not build this entry — ran the
complete fresh-clone gate green and re-verified the
load-bearing numbers; its report is included in this repo
([`docs/independent-audit-2026-12-09.md`](docs/independent-audit-2026-12-09.md)),
and the complete cold-run history, including the gate blocks,
is kept in [`docs/cold-run-log.md`](docs/cold-run-log.md).
Neither is presented as external adoption; no unaffiliated
users are claimed.

## The moment

The browser demo opens with a signature sequence — **"Kill the
agent. Keep the memory."** — four beats, every one executed live
against the real Relate WASM engine at click time:

1. **Death.** The working agent (Atlas) is shown mid-task, its
   session state read from live queries — then its engine instance
   is destroyed. The graph empties; the session is gone. The only
   survivor is the file card: the shipped `memory.rl` itself,
   fetched by the page so its size (**86,016 bytes**) and SHA-256
   are measured from the actual bytes, not printed from a script.
2. **Resurrection by a stranger.** A new agent (Beacon — a different
   harness, a different model) starts from a fresh engine instance
   with zero prior state, opens the one file, and answers questions
   about sessions it never witnessed — including *"what did you
   used to believe that turned out to be wrong?"*, each answer with
   its SUPERSEDES proof path.
3. **Poison, caught live.** One click inserts a plausible lie (a
   60%-discount claim) plus a quote drafted on top of it into the
   live graph. The same derivation rule the ingest runs — same
   conflict group, overlapping validity windows, different values —
   materializes the CONTRADICTS flag against the standing 15% cap
   on screen. A correction then retracts the lie, and the damage
   report names its blast radius: the quote that was built on it.
   Nothing is deleted; the poison, the flag, the correction and its
   reason all stay in the graph.
4. **Time travel.** A slider over the real 817-node store, dragged
   from 2023-06 to 2026-01: beliefs rewire as you move (prime
   ministers, popes, champions, versions), with the changed-belief
   counter computed at drag time from the validity windows —
   landing on **120 changed** (189 → 225 beliefs, 36 gained, 0
   lost), exactly the recorded Belief Diff in
   [`docs/damage-report.md`](docs/damage-report.md).

All four beats are covered by the demo's headless test suite
(`demo/test_wasm.mjs`, sections 8–11), which replays the exact
statements the page issues and asserts the live results.

## Why this shape — three connections

- **Minimal, optimal context.** The point of a graph memory is not
  more context but the *smallest context that still proves the
  answer*. On the real-world suite, a graph answer averages **52.6
  context tokens per question vs 216.9** for flat text over identical
  facts — and the tokens it returns are a traversable path, not a
  chunk that merely mentions the topic.
- **Memory as an artifact, not a service.** A memory *service* holds
  an agent's past behind an API; when the agent moves, the memory
  stays. OneFileBrain's memory is a **file** — an artifact you can
  copy, diff, archive, check into git, and hand to a different
  agent on a different harness. The handover demo below is exactly
  that transfer, performed live.
- **Derived structure, materialized at insert.** `CONTRADICTS`
  edges are derived and *written when a fact is ingested* (same
  conflict group + overlapping validity windows + different
  values), not reconstructed at query time — so integrity checks
  are lookups, not scans. Impact analysis is a quantified path
  pattern: the reverse `DEPENDS_ON` closure, returned as an
  explicit fact list (4/4 on the sealed agent task; the flat
  baseline scores 0 on the same questions).

## Adopt it in one command

- **Python:** `pip install .` from this repo — verified from a clean
  virtualenv: the installed package opens `data/memory.rl` and answers
  recall queries from any working directory.
- **Any MCP-capable agent:** paste the config in
  [`mcp/README.md`](mcp/README.md) into your host, point it at a
  `.rl` memory file, restart — verified end-to-end against Relate
  v1.5.0 (`initialize` → `tools/list` → `read_cypher` → `get_schema`).
- **Browser:** the demo in [`demo/`](demo/) is a static site —
  `./demo/make_deploy.sh` assembles the exact publishable directory
  (real Relate WASM engine, no CDN, no keys).

## Use case

Agent memory today is usually a pile of text chunks (notes files, vector
stores). That fails in predictable ways, and this project measures them:

- **Stale answers.** The chunk "we use PostgreSQL" never dies when the
  decision changes, so the agent keeps citing it.
- **No rationale.** Text chunks rarely preserve *what a decision depended
  on*, so impact analysis ("if this is wrong, what else breaks?") is
  guesswork.
- **No provenance.** Which session wrote this? Which agent? Who decided?
  Flat memory cannot say.
- **Poison spreads silently.** One hallucinated "fact" (here: a misread
  email claiming a 40% discount was approved, against a standing 15% cap)
  sits in the chunk pile forever and gets retrieved as truth.
- **No handover.** When a project moves to a different agent or harness,
  the memory does not move with it — it is locked in one tool's format.

OneFileBrain is for any team running long-lived agents (coding agents,
research agents, ops agents) whose work spans weeks, tools, and model
generations: the memory must outlive the agent that wrote it.

The demo world is **Project Lantern**, a fictional invoicing-SaaS
project: 11 work sessions, 2 different agent harnesses (Atlas, then
Beacon), 36 facts/decisions, 5 supersessions, and 1 poisoned fact that
is caught and retracted. All data ships in the repo and every number
below is reproduced by the included benchmark.

## How it uses Relate

- **Mode: single file** (`data/memory.rl`, 86,016 bytes for the whole
  project history). Why: the file *is* the product. Portability is the
  claim being tested, so the memory had to be one artifact you can copy,
  email, commit to git, or hand to another agent — no server, no export
  step, no conversion. A directory store or a server would weaken the
  one claim this project exists to prove.
- **What the graph models:**
  - `Fact` nodes carry a statement, a `(entity, predicate, value)` triple,
    and a **bi-temporal validity window** (`valid_from` / `valid_to`).
    Supersession closes the predecessor's window instead of deleting it,
    so "what is true now", "what was true on 2026-03-15", and "what did
    this replace, and why" are all the same kind of traversal.
  - Provenance is structure, not metadata strings:
    `(Fact)-[:RECORDED_IN]->(Episode)-[:BY_AGENT]->(Agent)` and
    `(Fact)-[:DECIDED_BY]->(Person)`.
  - Rationale is structure: `(Fact)-[:DEPENDS_ON]->(Fact)` makes impact
    analysis a reverse traversal.
  - Integrity is derived, not asserted: two facts in one
    `conflict_group` whose validity windows **overlap** with different
    values get a `CONTRADICTS` edge. Sequential (superseded) facts never
    overlap, so history is never misread as conflict — and the poisoned
    40%-discount fact is caught by exactly this rule.
  - `(new)-[:SUPERSEDES {reason}]->(old)` keeps the replacement chain
    and its reasons queryable forever.
- **Surfaces, all reading the same graph:** the Python API
  (`relate-db`), the Relate CLI, Relate's own MCP server
  (`relate serve --mcp stdio --read-only`), and the browser demo, which
  runs the **real Relate engine compiled to WASM**
  (`@relate/relate-wasm`) and rebuilds the identical graph in-tab from
  `data/world.cypher`, the same script that builds the `.rl` file.

## The benchmark (sealed — and, to our knowledge, the first in this genre)

25 questions over the Lantern memory in 7 categories — current state,
provenance, dependency chains (2–4 hops), supersession, bi-temporal
as-of, impact analysis, contradiction handling. Two conditions over the
*same* facts:

- **Graph:** the OneFileBrain recall API (Cypher traversals).
- **Flat:** BM25 top-5 retrieval over the facts as dated text lines
  (implemented from scratch in `src/onefilebrain/baseline.py`), answers
  extracted from the retrieved lines only.

A question is correct only if *every* expected field matches. Context
size = estimated tokens (ceil(chars/4), same estimator for both) of the
context each condition must hand to a model.

| condition | correct | avg context tokens / question |
|---|---|---|
| **Graph (Relate)** | **25 / 25** | **48.7** |
| Flat (BM25 top-5) | 8 / 25 | 127.0 |

The flat baseline's failures are the interesting part: it answers
"PostgreSQL 16" for the current database, returns the **poisoned 40%
discount as fact**, denies that a contradiction was open on 2026-05-06
(the retraction chunk outranks the timeline), and scores 0/4 on
dependency-chain questions. Full per-question results, including the
retrieval traces: [`benchmark/results.md`](benchmark/results.md).

**Sealed evaluation.** The question set was frozen before the official
run. SHA-256 of `benchmark/questions.json`:

```
00965608eab5baa0899e71eca29ee7d3db7da2cd1d724baf1ae900cdf6863037
```

This hash is recorded here and in git history *before* the run that
produced `benchmark/results.md`, and the benchmark runner refuses to
produce official results if the file's hash differs
(`make benchmark` passes `--sealed-hash`). Reproduce it yourself:

```sh
make setup && make build && make benchmark
```

## Two more sealed evaluations

### Suite 2 — real-world facts (304 questions)

The Lantern world is fictional, so suite 2 asks the same kinds of
questions over **real, verifiable changing-world facts**: 583 facts in
225 chains (office holders, CEOs, software versions, reigning
champions, award winners) in `src/onefilebrain/realworld.py` and
`src/onefilebrain/realworld_ext.py`,
`realworld_ext2.py` and `realworld_ext3.py`. Every fact carries a **source
note** naming where a judge can verify it (gov.uk, python.org,
fifa.com, …), and its supersession history is the real one. Suite 2
also carries **34 documented DEPENDS_ON relations between real facts**
(Django's supported Python versions, the Go release each Kubernetes
version was built with, the iOS each iPhone Pro shipped with, the
longterm kernel inside Debian 13 and Android 16, the Chromium
major each Electron release bundles, the V8 version each Chromium
milestone ships — a genuine two-hop chain, Electron → Chromium →
V8), so it adds
dependency and impact questions to the original four categories:
current, as-of, supersession, provenance. The flat condition sees the
same facts as text lines — statement, source note, and recording
session — so the only difference is, again, structure. Sealed SHA-256
of `benchmark/real_questions.json`, recorded here before its official
run (v3 seal, 2026-12-09; the v2 seal it supersedes is in git
history):

```
a919ac03caef083eb1d9cad374ef67af6afe6567071dd6e44a28b548f36d68d4
```

**Disclosure (repeated in `benchmark/results.md`):** the 304
questions were machine-generated from this corpus by
`benchmark/extend_questions.py`, over author-curated facts, and
the graph condition answers through the same structured
representation the questions were generated from. The result
worth citing is the *contrast* on identical questions (graph
304/304 vs flat 90/304); the absolute 304/304 partly reflects
that generator alignment.

### Agent-level task evaluation (7 tasks)

Single questions are not tasks. This harness measures **task
completion**: a tool-using agent assembles a deliverable (status
brief, provenance dossier, discount ruling, as-of audit, continuation
plan, impact memo, cold handover) from multiple memory lookups, and
the deliverable is scored field-by-field, including a count of
**stale-fact errors** (superseded or retracted values used as if
current). The agent is a **deterministic tool-using harness** — a
fixed task policy calling the same recall tools the MCP server
exposes (graph condition) or BM25 search + extraction (flat
condition). No LLM is in the loop and no external API key is used:
this isolates the memory layer, which is the variable under test —
we say so rather than dress the harness up as an LLM run. The same
tasks have since also been run by real LLM agents, as a separate,
unsealed fourth evaluation (below). Sealed SHA-256 of
`benchmark/agent_tasks.json`, recorded here before its official run:

```
10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470
```

All three evaluations are in [`benchmark/results.md`](benchmark/results.md)
(`make benchmark` regenerates them and refuses tampered sets).

### Fourth evaluation — real LLM agents (unsealed, with transcripts)

The same seven tasks, run by fresh LLM agents: the graph condition's
only interface was Relate's MCP server (the agent wrote its own
Cypher); the flat condition got the same facts as a text file.
Strict scoring with the sealed `evaluate()`: **graph 4/7, flat 0/7,
zero stale-fact errors in both** — and the file
([`benchmark/llm_agent_results.md`](benchmark/llm_agent_results.md))
explains why the strict numbers undersell both sides (episode
titles instead of ids; paraphrase drift instead of canonical
values), where flat genuinely failed (impact analysis: 3 false
positives in the dependency closure), and the caveats (n=1,
transcripts in `docs/llm-agent-transcripts/`). A second live-agent run (fresh agent context, run by the
builders — not an unaffiliated party; graph via the Python API,
flat in two file variants, one of them the baseline's exact line
format) is recorded in
[`docs/live-agent-eval.md`](docs/live-agent-eval.md):
**graph strict 5/7, flat 0/7 in both variants, zero stale-fact
errors anywhere** — two runs now agree on the pattern. (A
semantic reading of run 2 would count the graph side as 7/7;
that reading is the builders' own grading, is not sealed, and
the strict scores — run 1: 4/7, run 2: 5/7 — are the ones to
cite.)

### The hybrid entry point — retrieval proposes, the graph disposes

`onefilebrain.hybrid` is the natural-language front door: rule-based
paraphrase expansion → TF-IDF vector candidates → **graph
verification**. Retrieval alone ranks the superseded PostgreSQL fact
*above* CockroachDB for "what database now?" (0.84 vs 0.50) — the
graph is what knows it is no longer true. On the sealed suites'
current/provenance questions (169): graph API 169, **hybrid 169**,
retrieval-only 64, flat BM25 44, with **95 rescues** (top candidate
stale, hybrid still correct). The slot ranking behind that score was revised once by error
analysis on the sealed question set itself — tuning on the test
set, disclosed here and in `benchmark/hybrid_results.md`; the
unsealed paraphrase probe below is the counterweight that was
never tuned on — the four cases are written up in
[`benchmark/hybrid_results.md`](benchmark/hybrid_results.md) — and
an author-written paraphrase probe checks the front door on
phrasings the evaluation never showed it: hybrid 11/17 vs
retrieval-only 6/17, failures logged
([`benchmark/paraphrase_results.md`](benchmark/paraphrase_results.md)).

### Case study — a real overturned decision (PEP 632)

A real ADR-equivalent decision chain — Python's distutils:
standard library → deprecated in 3.10 → removed in 3.12 (PEP 632) —
encoded as a graph and as flat text. Graph 6/6; flat has no as-of
operation and answers both dated questions with the wrong era.
[`docs/adr-case-study.md`](docs/adr-case-study.md), reproducible via
`benchmark/adr_case.py`.

### External evaluation — LongMemEval (third-party authored)

Everything above is self-authored, and an independent audit
said so. So the same two conditions were also run against
questions and answers written by somebody else: **LongMemEval**
(Wu et al., ICLR 2025), used as-is, on a pre-registered subset
(every 10th instance by file order, N = 50; protocol in
[`benchmark/EXTERNAL.md`](benchmark/EXTERNAL.md), committed
before the run). Metric: deterministic answer-evidence recall —
the gold answer string appears in the context handed to a
model — not the official LLM-judge accuracy. Result: **flat
27/50, graph-window 27/50, graph-session 28/50**, at 1,261.8 /
4,721.1 / 10,128.4 average context tokens per question. On raw
chat histories, with no fact extraction, traversal expansion is
a draw — the graph's sealed-suite margins come from the
extracted bi-temporal fact layer, and this run is published,
with analysis, to bound the claim:
[`benchmark/external_results.md`](benchmark/external_results.md).

## For judges: verify everything in five minutes

```sh
make setup && make build     # both stores, from source
make test                    # the full test suite
make benchmark               # all three sealed evaluations -> benchmark/results.md
git diff --exit-code benchmark/   # no output = regenerated results are byte-identical to the committed ones
make switch                  # the 3-process handover proof
make demo                    # optional: serves the browser demo at http://localhost:8765 until Ctrl-C
```

## Setup and run

Prerequisites: Python 3.10+. The Relate CLI (from
https://relatedb.ai) is needed **only** for the CLI and MCP surfaces —
`make build`, `make test`, `make benchmark`, `make switch` and
`make demo` run on Python + the vendored WASM package alone.
Everything else is in the repo. (`make setup` in the judges' path
above creates a local `.venv` and installs the requirements into
it — this avoids PEP 668 "externally managed environment" refusals
on stock Debian/Ubuntu Pythons. All other `make` targets then run
on `.venv/bin/python`; override with `make PY=python3 …` if you
prefer your own interpreter with the requirements installed.)

```sh
make setup                               # .venv + relate-db + pytest
make build                               # rebuild both stores + Cypher exports
make test                                # test suite: ingest, recall, supersession, benchmarks, agent tasks, handover
make benchmark                           # all three sealed evaluations -> benchmark/results.md
make switch                              # the handover proof (see below)
make lint                                # memory integrity report for both stores
make audit                               # damage report + belief diff smoke run on both stores
make demo                                # browser demo on http://localhost:8765
PYTHONPATH=src .venv/bin/python -m onefilebrain.hybrid "What database does the project use now?"   # natural-language entry point
.venv/bin/python benchmark/hybrid_eval.py    # hybrid evaluation -> benchmark/hybrid_results.md
.venv/bin/python benchmark/adr_case.py       # PEP 632 case study -> docs/adr-case-study.md
```

### Memory lint — the memory audits itself

```sh
make lint    # or: python -m onefilebrain.lint data/memory.rl data/real_memory.rl
```

One command scores a store on the failure modes this project
measures: **open contradictions** (pairs still live on both sides),
**staleness load** (the share of facts closed by supersession —
exactly the mass a flat memory cannot tell from current truth), and
**orphaned provenance / isolated rationale** (facts no episode
recorded, facts no edge explains). Current scores: Lantern store
**96.7/100**, real-world store **98.3/100**, both with **0 open
contradictions** and **0 facts without provenance**. The formula is
printed in full in the report — [`docs/memory-lint.md`](docs/memory-lint.md).

### Audit — damage report and belief diff

```sh
python -m onefilebrain.audit damage data/memory.rl
python -m onefilebrain.audit diff data/real_memory.rl 2023-06-01 2026-01-01
```

Two operations the bi-temporal core makes trivial — and a flat text
memory cannot do at all. The **damage report** lists every dead
fact (superseded or retracted) with what closed it, the recorded
reason, and its **blast radius**: every fact recorded as depending
on it, transitively, split into live vs already-closed dependents.
On the Lantern store: **6 of 36 facts are dead** (1 retracted),
combined blast radius 4 — and **2 dead facts still have live
dependents** (storage and backups built on the dead Fly.io fact;
billing and settlement on the dead EUR-only fact). On the
real-world store: **358 of 583 facts dead, blast radius 32, 4 dead
facts with live dependents**. The **belief diff** prints exactly
what the agent's current-belief set gained, lost, and changed
between two dates — real-world, 2023-06-01 → 2026-01-01: 189 → 225
beliefs, **120 changed**. Recorded output:
[`docs/damage-report.md`](docs/damage-report.md); both operations
are covered by `tests/test_audit.py`.

### Snapshot compatibility — a newer file is not a dead end

```sh
python -m onefilebrain.compat inspect data/memory.rl
python -m onefilebrain.compat port --cypher data/world.cypher --out ~/memory_old.rl --verify data/memory.digest.json
```

Relate snapshots are versioned: relate-db 1.6.0 writes format v9,
which the v1.5.0 CLI refuses (`unsupported snapshot version 9` — a
friction this project found and disclosed during its LLM-agent
evaluation). The compat tool closes it: `inspect` reports the
snapshot version from the engine's own error, `port` rebuilds the
store from its shipped Cypher export using **your** installed
relate, and the result is checked against a content fingerprint
manifest (`data/*.digest.json` — SHA-256 over every node and
relationship, independent of internal ids). Verified end-to-end
under relate-db 1.5.0: detection, port, manifest PASS, and the
ported store opens under 1.5.0 with identical contents
(74/166 and 817/1565). Record: [`docs/compat-verification.md`](docs/compat-verification.md).

### The switch-agent moment

```sh
python3 agents/switch_demo.py    # or: make switch
```

Three **separate processes**, one file: Atlas writes episodes 1–7 and
exits → Beacon (a different harness) opens the same file cold, answers
questions about sessions it never ran, and appends its own episode 8 →
Atlas reopens the file and correctly answers questions about Beacon's
episode. Zero conversion at every step.

### Browser demo

```sh
make demo    # then open http://localhost:8765
```

Runs the real Relate WASM engine in your tab: the signature sequence
("Kill the agent. Keep the memory." — see *The moment* above), the
graph explorer, the scripted questions (each answer shows its Cypher,
its proof path highlighted in the graph, and its context size), the
**"Hand the file to a NEW agent"** handover, and the integrity check
that catches the poisoned fact. Details:
[`demo/README.md`](demo/README.md).

### MCP

```sh
relate serve --database data/memory.rl --mcp stdio --read-only
```

Verified end-to-end (initialize → tools/list → `read_cypher`).
Configs for Claude Code / Claude Desktop / Cursor:
[`mcp/README.md`](mcp/README.md).

## Where the data lives

- **`data/memory.rl`** — the persistent Relate store (single file,
  74 nodes / 166 relationships). This is the memory.
- `data/world.cypher` — the identical graph as a Cypher script
  (generated from the same source of truth, `src/onefilebrain/world.py`);
  used by the browser demo, and by CLI users to rebuild the store:
  `relate query --database copy.rl < data/world.cypher` (verified: it
  reproduces the same 74 nodes / 166 relationships).
- **`data/real_memory.rl`** — the real-world suite's store (583 real
  facts, 225 chains, 817 nodes / 1565 relationships), built from
  `src/onefilebrain/realworld.py` + `realworld_ext.py` +
  `realworld_ext2.py` + `realworld_ext3.py`;
  `data/real_world.cypher` is its Cypher export.
- `benchmark/questions.json` — the sealed Lantern question set;
  `benchmark/real_questions.json` — the sealed real-world question set;
  `benchmark/agent_tasks.json` — the sealed agent task set;
  `benchmark/results.md` — the combined official results of all three
  evaluations (per-suite files: `results_lantern.md`, `results_real.md`,
  `agent_results.md`).
- `agents/handover.rl` — scratch store created by the switch demo
  (git-ignored).

## Project layout

```
src/onefilebrain/  model.py (schema) · world.py (Lantern world, source of truth)
                   realworld.py + realworld_ext.py + realworld_ext2.py + realworld_ext3.py
                   (583 real source-cited facts, 225 chains)
                   ingest.py (.rl builder + Cypher export + contradiction derivation)
                   recall.py (graph recall API) · baseline.py (BM25 flat memory)
                   audit.py (damage report + belief diff) · lint.py (integrity score)
                   compat.py (snapshot version detect + Cypher port + fingerprint verify)
                   benchmark.py (sealed recall runner) · agentbench.py (sealed task runner)
                   report.py (combines the three result files) · tokens.py
agents/            switch_demo.py — 3-process handover proof
demo/              browser demo (Relate WASM, vendored, no CDN) + deploy/ (publishable site)
mcp/               MCP serving guide + agent configs
assets/            cover.png (Devpost image) + its generator
docs/              dogfooding-log.md · cold-run-log.md · dogfood/project-memory.rl
VIDEO-SCRIPT.md    frame-by-frame demo-video shooting script (≤ 2:00)
tests/             pytest suite
```

## AI use and reused code (disclosure)

This project was built with substantial AI assistance (an AI coding
agent wrote most of the code and text under human direction), as the
contest rules require us to state. All benchmark numbers were produced
by actually running the included harness; the question set was sealed
by hash before the official run. No third-party code is vendored except
the official `@relate/relate-wasm` package in `demo/vendor/`
(Apache-2.0, © Neo4j / the Relate project). The BM25 baseline, the demo
world, and all project code are original to this entry and were created
during the contest period. Relate itself is Apache-2.0.

## License

MIT (see `LICENSE`). Relate and `@relate/relate-wasm` are Apache-2.0.
