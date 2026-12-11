# QNX line -- current action brief (2026-12-11)

Produced by production-use session 3 (QNX store) from the
OneFileBrain memory file alone
(`docs/production-use/qnx-line-memory.rl`); the session had no
other access to the line's state. Fact ids in brackets are the
memory's proof references.

## Deadline

- QNX Global Hackathon submission deadline 2026-12-16 04:00 JST; total pool $50,000 (Grand Prize $10,000; category Best $4,000 x5; Runner-Up $2,000 x5; Honorable Mention $1,000 x3; Best Codelab $3,500; Best use of QNX-specific Technologies $3,500); official rules explicitly allow multiple substantially different submissions [qf01]

## Strategy in force

- ALL FIVE CATEGORIES (owner order 2026-12-11): Ports, Robotics & Medical, Low-level, Automotive, Tooling, each designed to saturate the rubric (100-point design doctrine: never design to merely edge the current leader); build order weakest rival pools first, Ports redo last, so the 2026-12-16 04:00 JST deadline is met [qf04]
- NOT the plan: session 1's niche-first plan (qf03, superseded)
  would have contested only the BearSSL Ports entry and the
  codelab bonus against a direct owner order.

## Entry states

- **BearSSL (Ports):** BearSSL on QNX 8.0 submitted on Devpost 2026-12-11 00:43 JST and stands as-is; owner ordered NO further work on it on 2026-12-11 01:23 (brush-up plans cancelled) - it remains only as a live ticket while effort goes to the new entries [qf05]
  Port verification: BearSSL port to QNX 8.0 verified: guest results match the host baseline exactly (testcrypto 99 suites, 0 failures; testx509 53 OK, 0 failures; mutual-TLS demo passes); the port itself is a single new file conf/QNX.mk with zero upstream changes; GitHub repo public (ryosuke2011/bearssl-qnx) and official qnx-ports PR #371 filed; aarch64 cross-builds but execution is x86_64 only (free SDP ships no aarch64 startup), stated in the README [qf02]
- **PulseGuard (Robotics & Medical):** PulseGuard verified on the QNX 8.0 guest (QEMU x86_64), final build 2026-12-11: normal 72 ground truth detected 72.0 BPM, tachycardia 128 -> 128.0 with TACHYCARDIA alarm, bradycardia 42 -> 42.3 with BRADYCARDIA alarm, asystole alarm ~1.4 s after the last QRS in the arrest scenario; 100,000-sample soak: zero false alarms, 98.3% of batches under 250 us end-to-end, mean 116 us (three processes over QNX message passing: ecg-gen -> vitals-mon -> vitals-log) [qf06]
- **WatchdogMgr (Low-level):** WatchdogMgr (resource manager /dev/wdog) verified on the QNX 8.0 guest 2026-12-11, full pass: healthy client feeds=30 misses=0; hung client detected with 4,643 us latency on a 5 ms tick (exactly 1 miss); a client killed with kill -9 was logged DEPARTED via the OCB close path with no goodbye message; final status table registered=3 feeds=53 misses=1 vanished=3 [qf07]
- **QNX Forge (Tooling):** QNX Forge (build -> boot -> deploy -> test -> report pipeline) verified end-to-end on 2026-12-11: WatchdogMgr PASS (3/3 guest tests), PulseGuard PASS, and the intentionally broken demo-broken correctly reported FAIL with exit 1 - the negative control proves the pipeline can fail a project [qf08]
- **CellGuard (Automotive):** CellGuard BMS Supervisor verified on the QNX 8.0 guest via QNX Forge 2026-12-11 - all 7 checks PASS: overvoltage (cell 4.40 V), overtemp (75 C) and pack mismatch (+1.0 V) each detected with 0-sample latency and contactor opened; sensor freeze detected at a 303 ms gap, fail-safe open, then contactor re-closed after 20 clean samples on recovery; the undervoltage rule is implemented in the design but was NOT part of the verified scenarios and is not claimed as measured [qf09]
- **ZeroMQ redo (Ports):** Ports redo = ZeroMQ with a native QNX transport (owner decision 2026-12-11; sequenced last under qf04): DESIGN.md complete - a qnx:// transport on name_attach/MsgSend with frame-faithful message transfer, peer-death detection via _NTO_CHF_DISCONNECT pulses, priority inheritance, ~1,500-2,500 lines of planned new code; base port done: libzmq v4.3.5 builds 100% clean for QNX x86_64 with zero library source changes; guest smoke (QEMU emulation overhead included): inproc_lat 64B x10,000 avg 717.8 us, tcp local/remote_lat avg 3,062.2 us, inproc_thr 64B x100,000 = 95,924 msg/s; next steps: upstream-test build + guest test subset, aarch64le cross-build, then the qnx:// transport itself [qf10]

## Next actions

- Submission preparation COMPLETE for the four finished entries (PulseGuard, WatchdogMgr, QNX Forge, CellGuard) as of 2026-12-11: README/RESULTS/DESIGN/build path/guest-test.sh all present and cross-checked with no contradiction between README claims and measured RESULTS; Devpost text drafts and 60-90 s synthetic-voice video scripts are ready in qnx-submission-prep/; remaining common work: create the public GitHub repositories, produce the demo videos, submit on Devpost - target: submitted by 2026-12-15, ahead of the 2026-12-16 04:00 JST deadline [qf11]
- ZeroMQ: upstream-test build + guest test subset, aarch64le
  cross-build, then implement the qnx:// native transport.
