"""Production-use session 6 (separate OS process), 2026-12-12 night.

The final pass, executed the night before the Relate edit deadline
instead of the planned morning slot, on the owner's direct order
(2026-12-12 ~02:57 JST: the owner cannot act in the morning; this
run is the last push). Records:

  pf35 final refresh planned for the morning -> pf36 the refresh
      EXECUTED tonight, in this run, as the last push
  plus the QNX line's completed-package state (pf37).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
DATE = "2026-12-12"
EP = "pe6"

# --- cold open: brief from memory alone, before writing anything ---
mem = Memory(STORE)
print("[session 6] cold-open briefing from the file alone:")
for entity, pred in [("prize_line", "current_focus"), ("qnx", "target")]:
    ans = mem.current_fact(entity, pred)
    print(f"  {entity}.{pred} = [{ans.fields.get('fact_id')}] {str(ans.fields.get('value'))[:70]}")
mem.close()

# --- apply the owner's 2026-12-12 decisions + verified results ---
conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 6, "date": DATE,
                  "title": "Final pass executed at night: the last push",
                  "summary": "Owner ordered the Relate final pass moved up "
                             "from the morning of 2026-12-12 to the night "
                             "before (he cannot act in the morning): this run "
                             "is the last push before the 11:00 JST edit "
                             "deadline. Session 6 recorded the line's state, "
                             "and the same run syncs the documents to the "
                             "three-day counts, re-audits the entry, and "
                             "pushes the repository."},
            "muse", people=["user"])

FACTS = [
    {"id": "pf36", "kind": "state", "predicate": "current_focus", "entity": "prize_line",
     "value": "Relate by Neo4j FINAL Usefulness refresh EXECUTED on the night of 2026-12-12 (owner order ~02:57 JST moved it up from the planned morning slot; this run is the last push before the 11:00 JST edit deadline): session 6 recorded, cold brief generated, README/SUBMISSION/production-use log synced to the three-day counts, Devpost final check, independent re-audit, and the full repository push in the same run. Rivals re-audited 2026-12-11 at Groundwork 95 / ISNAD 95 / WAKE 94; this entry audited at 93",
     "statement": "The refresh the owner ordered for 'right before the deadline' is this run; only its timing changed (night instead of morning), on the owner's explicit order, because the owner cannot act in the morning.",
     "decided_by": "user", "supersedes": "pf35",
     "reason": "Owner, 2026-12-12 ~02:57 JST: the morning is impossible for him; run the final pass now, tonight - this is the last push.",
     "source": "Owner decision 2026-12-12 (AI prize-hunting chat); AUDIT-RIVALS-2026-12-11.md"},
    {"id": "pf37", "kind": "state", "predicate": "status", "entity": "qnx",
     "value": "All six QNX entry packages complete as of 2026-12-11 (code, measurements, demo videos and submission documents mutually consistent); independent re-audit v2 scored BearSSL 75, ZeroMQ 73 (native qnx:// transport with wave-2 pipelining: 13,161 msg/s at 64B, ahead of tcp at 1KiB), PulseGuard 75, CellGuard 71, WatchdogMgr 73, QNX Forge 73. Submission of the five unpublished entries awaits the owner's browser session; target 2026-12-15, deadline 2026-12-16 04:00 JST",
     "statement": "Production on the QNX line is finished; what remains is the submission step itself, which needs the owner's browser.",
     "source": "QNX-AUDIT-2026-12-11-v2.md; qnx-submission-prep/STATUS.md"},
]

DEPS = {"pf36": ["pf32"], "pf37": ["pf32"]}

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)
for fid, deps in DEPS.items():
    link_deps(cur, fid, deps)

print(f"[session 6] wrote {len(FACTS)} facts in episode {EP} (1 supersession)")
print("[session 6] store counts:", counts(cur))
conn.close()

# --- verify in a fresh process view ---
mem = Memory(STORE)
q = mem.current_fact("prize_line", "current_focus")
print("[session 6] post-write check:")
print(f"  prize_line.current_focus now [{q.fields.get('fact_id')}]: {str(q.fields.get('value'))[:60]}...")
print("  pf35 status:", mem.fact_status("pf35").fields.get("status"))
mem.close()
print("[session 6] done")
