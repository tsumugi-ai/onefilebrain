"""Production-use session 5 (separate OS process), 2026-12-11 night.

Same-day continuation of session 4. Records the owner's 01:23 JST
reprioritization and the night's verified results:

  pf26 full sweep, unordered      -> pf32 weakest pools first,
                                       BearSSL dropped, Ports redo last
  pf28 BearSSL 'raise its score'  -> pf33 submission stands as-is;
                                       all brush-up plans cancelled
  pf30 Relate fix pass in flight  -> pf35 fix pass complete at 94;
                                       final Usefulness refresh ordered
                                       for the edit-window deadline
  plus: PulseGuard verified on the QNX guest (pf34).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
DATE = "2026-12-11"
EP = "pe5"

# --- cold open: brief from memory alone, before writing anything ---
mem = Memory(STORE)
print("[session 5] cold-open briefing from the file alone:")
for entity, pred in [("qnx", "target"), ("prize_line", "strategy"),
                     ("qnx", "submission")]:
    ans = mem.current_fact(entity, pred)
    print(f"  {entity}.{pred} = [{ans.fields.get('fact_id')}] {str(ans.fields.get('value'))[:70]}")
mem.close()

# --- apply the owner's 2026-12-11 01:23 decisions + verified results ---
conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 5, "date": DATE,
                  "title": "Owner reprioritizes: BearSSL dropped, weakest pools first",
                  "summary": "Owner ordered the 4th-place BearSSL entry dropped "
                             "(no further work), the Ports redo rebuilt from "
                             "scratch to a 100-point design but deferred, and "
                             "production to start from the weakest rival pools "
                             "so the 2026-12-16 deadline is met. PulseGuard "
                             "passed its on-guest verification the same night."},
            "muse", people=["user"])

FACTS = [
    {"id": "pf32", "kind": "decision", "predicate": "target", "entity": "qnx",
     "value": "Weakest pools first (owner order 2026-12-11 01:23): build order is Robotics & Medical (king ~75), Low-level (~78), Tooling (~80), Automotive (~84); the Ports redo (ZeroMQ + native QNX transport, 100-point design) is rebuilt from scratch but deferred to last so the 2026-12-16 04:00 JST deadline is met; BearSSL is dropped as a contender",
     "statement": "The full sweep stands, but sequenced by rival strength: the weakest pools are built first because the deadline is fixed, and the strongest pool (Ports) is re-entered last with a from-scratch entry.",
     "decided_by": "user", "supersedes": "pf26",
     "reason": "Owner, 2026-12-11 01:23: 'Rebuild Ports from scratch - drop the 4th-place one. Build it to 100 points, but set it aside for now and build from where the rivals are weak, because we have to make the deadline.'",
     "source": "Owner decision 2026-12-11 01:23 (AI prize-hunting chat)"},
    {"id": "pf33", "kind": "state", "predicate": "submission", "entity": "qnx",
     "value": "BearSSL on QNX 8.0 submission stands as-is (Devpost, public, submitted 2026-12-11 00:43 JST); owner ordered NO further work on it 2026-12-11 01:23 - the IPC/TLS service, interactive codelab and gallery plans are cancelled; the entry remains only as a live ticket",
     "statement": "BearSSL placed 4th of the identified Ports pool at 76 points after the brush-up re-score; 4th place pays $0, so the owner cut all further investment. The submission itself is left standing.",
     "decided_by": "user", "supersedes": "pf28",
     "reason": "Re-score 2026-12-11: BearSSL 76 (Ports #4). Owner: 'drop the 4th-place one.'",
     "source": "Owner decision 2026-12-11 01:23; qnx-competitive-analysis-2026-12-11.md"},
    {"id": "pf34", "kind": "state", "predicate": "status", "entity": "pulseguard",
     "value": "PulseGuard (Robotics & Medical entry) verified on the QNX 8.0 guest 2026-12-11: normal scenario detected 72.0 BPM vs 72 ground truth, tachycardia scenario 128.0 vs 128 with the tachycardia alarm raised, asystole alarm raised ~1.4 s after the last QRS in the arrest scenario; end-to-end IPC latency mean 226-342 us per 100 ms batch across 12,500 samples",
     "statement": "The three-process monitor (generator -> QRS detector -> logger, QNX message passing) reproduces ground truth exactly in steady state and raises the correct alarms; burst-mode histogram and bradycardia runs are the remaining build-out.",
     "source": "qnx-pulseguard/RESULTS.md (guest run 2026-12-11)"},
    {"id": "pf35", "kind": "state", "predicate": "current_focus", "entity": "prize_line",
     "value": "Relate by Neo4j fix pass complete 2026-12-11: re-score 94/100 (leaders ~95); Devpost text updated (results scoreboard + production-use numbers) and both repositories pushed and verified; the FINAL Usefulness update is scheduled for the morning of 2026-12-12, just before the 11:00 JST edit deadline, so the published numbers cover three days of production use",
     "statement": "The owner ordered the Usefulness evidence refreshed at the last possible moment before the edit window closes, with the freshest production-use counts, rather than frozen a day early.",
     "decided_by": "user", "supersedes": "pf30",
     "reason": "Owner, 2026-12-11 01:24: update Usefulness right before the deadline. Judging runs 2026-12-12 to 16; winners announced 2026-12-17.",
     "source": "Owner decision 2026-12-11 01:24 (AI prize-hunting chat)"},
]

DEPS = {"pf32": ["pf27"], "pf33": ["pf32"], "pf35": ["pf32"]}

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)
for fid, deps in DEPS.items():
    link_deps(cur, fid, deps)

print(f"[session 5] wrote {len(FACTS)} facts in episode {EP} (3 supersessions)")
print("[session 5] store counts:", counts(cur))
conn.close()

# --- verify in a fresh process view ---
mem = Memory(STORE)
q = mem.current_fact("qnx", "target")
sub = mem.current_fact("qnx", "submission")
print("[session 5] post-write check:")
print(f"  qnx.target now [{q.fields.get('fact_id')}]: {str(q.fields.get('value'))[:60]}...")
print(f"  qnx.submission now [{sub.fields.get('fact_id')}]: {str(sub.fields.get('value'))[:60]}...")
print("  pf26 status:", mem.fact_status("pf26").fields.get("status"))
print("  pf28 status:", mem.fact_status("pf28").fields.get("status"))
print("  pf30 status:", mem.fact_status("pf30").fields.get("status"))
mem.close()
print("[session 5] done")
