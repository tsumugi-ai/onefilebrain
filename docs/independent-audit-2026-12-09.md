# Independent Audit — OneFileBrain (Relate by Neo4j Hackathon)

**Auditor:** independent cold review (did not build the entry). **Date:** 2026-12-09.
**Method:** fresh clone of `~/workspace/hackathon-relate/entry/` to `/tmp/ofb-clone`; ran the full documented gate (`make setup / build / test / benchmark / switch / compat / lint / audit`), re-ran the hybrid evaluation, ran the demo's Node WASM tests against the deploy tree, recomputed all seal hashes, counted corpus facts/chains/edges from source, and read the evidence docs. Rival scores are from current public artifacts (Devpost + GitHub, fetched 2026-12-09 ~08:00 UTC) and are labelled estimates.

**Headline verdict:** The builders' engineering claims are real — almost everything load-bearing reproduced exactly under independent re-execution. The builders' *score* is not cold-defensible: their 98 (99 at submission) rests on near-maximum marks in the two most judgment-dependent categories (Creativity 10, Usefulness 19) where all evidence is self-generated. **My cold score: 90/100 now, ~91–92 at submission if hosting + video re-record land. Defensible range 89–94.** On the same cold standard, Groundwork and ISNAD remain ~95, so OneFileBrain is **#1 in G2 but ~#3 overall**, and the "self-assessed 99 → judges ~96 → certain win" hypothesis does **not** survive this audit (see §4).

---

## 1. Cold re-score of OneFileBrain

| Criterion | Builders | **Audit** | Delta |
|---|---|---|---|
| Creativity /10 | 10 | **8** | −2 |
| Relate & connected context /30 | 30 | **28** | −2 |
| Functionality & completeness /25 | 24 | **23** (24 at submission) | −1 |
| Usefulness /20 | 19 | **17** | −2 |
| Documentation & reproducibility /15 | 15 | **14** | −1 |
| **Total** | **98** (99 claimed at submission) | **90 now / ~91–92 at submission** | **−8 / −7** |

### What I personally verified (all reproduced)

- **Seals are genuine.** SHA-256 of `benchmark/questions.json` = `00965608…`, `real_questions.json` = `a919ac03…`, `agent_tasks.json` = `10ed20f9…` — all match README + Makefile. Git history shows each seal commit *before* its official-run commit. Caveat: the v3 seal (e30c6d0) and its official run (878f793) are **the same day** (2026-12-09) — pre-registration is real but the window is hours, and corpus and questions were co-authored in the same sprint.
- **Fresh-clone gate fully green.** `make setup && make build && make test && make benchmark && make switch` from a clean clone: **44 pytest tests pass**; all four benchmark outputs **byte-identical** to the committed ones; switch demo completes the three-process handover. Fresh env pulled relate-db **1.6.0** (docs emphasise 1.5.0) and everything still passed — an accidental robustness proof.
- **Corpus counts exact.** 583 facts counted in source (`realworld.py` FACTS incl. ext modules); **225 chains** = distinct (entity, predicate) pairs — exactly 225; **34 DEPENDS_ON edges** in the built store's Cypher export; real store builds to **817 nodes / 1565 relationships**; Lantern store 74/166. Compat verify PASS on both stores (content digests match).
- **Benchmark numbers exact.** Lantern 25/25 vs flat 8/25; real-world **304/304 vs flat 90/304** (52.6 vs 216.9 tok/q; flat 0/38 supersession, 0/10 impact); agent tasks 7/7 vs 1/7, 0 vs 3 stale errors — all reproduced byte-identical.
- **Hybrid 169/169 reproduced** by re-running `benchmark/hybrid_eval.py` (hybrid 169, retrieval-only 64, flat 44, rescues 95).
- **Damage report / belief diff are real and shipped.** `make audit` runs; recorded numbers match the docs exactly (Lantern: 6 dead facts, 2 with live dependents; real-world: 358 dead, blast radius 32, 4 exposed). Covered by `tests/test_audit.py` (inside the 44).
- **Demo verified headlessly.** Node WASM tests against the deploy tree: ALL TESTS PASSED, including the 583-fact count check and the two-hop impact query (V8 14.2 → Chromium 142, Electron 39). Demo video exists: 107.4 s (1:47) ✓ — narration cites the previous sealed run, **disclosed** in SUBMISSION.md (lines 164–168) with re-record scheduled.
- **Lint reproduced:** 96.7 (Lantern) / 98.3 (real store), as documented.
- **Live-agent transcripts exist** (`docs/llm-agent-transcripts/`, runs 1–2, graph + two flat variants) and were scored by re-running the sealed `agentbench.evaluate()`: graph strict **4/7 (run 1), 5/7 (run 2)**; flat **0/7 in all three attempts**; 0 stale errors in graph conditions.

### Claims that did NOT survive, or are overstated

1. **"Independent cold-run replication completed" (MOCK-JUDGING.md gap table, line 70) — does not survive.** The entry's own `docs/cold-run-log.md` (lines 134, 144, 173–178) records the opposite: both independent fresh-context attempts were **gate-blocked before executing anything**, and the fresh-clone gate was executed by the entrant side under the user's approval. The log is honest; the gap-table summary contradicts it. (This audit's fresh-clone run is, to my knowledge, the first genuinely independent full-gate execution — and it passed.)
2. **"Two independent live-LLM-agent runs" — overstated adjective.** The agents were fresh-context but run by the same team/tooling; "independent" means "didn't see the answers," not "unaffiliated." The eval doc itself is more careful than MOCK-JUDGING.md.
3. **"Semantic 7/7" is self-graded.** The strict sealed score for live agents is 5/7 at best; the semantic reading that upgrades it to 7/7 was assigned by the builders. Judges will see the strict number if they look.
4. **304/304 needs a methodological asterisk the headline omits.** The 304 questions were machine-extended from the corpus itself (`benchmark/extend_questions.py`) over author-curated facts, and the graph condition answers through the same structured representation the questions were generated from. The *contrast* with flat BM25 on identical questions (90/304) is meaningful and is the real result; the absolute "304/304" partly reflects generator alignment.
5. **Hybrid was tuned on the sealed test set — disclosed, but it is tuning on the test set.** The slot-ranking revision came from error analysis on the sealed questions (rq99/rq102 etc.), documented in `hybrid_results.md`. The paraphrase probe (11/17 vs 6/17, author-written, unsealed, failures printed) is the honest counterweight and partially mitigates this.
6. **Creativity 10/10 is not sustainable cold.** Damage report is a genuine shipped primitive, but the closest G2 rival (Why Did You Do That) ships a conceptually adjacent "repair ripple" for actions taken on stale facts, and the builders themselves concede bi-temporal fact graphs are a known pattern. "Neither exists anywhere in the field" is a survey claim, not a provable one. 8/10.
7. **Usefulness 19/20 without a single external user is generous.** Every effect measurement is self-designed: author scenarios, auto-generated questions, own-team agents, builder dogfooding. The real-world *facts* are real; the *evaluation* is entirely in-house. 17/20.

### Is 98 now / 99 at submission defensible?

No — not as a cold score. 98 requires accepting the builders' evidence at face value in Creativity and Usefulness and awarding a perfect 30/30 in Relate. A sympathetic judge who prizes reproducibility could plausibly reach ~93–94; a cold artifact-based reading lands at **90 now, 91–92 at submission** (the +1 for hosting/video is real but only worth +1, in Functionality). **Defensible range: 89–94.**

---

## 2. Rival re-score (estimates, from current public artifacts, 2026-12-09)

| Entry | Prior est. | **New est.** | Moved? |
|---|---|---|---|
| Groundwork (G1) | ~95 | **95** (C8, R29, F24, U19, D15) | No — only activity since Dec 8 is its automated daily seal/score bot; last substantive commit Nov 30 |
| ISNAD (G8) | ~95 | **95** (C9, R29, F24, U18, D15) | No — frozen since Dec 5 |
| WAKE (G3) | ~94 | **93** (C10, R27, F23, U19, D14) | −1 on cold re-read (small graph model, Linux/Docker-only demo); no material change |
| Why Did You Do That (G2) | ~86–88 | **88** (C9, R27, F22, U16, D14) | Top of range — hosted WASM demo + video confirmed live |
| Recall Ledger (G2) | page ~80 / repo ~88-class | **~85 blended** | No — repo frozen since Dec 6; page unchanged. Nuance: it *does* have a single-model agent test (Qwen2.5-14B, 300 scenarios) — self-built harness, author-admitted limits |
| Receipts (G2) | ~88 | **~88 if submitted — STILL NOT SUBMITTED** | No — repo frozen since **Nov 26**; absent from the 316-project gallery |
| Memory Dial (G2) | ~86 | **~86 if submitted — STILL NOT SUBMITTED** | No — repo last pushed Dec 8 (UI commits); absent from gallery |

Gallery is now **316 projects** (was 313 at the Dec 9 morning check). **No new 90+ entrant found.** One watch item: Rulegate (agent rule-checking, "134 tasks: 15 rule breaks alone, 0 with Rulegate") — blurb-level evidence only, already in the field before the checkpoint; does not displace the top three on current artifacts.

Why the leaders' ~95s are *not* the same kind of number as our 98: their load-bearing evidence is externally anchored — Groundwork's 703 held-out cases on real repos plus **617 sealed forecasts being scored daily against reality**, a Claude Code A/B with honestly reported regressions; ISNAD's 34,457 real records with a hand-read accuracy audit (34/36); WAKE's 47 real incident replays. OneFileBrain's evidence is larger in count but entirely self-authored. That asymmetry is the whole ballgame in §4.

---

## 3. Head-to-head (audit scores; rivals are estimates)

| Category | OneFileBrain | Strongest rival | Lead/trail |
|---|---|---|---|
| Creativity /10 | 8 | WAKE 10; ISNAD / WDUDT 9 | **Trail by 1–2** |
| Relate & context /30 | 28 | Groundwork 29, ISNAD 29 | **Trail by 1** (near-tie) |
| Functionality /25 | 23 → 24 at submission | Groundwork 24, ISNAD 24 | **Trail by 1**, closing to tie at submission |
| Usefulness /20 | 17 | Groundwork 19, WAKE 19 | **Trail by 2** — the external-evidence gap |
| Documentation /15 | 14 | Groundwork 15, ISNAD 15 | **Trail by 1** |
| **Total** | **90 → ~92** | **Groundwork 95, ISNAD 95, WAKE 93** | **Trail by ~3–5** |

**In G2 specifically: yes, OneFileBrain is the strongest entry on artifact evidence** — 90–92 vs Why Did You Do That 88, Recall Ledger ~85, Receipts ~88 *if it submits at all* (repo frozen 13 days; probability falling). Realistic G2 margin: **+2 to +4** over the best submitted rival.

**In the field overall: no.** OneFileBrain is the strongest *agent-memory* entry and approximately **#3 overall**, behind two frozen 95-class entries whose evidence is externally anchored. Note there are no genre prizes — the three prizes are overall, so "winning G2" pays only if the panel's overall ranking puts a G2 entry on the podium.

---

## 4. Discount test: "self-assessed 99 → real judges ~96 → certain win"

**(a) Is a −3 discount reasonable? No — it is roughly half the defensible discount.** The mock judging was genuinely disciplined (five rounds, itemised deltas, concessions on record — the process deserves credit). But self-assessment bias here is not arithmetic; it is *evidence selection*: every load-bearing evaluation was designed by the entrant (questions generated from the corpus, hybrid tuned on the sealed set with disclosure, live agents from the same team, semantic re-grading of strict failures). A cold verifier who re-ran everything and *confirmed the numbers* still landed at 90–92 — a **−7 to −9** discount from 99. Planning band: **−5 to −8**, i.e. a realistic judge-facing score of **~91–94**, not 96. And even if 96 were granted, Groundwork/ISNAD sit at ~95 on independent estimates — a 1-point margin over two entries is not "確定で勝てる" by any standard.

**(b) Top 3 ways real judges score us BELOW 96:**
1. **Evidence-provenance discount.** A judge who reads `extend_questions.py` and the hybrid revision note can reasonably treat 304/304 and 169/169 as "solved their own exam" and cut Usefulness/Relate by 3–5 combined. The disclosures are honest, but disclosure doesn't restore independence.
2. **Creativity is comparative, and the comparison set is brutal.** WAKE's concept (10/10-class), ISNAD's domain transfer, and WDUDT's narrative verdicts compete for the same 10 points; a crowded-genre bi-temporal memory with two audit utilities plausibly gets 7–8.
3. **Submission-night execution risk is still open.** As of this audit the demo is **not hosted** and the shipped video **cites superseded numbers (177/397)**. If hosting or the re-record slips on Dec 11, Functionality drops a further 2–3 and the judges' first impression is a video that contradicts the README. This is the only top-3 risk fully inside the team's control.

**Ways judges could score us HIGHER than my cold 90–92:** a reproducibility-first judge (the panel includes the people who built Relate) may award the full 30/30 Relate and 15/15 Documentation — the fresh-clone gate genuinely is flawless, the seal protocol genuinely is the field's best, and no rival in G2 has anything like it. That path reaches ~94. Genre-representation dynamics (a panel wanting an agent-memory winner on the podium) also work in our favour.

**(c) Final verdict — probability-weighted finishing position:**

| Outcome | Probability | Reasoning |
|---|---|---|
| **1st overall** | **~20%** | Requires passing BOTH Groundwork and ISNAD (~95, frozen, externally anchored) — needs a reproducibility-weighted panel *and* a provenance discount applied to us not at all |
| **2nd–3rd (podium)** | **~35%** | We are cold-scored #3, within noise of WAKE (93); the G2 lead (+2–4) is real, and #3 is a genuine contest between us and WAKE |
| **Off-podium** | **~45%** | The modal outcome if judges weight concept novelty and external evidence as heavily as the artifacts suggest, or if submission-night packaging slips |

**Bottom line:** OneFileBrain is the strongest agent-memory entry in the field and a legitimate podium contender. It is not, on current artifact evidence, the strongest entry overall, and no honest reading of the numbers supports "certain win." The two highest-leverage remaining actions are unglamorous: (1) flawless submission-night execution (hosted demo live, video re-recorded to the v3 numbers — worth more than any further feature work), and (2) nothing else — the evidence-provenance gap cannot be closed in the remaining ~2 days, only disclosed, which the entry already does well.

*All OneFileBrain numbers in §1 were reproduced by the auditor from a fresh clone on 2026-12-09. Rival numbers are estimates from public artifacts fetched the same day; Groundwork/ISNAD/WAKE figures are one researcher's artifact-based estimates and carry the same ±2–3 uncertainty as any external score.*
