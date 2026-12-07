# Mock judging — OneFileBrain vs the G2 field

Self-assessment against the official rubric (Creativity /10, Relate &
connected context /30, Functionality & completeness /25, Usefulness
/20, Documentation & reproducibility /15), scored as coldly as we can
manage, plus a head-to-head gap table against the three strongest G2
competitors identified in our field research (Receipts and Memory
Dial are unsubmitted as of 2026-12-08; Recall Ledger is submitted).
Competitor facts are from their public repos/Devpost pages only.

## OneFileBrain — mock score: 89 / 100

| criterion | score | evidence | deductions |
|---|---|---|---|
| Creativity | 8 / 10 | "The memory is one file; hand it to another agent" is a distinctive, demo-able claim, and the cross-harness handover is the demo's centrepiece. Derived contradictions (overlap of validity windows) are a neat, non-obvious use of the model. | Agent memory is a crowded genre; bi-temporal fact graphs are a known pattern, and the file-portability angle — while unclaimed in this field — is an application of Relate's headline feature rather than a new primitive. |
| Relate & connected context | 27 / 30 | Answers *are* traversals: supersession chains, dependency closure, reverse impact, bi-temporal as-of, derived CONTRADICTS. Four surfaces (Python, CLI, MCP, WASM) read the same store; single-file mode is chosen and argued, not defaulted. | The Lantern graph is small (74 nodes). The real-world suite's chains use supersession/provenance structure but no DEPENDS_ON web, so traversal depth there is shallower. |
| Functionality & completeness | 23 / 25 | Everything claimed runs: 30 pytest tests, 3 sealed evaluations reproduced from a fresh clone, 3-process handover, MCP verified end-to-end, WASM demo's engine and queries verified headlessly in Node. | The browser demo's *visual* rendering was not screenshot-verified (no headless browser in the build environment) — documented in demo/README.md. No hosted live demo yet (publishing is a human step). |
| Usefulness | 17 / 20 | The failure modes are measured, not asserted: flat memory succeeds on 1/7 agent tasks and commits 3 stale-fact errors, including returning a retracted hallucination as truth. Real-world suite shows the same effect on public-record facts. | Demo worlds are curated; no production deployment or third-party user evidence. The agent evaluation uses a deterministic harness, not an LLM agent (labelled honestly; LLM runs are future work). |
| Documentation & reproducibility | 14 / 15 | README follows the official template, states the single-file mode and why, records all three sealed hashes, and gives a 5-minute judge verification path. Limitations are stated, not hidden. | The demo video exists as a script only (recording is a human step). |

**Total: 89.** Our own verdict: this is a podium-grade G2 entry, not a
guaranteed crown. The remaining distance to 92+ is mostly *packaging
that requires a human* (recorded video, hosted demo) and *scale*
(Recall Ledger's real-data bench covers 468 facts to our 81).

## Head-to-head gap table (G2)

| dimension | OneFileBrain | Receipts (est. ~88) | Memory Dial (est. ~86) | Recall Ledger (page ~80, repo stronger) |
|---|---|---|---|---|
| Sealed / pre-registered evaluation | **Yes — 3 sets, SHA-256 in README + git before the runs; runners refuse tampered files** | None found | None found | Benches exist but author states they are not independent; no sealing found |
| External baseline, head-to-head | **BM25 flat memory in all 3 evaluations** | None found | None found | No Mem0/Graphiti baselines (author-admitted); ablations are of its own governance "fences" |
| Real-data evaluation | **81 real source-cited facts, 46 questions (46/46 vs 13/46)** | No evaluation found | No evaluation (9-memory fixture) | **468 real Wikidata facts (STALEBENCH) + 300 paper scenarios (MEMTRAP)** — larger real corpus than ours |
| Agent-level evaluation | **7 multi-step tasks, deterministic harness: 7/7 vs 1/7, 0 vs 3 stale errors** | None found | None found | Agent runs with real local models exist, but author states the agent-level evaluation is "not included yet" |
| Live demo | WASM demo (real engine, local; Node-verified) — hosting pending | **Live hosted WASM demo** | demo.mp4; no WASM | Not stated in our research |
| Demo video | Script only (≤2 min, in SUBMISSION.md) — recording pending | **1:55 narrated video, done** | **1:43 demo.mp4, done** | Not stated in our research |
| Committed persistent store | Yes — two stores (Lantern + real-world) | Yes (89-node .rl) | Yes (.rl) | Not stated in our research |
| Tests | 30 pytest + Node WASM checks | 20 Cypher queries across Node/CLI/WASM builds | 26 pytest + 18-check verifier | Not stated in our research |
| Concept | One-file portable memory, cross-harness handover | Decision memory with provenance, supersession, time travel | Switchable memory: the on/off dial *is* the context boundary (freshest concept in hidden G2) | Governed memory with per-fence ablations |

## Top fixable gaps — and what was done

1. **No real-data evaluation** (Recall Ledger's strongest card).
   → Fixed: suite 2, 81 real source-cited facts, sealed.
2. **No agent-level evaluation** (the gap Recall Ledger's author
   explicitly admits; nobody in G2 had it).
   → Fixed: 7-task deterministic harness A/B, sealed, honestly labelled.
3. **Evidence buried mid-README** (Receipts' polish sets the bar).
   → Fixed: results scoreboard at the top of the README; a
   "For judges: verify in five minutes" section; SUBMISSION.md
   updated with all three evaluations.
4. **Concept scale** (36-fact fictional world reads small).
   → Partially fixed: the entry now ships two stores and 117 facts
   total across worlds; growing the real corpus further is possible
   but was traded against verification quality per fact.

## Residual risks (not fixable in code)

- **No recorded video yet.** Receipts and Memory Dial both have one.
  The script is written to make recording a single take; until it
  exists, judges who skim video-first will underrate this entry.
- **Demo not hosted.** Receipts has a live hosted WASM demo; ours runs
  locally via `make demo` (and can be published to GitHub Pages from
  `demo/` unchanged — see the publishing checklist).
- **Real-corpus size.** 81 facts vs Recall Ledger's 468. Ours are
  sealed with an external baseline and agent-level tasks, which theirs
  are not; but a judge who weights raw corpus size will notice.
- **Browser rendering unverified visually** (engine and queries are
  Node-verified; no headless browser in the build environment).
