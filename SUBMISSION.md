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
8/25), a 304-question benchmark over 583 real, source-cited
changing-world facts in 225 chains (304/304 vs 90/304), and a 7-task
agent-level evaluation where the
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
   - **Real-world recall** (304 questions over 583 *real*
     changing-world facts in 225 chains — prime ministers, popes,
     CEOs, software versions, reigning champions, award winners —
     each with a source note a judge can verify, plus 34 documented
     DEPENDS_ON relations between real facts, including a two-hop
     chain: Electron → Chromium → V8):
     **graph 304/304, flat 90/304**; flat goes 0/38 on supersession
     and 0/10 on impact questions (7/34 on dependency + impact
     combined).
   - **Agent-level tasks** (7 multi-step deliverables assembled by a
     deterministic tool-using harness — no LLM in the loop, stated
     plainly): **graph 7/7 tasks with 0 stale-fact errors; flat 1/7
     with 3 stale-fact errors.**
   Every number reproduces with `make benchmark`; the runners refuse
   to run if a sealed set has been altered.
   Beyond the sealed three: the same tasks run by **real LLM agents**,
   twice (run 1 via MCP: graph strict 4/7 vs flat 0/7; run 2 via the
   Python API, with flat in two file variants: graph strict 5/7 vs flat 0/7 in both variants (a semantic
  reading of run 2 would count 7/7; it is the builders'
  self-grading, and the strict scores — run 1: 4/7, run 2: 5/7 —
  are the citable ones);
   zero stale errors in every live-agent condition; transcripts
   committed — `benchmark/llm_agent_results.md`,
   `docs/live-agent-eval.md`); a
   **hybrid entry point** (natural language → vector candidates →
   graph verification) scoring 169/169 on the sealed
   current/provenance questions where retrieval alone scores 64
   (ranking revised once by disclosed error analysis on the
  sealed set — tuning on the test set, disclosed; on
  author-written rewordings it scores 11/17 vs retrieval's 6/17); a
   **memory lint** that audits the memory's own integrity
   (96.7/100 and 98.3/100); a **damage report** that lists every
   dead fact with its DEPENDS_ON blast radius (Lantern: 6 dead, 2
   with live dependents; real-world: 358 dead, blast radius 32) and
   a **belief diff** between any two dates (real-world 2023→2026:
   120 beliefs changed) — `docs/damage-report.md`; and a case study
   on a real overturned decision record (PEP 632, the removal of
   Python's distutils).

And one evaluation that is not ours at all: **LongMemEval**
(third-party authored; pre-registered 50-instance subset,
answer-evidence recall) — **flat 27/50, graph-window 27/50,
graph-session 28/50**: a draw on raw chat histories, published
with its analysis in `benchmark/external_results.md`. A
pre-registered scale-up to N = 100 (addendum committed before
the run) breaks the draw: **flat 49/100, graph-window 50/100,
graph-session 53/100**, the margin concentrated in
multi-session questions (`benchmark/external_results_n100.md`).
On the full 500-instance set (same pre-registered addendum)
the ordering holds and widens: **flat 221/500, graph-session
251/500, discordant pairs 30-0**, the lead largest in
multi-session questions (61 vs 47). A fourth, budgeted
condition (traversal under a 3,000-token cap) scores 50/100
at 2,929 average tokens, so the recall/cost frontier is
measured too (`benchmark/external_results_full.md`,
`benchmark/external_results_budget.md`). The
graph's margins in the sealed suites come from the extracted
fact layer; the external run is there to bound that claim, not
to extend it. The fact layer itself has also been run on
that exam — as a mechanism demonstration under a
pre-registered addendum, not as a score condition: rule
extraction into a real store per instance, answered by
as-of queries over supersession chains, resolved a mortgage
pre-approval chain to its current value ($400,000) at the
question date, and returned the chain's current value in
all 3 cases the typed route reached. Its reach is the
measured limit: typed facts for 21.0% of instances, chains
in 3.6%, the route firing on 3/500 — extraction coverage is
the bottleneck, stated in full in
`benchmark/external_results_factlayer.md`. A pre-registered
follow-up (2026-12-12,
`benchmark/EXTERNAL-ADDENDUM-FACTLAYER-V2-2026-12-12.md`)
widened the extractor's patterns and the question router
and re-ran all 500 with the machinery unchanged: its
registered primary reach criterion (firing on at least
12/500) was missed — the route fired on 4/500, with 3
scored hits, and stayed mechanism-correct in all 4 cases
it reached (4/4 as-of answers). Coverage rose, with a
qualification that is part of the result: one new pattern
family (`university`) over-matches everyday motion rather
than education (802 of 1,015 typed facts, mostly noise),
so the headline coverage (81.0% of instances with a typed
fact, 46.8% with a chain) must not be quoted alone;
excluding that predicate, the same run measures typed
facts in 32.6% of instances and chains in 5.4% — above
v1's 21.0% and 3.6%, but a far smaller gain, published as
measured in `benchmark/external_results_factlayer_v2.md`.

And the product is in production use by its builders: since
2026-12-09, the working memory of a real, ongoing work line —
an AI prize-hunting operation whose state (competitions,
deadlines, owner decisions) is shared across weekly and daily
recurring agent sessions — is a OneFileBrain file: 38 real
facts, 10 supersessions across three days (2026-12-09,
2026-12-11, 2026-12-12; among them a
competition line put on hold by owner order, a hackathon
target cut to niche-only the same day it was recorded as a
full-pool candidate, and the owner's final-pass refresh moved
up to the night before the edit deadline and executed in the
run that produced these numbers), and the line's
current action brief generated by a cold process from the file
alone, with the stale values correctly not used
(`docs/production-use-log.md`; the live store and the session
scripts are in `docs/production-use/`). A second OneFileBrain
file runs a second line's state the same way — the QNX
hackathon line: 12 facts, 3 episodes across two days
(`docs/production-use-qnx.md`). Builder production
use, honestly labelled — not unaffiliated external adoption,
which we do not claim.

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
  https://tsumugi-ai.github.io/onefilebrain/ — switch between the
  74-node project store and the 817-node real-world store in the same
  engine; the Lantern store's scripted questions include Q-DAMAGE,
  the damage report. Both stores also carry the unscripted **as-of
  explorer**: pick any entity + predicate and a date, and the fact
  valid on that date is computed live next to today's — the demo
  form of `fact_as_of`. (Prefer to run it locally instead?
  `make demo` → http://localhost:8765)
- Benchmark: `make setup && make build && make benchmark`
- Handover: `make switch`
- Memory self-audit: `make lint`
- Damage report / belief diff: `python -m onefilebrain.audit damage data/memory.rl` · `python -m onefilebrain.audit diff data/real_memory.rl 2023-06-01 2026-01-01`
- Natural language: `python -m onefilebrain.hybrid "What database does the project use now?"`
- Recall CLI: `python -m onefilebrain.recall --store data/memory.rl as-of pricing model 2026-03-15` — every recall operation (current / as-of / history / supersession / depends-on / impact / contradictions / status / source) as a subcommand
- Traversal CLI: `python -m onefilebrain.traversal --store turns.rl --seeds s1#3 --mode budget` — the window / session / budget expansion modes over a Turn/Session store
- MCP: `relate serve --database data/memory.rl --mcp stdio --read-only` (Relate's generic `read_cypher` surface), or the product API as named tools: `python -m onefilebrain.mcp_server --store data/memory.rl --turns-store turns.rl` exposes `fact_as_of`, `current_fact`, `graph_context` (all three traversal modes) and the rest of the recall API — thin calls into the same modules, no hand-written Cypher

## Built with

- Relate by Neo4j (v1.5.0) — embedded graph database, single-file store
- relate-db (official Python client)
- @relate/relate-wasm (official WASM build, vendored) — browser demo
- Relate MCP server (`relate serve`)
- Python 3.12, pytest
- BM25 baseline implemented from scratch (no libraries) for the benchmark
- Vanilla HTML/CSS/JS for the demo UI (no frameworks, no CDN)

## Demo video

**Recorded:** [`assets/demo-video.mp4`](assets/demo-video.mp4) —
1:59 (118.8s), 1920×1080. It is a programmatic capture of the *real*
shipped demo (the live browser demo driven against the real Relate
WASM engine; every click is the demo's real button and every answer
is the live engine's), with locally synthesized narration (Piper
TTS) and the script's on-screen text burned in. No screen acting, no
mocked answers. The frame-by-frame script it follows lives in
[`VIDEO-SCRIPT.md`](VIDEO-SCRIPT.md). This is the final take: its
narration and on-screen numbers cite the final sealed run
(304 questions / 583 facts / 225 chains / 817 nodes), it opens with
the kill-and-resurrect sequence (0:00–0:27), and it is uploaded
(unlisted) at https://www.youtube.com/watch?v=d-8G3qMvptM and linked
as the video demo on the Devpost submission (submitted
2026-12-09).

## Cover image

`assets/cover.png` (1200×630) — product name, tagline, and the three
headline results over a graph motif in the demo's colours. No logos,
no third-party marks. Regenerate with `assets/make_cover.py`.

## Publishing checklist (human)

- [ ] Create the public GitHub repo; push this directory as-is
      (commit history starts 2026-12-08, inside the contest period).
- [ ] Add GitHub topics: `relate` (required) and `relate-neo4j-hackathon`.
- [ ] Confirm `data/memory.rl`, `data/real_memory.rl` and
      `benchmark/results.md` are in the repo.
- [x] Re-record the demo video from the updated `VIDEO-SCRIPT.md`
      (≤ 2 minutes) — done 2026-12-09: the final take (1:59,
      1920×1080) cites the final sealed numbers (304/583/225/817).
- [x] Upload the video to YouTube/Vimeo as public/unlisted-with-link
      — done 2026-12-09: https://www.youtube.com/watch?v=d-8G3qMvptM
      (unlisted), linked on the Devpost submission.
- [x] Publish the browser demo — done 2026-12-09: live at
      https://tsumugi-ai.github.io/onefilebrain/ (GitHub Pages),
      linked on Devpost and in the README.
- [x] On Devpost: create the project, paste Title / Tagline / Full
      description from this file, upload `assets/cover.png` as the
      project image, link the repo and the video, list Built-with,
      and include the AI-use disclosure from the README.
- [ ] Submit before **2026-12-12 11:00 JST** (2026-12-11 18:00 PST).
