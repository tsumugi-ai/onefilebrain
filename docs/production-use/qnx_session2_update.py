"""Production-use store 2, session 2 (separate OS process), 2026-12-11.

Cold-opens qnx-line-memory.rl, briefs itself from the file alone,
then records what actually happened on 2026-12-11: the owner's
full-sweep order (superseding the niche-first plan qf03), the
BearSSL submission standing as-is, the four new entries' guest
verification results, the ZeroMQ Ports redo, and the submission
preparation state. All figures are taken from each project's own
RESULTS.md / PROGRESS.md / STATUS.md; nothing is estimated.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "qnx-line-memory.rl")
DATE = "2026-12-11"
EP = "qe2"

# --- cold open: brief from memory alone, before writing anything ---
mem = Memory(STORE)
print("[qnx session 2] cold-open briefing from the file alone:")
for entity, pred in [("qnx_line", "strategy"), ("qnx_line", "deadline"),
                     ("bearssl", "status")]:
    ans = mem.current_fact(entity, pred)
    print(f"  {entity}.{pred} = [{ans.fields.get('fact_id')}] {str(ans.fields.get('value'))[:70]}")
mem.close()

conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 2, "date": DATE,
                  "title": "Full sweep ordered; four entries verified on the guest; ZeroMQ redo started",
                  "summary": "Owner replaced the niche-first plan with a full "
                             "five-category sweep under the 100-point design "
                             "doctrine. BearSSL submitted and left standing. "
                             "PulseGuard, WatchdogMgr, QNX Forge and CellGuard "
                             "were built and verified on the QNX 8.0 guest; "
                             "the Ports redo (ZeroMQ + native qnx:// "
                             "transport) was designed and its base port "
                             "guest-verified. Submission prep for the four "
                             "completed entries finished the same day."},
            "muse", people=["user"])

FACTS = [
    {"id": "qf04", "kind": "decision", "predicate": "strategy", "entity": "qnx_line",
     "value": "ALL FIVE CATEGORIES (owner order 2026-12-11): Ports, Robotics & Medical, Low-level, Automotive, Tooling, each designed to saturate the rubric (100-point design doctrine: never design to merely edge the current leader); build order weakest rival pools first, Ports redo last, so the 2026-12-16 04:00 JST deadline is met",
     "statement": "The full sweep replaces the niche-first plan. Genre/rival analysis picks where to play; the build target is always the maximum score.",
     "decided_by": "user", "supersedes": "qf03",
     "reason": "Owner, 2026-12-11: enter everything enterable; design every entry for a full-score win, not for edging the leader. Competitive analysis put the Ports king at 89 and BearSSL 4th in its pool - 4th place pays $0.",
     "source": "Owner decisions 2026-12-11 (AI prize-hunting chat); qnx-competitive-analysis-2026-12-11.md ch.4"},
    {"id": "qf05", "kind": "state", "predicate": "submission", "entity": "bearssl",
     "value": "BearSSL on QNX 8.0 submitted on Devpost 2026-12-11 00:43 JST and stands as-is; owner ordered NO further work on it on 2026-12-11 01:23 (brush-up plans cancelled) - it remains only as a live ticket while effort goes to the new entries",
     "statement": "Submission state is final unless the owner orders otherwise; the entry is deliberately left untouched.",
     "decided_by": "user",
     "source": "Prize-line store pf33 (session 5, 2026-12-11); owner decision 2026-12-11 01:23"},
    {"id": "qf06", "kind": "state", "predicate": "status", "entity": "pulseguard",
     "value": "PulseGuard verified on the QNX 8.0 guest (QEMU x86_64), final build 2026-12-11: normal 72 ground truth detected 72.0 BPM, tachycardia 128 -> 128.0 with TACHYCARDIA alarm, bradycardia 42 -> 42.3 with BRADYCARDIA alarm, asystole alarm ~1.4 s after the last QRS in the arrest scenario; 100,000-sample soak: zero false alarms, 98.3% of batches under 250 us end-to-end, mean 116 us (three processes over QNX message passing: ecg-gen -> vitals-mon -> vitals-log)",
     "statement": "An earlier soak run failed (detector threshold poisoned by a non-decaying noise peak, 9 false asystole alarms); the fix follows Pan-Tompkins practice (decaying noise peak + 2 s learning phase) and the re-run is the table above.",
     "source": "qnx-pulseguard/RESULTS.md (guest runs 2026-12-11)"},
    {"id": "qf07", "kind": "state", "predicate": "status", "entity": "watchdog",
     "value": "WatchdogMgr (resource manager /dev/wdog) verified on the QNX 8.0 guest 2026-12-11, full pass: healthy client feeds=30 misses=0; hung client detected with 4,643 us latency on a 5 ms tick (exactly 1 miss); a client killed with kill -9 was logged DEPARTED via the OCB close path with no goodbye message; final status table registered=3 feeds=53 misses=1 vanished=3",
     "statement": "Every registered client's departure is accounted for, clean exit and SIGKILL alike - the close-path property is the demonstrated point.",
     "source": "qnx-watchdog/RESULTS.md (guest run 2026-12-11)"},
    {"id": "qf08", "kind": "state", "predicate": "status", "entity": "forge",
     "value": "QNX Forge (build -> boot -> deploy -> test -> report pipeline) verified end-to-end on 2026-12-11: WatchdogMgr PASS (3/3 guest tests), PulseGuard PASS, and the intentionally broken demo-broken correctly reported FAIL with exit 1 - the negative control proves the pipeline can fail a project",
     "statement": "Reports (report.json + REPORT.md with stage timings and SHA-256 of every built artifact) are committed under each project's forge-report/ directory.",
     "source": "qnx-forge/RESULTS.md (runs 2026-12-11)"},
    {"id": "qf09", "kind": "state", "predicate": "status", "entity": "cellguard",
     "value": "CellGuard BMS Supervisor verified on the QNX 8.0 guest via QNX Forge 2026-12-11 - all 7 checks PASS: overvoltage (cell 4.40 V), overtemp (75 C) and pack mismatch (+1.0 V) each detected with 0-sample latency and contactor opened; sensor freeze detected at a 303 ms gap, fail-safe open, then contactor re-closed after 20 clean samples on recovery; the undervoltage rule is implemented in the design but was NOT part of the verified scenarios and is not claimed as measured",
     "statement": "4-cell pack monitored at 20 Hz with 5 rule checks and contactor control. First Forge run exposed a harness flaw (a finished generator looks like a dead sensor); fixed at protocol level with an explicit END message - the fail-safe itself was never wrong.",
     "source": "qnx-bms/RESULTS.md (guest run via Forge, 2026-12-11)"},
    {"id": "qf10", "kind": "state", "predicate": "status", "entity": "zeromq",
     "value": "Ports redo = ZeroMQ with a native QNX transport (owner decision 2026-12-11; sequenced last under qf04): DESIGN.md complete - a qnx:// transport on name_attach/MsgSend with frame-faithful message transfer, peer-death detection via _NTO_CHF_DISCONNECT pulses, priority inheritance, ~1,500-2,500 lines of planned new code; base port done: libzmq v4.3.5 builds 100% clean for QNX x86_64 with zero library source changes; guest smoke (QEMU emulation overhead included): inproc_lat 64B x10,000 avg 717.8 us, tcp local/remote_lat avg 3,062.2 us, inproc_thr 64B x100,000 = 95,924 msg/s; next steps: upstream-test build + guest test subset, aarch64le cross-build, then the qnx:// transport itself",
     "statement": "The redo answers the BearSSL post-mortem directly: infrastructure-grade subject, substantial original QNX-specific code, guest-run evidence - instead of a one-file port configuration.",
     "decided_by": "user",
     "source": "qnx-zeromq/DESIGN.md; qnx-zeromq/PROGRESS.md; qnx-zeromq/logs/guest-smoke-2026-12-11.log"},
    {"id": "qf11", "kind": "state", "predicate": "submission_prep", "entity": "qnx_line",
     "value": "Submission preparation COMPLETE for the four finished entries (PulseGuard, WatchdogMgr, QNX Forge, CellGuard) as of 2026-12-11: README/RESULTS/DESIGN/build path/guest-test.sh all present and cross-checked with no contradiction between README claims and measured RESULTS; Devpost text drafts and 60-90 s synthetic-voice video scripts are ready in qnx-submission-prep/; remaining common work: create the public GitHub repositories, produce the demo videos, submit on Devpost - target: submitted by 2026-12-15, ahead of the 2026-12-16 04:00 JST deadline",
     "statement": "Being unsubmitted is the line's largest single risk; preparation is done so the remaining steps are mechanical.",
     "source": "qnx-submission-prep/STATUS.md (2026-12-11)"},
]

DEPS = {"qf04": ["qf01"], "qf05": ["qf02"], "qf10": ["qf04"],
        "qf11": ["qf06", "qf07", "qf08", "qf09"]}

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)
for fid, deps in DEPS.items():
    link_deps(cur, fid, deps)

print(f"[qnx session 2] wrote {len(FACTS)} facts in episode {EP} (1 supersession)")
print("[qnx session 2] store counts:", counts(cur))
conn.close()

# --- verify in a fresh process view ---
mem = Memory(STORE)
s = mem.current_fact("qnx_line", "strategy")
print("[qnx session 2] post-write check:")
print(f"  qnx_line.strategy now [{s.fields.get('fact_id')}]: {str(s.fields.get('value'))[:60]}...")
print("  qf03 status:", mem.fact_status("qf03").fields.get("status"))
mem.close()
print("[qnx session 2] done")
