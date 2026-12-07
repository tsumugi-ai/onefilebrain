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
| Recall benchmark — real-world facts (177 questions) | **177/177**, 53.9 ctx tokens/q | 44/177, 216.0 ctx tokens/q |
| Agent-level tasks (7 multi-step tasks) | **7/7 tasks, 0 stale-fact errors** | 1/7 tasks, 3 stale-fact errors |

Every question/task set was frozen and SHA-256-sealed in this README
and in git history *before* its official run; the runners refuse to
score a tampered set. Full detail: [`benchmark/results.md`](benchmark/results.md).
Mock-judging against the field: [`MOCK-JUDGING.md`](MOCK-JUDGING.md).
Usage evidence, honestly labelled: a 3-session dogfooding log from
real work on this entry ([`docs/dogfooding-log.md`](docs/dogfooding-log.md))
and a cold-run replication attempt by a fresh-context agent, which
was blocked by an environment execution-risk gate before any code
ran ([`docs/cold-run-log.md`](docs/cold-run-log.md)). Neither is
presented as external adoption; no unaffiliated users are claimed.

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

## The benchmark (the genre's first, and it is sealed)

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

### Suite 2 — real-world facts (177 questions)

The Lantern world is fictional, so suite 2 asks the same kinds of
questions over **real, verifiable changing-world facts**: 318 facts in
135 chains (office holders, CEOs, software versions, reigning
champions, award winners) in `src/onefilebrain/realworld.py` and
`src/onefilebrain/realworld_ext.py`. Every fact carries a **source
note** naming where a judge can verify it (gov.uk, python.org,
fifa.com, …), and its supersession history is the real one. Suite 2
also carries **documented DEPENDS_ON relations between real facts**
(Django's supported Python versions, the Go release each Kubernetes
version was built with, the iOS each iPhone Pro shipped with, the
longterm kernel inside Debian 13 and Android 16), so it adds
dependency and impact questions to the original four categories:
current, as-of, supersession, provenance. The flat condition sees the
same facts as text lines — statement, source note, and recording
session — so the only difference is, again, structure. Sealed SHA-256
of `benchmark/real_questions.json`, recorded here before its official
run:

```
55c5e1fb8b4881061981a12d815785cb7f1c402ea1175e379c34f97e8b6f77d1
```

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
this isolates the memory layer, which is the variable under test.
LLM-agent runs are future work, and we say so rather than dress the
harness up as one. Sealed SHA-256 of `benchmark/agent_tasks.json`,
recorded here before its official run:

```
10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470
```

All three evaluations are in [`benchmark/results.md`](benchmark/results.md)
(`make benchmark` regenerates them and refuses tampered sets).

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
make demo                                # browser demo on http://localhost:8765
```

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

Runs the real Relate WASM engine in your tab: explore the graph, ask
the scripted questions (each answer shows its Cypher, its proof path
highlighted in the graph, and its context size), press **"Hand the file
to a NEW agent"** to watch a fresh engine instance pick the memory up,
and run the integrity check that catches the poisoned fact. Details:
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
- **`data/real_memory.rl`** — the real-world suite's store (318 real
  facts, 135 chains, 461 nodes / 836 relationships), built from
  `src/onefilebrain/realworld.py` + `realworld_ext.py`;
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
                   realworld.py + realworld_ext.py (318 real source-cited facts, 135 chains)
                   ingest.py (.rl builder + Cypher export + contradiction derivation)
                   recall.py (graph recall API) · baseline.py (BM25 flat memory)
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
