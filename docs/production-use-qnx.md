# Production use, second line — OneFileBrain as the working memory of the QNX line

**What this is:** a second, distinct production deployment of
OneFileBrain, stood up on 2026-12-11. The first store
(`production-use/prize-line-memory.rl`, see
`production-use-log.md`) carries the prize-hunting line's state.
This store — [`production-use/qnx-line-memory.rl`](production-use/qnx-line-memory.rl)
— carries the state of a different real work line: the **QNX
Global Hackathon production line** (deadline 2026-12-16 04:00
JST), whose entries, verification results and owner decisions a
series of separate agent sessions must share. It answers the
audit observation that production use was confined to a single
line inside the builder organisation: the product now runs two
lines' live state, in two files, with the same write/read
discipline.

**Honesty label, up front:** the operator is the **same person
and the same builder organisation** as the first store. This is
**not** adoption by unaffiliated external users, and it is not
presented as such. What it demonstrates is breadth of real use —
a second line with its own deadlines, reversals and consequences
for stale state — not external adoption.

Writes went through the product's own model layer (shared writer
`production-use/ofb_write.py`); reads through its public recall
API (`onefilebrain.recall`). Session scripts:
`production-use/qnx_session1_seed.py`, `qnx_session2_update.py`,
`qnx_session3_brief.py`. The brief the third session produced:
`production-use/qnx-action-brief-2026-12-11.md`.

## Store counts (measured, final)

- **12 facts** (11 current, 1 superseded), **25 nodes,
  47 relationships**: 7 entities (the QNX line + 6 entries),
  3 episodes, 1 agent, 1 deciding person, 1 artifact.
- 8 DEPENDS_ON rationale links; 1 SUPERSEDES edge with the
  owner's reason recorded on it.

## Sessions (three separate OS processes)

| # | Episode | Date | What happened | Result |
|---|---|---|---|---|
| 1 | qe1 "QNX line: state capture" | 2026-12-10 | Wrote the line's state as of that day: the deadline and prize structure (qf01), the verified BearSSL port (qf02), and the then-current **niche-first** plan (qf03). | 3 facts written |
| 2 | qe2 "Full sweep ordered; four entries verified" | 2026-12-11 | A new process cold-opened the file and briefed itself from session 1's facts alone (strategy/deadline/BearSSL spot-checks all correct), then recorded the day's reality: the owner's full-sweep order **qf04 superseding qf03**, BearSSL submitted and left standing (qf05), guest-verified results for PulseGuard (qf06), WatchdogMgr (qf07), QNX Forge (qf08) and CellGuard (qf09), the ZeroMQ Ports redo (qf10), and completed submission preparation (qf11). Post-write check: `fact_status(qf03)` reports `superseded`; current strategy reads qf04. | 8 facts, 1 supersession; 0 stale reads |
| 3 | qe3 "Cold handover brief" | 2026-12-11 | A third process that never ran sessions 1–2 opened the file, asserted the current strategy is qf04 (not the superseded qf03), and generated the line's **current action brief** (`qnx-action-brief-2026-12-11.md`) from memory reads alone, then recorded the brief back into the memory (qf12 + Artifact node). | Brief produced from memory alone; stale-fact assertion passed |

A fourth, read-only cold process re-opened the store after
session 3 and confirmed the final state (deadline qf01, ZeroMQ
qf10, next actions qf12; qf03 superseded, qf04 current).

## What was stored (all figures from the projects' own records)

- **Deadline/structure (qf01):** 2026-12-16 04:00 JST; $50,000
  pool; multiple substantially different submissions explicitly
  allowed by the official rules.
- **BearSSL (qf02, qf05):** port verified against the host
  baseline (testcrypto 99 suites / 0 failures, testx509 53 OK,
  mutual-TLS demo; single new file `conf/QNX.mk`, zero upstream
  changes; qnx-ports PR #371). Submitted on Devpost 2026-12-11
  00:43 JST; the owner ordered no further work on it — it stands
  as a live ticket.
- **PulseGuard (qf06):** guest-verified — 72→72.0, 128→128.0,
  42→42.3 BPM with correct alarms; asystole alarm ~1.4 s after
  the last QRS; 100,000-sample soak with zero false alarms,
  98.3% of batches under 250 µs (mean 116 µs). The failed first
  soak and its Pan-Tompkins fix are recorded in the fact's
  statement, not hidden.
- **WatchdogMgr (qf07):** healthy client feeds=30/misses=0;
  hang detected in 4,643 µs; a `kill -9` departure caught via
  the close path.
- **QNX Forge (qf08):** WatchdogMgr PASS, PulseGuard PASS, and
  the intentionally broken control correctly FAIL (exit 1).
- **CellGuard (qf09):** all 7 Forge checks PASS; overvoltage /
  overtemp / pack-mismatch detected at 0-sample latency;
  sensor freeze caught at a 303 ms gap with fail-safe open and
  recovery re-close. The fact states plainly that the
  undervoltage rule is designed but was **not** in the verified
  scenarios.
- **ZeroMQ redo (qf10):** DESIGN complete (native `qnx://`
  transport, ~1,500–2,500 planned new lines); libzmq v4.3.5
  base build 100% clean with zero library source changes;
  guest smoke inproc_lat 717.8 µs / tcp 3,062.2 µs /
  inproc_thr 95,924 msg/s (QEMU overhead included, as the log
  itself notes). Next steps recorded: upstream-test build,
  aarch64le cross-build, then the transport.
- **Submission preparation (qf11):** the four finished entries
  are prep-complete (documents cross-checked against measured
  results; Devpost drafts and video scripts ready); remaining
  steps are GitHub publication, demo videos and Devpost
  submission, targeted for 2026-12-15.

## The stale-fact incident this store already carries

Session 1's niche-first plan (qf03) was the line's real plan on
2026-12-10. Within a day the owner reversed it (qf04: all five
categories). A session planning from the stale qf03 would have
contested only two slots against a direct order. Session 3's
brief is built on qf04 and names qf03 as superseded, with the
owner's reason on the SUPERSEDES edge. Stale-fact incidents in
these sessions: **0**.

## Honest limits

- The operator of both stores is the builder organisation's
  owner and its agents — a second real production line, **not**
  unaffiliated external adoption; no external users are claimed
  for either store.
- The store is deliberately the size of the real state it
  tracks (12 facts), not a synthetic enlargement; scale evidence
  lives in the sealed benchmarks.
- Sessions ran on 2026-12-10 and 2026-12-11 because those are
  the days the QNX line's state was actually created and then
  reversed; the file is the line's live store going forward,
  and this document records its use as it happens.
