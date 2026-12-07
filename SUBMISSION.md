# Devpost submission — OneFileBrain

> Do not submit from this file automatically. A human publishes the
> GitHub repo, uploads/links the demo video, and submits on Devpost
> using the text below.

## Title

OneFileBrain

## Tagline

One agent's memory. One file. Any agent can pick it up and keep working.

## Elevator pitch (short description)

An AI agent's entire long-term memory — facts, decisions, rationale,
provenance, corrections — as a single portable Relate file. Hand the
file to a different agent and it answers what was decided, why, what it
depended on, and what replaced it, with graph paths as proof. Measured,
not asserted, in three sealed (SHA-256 pre-registered) evaluations: a
25-question multi-hop recall benchmark (graph 25/25 vs BM25 flat-text
8/25), a 46-question benchmark over 81 real, source-cited changing-world
facts (46/46 vs 13/46), and a 7-task agent-level evaluation where the
graph memory completes 7/7 tasks with zero stale-fact errors while the
flat memory completes 1/7 and returns a poisoned hallucinated fact as
truth.

## Full description (Devpost story)

### The problem

Agent memory today is a pile of text chunks. It fails in ways that are
quiet, compounding, and — until now — unmeasured in this genre:

- The chunk "we use PostgreSQL" never dies when the decision changes.
- Chunks don't record what a decision *depended on*, so "if this is
  wrong, what else breaks?" is unanswerable.
- Chunks can't say which session, which agent, or which human produced
  a fact.
- One hallucinated fact (our demo: a misread email "approving" a 40%
  discount against a standing 15% cap) is retrieved as truth forever.
- And when the project moves to a different agent or harness, the
  memory doesn't move — it's trapped in one tool's format.

### What OneFileBrain does

The whole memory is a **graph in one Relate file** (86 KB for an entire
project history). Facts carry bi-temporal validity windows; supersession
closes a window instead of deleting history; provenance
(fact → episode → agent, fact → deciding human) and rationale
(fact → depends-on facts) are relationships, not annotations.
Contradictions are *derived*: two facts in one conflict group with
overlapping validity windows and different values are in conflict —
which is exactly how the poisoned discount fact gets caught, while
legitimate history (sequential replacements) is never misflagged.

Three moments define the demo:

1. **The handover.** Atlas (agent harness A) works 7 sessions and
   exits. Beacon (a different harness, a different process) opens the
   same `.rl` file cold and answers questions about sessions it never
   ran — then appends its own session, which Atlas later reads back.
   One file, zero conversion. (`agents/switch_demo.py`, three real
   processes.)
2. **The poison catch.** The integrity check surfaces f31 (40%
   discount) contradicting f11 (15% cap) with its overlap window, and
   the correction f32 that retracted it. Recall for "what discount was
   approved for Nordwind?" returns the *retraction*, not the poison.
3. **The benchmarks.** Three sealed (SHA-256 pre-registered)
   evaluations, all head-to-head against a from-scratch BM25 flat-text
   baseline over the identical facts:
   - **Lantern recall** (25 questions — current state, provenance,
     2–4-hop dependency chains, supersession, as-of, impact,
     contradiction): **graph 25/25, flat 8/25**; context 1,217 tokens
     total vs 3,175. The flat baseline answers the stale database,
     returns the poisoned discount as fact, denies a contradiction
     that was open on the asked date, and goes 0/4 on dependency chains.
   - **Real-world recall** (46 questions over 81 *real* changing-world
     facts — prime ministers, popes, CEOs, software versions, reigning
     champions — each with a source note a judge can verify):
     **graph 46/46, flat 13/46**; flat goes 0/10 on supersession.
   - **Agent-level tasks** (7 multi-step deliverables assembled by a
     deterministic tool-using harness — no LLM in the loop, stated
     plainly): **graph 7/7 tasks with 0 stale-fact errors; flat 1/7
     with 3 stale-fact errors.**
   Every number reproduces with `make benchmark`; the runners refuse
   to run if a sealed set has been altered.

### Why Relate is necessary, not decorative

- The memory *is* a graph problem: answers are paths (provenance
  chains, dependency closures, supersession chains), and every answer
  in the demo is a traversable path the judge can inspect.
- The **single-file embedded** form is the feature under test:
  portability across agents/processes is only provable because the
  store is one file that any Relate surface can open — Python client,
  CLI, MCP server, and the WASM engine in the browser demo, all reading
  the same graph.
- Bi-temporal windows + relationship properties (`SUPERSEDES {reason}`)
  make "current", "as-of", and "why did it change" the same traversal
  machinery instead of three special cases.

### Try it

- Browser demo (real Relate WASM engine, no install, no keys):
  `make demo` → http://localhost:8765
- Benchmark: `make setup && make build && make benchmark`
- Handover: `make switch`
- MCP: `relate serve --database data/memory.rl --mcp stdio --read-only`

## Built with

- Relate by Neo4j (v1.5.0) — embedded graph database, single-file store
- relate-db (official Python client)
- @relate/relate-wasm (official WASM build, vendored) — browser demo
- Relate MCP server (`relate serve`)
- Python 3.12, pytest
- BM25 baseline implemented from scratch (no libraries) for the benchmark
- Vanilla HTML/CSS/JS for the demo UI (no frameworks, no CDN)

## Demo video script (≤ 2:00, ~290 words of narration)

**[0:00–0:18] Problem.**
VISUAL: a notes file full of text chunks; one chunk highlighted: "We use PostgreSQL."
NARRATION: "Your agent's memory is a pile of text. This chunk says the
project uses PostgreSQL. The decision changed two months ago — but the
chunk never died. Text memory goes stale, loses the reasons, and can't
tell you who wrote what. OneFileBrain is the alternative: the whole
memory, as a graph, in one file."

**[0:18–0:42] Baseline fails.**
VISUAL: browser demo, benchmark panel; flat column lighting up red on
q01, q07, q24.
NARRATION: "We measured it. Twenty-five questions over a real project
history — what was decided, why, what it depended on, what replaced
it. A BM25 text memory over the same facts gets eight right. It
answers with the stale database. It returns a hallucinated forty
percent discount as fact. It even denies a contradiction that was open
on the day you ask about."

**[0:42–1:12] The switch-agent moment.**
VISUAL: click "Hand the file to a NEW agent". Log lines roll; the fresh
engine answers the episode-5 question; proof path highlights in the
graph.
NARRATION: "Now the moment text can't do. Agent Atlas worked seven
sessions and exited. This is Beacon — a different agent, a brand-new
engine instance, zero prior state. It opens the same single file… and
answers questions about sessions it never attended, showing the exact
graph path as proof. One file. Eighty-six kilobytes. The memory
outlives the agent."

**[1:12–1:38] Benchmark numbers + poison catch.**
VISUAL: integrity check button; f31–f11 conflict highlights; totals
tables: 25/25 vs 8/25, real-world 46/46 vs 13/46, tasks 7/7 vs 1/7.
NARRATION: "The graph memory scores twenty-five out of twenty-five —
with less than half the context tokens, because it returns the
smallest relevant subgraph instead of the five nearest chunks. On
real-world facts — prime ministers, popes, software versions — it
scores forty-six out of forty-six; the text memory, thirteen. And on
full agent tasks, the text memory completes one of seven and serves a
retracted hallucination as truth. The poisoned discount? The graph
caught it: overlapping validity windows, conflicting values —
flagged, then retracted, with the full trail preserved. Every set was
sealed by SHA-256 before its run; the harness refuses to score a
tampered file."

**[1:38–2:00] Why Relate / close.**
VISUAL: four surfaces on screen — Python, CLI, MCP, browser — all
opening memory.rl.
NARRATION: "This only works because Relate is an embedded graph in a
single file: the same memory opens in Python, in the CLI, over MCP,
and in this browser tab. Facts, reasons, provenance, corrections — one
file, any agent. OneFileBrain: one agent's memory, one file, any agent
can pick it up."

## Publishing checklist (human)

- [ ] Create the public GitHub repo; push this directory as-is
      (commit history starts 2026-12-08, inside the contest period).
- [ ] Add GitHub topics: `relate` (required) and `relate-neo4j-hackathon`.
- [ ] Confirm `data/memory.rl`, `data/real_memory.rl` and
      `benchmark/results.md` are in the repo.
- [ ] Record the demo video from the script above (≤ 2 minutes);
      upload to YouTube/Vimeo as public/unlisted-with-link.
- [ ] Optionally publish the browser demo (GitHub Pages from `demo/`)
      and add the live link.
- [ ] On Devpost: create the project, paste Title / Tagline / Full
      description from this file, link the repo and the video, list
      Built-with, and include the AI-use disclosure from the README.
- [ ] Submit before **2026-12-12 11:00 JST** (2026-12-11 18:00 PST).
