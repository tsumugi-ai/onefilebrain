# Mock judging — OneFileBrain vs the G2 field

Self-assessment against the official rubric (Creativity /10, Relate &
connected context /30, Functionality & completeness /25, Usefulness
/20, Documentation & reproducibility /15), scored as coldly as we can
manage, plus a head-to-head gap table against the three strongest G2
competitors identified in our field research (Receipts and Memory
Dial are unsubmitted as of 2026-12-08; Recall Ledger is submitted).
Competitor facts are from their public repos/Devpost pages only.

This is the second mock judging. The first (2026-12-08, after the
hardening pass) scored 89; the deltas below are itemised so the change
is auditable, not vibes.

## OneFileBrain — mock score: 91 / 100 (was 89)

| criterion | score | evidence | deductions |
|---|---|---|---|
| Creativity | 8 / 10 (±0) | "The memory is one file; hand it to another agent" is a distinctive, demo-able claim, and the cross-harness handover is the demo's centrepiece. Derived contradictions (overlap of validity windows) are a neat, non-obvious use of the model. | Agent memory is a crowded genre; bi-temporal fact graphs are a known pattern, and the file-portability angle — while unclaimed in this field — is an application of Relate's headline feature rather than a new primitive. |
| Relate & connected context | 28 / 30 (+1) | Answers *are* traversals: supersession chains, dependency closure, reverse impact, bi-temporal as-of, derived CONTRADICTS. Four surfaces (Python, CLI, MCP, WASM) read the same store; single-file mode is chosen and argued, not defaulted. The real-world suite now has a documented DEPENDS_ON web between real facts (Django→Python, Kubernetes→Go build versions, iPhone→bundled iOS, Debian/Android→longterm kernel) exercised by dependency and impact questions the flat baseline scores 0/12 on. The real store is 461 nodes / 836 relationships over 318 facts. | The Lantern graph — the one the demo shows — is still small (74 nodes). The real-world dependency web is 11 edges: real and documented, but thin. |
| Functionality & completeness | 23 / 25 (±0) | Everything claimed runs: 31 pytest tests, 3 sealed evaluations, 3-process handover, MCP verified end-to-end twice, WASM demo's engine and queries verified headlessly in Node. The demo is now deploy-ready: `demo/deploy/` assembled by one command, served over HTTP (all assets 200), and the Node WASM test run against the deploy tree itself (ALL TESTS PASSED). `pip install .` verified from a clean virtualenv. | The browser demo's *visual* rendering was still not screenshot-verified (no headless browser in the build environment). No hosted live demo yet and no recorded video — both are human publishing steps, prepared but not done. A fresh-context cold-run replication was attempted twice and both times stopped by an environment execution-risk gate before any code ran (docs/cold-run-log.md); a fully independent replication is therefore still unproven. The full documented path was, however, executed from a fresh clone under the entrant's explicit approval — all steps green, benchmark outputs byte-identical — and that gate caught a real defect (PEP 668 broke `make setup` on stock Ubuntu Python; fixed with a `.venv`-based setup). |
| Usefulness | 18 / 20 (+1) | The failure modes are measured, not asserted: flat memory succeeds on 1/7 agent tasks and commits 3 stale-fact errors, including returning a retracted hallucination as truth; on real-world facts it scores 44/177 with 0/24 on supersession. Adoption is packaged and verified: one-command `pip install`, a copy-paste MCP config that gives any MCP-capable agent this memory (verified end-to-end against Relate v1.5.0), a one-command static deploy of the demo. Dogfooding: 3 real agent work sessions used OneFileBrain as their memory for this entry's own improvement pass — 14 facts, 3 supersessions, handover briefing 6/6 correct from the file alone, 0 stale-fact incidents (docs/dogfooding-log.md). | **Conceded:** no unaffiliated external users and no production deployment exist. The dogfooding users are the project's own builders; it proves the workflow, not adoption. Demo worlds are curated. The agent evaluation uses a deterministic harness, not an LLM agent (labelled honestly; LLM runs are future work). |
| Documentation & reproducibility | 14 / 15 (±0) | README follows the official template, states the single-file mode and why, records all three sealed hashes, gives a 5-minute judge verification path and an adoption section. A frame-by-frame video shooting script (VIDEO-SCRIPT.md) and a cover image (assets/cover.png) are prepared. The cold-run attempt and the dogfooding are logged in docs/, including their limits. Limitations are stated, not hidden. | The demo video exists as a script only (recording is a human step). The cold-run log records two gate-blocked independent attempts plus a successful team-run fresh-clone gate; it does not claim a successful independent replication. |

**Total: 91.** Our own verdict: a strong G2 entry whose remaining
distance is concentrated in two human publishing steps (recorded
video, hosted demo) and in independent replication — not in the
measured core, which is now sealed, baselined, agent-tested, and
dogfooded. We do not claim the crown; we claim the lane (sealed
pre-registered evaluation + external baseline + agent-level A/B)
is still ours alone in this genre.

## Head-to-head gap table (G2)

| dimension | OneFileBrain | Receipts (est. ~88) | Memory Dial (est. ~86) | Recall Ledger (page ~80, repo stronger) |
|---|---|---|---|---|
| Sealed / pre-registered evaluation | **Yes — 3 sets, SHA-256 in README + git before the runs; runners refuse tampered files** | None found | None found | Benches exist but author states they are not independent; no sealing found |
| External baseline, head-to-head | **BM25 flat memory in all 3 evaluations** | None found | None found | No Mem0/Graphiti baselines (author-admitted); ablations are of its own governance "fences" |
| Real-data evaluation | **318 real source-cited facts, 135 chains, 177 questions (177/177 vs 44/177)** | No evaluation found | No evaluation (9-memory fixture) | **468 real Wikidata facts (STALEBENCH) + 300 paper scenarios (MEMTRAP)** — still a larger real corpus than ours (318), but with no external baseline and no sealing |
| Dependency structure on real data | **11 documented DEPENDS_ON edges between real facts; dependency + impact questions (graph 12/12, flat 0/12)** | None found | None found | Not stated in our research |
| Agent-level evaluation | **7 multi-step tasks, deterministic harness: 7/7 vs 1/7, 0 vs 3 stale errors** | None found | None found | Agent runs with real local models exist, but author states the agent-level evaluation is "not included yet" |
| Live demo | WASM demo (real engine), deploy directory assembled and verified — hosting pending (human step) | **Live hosted WASM demo** | demo.mp4; no WASM | Not stated in our research |
| Demo video | Frame-by-frame shooting script (VIDEO-SCRIPT.md, ≤2:00) — recording pending (human step) | **1:55 narrated video, done** | **1:43 demo.mp4, done** | Not stated in our research |
| Committed persistent store | Yes — two stores (Lantern 74 nodes + real-world 461 nodes) | Yes (89-node .rl) | Yes (.rl) | Not stated in our research |
| Tests | 31 pytest + Node WASM checks (incl. against the deploy tree) | 20 Cypher queries across Node/CLI/WASM builds | 26 pytest + 18-check verifier | Not stated in our research |
| Adoption path | pip install (verified, clean venv) + copy-paste MCP config (verified) + one-command static deploy | Not stated | Not stated | Not stated |
| Real usage evidence | Dogfooding log: 3 real builder sessions, 0 stale incidents (docs/dogfooding-log.md); cold-run replication attempted, blocked by an environment gate (docs/cold-run-log.md) | None stated | None stated | None stated |
| Concept | One-file portable memory, cross-harness handover | Decision memory with provenance, supersession, time travel | Switchable memory: the on/off dial *is* the context boundary (freshest concept in hidden G2) | Governed memory with per-fence ablations |

## Gap history — what was fixed since the 89-point mock judging

1. **Real-corpus size** (was 81 facts vs Recall Ledger's 468).
   → Largely closed: 318 real source-cited facts in 135 chains
   (68% of their count), with a sealed 177-question evaluation and an
   external baseline they do not have. Their remaining edge is raw
   count only.
2. **No dependency structure on real data.**
   → Fixed: 11 documented DEPENDS_ON edges between real facts;
   dependency/impact questions added (flat baseline: 0/12).
3. **Demo not deployable as-is.**
   → Fixed: `demo/deploy/` one-command assembly, HTTP-served and
   WASM-verified against the deploy tree. Hosting remains a human
   step by the entrant's own submission plan.
4. **No adoption artifact** (the 95-point entries ship something
   immediately usable).
   → Fixed: verified `pip install`, copy-paste MCP adoption config
   (re-verified end-to-end), README adoption section.
5. **No usage evidence of any kind.**
   → Partially fixed, honestly labelled: a 3-session dogfooding log
   on real work (docs/dogfooding-log.md) and a cold-run replication
   attempt that was blocked by an environment execution-risk gate
   before running (docs/cold-run-log.md). Unaffiliated external
   usage remains zero and is conceded, not dressed up.

## Residual risks (not fixable in code)

- **No recorded video yet.** Receipts and Memory Dial both have one.
  VIDEO-SCRIPT.md makes recording a single short session; until it
  exists, judges who skim video-first will underrate this entry.
- **Demo not hosted.** Receipts has a live hosted WASM demo; ours is
  deploy-ready and verified locally, published at submission time.
- **Independent replication unproven.** Two fresh-context cold-run
  attempts were stopped by an environment security gate, not by a
  project failure; the log says exactly that. The documented path
  itself was fully verified from a fresh clone (team-run, under the
  entrant's approval), including byte-identical benchmark outputs.
- **Real-corpus count.** 318 vs Recall Ledger's 468. Ours are sealed
  with an external baseline, agent-level tasks, and a dependency
  web, which theirs are not; but a judge who weights raw corpus
  size alone will still notice the difference.
- **Browser rendering unverified visually** (engine and queries are
  Node-verified; no headless browser in the build environment).
