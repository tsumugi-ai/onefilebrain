# Mock judging — OneFileBrain vs the field (round 6, audit-anchored)

This round is different from rounds 1–5, and the difference is the
point. Rounds 1–5 were self-assessments; round 5 claimed **98/100**.
On 2026-12-09 an **independent audit** — a reviewer who did not
build this entry, working from a fresh clone — re-ran every
load-bearing check, confirmed the engineering numbers, and still
cold-scored the entry at **90/100** (report:
[`docs/independent-audit-2026-12-09.md`](docs/independent-audit-2026-12-09.md)).
The audit found the gap was not in the artifacts but in the
*scoring*: near-maximum marks in the two most judgment-dependent
categories, resting entirely on self-generated evidence, plus
several summary lines that overstated what the underlying logs say.

**This file therefore starts from the auditor's scores, not ours.**
Adjustments are made only for what the post-audit fix sprint
verifiably changed, itemised below. Where the sprint bought
credibility but not capability, the score does not move, and we
say so.

## OneFileBrain — honest mock score: 90 / 100 (91 at submission)

| criterion | score | basis |
|---|---|---|
| Creativity | **8 / 10** | Auditor's score, unchanged. The damage report and belief diff are genuine shipped primitives, but the closest G2 rival (Why Did You Do That) ships a conceptually adjacent "repair ripple", bi-temporal fact graphs are a known pattern, and "exists nowhere else in the field" is a survey claim, not a provable one. The fix sprint added no new primitive and claims none. |
| Relate & connected context | **28 / 30** | Auditor's score, unchanged. Everything the auditor verified still holds: 583 source-cited facts / 225 chains, 34 DEPENDS_ON edges with a two-hop chain, sealed 304/304 vs flat 90/304, hybrid 169/169, five surfaces on one store, flawless fresh-clone gate. The −2 stands because a perfect 30 requires the panel to accept self-authored evidence at face value. The external benchmark (below) deliberately does not exercise this machinery and changes nothing here. |
| Functionality & completeness | **23 / 25 → 24 at submission** | Auditor's score and the auditor's own projection. Everything claimed runs and reproduces byte-identically from a fresh clone (now 48 pytest tests). The remaining points were submission execution, not code — and they have landed: the demo is hosted live (https://tsumugi-ai.github.io/onefilebrain/) and the recorded video is the final take citing the final sealed run (304/583). The +1 is counted as of the 2026-12-09 submission. |
| Usefulness | **17 / 20** | Auditor's score, unchanged — deliberately. The fix sprint added the first externally-authored evaluation (LongMemEval, below), and its result is a **draw** (flat 27/50, graph-session 28/50 at 8x the tokens). A draw removes the "never tested outside its own exam" objection; it does not demonstrate superiority, and awarding ourselves a point for it would repeat exactly the error the audit caught. Still true and still conceded: no unaffiliated external users, no production deployment, and every effect size in the sealed suites is measured on self-designed evaluations. |
| Documentation & reproducibility | **14 / 15** | Auditor's score, held by us even after fixing what he cited. The fix sprint corrected the cold-run summary (it now states that both independent attempts were gate-blocked, that the entrant ran the gate under approval, and that the first genuinely independent full-gate run is the 2026-12-09 audit itself), put strict live-agent scores (4/7, 5/7) ahead of any semantic reading everywhere (semantic readings are now labelled builders' self-grading), fixed a stale cover in `benchmark/results.md` (177/397 → 304/583/225), and added a prominent methodological-disclosures section (machine-generated questions; hybrid tuned on the sealed set; paraphrase-probe mitigation). The defects are closed; we do not award ourselves the point back for closing them. |
| **Total** | **90** (91 at submission) | vs the auditor's 90 / ~91–92. We land at the bottom of his submission range because the +1 for hosting/video is the only submission-night gain we can name in advance. |

## Round 7 note (2026-12-09, after round 6): production use

One line of the round-6 Usefulness basis is no longer true, and
this note corrects the score for exactly that line and no other.

Round 6 held Usefulness at the auditor's **17**, with the basis
stating, in part: "no unaffiliated external users, **no production
deployment**". On 2026-12-09 the entry went into genuine
production use inside the builder organisation's real work: the
working memory of the AI prize-hunting line — a real, ongoing
line with weekly/daily recurring agent sessions — is now a
OneFileBrain file (25 real facts: the line's rotation, deadlines,
targets, and owner decisions), used across three process-separated
sessions the day it was created, and load-bearing in the line's
current action brief, which a cold process generated from the
file alone. Two of the day's facts were superseded the same day
(Kaggle active → on hold by owner order; QNX full-pool candidate
→ niche-only by owner decision), and planning from either stale
value would have produced a wrong real-world action; the brief
rests on the superseding facts, with the stale ones never returned
as current. Full log, the live store, and the session scripts:
[`docs/production-use-log.md`](docs/production-use-log.md).

**Adjustment: Usefulness 17 → 18.** Reasoning, against the
auditor's framework rather than our old one: the specific
deduction "no production deployment" is now factually closed —
there is a real deployment, on a real workflow, with real state
and a documented case of the memory changing an outcome. What
remains of the auditor's deduction stands untouched: this is the
builder organisation's own production use, **not** unaffiliated
external adoption; there are still no external users; and every
effect size in the sealed suites is still measured on
self-designed evaluations, with the one external benchmark a
draw. Awarding more than +1 would claim the external-adoption
point we do not have; awarding zero would leave a closed
deduction on the books. **Revised totals: 91 now, 92 at
submission** (the submission figure keeps round 6's projected
+1 Functionality for hosting/video, unchanged). This note is the
builders' own mock judging adjusting one line; the independent
auditor has not re-scored, and no other category moves.

## Round 8 note (2026-12-11): N=100, a second audit, and what is still true

Three facts postdate round 7, and this note records them without
re-scoring anything ourselves.

- **The external exam now has a leader.** The pre-registered
  scale-up to N=100 (addendum committed before the run) broke
  the N=50 draw: **flat 49/100, graph-window 50/100,
  graph-session 53/100**. The margin is one-directional
  (discordant pairs 4-0) and concentrated in multi-session
  questions (17/27 vs 13/27); knowledge-update (12/15) and
  temporal-reasoning (5/27) tie. The cost stands as published:
  graph-session spends ~8x flat's context tokens.
- **Production use ran a second day** (sessions 4-5,
  2026-12-11), absorbing two more same-day owner reversals:
  **35 facts, 9 superseded**, daily cold briefs still planning
  from current values only.
- **A second independent audit** (2026-12-11, fresh clone;
  [`docs/independent-audit-2026-12-11.md`](docs/independent-audit-2026-12-11.md))
  reproduced every load-bearing number - including the full
  N=100 run, row for row - and scored the entry **93/100**
  (Creativity 8, Relate 28, Functionality 24, Usefulness 19,
  Documentation 14). Usefulness rose on the external lead and
  the deepened production use. Documentation was held at 14
  because the N=100 result was then referenced by no
  judge-facing document; that defect is fixed in the state
  this note ships with (README, SUBMISSION and Devpost now
  carry it), but we do not award ourselves the point for
  closing it - **93, the auditor's number, is the score this
  file carries.**

Still true, and still conceded: no unaffiliated external
users; the external anchor is one benchmark family; the win
costs ~8x tokens. Two further pre-registered runs - the full
set (N=500) and a graph-budget condition capped at 3,000
tokens - are registered in
`benchmark/EXTERNAL-ADDENDUM-SCALEUP-2026-12-11.md` to test
exactly those two weaknesses. Their outcomes will be recorded
in a round 9 note, whichever way they land.

## What the fix sprint changed (and what it did not)

1. **Corrections (Fix 1).** Every overstatement the audit flagged
   is corrected in README.md, SUBMISSION.md,
   `docs/live-agent-eval.md`, and `benchmark/results.md`:
   the cold-run claim, the "independent" live-agent adjective
   (the agents were fresh-context but builder-run), strict-first
   live-agent scores with self-graded semantic readings labelled
   as such, and the "genre's first" survey claim softened to
   "to our knowledge".
2. **External benchmark (Fix 2).** LongMemEval (Wu et al., ICLR
   2025), used as-is, pre-registered protocol committed before the
   run (`benchmark/EXTERNAL.md`): every 10th instance by file
   order, N = 50, all six question types. Deterministic
   answer-evidence recall, same no-LLM protocol as the sealed
   suites. **Flat 27/50, graph-window 27/50, graph-session 28/50**
   (avg context tokens 1,261.8 / 4,721.1 / 10,128.4). Published
   with analysis in `benchmark/external_results.md`: over raw
   chat, traversal expansion is a draw; the graph's sealed-suite
   margins come from the extracted bi-temporal fact layer, which
   this benchmark cannot exercise. (The run also caught and fixed
   a real bug — session expansion initially dropped each seed
   turn; regression-tested, re-run, disclosed in the results.)
3. **Prominent disclosures.** `benchmark/results.md` now opens
   with a methodological-disclosures section: the 304 questions
   are machine-generated from the corpus by
   `benchmark/extend_questions.py`; the hybrid ranking was revised
   using error analysis on the sealed set (tuning on the test
   set), with the unsealed paraphrase probe (11/17 vs 6/17) as
   the mitigation. A judge finds these before finding the issues.
4. **No score inflation.** Net effect of the sprint on this file:
   **zero points now** (+1 at submission, as the auditor already
   projected). What it buys is that the 90 is now defensible line
   by line against the audit that produced it.

## Head-to-head (auditor's estimates for rivals, 2026-12-09)

Overall field — there are no genre prizes; the three prizes are
overall, so this table is the one that pays:

| entry | est. | note |
|---|---|---|
| Groundwork (G1) | ~95 | 703 held-out cases on real repos; 617 sealed forecasts scored daily against reality; Claude Code A/B with honestly reported regressions |
| ISNAD (G8) | ~95 | 34,457 real records; hand-read accuracy audit (34/36) |
| WAKE (G3) | ~93 | 47 real incident replays; concept-led |
| **OneFileBrain (G2)** | **90 → 91** | **this file; strongest in G2, ~#3–4 overall** |
| Why Did You Do That (G2) | ~88 | strongest submitted G2 rival; hosted demo + video live |
| Receipts (G2) | ~88 *if submitted* | still unsubmitted; repo frozen since 2026-11-26 |
| Memory Dial (G2) | ~86 *if submitted* | still unsubmitted |
| Recall Ledger (G2) | ~85 blended | 468-fact corpus; author-admitted non-independent benches |

Dimension table (G2 focus, corrected):

| dimension | OneFileBrain | strongest rival position |
|---|---|---|
| Sealed / pre-registered evaluation | Yes — 3 sets, SHA-256 in README + git before the runs; runners refuse tampered files | None in G2 (Recall Ledger's benches are author-admitted non-independent, unsealed) |
| **Externally-authored evaluation** | **Yes — LongMemEval subset (third-party questions/answers): flat 27/50, graph-session 28/50 — a draw, published with analysis** | **None found in the field** |
| External baseline, head-to-head | BM25 flat memory in all evaluations, plus retrieval-only ablation in the hybrid eval | Recall Ledger: no external baseline (author-admitted) |
| Real-data evaluation | 583 real source-cited facts, 225 chains, 304 machine-generated questions (304/304 vs 90/304) — generation method disclosed | Recall Ledger: 468 real Wikidata facts + 300 paper scenarios, no baseline, no sealing |
| Dependency structure on real data | 34 documented DEPENDS_ON edges incl. a two-hop chain (Electron → Chromium → V8) | None stated |
| Memory audit operations | Damage report (dead facts + blast radius) and belief diff, shipped, tested, in the demo | WDUDT ships an adjacent "repair ripple" |
| Agent-level evaluation | Deterministic harness 7/7 vs 1/7 (0 vs 3 stale errors); two builder-run live-LLM runs, strict 4/7 and 5/7, flat 0/7 in all attempts, transcripts committed | Recall Ledger: single-model agent test, author-admitted limits |
| Live demo | WASM demo (real engine), both stores switchable (74 ↔ 817 nodes); hosting publish-ready, goes live at submission | WDUDT: hosted demo live now |
| Demo video | Final take recorded (1:59, 1920×1080); narration cites the final sealed run (304/583/225/817); uploaded and linked on Devpost at submission (2026-12-09) | Receipts 1:55, Memory Dial 1:43 — both final |
| Tests | 48 pytest + Node WASM checks (incl. against the deploy tree) | Memory Dial: 26 pytest + 18-check verifier |
| Real usage evidence | Builder dogfooding (3 sessions, 0 stale incidents) **plus builder production use**: a real work line's live memory (25 real facts, 4 supersessions, brief generated from the file alone — `docs/production-use-log.md`; see round 7 note); **no unaffiliated users — conceded** | None stated anywhere in G2 |

## Remaining deductions, stated coldly

- **Evidence provenance (the big one, now bounded, not closed).**
  The sealed suites remain self-authored; disclosure tells the
  judge exactly how they were made but does not make them
  independent. The LongMemEval run is independent and is a draw.
  A judge who weights provenance heavily can still cut
  Usefulness/Relate by several points; a reproducibility-first
  judge can restore them. Our 90 assumes neither extreme.
- **Creativity is comparative.** WAKE-class concepts compete for
  the same 10 points; 8 is the cold number and could be 7.
- **Submission-night execution risk.** As of this writing the
  demo is not hosted and the shipped video cites superseded
  numbers. If either slips on 2026-12-11, Functionality drops a
  further 2–3 and the judges' first impression contradicts the
  README. This is the only top risk fully inside our control.
- **No external users.** Conceded since round 1 and still true.
  The beta kit exists; a kit is not usage.

## Round 9 note (2026-12-11): the two pre-registered follow-ups

- **Full set (N=500):** flat 221, graph-window 239,
  graph-session 251. Discordant pairs **30-0** - the N=100
  margin was not a subset artefact. The lead now also
  appears in knowledge-update (+6) and temporal-reasoning
  (+4); multi-session remains largest (+14).
- **graph-budget (cap 3,000, fixed before implementation):**
  50/100 at 2,929 average tokens - ahead of flat (49;
  discordant 1-0), level with graph-window at ~37% fewer
  tokens, 3 short of graph-session at ~29% of its cost. The
  cost objection now has a measured frontier instead of a
  single expensive point.
- **We do not re-score.** The auditor's 93 stands until a
  further independent audit prices these runs; one is
  scheduled before the 2026-12-12 11:00 edit deadline.

## Round 10 note (2026-12-11): the fact layer, on external data

- **This answers the audit's Relate deduction directly.**
  The 2026-12-11 audit held Relate at 28 because the core
  evidence for the bi-temporal fact layer was self-authored
  and the external run "deliberately does not exercise this
  machinery". So the machinery itself - rule extraction into
  a real store per instance, SUPERSEDES chains,
  `fact_as_of` - was run on all 500 LongMemEval instances,
  under a pre-registered addendum
  (`benchmark/EXTERNAL-ADDENDUM-FACTLAYER-2026-12-11.md`).
- **The evidence is a mechanism demonstration, not a score
  condition, and we present it as exactly that.** No
  hit-rate claim is registered or made. The typed route
  fired on 3/500 instances and returned the chain's current
  value in all 3: a mortgage pre-approval chain resolved to
  $400,000 at the question date (scored hit); the disclosed
  router case fix let a correctly extracted residence fact
  answer (scored hit); a 5K personal-best chain resolved to
  25:50, mechanism-correct and scored MISS on the gold
  string's format - the miss stands in the count.
- **Reach is the honest headline.** Typed facts exist for
  105/500 instances (21.0%), chains in 18/500 (3.6%), and
  the router matched only 8 questions. The prototype's
  expectation of firing on ~4-6% did not hold over the full
  exam (actual 0.6%), and the addendum's Outcome says so.
  Extraction and routing coverage - not the store, not the
  query layer - are where this mechanism stops on
  third-party data today.
- **We do not re-score.** Whether this retires any part of
  the auditor's -2 is the auditor's call, in the re-audit
  scheduled before the 2026-12-12 11:00 edit deadline.

## Round 11 note (2026-12-12): the product API, reachable from every surface

The audit's Functionality deduction was that the core machinery
lived on the benchmark side of the house: the traversal modes were
a product API (`onefilebrain.traversal`) that only the benchmark
runners called, the fact layer's as-of recall was reachable only
from Python (or by hand-writing Cypher against Relate's generic
MCP server), and the demo's as-of was one scripted question with a
fixed date. Round 11 adds no new logic — it adds the missing
*reach*, each surface a thin call into the same modules:

- **CLI.** `python -m onefilebrain.recall` exposes every recall
  operation as a subcommand (`current / as-of / history /
  supersession / depends-on / impact / contradictions / status /
  source`); `python -m onefilebrain.traversal` exposes the
  window / session / budget modes over any Turn/Session store,
  deriving the session order from the store itself.
- **MCP.** `python -m onefilebrain.mcp_server` serves the product
  API as named tools (`fact_as_of`, `current_fact`, `graph_context`
  in all three modes, and the rest of the recall API) over stdio —
  standard-library JSON-RPC, no extra dependency, read-only. It
  complements Relate's generic `read_cypher` server; it does not
  replace it.
- **Demo.** The browser demo gains an unscripted **as-of
  explorer**: any (entity, predicate) pair in either store plus a
  date, computed live by the WASM engine with the as-of fact shown
  next to today's. Its queries were verified headlessly against
  the real engine on both stores (Lantern pricing @2026-03-15 →
  the per-seat fact, matching the Python API; UK prime minister
  @2024-06-01 → Sunak), and the pre-existing demo suite still
  passes in full.

**Verification.** `tests/test_surfaces.py` (11 tests) asserts each
surface's output equals the product API called directly — a
surface passes only by calling the same code. Suite: 64 passed
(53 + 11). Sealed benchmark files byte-identical; `make switch`
PASS; demo WASM suite ALL TESTS PASSED.

**What did not change.** The traversal modes still do not appear
in the browser demo as modes: the demo's stores are Fact stores
and hold no Turn/Session nodes, so there is nothing honest for a
window/session/budget control to operate on — the demo surface
for traversal remains the CLI and MCP tools. No scores are
re-stated here; whether this retires any part of the auditor's
Functionality deduction is the auditor's call.

## Gap history (rounds 1–5, condensed) and round 6

Rounds 1–5 closed, in order: missing video (recorded; re-record
pending), unproven replication (entrant-run gate; then the
independent audit), 74-node-only demo (store switch), LLM-agent
evidence (two builder-run live runs), document consistency
(per-round passes), thin dependency web (34 edges, two-hop chain),
no natural-language entry point (hybrid + lint), corpus deficit
vs Recall Ledger (583 vs 468), no new primitive (damage report +
belief diff). Round 5 scored those closures at 98; the independent
audit re-scored the same artifacts at 90, and round 6 adopts the
audit: **the artifacts were real; the marks were ours.** Round 6
adds the corrections, the external benchmark, and the disclosures
above — and moves the score by zero, on purpose.
