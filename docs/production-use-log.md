# Production-use log — OneFileBrain as the working memory of a real line

**What this is:** OneFileBrain used in genuine production, not in a
scenario. The workflow is this workspace's **AI prize-hunting line**
(the competition/prize-money line surveyed in
`~/workspace/hackathon-relate/PRIZE-HUNTING.md`): a real, ongoing
line of work with a dedicated chat, a weekly scan and a daily
deadline-guard running against it, and state that many separate
agent sessions must share — which competitions are live, what their
deadlines and targets are, and what the owner has decided about
each. On 2026-12-09 three separate processes ran real work sessions
against one OneFileBrain file holding that line's state, and the
third produced the line's current action brief from the file alone.

**Honesty label, up front:** this is the **builder organisation's
own production use** — the same organisation that built OneFileBrain
uses it to run one of its own real work lines. It is **not**
adoption by unaffiliated external users, and it is not presented as
such anywhere in this entry. What it demonstrates is narrower and,
we think, still material: the product carrying real state, with
real consequences for acting on the wrong version of it, across
process boundaries, in work that is still ongoing.

The memory file is committed beside this log:
[`production-use/prize-line-memory.rl`](production-use/prize-line-memory.rl),
together with the three session scripts that wrote and read it
(`production-use/session1_seed.py`, `session2_update.py`,
`session3_brief.py`, shared writer `production-use/ofb_write.py`)
and the brief the third session produced
(`production-use/action-brief-2026-12-09.md`). Writes went through
the product's own model layer; reads through its public recall API
(`onefilebrain.recall`).

## What was stored

- **25 facts** (21 current, 4 superseded), **40 nodes,
  76 relationships**: 9 entities (the line + 8 competitions), 3
  episodes, 1 agent, 1 deciding person, 1 artifact.
- Content: the 4-pillar rotation and its EV estimate, the
  per-competition deadlines (QNX 2026-12-16, Codegeist 2026-12-23,
  Cloud9 2027-01-13, Amplify 2027-01-16, Twilio 2027-01-26,
  Vesuvius GP 2027-06-25), targets and prize structures, the line's
  approval rule, the owner's strategy decision, and the operational
  cautions (e.g. Vesuvius's monthly form URL must be re-fetched in
  the submission month). Every fact carries a source note naming
  the line's own document it came from (PRIZE-HUNTING.md,
  PRIZE-HUNTING-UPDATE-2026-12-09, KAGGLE-SCOUT.md, or the recorded
  user decision of 2026-12-09).
- 9 DEPENDS_ON rationale links (e.g. the QNX niche decision depends
  on the all-line niche strategy and on the deadline; the produced
  brief depends on the facts it was built from).

## Sessions (all 2026-12-09, three separate OS processes)

| # | Episode | What happened | Result |
|---|---|---|---|
| 1 | pe1 "Prize-hunting line: survey state capture" | Wrote the line's state as surveyed that morning: rotation, EV estimate, approval rule, per-competition deadlines/targets — including Kaggle as an **active** pillar (pf04) and QNX as a **full-pool candidate incl. the grand prize** (pf06). | 15 facts written |
| 2 | pe2 "Update wash + user decisions" | A new process cold-opened the file and briefed itself from session 1's facts alone (all five spot-checks correct), then applied the same day's real update wash and the owner's decisions as 9 new facts, **4 of them supersessions**: Kaggle active → **ON HOLD** (pf16, user order); QNX full-pool → **NICHE ONLY** (pf18, user decision); Vesuvius First Letters 10 scrolls → **5 scrolls** (pf21, official page corrected the survey); lablab active → **no qualifying round at present** (pf23, wash result). Post-write check: `fact_status(pf04)` and `fact_status(pf06)` both report `superseded`. | 9 facts, 4 supersessions; 0 stale reads |
| 3 | pe3 "Cold handover brief" | A third process that never ran sessions 1–2 opened the file, asserted the current QNX/Kaggle values are the superseding ones, and generated the line's **current action brief** (`action-brief-2026-12-09.md`) from memory reads alone — next deadline, work windows, held lines, Vesuvius terms — then recorded the brief back into the memory (pf25 + Artifact node). | Brief produced from memory alone; stale-fact assertions passed |

## The stale-fact incidents (what the memory prevented)

Two of session 1's facts were replaced within the same day, and
either one, read stale in session 3, would have produced a wrong
real-world action:

1. **QNX (pf06 → pf18).** Session 1 recorded QNX as a candidate
   across the full $50,000 pool including the $10,000 grand prize.
   The owner then decided the opposite: with only four working days
   (2026-12-12→15) after the Relate submission, only the niche
   slots (Best Codelab/Tutorial $3,500; OSS Contribution & Ports
   $4,000/$2,000) are contested. A session planning from the stale
   pf06 would have aimed the 4-day build at a grand-prize
   application — exactly the plan the owner ruled out. Session 3's
   brief is built on pf18, names pf06 as superseded, and its only
   pre-12-12 action is the approved prep (candidate selection).
2. **Kaggle (pf04 → pf16).** Session 1 recorded Kaggle as an active
   pillar with a scouted first target ready to work. The owner then
   ordered it held — no Kaggle work until his explicit signal —
   because all effort goes to the 2026-12-11 submission. A session
   acting on the stale pf04 would have started Santa 2026 work
   against a direct order, during the submission crunch. Session 3
   lists Kaggle under "Held", with the scout kept on file (pf05)
   and unworked.

In both cases the superseded values remain queryable as history
(with the recorded reasons on the SUPERSEDES edges); they are never
returned as current. Stale-fact incidents in these sessions: **0**.

## What the memory changed in the outcome

- Session 2 did not need the survey documents re-read to know the
  line's state: it briefed itself from the file, then recorded the
  day's reversals against the facts they replaced, with reasons.
- Session 3's brief — the document the line actually plans from —
  is correct on the two points where the line's own documents now
  disagree with each other (PRIZE-HUNTING.md still describes Kaggle
  as a pillar and First Letters as 10 scrolls; the memory returns
  the current values and shows the chain).
- The line's recurring sessions (weekly scan, daily deadline
  guard) now have a single file that carries decisions, not just
  documents: the next session inherits pf16/p18/p21/p23 as current
  and pf04/pf06/pf13/pf14 as history.

## Day 2 — session 4 (2026-12-11, a fourth process)

Two days later the line's state reversed again, and the file —
not a document — is where the reversal was recorded.

- **Cold open:** session 4 briefed itself from the file alone and
  correctly read the then-current values (pf17 niche strategy,
  pf18 QNX niche-only) before writing anything.
- **The reversal:** the owner rejected the niche-only scope and
  the design mindset behind it. Session 4 recorded pf27 (the
  100-point design doctrine) superseding pf17, and pf26 (QNX: all
  five categories) superseding pf18 — both with the owner's
  reasons on the SUPERSEDES edges — plus the BearSSL submission
  (pf28), the Ports redo order (pf29), and the Relate re-audit
  order (pf30).
- **The brief:** the session then generated the line's
  2026-12-11 action brief cold from the file
  (`production-use/action-brief-2026-12-11.md`, recorded as pf31).
  Planning from the superseded pf18 would have scoped the QNX
  work to two slots against a direct owner order; the brief
  plans from pf26/pf27. Stale-fact incidents: **0**, again.
- **Store now:** **31 facts** (25 current, 6 superseded),
  **48 nodes, 102 relationships**, 4 episodes across 2 days.

## Day 2, later — session 5 (2026-12-11, a fifth process)

The same night, the line's plan reversed a third time — and the
owner also ordered this log's final form: the Usefulness numbers
on the submission will be refreshed once more, on the morning of
2026-12-12, just before the edit window closes.

- **Cold open:** session 5 read the then-current plan (pf26,
  all five categories) from the file alone before writing.
- **The reversal:** the owner dropped the 4th-place BearSSL
  entry (pf33 supersedes pf28: submission stands, all brush-up
  plans cancelled), re-sequenced the sweep weakest-pools-first
  with the Ports redo rebuilt from scratch but deferred to last
  (pf32 supersedes pf26), and the session recorded PulseGuard's
  on-guest verification (pf34) and the completed Relate fix pass
  with its deadline-eve refresh order (pf35 supersedes pf30).
- **Post-write check:** a fresh view reads qnx.target = pf32
  and qnx.submission = pf33; pf26/pf28/pf30 report
  `superseded`. Stale-fact incidents: **0**, again.
- **Store now:** **35 facts** (26 current, 9 superseded),
  **53 nodes, 120 relationships**, 5 episodes across 2 days.

## Day 3 — session 6 (2026-12-12, night, a sixth process)

The refresh session 5 recorded as ordered for the morning of
2026-12-12 was moved up by the owner to the night before: he
cannot act in the morning, so this run is the last push before
the 11:00 JST edit deadline.

- **Cold open:** session 6 read the then-current focus (pf35,
  the fix pass complete, refresh pending) from the file alone
  before writing.
- **The execution:** pf36 supersedes pf35 — the final
  Usefulness refresh executed tonight, in this run: session 6's
  recording, a cold brief (session 7, below), the document sync
  to the three-day counts, the Devpost final check, an
  independent re-audit, and the full repository push. The same
  session recorded the QNX line's completed-package state
  (pf37: all six packages finished and re-audited; submissions
  pending the owner's browser session).
- **Post-write check:** a fresh view reads
  prize_line.current_focus = pf36; pf35 reports `superseded`.
  Stale-fact incidents: **0**, again.
- **Store now:** **37 facts** (27 current, 10 superseded),
  **56 nodes, 130 relationships**, 6 episodes across 3 days.

## Day 3, later — session 7 (2026-12-12, a seventh process)

- A seventh process that never ran sessions 1–6 opened the
  file, asserted the current focus is pf36 (the executed final
  pass) and not pf35 (the superseded morning plan), and
  generated the line's post-Relate action brief
  (`production-use/action-brief-2026-12-12.md`) from memory
  reads alone — Relate closed, QNX submission next, Codegeist
  after — then recorded the brief back into the memory
  (pf38 + Artifact node).
- **Store now:** **38 facts** (28 current, 10 superseded),
  **59 nodes, 139 relationships**, 7 episodes across 3 days
  (2026-12-09, 2026-12-11, 2026-12-12).

## Honest limits

- The users are the builder organisation's own agents and its
  owner — real production use of a real workflow, **not**
  unaffiliated external adoption; no external users are claimed.
- Sessions 1–3 ran on 2026-12-09 because that is the day the
  line's state genuinely reversed twice; sessions 4 and 5 ran on
  2026-12-11, the day it reversed twice more; sessions 6 and 7
  ran on the night of 2026-12-12 because the owner moved the
  final pass up from the morning. The file is the
  line's live store going forward, and this log records its use
  as it happens.
- Scale evidence for the product lives in the sealed benchmarks;
  this store is deliberately the size of the real state it tracks
  (38 facts), not a synthetic enlargement of it.
