# Independent Audit — OneFileBrain (2026-12-11, post-N=100 / production-day-2)

**Auditor:** independent cold review (did not build the entry). **Date:** 2026-12-11 (early morning JST; deadline 2026-12-12 11:00 JST).
**Scope:** full re-audit against the predecessor re-audit (`RE-AUDIT-2026-12-09.md`: **92/100** — C8 / R28 / F24 / U18 / D14; probabilities 20 / 37 / 43; rivals Groundwork ~95, ISNAD ~95, WAKE ~93).
**Method:** fresh `git clone` of the public repo into `~/workspace/hackathon-relate/audit-clone-2026-12-11/repo` (clone HEAD `1c1bb81`, identical to the local entry tree's HEAD and remote); ran the full judge path in the clone (`make setup / build / test / benchmark / compat / switch`), the Node WASM suite in both demo trees, and — for the first time in any audit — **independently re-ran both LongMemEval evaluations from the original dataset**, after verifying the downloaded dataset file against the protocol's pinned SHA-256. Fetched the live demo and the Devpost page. Recounted both external results files' per-instance tables by hand (script).

**Headline verdict: 93/100 — up exactly one point from 92, and the point is earned by evidence, not presentation.** Since the re-audit, the entry acquired the one thing the predecessor said it lacked: an externally-authored evaluation in which the graph condition actually leads. The LongMemEval scale-up to N=100 was genuinely pre-registered (commit `f078b2e`, 2026-12-11 01:25 JST, ~64 minutes before the outcome commit `1c1bb81`), and I reproduced it end-to-end from the pinned dataset: **flat 49/100, graph-window 50/100, graph-session 53/100, with all 100 per-instance rows identical to the committed file.** Production use also deepened (35 facts, 9 supersessions, a second day of real owner reversals). That buys Usefulness +1. Everything else holds — including Documentation, where the sprint's fix of the predecessor's named defect is cancelled by new staleness the builders introduced at the same HEAD: **the N=100 result is referenced by no judge-facing document in the entry** (not README, not SUBMISSION, not `benchmark/results.md`, not MOCK-JUDGING, not Devpost). The entry's best new evidence is real, verified, and — as presented — nearly invisible.

---

## 1. What I re-ran, and whether the numbers reproduced

All runs below were executed by me, in the fresh clone, on 2026-12-11. Environment: Python 3.12.3, Node 24.22.1, pip resolved **relate-db 1.6.0** (requirements say `>=1.5`; the repo was built against 1.5.0 — see §4, item 6).

| Check | Claimed | My result | Verdict |
|---|---|---|---|
| `make build` store counts | Lantern 74 nodes / 166 rels; real-world 817 / 1,565 | Identical counts | ✅ reproduced |
| `make test` (pytest) | 48 passed | **48 passed** (5.07 s) | ✅ reproduced |
| Sealed Lantern suite | graph 25/25 vs flat 8/25; seal `00965608…` | 25/25 vs 8/25; seal verified by the runner | ✅ reproduced |
| Sealed real-world suite | graph 304/304 vs flat 90/304 (583 facts / 225 chains); seal `a919ac03…` | 304/304 vs 90/304; seal verified | ✅ reproduced |
| Sealed agent tasks | graph 7/7, 0 stale vs flat 1/7, 3 stale; seal `10ed20f9…` | 7/7 / 0 stale vs 1/7 / 3 stale; seal verified | ✅ reproduced |
| Byte-identical regeneration | `git diff --exit-code benchmark/` = 0 | **Exit 0** — all regenerated result files byte-identical to committed | ✅ reproduced |
| `make compat` (content fingerprints) | both stores PASS | PASS — 74/74 + 166/166, 817/817 + 1565/1565, sha256 match (rebuilt `.rl` bytes differ in header only, as documented) | ✅ reproduced |
| `make switch` (3-process handover) | PASS | PASS — Beacon's episode read back by Atlas from the same file | ✅ reproduced |
| Node WASM demo suite, `demo/` and `demo/deploy/` | ALL TESTS PASSED | ALL TESTS PASSED in both trees; demo `memory.rl` = 86,016 bytes, size-identical to `data/memory.rl` | ✅ reproduced |
| LongMemEval dataset integrity | 278,025,796 bytes, SHA-256 `08d8dad4…`, pinned revision `2ec2a557…` | Downloaded from the pinned revision URL: **exact byte count and SHA-256 match** | ✅ verified |
| LongMemEval N=50 (original protocol) | flat 27/50, graph-window 27/50, graph-session 28/50 | **27 / 27 / 28** — exact | ✅ independently reproduced |
| LongMemEval N=100 (addendum) | flat 49/100, graph-window 50/100, graph-session 53/100 | **49 / 50 / 53** — exact; **100/100 per-instance rows identical** to the committed file | ✅ independently reproduced |
| External tables' internal arithmetic | N=50: 27/27/28; N=100: 49/50/53 | Recounted from the per-instance tables: exact match both files; N=100 by-type subtotals also sum correctly (flat 11+13+0+5+12+8=49; graph-session 11+17+0+5+12+8=53) | ✅ consistent |
| N=100 runner integrity | "byte-copy of the N=50 runner, only STRIDE 10→5 and output name changed" | `diff` confirms exactly three changed lines: docstring output path, `STRIDE`, default `--out` | ✅ claim accurate |
| Demo video file | 118.8 s, 1920×1080 (SUBMISSION.md) | ffprobe: duration 118.8 s, 1920×1080; file unchanged since commit `3804be8` | ✅ verified |
| Live demo (Pages) | up, signature sequence, both stores | Up; fetched content matches repo claims (583 facts / 225 chains, 817-node store, signature beats) | ✅ up and consistent |
| Devpost page | up, SUBMITTED, leads with live demo | Up; story consistent with README — including its staleness (§3) | ✅ up; ⚠️ lags HEAD |
| GitHub repo | public, topics `relate` + `relate-neo4j-hackathon` | Public; both topics present; **stars 0, forks 0, watchers 0, open issues 0** (API, today) | ✅ present; adoption still zero |

**Numbers I could NOT reproduce or verify:** none of the load-bearing ones. The only unverifiable-from-outside items remain the Devpost like/comment counts (not exposed in the fetched page — same limitation as both prior audits) and the visual rendering of the browser demo (verified at engine/query level via the WASM suite, not by screenshot; unchanged from prior audits).

One methodological note on the N=100 result, stated coldly because the entry's fans will not state it: the decision to scale up was taken *after* the N=50 draw was known. That is a researcher degree of freedom, and a hostile judge can call it optional stopping. Three things blunt the charge, all verified: the scale-up was pre-registered in git before the run (timestamps above); the subset is a strict superset chosen by a mechanical rule (every 5th), not cherry-picked instances; and the full per-instance table is published — and now independently reproduced, row for row. The margin itself is narrow but one-directional: among the 100 instances, graph-session wins 4 that flat loses, and loses **0** that flat wins (discordant pairs 4–0). Everything except multi-session questions ties (knowledge-update 12/15 = 12/15; temporal-reasoning 5/27 = 5/27); the entire margin is multi-session (17/27 vs 13/27) — which is, to be fair, precisely the connected-context category the project claims. The cost is also real and disclosed: graph-session spends ~8× the context tokens of flat (10,060 vs 1,261 avg/question). And the metric remains answer-evidence recall, not judged answer accuracy — the file says so itself.

---

## 2. Re-score, category by category

Baseline (predecessor re-audit, 2026-12-09): **C8, R28, F24, U18, D14 = 92.**

| Criterion | Predecessor re-audit | **This audit** | Δ |
|---|---|---|---|
| Creativity /10 | 8 | **8** | 0 |
| Relate & connected context /30 | 28 | **28** | 0 |
| Functionality & completeness /25 | 24 | **24** | 0 |
| Usefulness /20 | 18 | **19** | **+1** |
| Documentation & reproducibility /15 | 14 | **14** | 0 (net) |
| **Total** | **92** | **93** | **+1** |

- **Creativity 8 → 8.** Nothing new entered the entry since Dec 9: no new primitive, no new idea. The N=100 run and the extra production sessions are evidence, not creativity. Hold.
- **Relate & connected context 28 → 28.** No change to how Relate is used. The N=100 graph-session condition does exercise traversal on external data, and its only wins are in multi-session (connected-context) questions — a genuine, if small, corroboration. But the builders' own MOCK-JUDGING framing concedes the external run "deliberately does not exercise this machinery" (the bi-temporal fact layer that earns the 28), and the −2 discount was for the *core* evidence being self-authored; that remains true of the sealed suites. Corroboration at the margin does not retire the discount. Hold.
- **Functionality 24 → 24.** Everything still runs; I re-ran the complete gate in a genuinely independent clone and it is green end-to-end, including byte-identical regeneration — the strongest reproducibility state this entry has ever been in. But the category was already scored on the assumption that all of this works (the predecessor verified the same gate). No new capability shipped. Hold.
- **Usefulness 18 → 19 (+1).** The predecessor's deduction rested on two legs: (i) "every effect measurement is self-generated — on the only external exam, it's a draw"; (ii) "the only use is the builders' own production line." Leg (i) is now factually weaker: there is an external, third-party-authored exam — pre-registered, dataset-sealed, and as of today independently reproduced by this audit — on which the graph condition leads, with a one-directional discordance (4–0) concentrated in exactly the question type the product is about. Leg (ii) also strengthened modestly: production use ran a second day (sessions 4–5, 2026-12-11), absorbing two more real owner reversals the same day they were issued, reaching 35 facts / 9 supersessions with daily cold briefs. Still builder-only use, still no external user — which is why this is +1 and not more. **Fragility, stated plainly:** the N=100 evidence is not linked from any judge-facing document (§3, defect 2). I credit it because it is committed, timestamped, and discoverable in `benchmark/` beside the linked protocol. A panel that reads only README + Devpost will never see it, and for that panel this point does not exist.
- **Documentation & reproducibility 14 → 14 (net zero, two opposing movements).** Up: the predecessor's named defect — SUBMISSION.md's stale "Demo video" section describing the superseded 1:47/1280×720 take — **is fixed** (current text: 1:59 / 118.8 s, 1920×1080, final sealed numbers, verified against the shipped file). Reproducibility itself is now beyond reasonable dispute: an auditor's fresh clone regenerated every committed result byte-for-byte, twice over (builders' recorded cold-clone rerun, honestly labelled as author-run, and this audit's independent one). Down: three new staleness defects at HEAD, itemised in §3 — most seriously, the entry's newest evidence file carries the wrong protocol header, and its newest result is unlinked from every surface a judge reads. +1 and −1 cancel, exactly as in the predecessor's arithmetic. Hold — with named, cheaply fixable defects outstanding (§4).

**On any claim of 96–97:** no such number appears anywhere in the entry's own documents at HEAD. MOCK-JUDGING.md still states the audit-anchored 90/91 (91/92 with its round-7 production-use note) and has not been updated for the Dec-10/11 developments — conservative staleness, in the self-harming direction, but it means the repo's own self-assessment and this audit now differ mainly because the builders stopped updating their file, not because anyone inflated it. Any 96–97 figure circulating outside the repo has no documentary basis and should not be quoted to judges or the user as an audit-standard number.

---

## 3. Defects and inconsistencies found (all at HEAD `1c1bb81` unless noted)

1. **`benchmark/external_results_n100.md` carries the wrong protocol header.** Its preamble still reads "Protocol: `benchmark/EXTERNAL.md`… subset = every 10th instance by file order, N = 50" — text inherited verbatim when the runner was byte-copied — directly above a 100-instance table run under the addendum protocol (every 5th, N=100). A judge who opens the entry's newest evidence file is told, in its first lines, that it is a different experiment from the one its table reports. The numbers are right (I reproduced them); the file's own description of them is wrong.
2. **The N=100 result is referenced by nothing.** Zero mentions of the addendum, `external_results_n100.md`, or "N=100" in README.md, SUBMISSION.md, `benchmark/results.md`, MOCK-JUDGING.md, or the production log — and the Devpost story likewise presents only the N=50 draw. The single most valuable evidence change since Dec 9 is discoverable only by browsing the `benchmark/` directory listing or the git log.
3. **Production-use figures in README and Devpost lag the production log at the same HEAD.** README/Devpost: "31 real facts, 6 supersessions." The log at HEAD (session 5, commit `0416009`): **35 facts (26 current), 9 supersessions**. Self-understating, but an internal contradiction a careful judge can find in two clicks — the log is linked from the very paragraph that misstates it.
4. **MOCK-JUDGING.md is stale relative to its own repo.** It predates the N=100 run and production sessions 4–5; its Usefulness basis still argues from the N=50 draw. Conservative in direction, but the file that advertises itself as the honest self-score no longer describes the entry it sits in.
5. **Adoption is still exactly zero.** GitHub API today: stars 0, forks 0, watchers 0, open issues 0. `docs/replications.md` still reads "No independent replications yet." The Dec-10 replication invite has produced nothing. (This audit is a commissioned-style independent verification, not a replication by an unaffiliated user, and the repo correctly does not list such audits as replications.)
6. **Forward reproducibility risk (minor):** `requirements.txt` pins `relate-db>=1.5` with no upper bound; fresh installs now resolve 1.6.0. All results held byte-identical under 1.6.0 in two independent cold runs, so this is a risk note, not a defect — but the judges' path depends on a third party's versioning discipline from here to the announcement.

**Checked and clean** (suspected in prior rounds, verified not-defects today): the demo's two discount figures are two different, correctly labelled mechanisms (stored poison f31 = 40% in the integrity check; live signature injection = 60% for client Acme) — no contradiction in the shipped demo, README, or Devpost text; the cold-run history paragraph in the README now states the gate-blocked attempts and the entrant-run gate accurately; strict live-agent scores (4/7, 5/7) still lead everywhere the semantic reading appears.

---

## 4. Head-to-head and probabilities

| Entry | Score | Change since predecessor re-audit |
|---|---|---|
| Groundwork | ~95 (estimate) | None — not re-audited; externally anchored evidence stands |
| ISNAD | ~95 (estimate) | None — not re-audited |
| WAKE | ~93 (estimate) | None — not re-audited |
| **OneFileBrain** | **93** | **+1** (Usefulness: N=100 external result, independently reproduced; production use day 2) |
| Why Did You Do That | ~88 (estimate) | None |

The ranking picture changes in one respect: OneFileBrain no longer trails WAKE by ~1 — it is **level with WAKE's estimate at ~93**, making the last podium slot a genuine coin-flip contest rather than a chase. The gap to the two leaders narrows from ~3 to ~2 but does not close: Groundwork's and ISNAD's load-bearing evidence is externally anchored *at scale and by construction* (held-out cases scored against reality; tens of thousands of real records with a hand audit), whereas OneFileBrain's external anchor is one benchmark family, one narrow (if one-directional) margin, at ~8× the token cost. Genre position unchanged: clear #1 in agent memory (G2).

| Outcome | Predecessor re-audit | **This audit** | Reasoning |
|---|---|---|---|
| 1st overall | ~20% | **~22%** | Slightly up: part of the evidence portfolio is now external and auditor-reproduced, so a reproducibility-weighted panel needs a smaller leap to put this first. Still requires passing *both* ~95s. |
| 2nd–3rd (podium) | ~37% | **~40%** | Score parity with WAKE converts the last podium slot from "trailing by a point" to roughly even odds against a single rival instead of the field. |
| Off-podium | ~43% | **~38%** | Mirror of the above. The modal failure mode is unchanged in kind — a panel that weights external evidence breadth and concept novelty as the leaders' artifacts invite — but it now has to discount one external result that is real, rather than a draw. |

**Conditionality:** these probabilities assume the panel encounters the entry roughly as a thorough judge would, including the `benchmark/` directory. If the panel reads only README + Devpost (which still present the N=50 draw and the 31/6 production state), the effective entry is the 92-point one and the predecessor's probabilities (20 / 37 / 43) are the better estimate. The difference between those two futures is a two-line edit (§5) that has not been made.

---

## 5. Highest-value remaining actions before the 2026-12-12 11:00 JST deadline

1. **Surface the N=100 result where judges actually read.** Add the addendum's outcome (with its ties and token costs, as the addendum itself honestly reports them) to README's External evaluation section, SUBMISSION.md, and the Devpost story, and link `EXTERNAL-ADDENDUM-N100.md` from `benchmark/results.md`. This converts this audit's +1 from "present but invisible" to banked, and it is the only remaining move that changes what a judge believes. Minutes of editing; the underlying evidence is already committed and now independently reproduced.
2. **Fix the N=100 results file's protocol header** to cite the addendum, stride 5, N=100 — or regenerate the file with a corrected header. As it stands, the file contradicts its own table in its first paragraph.
3. **Sync the production-use figures** in README/Devpost with the log (35 facts / 9 supersessions), and add one line to MOCK-JUDGING.md recording the N=100 outcome and sessions 4–5 so the self-score file describes the same entry as the repo around it.

None of these adds capability or evidence; all three defend or surface what already exists. After them, no honest action in the remaining window adds a category point — the residual gap to the leaders is an evidence-breadth gap, and it closes over weeks of external use, not hours of editing.

*All OneFileBrain claims in §1 were re-verified by the auditor on 2026-12-11 from a fresh clone of the public repo (HEAD `1c1bb81`), the pinned LongMemEval dataset (SHA-256 matched), the live Pages demo, the live Devpost page, and the GitHub API. Rival scores are the predecessor audits' artifact-based estimates, unchanged; no rival re-audit was in scope. The dataset file used for the external re-runs remains at `~/workspace/hackathon-relate/audit-clone-2026-12-11/longmemeval_s` alongside the clone.*
