"""Production-use session 4 (separate OS process), 2026-12-11.

Day 2 of production use. Cold-opens the store written by sessions
1-3, briefs itself from the memory file alone, then records the
owner's real 2026-12-11 reversals in the prize-hunting line:

  pf18 QNX 'niche only'        -> pf26 ALL FIVE CATEGORIES (owner order)
  pf17 'niche strategy'        -> pf27 100-point design doctrine (owner order)
  plus: BearSSL submitted (pf28), Ports redo ordered (pf29),
  Relate 100-point re-audit ordered (pf30), and a fresh action
  brief generated cold from the file (pf31).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_artifact, add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
BRIEF = os.path.join(HERE, "action-brief-2026-12-11.md")
DATE = "2026-12-11"
EP = "pe4"

# --- cold open: brief from memory alone, before writing anything ---
mem = Memory(STORE)
print("[session 4] cold-open briefing from the file alone:")
for entity, pred in [("prize_line", "strategy"), ("qnx", "target"),
                     ("kaggle", "status"), ("lablab", "status")]:
    ans = mem.current_fact(entity, pred)
    print(f"  {entity}.{pred} = [{ans.fields.get('fact_id')}] {ans.fields.get('value')}")
mem.close()

# --- apply the owner's 2026-12-11 decisions ---
conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 4, "date": DATE,
                  "title": "Prize-hunting line: owner reversals - full sweep + 100-point doctrine",
                  "summary": "Owner rejected the niche-only QNX scope and the "
                             "edge-the-leader mindset: enter all five QNX "
                             "categories, redo Ports with a heavier subject, "
                             "design every entry to saturate the rubric (100 "
                             "points), and re-audit the Relate entry the same way."},
            "muse", people=["user"])

FACTS = [
    {"id": "pf27", "kind": "decision", "predicate": "strategy", "entity": "prize_line",
     "value": "100-point design doctrine (owner order 2026-12-11): never design an entry to merely edge the current leader; saturate every judging criterion with evidence so the outcome does not depend on who else enters",
     "statement": "Genre and rival analysis decides where to play; the build target is always the maximum score. A design that aims at 'king + a few points' is rejected, because a stronger late entry overturns it.",
     "decided_by": "user", "supersedes": "pf17",
     "reason": "Owner, 2026-12-11: 'You lose because you aim just barely above. At 100 points you win no matter what comes.' The niche-harvest strategy (pf17) is replaced as the line's design doctrine.",
     "source": "Owner decision 2026-12-11 (AI prize-hunting chat)"},
    {"id": "pf26", "kind": "decision", "predicate": "target", "entity": "qnx",
     "value": "ALL FIVE CATEGORIES (owner order 2026-12-11): Ports (BearSSL submitted + ZeroMQ redo), Robotics & Medical (PulseGuard), Low-level (resmgr driver), Automotive (BMS supervisor), Tooling (verification pipeline); official rules allow multiple substantially different submissions and every category Best pays $4,000",
     "statement": "The QNX entry is a full sweep of all five categories, each built to the 100-point design doctrine, produced back-to-back before the 2026-12-16 04:00 JST deadline.",
     "decided_by": "user", "supersedes": "pf18",
     "reason": "Competitive analysis 2026-12-11: Ports is the strongest pool (king 89) and BearSSL stands 4th at 75 - and 4th place pays $0. Owner ordered the full sweep instead of the two niche slots.",
     "source": "Owner decision 2026-12-11; QNX official rules (multiple submissions); qnx-competitive-analysis-2026-12-11.md"},
    {"id": "pf28", "kind": "state", "predicate": "submission", "entity": "qnx",
     "value": "BearSSL on QNX 8.0 submitted on Devpost 2026-12-11 00:43 JST (public); editable until the 2026-12-16 04:00 JST deadline; official qnx-ports PR #371 open",
     "statement": "The first QNX submission is in. It stays as a live ticket while the sweep is built; its score is raised by an added QNX-native IPC/TLS service, an interactive codelab, and gallery work.",
     "source": "Devpost submission record 2026-12-11"},
    {"id": "pf29", "kind": "decision", "predicate": "ports_redo", "entity": "qnx",
     "value": "Ports redo ordered (owner, 2026-12-11): a second, substantially different Ports entry - ZeroMQ port plus a native QNX message-passing transport layer",
     "statement": "BearSSL's port delta is one file and its upstream is small; the redo picks an industry-standard subject (ZeroMQ) and adds original QNX-specific code (a MsgSend transport) inside it - the winning shape of the pool's leaders, on a heavier subject.",
     "decided_by": "user",
     "source": "Owner decision 2026-12-11"},
    {"id": "pf30", "kind": "state", "predicate": "current_focus", "entity": "prize_line",
     "value": "Relate by Neo4j entry (OneFileBrain) under owner-ordered 100-point re-audit and fix pass (2026-12-11); submission editable until 2026-12-12 11:00 JST; judging 2026-12-12 to 16; winners announced 2026-12-17",
     "statement": "The owner ordered the same 100-point standard applied to the already-submitted Relate entry: audit every criterion, fix every fixable gap before the edit window closes. 'Impossible is a liar's word' is recorded as a standing rule.",
     "decided_by": "user",
     "source": "Owner decision 2026-12-11"},
]

DEPS = {"pf26": ["pf27"], "pf29": ["pf26"]}

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)
for fid, deps in DEPS.items():
    link_deps(cur, fid, deps)

print(f"[session 4] wrote {len(FACTS)} facts in episode {EP} (2 supersessions)")
print("[session 4] store counts:", counts(cur))
conn.close()

# --- generate today's action brief cold, from the file alone ---
mem = Memory(STORE)
q = mem.current_fact("qnx", "target")
s = mem.current_fact("prize_line", "strategy")
k = mem.current_fact("kaggle", "status")
sub = mem.current_fact("qnx", "submission")
lines = [
    "# Prize-hunting line - action brief, 2026-12-11",
    "",
    "Generated cold by a fresh process from `prize-line-memory.rl` alone",
    "(production-use session 4). Values below are the memory's current",
    "facts; superseded values are not used.",
    "",
    f"- Doctrine [{s.fields.get('fact_id')}]: {s.fields.get('value')}",
    f"- QNX target [{q.fields.get('fact_id')}]: {q.fields.get('value')}",
    f"- QNX submission [{sub.fields.get('fact_id')}]: {sub.fields.get('value')}",
    f"- Kaggle [{k.fields.get('fact_id')}]: {k.fields.get('value')}",
    "",
    "## Actions",
    "",
    "1. Build the QNX sweep back-to-back (PulseGuard, ZeroMQ redo,",
    "   driver, BMS, tooling); no day-by-day waiting.",
    "2. Finish the Relate 100-point fix pass before 2026-12-12 11:00 JST.",
    "3. Keep BearSSL's brush-up (IPC/TLS service, interactive codelab)",
    "   moving in parallel; push pending commits when GitHub auth clears.",
    "",
]
with open(BRIEF, "w") as fh:
    fh.write("\n".join(lines))
print(f"[session 4] brief written: {BRIEF}")
mem.close()

# --- record the brief in the memory ---
conn, cur = open_store(STORE)
add_fact(cur, {"id": "pf31", "kind": "state", "predicate": "action_brief",
               "entity": "prize_line", "date": DATE, "episode": EP,
               "value": "action-brief-2026-12-11.md generated cold from this file alone (session 4); plans from pf26/pf27, not the superseded pf17/pf18",
               "statement": "The line's 2026-12-11 action brief was produced by a cold process reading only this memory file; the stale niche-only values were correctly not used.",
               "decided_by": None, "supersedes": None, "reason": None,
               "source": "docs/production-use/action-brief-2026-12-11.md"})
add_artifact(cur, {"id": "ab-2026-12-11", "name": "action-brief-2026-12-11.md",
                   "kind": "action brief"}, EP, fact_id="pf31")
link_deps(cur, "pf31", ["pf26", "pf27"])
print("[session 4] final counts:", counts(cur))
conn.close()

# --- verify in a fresh connection ---
mem = Memory(STORE)
q = mem.current_fact("qnx", "target")
s = mem.current_fact("prize_line", "strategy")
print("[session 4] post-write check:")
print(f"  qnx.target now [{q.fields.get('fact_id')}]: {q.fields.get('value')[:60]}...")
print(f"  prize_line.strategy now [{s.fields.get('fact_id')}]: {s.fields.get('value')[:60]}...")
print("  pf18 status:", mem.fact_status("pf18").fields)
print("  pf17 status:", mem.fact_status("pf17").fields)
mem.close()
print("[session 4] done")
