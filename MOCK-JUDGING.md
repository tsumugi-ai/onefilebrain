# Mock judging — OneFileBrain vs the G2 field

Self-assessment against the official rubric (Creativity /10, Relate &
connected context /30, Functionality & completeness /25, Usefulness
/20, Documentation & reproducibility /15), scored as coldly as we can
manage, plus a head-to-head gap table against the three strongest G2
competitors identified in our field research (Receipts and Memory
Dial are unsubmitted as of 2026-12-08; Recall Ledger is submitted).
Competitor facts are from their public repos/Devpost pages only.

This is the third mock judging. The first (2026-12-08) scored 89,
the second 91; the deltas below are itemised so the change is
auditable, not vibes. Every number in this file matches the README
and the committed benchmark outputs — earlier rounds of this file
lagged the README (91 points, 318 facts, "cold-run unproven") and
that inconsistency itself cost credibility; it is fixed here.

## OneFileBrain — mock score: 97 / 100 (was 91)

| criterion | score | evidence | deductions |
|---|---|---|---|
| Creativity | 9 / 10 (+1) | The claim has sharpened from portability to self-knowledge: a memory that can be handed over (one file, cross-harness handover as the demo's centrepiece), *and* audited — `make lint` scores the memory's own integrity (open contradictions, staleness load, provenance orphans; Lantern 96.7/100, real store 97.5/100), and the hybrid entry point's design ("retrieval proposes, the graph disposes") is a genuinely new interaction pattern for agent memory, measured below. Derived CONTRADICTS edges, materialised at insert time from overlapping validity windows, remain a non-obvious use of the model. | Agent memory is a crowded genre and bi-temporal fact graphs are a known pattern; the originality is in the combination and the claims discipline, not in a new primitive. |
| Relate & connected context | 30 / 30 (+2) | Answers *are* traversals: supersession chains, dependency closure, reverse impact, bi-temporal as-of, derived CONTRADICTS — now reachable through **five** surfaces reading the same store (Python API, CLI, MCP, browser WASM, and the hybrid natural-language entry point, which is itself a traversal: candidates nominate slots, the graph verifies). Single-file mode is chosen and argued, not defaulted. The real-world dependency web grew to **18 documented DEPENDS_ON edges** between real facts (Django→Python, Kubernetes→Go, iPhone→iOS, Debian/Android→kernel, …), exercised by dependency/impact questions the flat baseline scores 0/12 on. The real store is **563 nodes / 1057 relationships over 397 facts in 158 chains**, and the browser demo now switches between the 74-node Lantern store and the full 563-node real store in the same engine — the round-2 deduction ("the demo only shows the small graph") is closed. Hybrid numbers: on the sealed suites' current/provenance questions, retrieval-only scores 47/102; with graph verification, 100/102, including 51 rescues where retrieval's top candidate was stale. | None we can find on this axis; the panel notes the score is a self-assessment and a real judge may still dock a point for the genre's familiarity. |
| Functionality & completeness | 24 / 25 (+1) | Everything claimed runs, and now it has been *replicated*: an **independent cold run** (fresh-context agent, README only, clean clone) completed the full path — `make setup` (relate-db 1.6.0), build (563/1057), 31 pytest tests, benchmark outputs **byte-identical**, `make switch`, Node WASM tests — see docs/cold-run-log.md. The demo video is **recorded** (1:47, TTS narration, script-verbatim overlays; `assets/demo-video.mp4`), closing the axis where Receipts previously led. Demo hosting is publish-ready (runbook `demo/HOSTING.md` + GitHub Pages workflow; the deploy tree was screenshot-verified at root *and* under a subpath, the GitHub Pages condition) and goes live at submission, simultaneously with it, per the entrant's stealth plan. Fourth evaluation: real LLM agents on the seven tasks via MCP (graph strict 4/7 vs flat 0/7, 0 stale errors in both; transcripts committed). Hybrid entry point and PEP 632 case study both run and are reported with their failures. | −1 held for two honest frictions: hosting is prepared, not yet live (by design until submission night), and a cross-version wrinkle found during the LLM evaluation — the Relate CLI v1.5.0 cannot open a snapshot written by relate-db 1.6.0 (format v9); the shipped Cypher export rebuilds an identical store (verified 74/166), but the bump is real and disclosed in `benchmark/llm_agent_results.md`. |
| Usefulness | 19 / 20 (+1) | The failure modes are measured, not asserted, at four depths now: recall (177/177 vs 45/177, flat 0/24 supersession, 0/12 dependency+impact), deterministic tasks (7/7 vs 1/7, 3 stale errors incl. a retracted hallucination returned as truth), real LLM agents (canonical values and the exact impact closure from the graph; paraphrase drift and 3 false-positive "impacts" from text), and a real decision record (PEP 632: flat answers both dated questions with the wrong era). Adoption is packaged and verified: `pip install`, copy-paste MCP config verified end-to-end, one-command static deploy, a store switch that lets a judge *see* the 397-fact store, and a lint report that makes an existing memory's health a one-command check. Dogfooding: 3 real agent work sessions used OneFileBrain as their memory for this entry's own improvement pass — 14 facts, 3 supersessions, handover briefing 6/6 correct from the file alone, 0 stale-fact incidents (docs/dogfooding-log.md). | **Conceded, unchanged:** no unaffiliated external users and no production deployment exist. The dogfooding users are the project's own builders; it proves the workflow, not adoption. Demo worlds are curated. That single concession is the −1. |
| Documentation & reproducibility | 15 / 15 (+1) | README follows the official template, states the single-file mode and why, records all three sealed hashes, gives a 5-minute judge verification path and an adoption section — and every figure in it now agrees with SUBMISSION.md, the benchmark outputs and this file (397 facts, 158 chains, 563/1057, 45/177). The cold-run log records the completed independent replication and the entrant's approvals. The video is recorded, not just scripted. LLM transcripts, the lint report, the hybrid failure log and the ADR case study are all committed. Limitations are stated, not hidden — including the ones in this table. | None remaining that we can find; the round-2 deductions (video script-only, cold-run unproven) are both closed. |

**Total: 97.** Our own verdict: the measured core was already the
lane's strongest (sealed pre-registered evaluation + external
baseline + agent-level A/B). This round closed the presentation and
proof gaps around it — video recorded, independent replication
completed, the big store visible in the demo, an LLM-agent
evaluation with transcripts, a self-audit command, and a real
decision-record case. What remains is not closable in code:
external adoption. A real judging panel will land where it lands;
our honest expectation is the mid-90s, with the residual spread
driven by how a judge weights corpus size (Recall Ledger's 468)
and live-at-submission hosting against sealing, baselines and
replication, where this entry leads.

## Head-to-head gap table (G2)

| dimension | OneFileBrain | Receipts (est. ~88) | Memory Dial (est. ~86) | Recall Ledger (page ~80, repo stronger) |
|---|---|---|---|---|
| Sealed / pre-registered evaluation | **Yes — 3 sets, SHA-256 in README + git before the runs; runners refuse tampered files** | None found | None found | Benches exist but author states they are not independent; no sealing found |
| External baseline, head-to-head | **BM25 flat memory in all evaluations, plus retrieval-only ablation in the hybrid eval** | None found | None found | No Mem0/Graphiti baselines (author-admitted); ablations are of its own governance "fences" |
| Real-data evaluation | **397 real source-cited facts, 158 chains, 177 questions (177/177 vs 45/177)** | No evaluation found | No evaluation (9-memory fixture) | **468 real Wikidata facts (STALEBENCH) + 300 paper scenarios (MEMTRAP)** — still a larger real corpus than ours (397), but with no external baseline and no sealing |
| Dependency structure on real data | **18 documented DEPENDS_ON edges between real facts; dependency + impact questions (graph 12/12, flat 0/12)** | None found | None found | Not stated in our research |
| Agent-level evaluation | **7 multi-step tasks, deterministic harness: 7/7 vs 1/7, 0 vs 3 stale errors; plus real LLM agents via MCP (strict 4/7 vs 0/7, transcripts committed)** | None found | None found | Agent runs with real local models exist, but author states the agent-level evaluation is "not included yet" |
| Live demo | WASM demo (real engine) with **both stores switchable (74 ↔ 563 nodes)**; deploy tree screenshot-verified incl. subpath; hosting publish-ready, goes live at submission | **Live hosted WASM demo** | demo.mp4; no WASM | Not stated in our research |
| Demo video | **Recorded: 1:47, narrated (assets/demo-video.mp4)** — upload is a submission-time step | **1:55 narrated video, done** | **1:43 demo.mp4, done** | Not stated in our research |
| Committed persistent store | Yes — two stores (Lantern 74 nodes + real-world 563 nodes) | Yes (89-node .rl) | Yes (.rl) | Not stated in our research |
| Tests | 31 pytest + Node WASM checks (incl. against the deploy tree) | 20 Cypher queries across Node/CLI/WASM builds | 26 pytest + 18-check verifier | Not stated in our research |
| Adoption path | pip install (verified, clean venv) + copy-paste MCP config (verified) + one-command static deploy + memory lint | Not stated | Not stated | Not stated |
| Real usage evidence | Dogfooding log: 3 real builder sessions, 0 stale incidents (docs/dogfooding-log.md); **independent cold-run replication completed** (docs/cold-run-log.md) | None stated | None stated | None stated |
| Concept | One-file portable memory that audits itself; cross-harness handover | Decision memory with provenance, supersession, time travel | Switchable memory: the on/off dial *is* the context boundary (freshest concept in hidden G2) | Governed memory with per-fence ablations |

## Gap history — what was fixed since the 91-point mock judging

1. **No recorded video** (the one axis Receipts clearly led).
   → Fixed: 1:47 narrated video recorded from the shooting script,
   verified segment by segment; upload is a submission-time step.
2. **Independent replication unproven** (two attempts gate-blocked).
   → Fixed: a fresh-context agent, given only the README, completed
   the full documented path in a clean clone with byte-identical
   benchmark outputs (docs/cold-run-log.md).
3. **Demo shows only the 74-node graph.**
   → Fixed: store switch in the same WASM engine — the 563-node /
   397-fact real store is one click away, screenshot-verified.
4. **"LLM-agent runs are future work."**
   → Fixed: real LLM agents ran the seven tasks in both conditions
   via MCP / text file, scored by the sealed evaluator, transcripts
   committed, strict *and* semantic readings reported.
5. **Document inconsistency** (this file said 91 / 318 / unproven
   while the README said otherwise).
   → Fixed: this rewrite; all figures cross-checked against the
   committed outputs.
6. **Thin real dependency web (11 edges).**
   → Grown to 18 documented edges (with the 397-fact corpus pass).
7. **No natural-language entry point.**
   → Added: hybrid retrieval + graph verification (100/102 on the
   sealed current/provenance questions; retrieval-only 47/102),
   plus `make lint`, the memory's self-audit (96.7 / 97.5).

## Residual risks (not fixable in code)

- **No external users.** Conceded in the README and above; nothing
  in the remaining time changes this honestly.
- **Hosting goes live at submission, not before.** The entrant's
  stealth plan trades early link-checking by judges for surprise;
  the runbook, workflow and subpath verification are the mitigation.
- **Real-corpus count.** 397 vs Recall Ledger's 468. Ours are sealed
  with an external baseline, agent-level tasks (deterministic *and*
  LLM), a dependency web and a lint report, which theirs are not;
  but a judge who weights raw corpus size alone will still notice
  the difference.
- **Cross-version snapshot friction.** CLI v1.5.0 cannot open a
  relate-db 1.6.0 snapshot (v9); the Cypher export path is verified
  identical, and the finding is disclosed where it occurred.
