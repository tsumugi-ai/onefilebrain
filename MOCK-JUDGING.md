# Mock judging — OneFileBrain vs the G2 field

Self-assessment against the official rubric (Creativity /10, Relate &
connected context /30, Functionality & completeness /25, Usefulness
/20, Documentation & reproducibility /15), scored as coldly as we can
manage, plus a head-to-head gap table against the three strongest G2
competitors identified in our field research (Receipts and Memory
Dial are unsubmitted as of 2026-12-08; Recall Ledger is submitted).
Competitor facts are from their public repos/Devpost pages only.

This is the fifth mock judging. The first (2026-12-08) scored 89,
the second 91, the third 97, the fourth 97 with a hardened
composition. This round's deltas are itemised so the change is
auditable, not vibes. Every number in this file matches the README
and the committed benchmark outputs.

## OneFileBrain — mock score: 98 / 100 (was 97 — creativity +1, see below)

Round 5 was a sprint against the three deductions round 4 carried.
Two of them moved: creativity's "no new primitive" is retired by
two shipped primitives (damage report, belief diff), and the
real-world corpus — the axis where Recall Ledger's 468 facts beat
our 397 — now stands at **583 facts / 225 chains**, sealed and run.
The two deductions that remain are the two that were always
structural, and they are still not claimed: the demo link goes
live on submission night by design, and there are no unaffiliated
external users. A new honest friction appeared and is recorded,
not buried: the recorded demo video's narration cites the
*previous* sealed run, so a re-record from the updated script is
a scheduled submission-night task.

| criterion | score | evidence | deductions |
|---|---|---|---|
| Creativity | 10 / 10 (+1) | Round 4's deduction was specific: originality "in the combination, not in a new primitive". Round 5 ships **two new primitives** on the bi-temporal core, neither of which exists anywhere in the G2 field we surveyed: (1) the **Damage Report** — one command listing every dead fact with its closer, its recorded reason, and its **blast radius** (the transitive DEPENDS_ON closure, split live vs contained): Lantern 6 dead facts, 2 with live dependents; real-world 358 dead, blast radius 32, 4 exposed. It answers the question no other memory system in the field can answer: *a premise turned out wrong — what was built on it?* (2) the **Belief Diff** — the exact gained/lost/changed belief set between two dates (real-world 2023→2026: 120 beliefs changed, as one diff). Both are implemented, tested (`tests/test_audit.py`), CLI-exposed, documented with recorded output (`docs/damage-report.md`), and the damage report is integrated into the browser demo as Q-DAMAGE, executed as real Cypher in the WASM engine and asserted by the Node test suite. They join the earlier originals: derived CONTRADICTS edges materialised from overlapping validity windows, the self-audit lint, and the hybrid "retrieval proposes, the graph disposes" pattern (now 169/169, paraphrase probe 11/17 vs 6/17). | None we can honestly sustain on this axis any longer — the named gap (no new primitive) is closed twice over. The panel notes the standing caveat: agent memory is a crowded genre, bi-temporal fact graphs are a known pattern, and a real judge may still weight familiarity over the new operations. We score what the artifacts prove; the risk paragraph below keeps the caveat visible. |
| Relate & connected context | 30 / 30 (±0) | Answers *are* traversals: supersession chains, dependency closure, reverse impact, bi-temporal as-of, derived CONTRADICTS, and now blast-radius and belief-diff traversals — reachable through five surfaces reading the same store (Python API, CLI, MCP, browser WASM, hybrid entry point). The real-world corpus grew past the field's largest: **583 source-cited facts in 225 chains** (Recall Ledger: 468), **34 documented DEPENDS_ON edges** including a genuine two-hop chain (Electron 39 → Chromium 142 → V8 14.2) whose impact query is verified in the browser's WASM engine by the Node tests. The demo switches between the 74-node Lantern store and the **817-node / 1565-relationship** real store in the same engine. Sealed v3 run: graph **304/304** vs flat 90/304; flat 0/38 supersession, 0/10 impact; hybrid 169/169 with 95 rescues where retrieval-only scores 64. | None we can find on this axis; the corpus-size gap that round 4 listed as a residual risk is inverted (583 vs 468, and ours is sealed with an external baseline). Same standing caveat as round 4: a real judge may still dock a point for the genre's familiarity. |
| Functionality & completeness | 24 / 25 (±0) | Everything claimed runs, and the final state was **replicated from a fresh clone in this round**: `make setup && make build && make test && make benchmark && make switch` all green, **44 pytest tests** passing, sealed benchmark outputs **byte-identical** to the committed ones, Node WASM tests passing against the rebuilt deploy tree (all assets HTTP 200, subpath-safe). The compat loop was re-run end-to-end on the rebuilt store under relate-db 1.5.0 (detect → port → manifest PASS, 817/1565). Live-agent evidence doubled: run 2 (graph via Python API) strict 5/7, 7/7 on a labelled semantic reading; flat 0/7 in both file variants; zero stale errors everywhere (`docs/live-agent-eval.md`, transcripts committed). Demo hosting remains publish-ready (runbook + Pages workflow) and goes live at submission per the stealth plan. | −1 held, now with two named components, both scheduled rather than claimed: (a) hosting is prepared and re-verified but **not yet live** — by design until submission night; (b) the recorded demo video (1:47) is real, but its narration cites the previous sealed run (177/397) — `VIDEO-SCRIPT.md` is updated to the final numbers (304/583) and the re-record is a submission-night checklist item, disclosed in SUBMISSION.md. Claiming either in advance would be the inflation this file exists to avoid. |
| Usefulness | 19 / 20 (±0) | The failure modes are measured at five depths now: sealed recall (304/304 vs 90/304, 4x less context), deterministic agent tasks (7/7 vs 1/7, 0 vs 3 stale errors), **two independent live-LLM-agent runs** (graph strict 4/7 then 5/7, semantic 7/7; flat 0/7 in all three attempts, with impact over-inclusion — 3–4 false positives — as its reproducible failure mode), a real decision record (PEP 632), and the audit operations a team actually needs when a premise breaks (damage report) or a quarter needs explaining (belief diff). Adoption path unchanged and verified: pip install, copy-paste MCP config, one-command static deploy, memory lint, snapshot compat. Dogfooding: 3 real builder sessions, 0 stale incidents. | **Conceded, unchanged:** no unaffiliated external users and no production deployment exist. The invited-beta kit (`docs/beta-kit.md`) is prepared and its barriers recorded; a prepared kit is not usage. That single concession remains the −1, and nothing in this round's code changes it. |
| Documentation & reproducibility | 15 / 15 (±0) | Full consistency pass against the v3 sealed state: README, SUBMISSION.md, VIDEO-SCRIPT.md, demo metadata and this file all carry the same figures (583 facts, 225 chains, 817/1565, 304/304 vs 90/304, hybrid 169/169, lint 96.7/98.3, 44 tests), verified by a stale-number scan and by the fresh-clone gate (benchmark outputs byte-identical). New records committed: live-agent run-2 pack with transcripts, damage-report output, compat addendum for the rebuilt store. The one stale artifact (the video take) is *labelled* stale in SUBMISSION.md with its remedy — documentation doing its job is why this axis holds while functionality carries the deduction. | None remaining that we can find. |

**Total: 98.** Our own verdict: round 5 retired the two
deductions that were closable in code — the missing primitive
(twice) and the corpus-size deficit (now a lead: 583 sealed,
baseline-compared facts vs the field's 468 unsealed ones). What
remains is exactly the pair that was never a code problem: a demo
link that goes live on submission night by the entrant's design
(+1 when it happens, claimed only then — at which point this
file's arithmetic reaches 99), a video re-record scheduled
alongside it, and external adoption, which no sprint can
manufacture honestly. A real judging panel will land where it
lands; our honest expectation is the mid-to-high 90s, with the
residual spread driven by how a judge weights genre familiarity
and live-at-submission hosting against sealing, baselines,
replication and the audit primitives, where this entry leads.

## Head-to-head gap table (G2)

| dimension | OneFileBrain | Receipts (est. ~88) | Memory Dial (est. ~86) | Recall Ledger (page ~80, repo stronger) |
|---|---|---|---|---|
| Sealed / pre-registered evaluation | **Yes — 3 sets, SHA-256 in README + git before the runs; runners refuse tampered files** | None found | None found | Benches exist but author states they are not independent; no sealing found |
| External baseline, head-to-head | **BM25 flat memory in all evaluations, plus retrieval-only ablation in the hybrid eval** | None found | None found | No Mem0/Graphiti baselines (author-admitted); ablations are of its own governance "fences" |
| Real-data evaluation | **583 real source-cited facts, 225 chains, 304 questions (304/304 vs 90/304)** — now the largest real corpus in the field | No evaluation found | No evaluation (9-memory fixture) | 468 real Wikidata facts (STALEBENCH) + 300 paper scenarios (MEMTRAP), no external baseline, no sealing |
| Dependency structure on real data | **34 documented DEPENDS_ON edges between real facts incl. a two-hop chain (Electron → Chromium → V8); dependency + impact questions (graph 34/34, flat 7/34)** | None found | None found | Not stated in our research |
| Memory audit operations | **Damage report (dead facts + blast radius) and belief diff, shipped, tested, in the demo** | None found | None found | None found |
| Agent-level evaluation | **7 multi-step tasks, deterministic harness: 7/7 vs 1/7, 0 vs 3 stale errors; plus two independent live-LLM-agent runs (graph strict 4/7, 5/7; flat 0/7 ×3 attempts; transcripts committed)** | None found | None found | Agent runs with real local models exist, but author states the agent-level evaluation is "not included yet" |
| Live demo | WASM demo (real engine) with **both stores switchable (74 ↔ 817 nodes)**; deploy tree verified incl. subpath and Node tests against the tree itself; hosting publish-ready, goes live at submission | **Live hosted WASM demo** | demo.mp4; no WASM | Not stated in our research |
| Demo video | Recorded: 1:47, narrated (assets/demo-video.mp4); **narration cites the previous sealed run — re-record from the updated script scheduled before submission, disclosed in SUBMISSION.md** | **1:55 narrated video, done** | **1:43 demo.mp4, done** | Not stated in our research |
| Committed persistent store | Yes — two stores (Lantern 74 nodes + real-world 817 nodes) | Yes (89-node .rl) | Yes (.rl) | Not stated in our research |
| Tests | **44 pytest + Node WASM checks (incl. against the deploy tree)** | 20 Cypher queries across Node/CLI/WASM builds | 26 pytest + 18-check verifier | Not stated in our research |
| Adoption path | pip install (verified, clean venv) + copy-paste MCP config (verified) + one-command static deploy + memory lint + damage report / belief diff + snapshot compat tool (cross-version run recorded, re-run on the rebuilt store) | Not stated | Not stated | Not stated |
| Real usage evidence | Dogfooding log: 3 real builder sessions, 0 stale incidents (docs/dogfooding-log.md); **independent cold-run replication completed; final state re-verified from a fresh clone, outputs byte-identical** | None stated | None stated | None stated |
| Concept | One-file portable memory that audits itself — handover, damage report, belief diff | Decision memory with provenance, supersession, time travel | Switchable memory: the on/off dial *is* the context boundary (freshest concept in hidden G2) | Governed memory with per-fence ablations |

## Gap history — what was fixed since the 91-point mock judging

1. **No recorded video** → recorded (1:47, narrated). *Round-5
   caveat:* its narration predates the v3 seal; re-record
   scheduled, disclosed.
2. **Independent replication unproven** → cold-run replication
   completed; round 5 re-verified the final state from a fresh
   clone, byte-identical.
3. **Demo shows only the 74-node graph** → store switch; the
   real store is now 817 nodes / 583 facts.
4. **"LLM-agent runs are future work"** → two independent
   live-agent runs, three flat attempts, transcripts committed.
5. **Document inconsistency** → consistency passes each round;
   round 5 re-synced every figure to the v3 seal and scanned for
   stale numbers.
6. **Thin real dependency web (11 edges)** → 18 (round 3) →
   **34 edges with a two-hop chain** (round 5).
7. **No natural-language entry point** → hybrid retrieval + graph
   verification (169/169 on the enlarged sealed subset;
   retrieval-only 64), plus `make lint`.
8. **Corpus smaller than Recall Ledger's 468** (round 4 residual
   risk) → **583 facts / 225 chains**, re-sealed before the run
   (round 5).
9. **No new primitive** (round 4 creativity deduction) →
   **damage report + belief diff**, shipped with tests, CLI,
   docs and demo integration (round 5).

## Residual risks (not fixable in code)

- **No external users.** Conceded in the README and above; a
  beta kit is ready (`docs/beta-kit.md`) but nothing in the
  remaining time changes this honestly without the entrant
  naming a tester or a channel.
- **Hosting goes live at submission, not before.** The entrant's
  stealth plan trades early link-checking by judges for surprise;
  the runbook, workflow and subpath verification are the
  mitigation.
- **Video narration predates the final seal.** The take is real
  and the demo it shows is the shipped one, but it cites 177/397;
  the script now cites 304/583 and the re-record is on the
  submission checklist. Until it is re-recorded, a judge who
  watches the video and then reads the results will see two
  different (both honestly labelled) number sets.
- ~~**Real-corpus count.** 397 vs Recall Ledger's 468.~~ —
  retired in round 5: 583 vs 468, and ours is sealed with an
  external baseline, agent-level tasks (deterministic *and*
  LLM), a dependency web and audit operations, which theirs
  are not.
- ~~**Cross-version snapshot friction.**~~ — closed in round 4
  (compat tool); re-verified on the rebuilt store in round 5.
