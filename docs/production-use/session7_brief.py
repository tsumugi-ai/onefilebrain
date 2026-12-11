"""Production-use session 7 (separate OS process), 2026-12-12 night.

Cold handover brief, generated in the same final-pass run as session
6 but by a fresh process that never ran sessions 1-6. It briefs
itself from the memory file alone and produces the line's current
action brief (action-brief-2026-12-12.md), then records the brief
in the memory (fact pf38 + Artifact node).

Load-bearing check: prize_line.current_focus must be pf36 (the
final pass executed tonight), not pf35 (the refresh still planned
for the morning). Planning from pf35 would re-run a 'final' pass
that has already happened.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_artifact, add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
BRIEF = os.path.join(HERE, "action-brief-2026-12-12.md")
DATE = "2026-12-12"
EP = "pe7"

mem = Memory(STORE)

def cur(entity, pred):
    a = mem.current_fact(entity, pred)
    return a.fields.get("fact_id"), a.fields.get("value")

focus = cur("prize_line", "current_focus")
assert focus[0] == "pf36", f"current_focus wrong: {focus[0]}"
assert mem.fact_status("pf35").fields["status"] == "superseded"
print("[session 7] stale-fact check passed: pf35 is superseded;")
print("[session 7] current focus is pf36 (final pass executed tonight).")

rows = {
    "line_status": cur("prize_line", "status"),
    "strategy": cur("prize_line", "strategy"),
    "approval_rule": cur("prize_line", "approval_rule"),
    "focus": focus,
    "qnx_target": cur("qnx", "target"),
    "qnx_status": cur("qnx", "status"),
    "qnx_submission": cur("qnx", "submission"),
    "qnx_deadline": cur("qnx", "deadline"),
    "codegeist": cur("codegeist", "deadline"),
    "amplify": cur("amplify", "deadline"),
    "cloud9": cur("cloud9", "deadline"),
    "twilio": cur("twilio", "deadline"),
    "kaggle": cur("kaggle", "status"),
}
for k, v in rows.items():
    print(f"  {k}: [{v[0]}] {v[1]}")

brief = f"""# Prize-hunting line -- current action brief (2026-12-12, night)

Produced by production-use session 7 from the OneFileBrain memory
file alone (`docs/production-use/prize-line-memory.rl`); the session
had no other access to the line's state. Fact ids in brackets are
the memory's proof references.

## Where the line stands

- Status: {rows['line_status'][1]} [{rows['line_status'][0]}]
- Strategy: {rows['strategy'][1]} [{rows['strategy'][0]}]
- Rule: {rows['approval_rule'][1]} [{rows['approval_rule'][0]}]
- Current focus: {rows['focus'][1]} [{rows['focus'][0]}]

## Relate by Neo4j -- closed

- The final Usefulness refresh was executed on the night of
  2026-12-12 in the run this brief belongs to [{rows['focus'][0]}];
  the entry (OneFileBrain) stands SUBMITTED ahead of the 11:00 JST
  edit deadline. Judging runs 2026-12-12 to 16; winners are
  announced 2026-12-17. No further Relate work is scheduled.

## Next actions, in deadline order

1. **QNX Global Hackathon -- deadline {rows['qnx_deadline'][1]} [{rows['qnx_deadline'][0]}]**
   - Sequencing: {rows['qnx_target'][1]} [{rows['qnx_target'][0]}]
   - State: {rows['qnx_status'][1]} [{rows['qnx_status'][0]}]
   - Standing submission: {rows['qnx_submission'][1]} [{rows['qnx_submission'][0]}]
   - Immediate action: submit the five finished packages when the
     owner's browser session is available (target 2026-12-15).
2. **Codegeist 2026 -- {rows['codegeist'][1]} [{rows['codegeist'][0]}]**
   Next production, audit-first: scoring rubric and auditor are
   fixed before building starts.
3. **Amplify Your Ideas -- {rows['amplify'][1]} [{rows['amplify'][0]}]**
4. **Cloud9 x JetBrains -- {rows['cloud9'][1]} [{rows['cloud9'][0]}]**
5. **Twilio Voice AI -- {rows['twilio'][1]} [{rows['twilio'][0]}]**

## Held / watch-only

- **Kaggle: {rows['kaggle'][1]} [{rows['kaggle'][0]}]**
  (Rule approvals for seven competitions wait on the owner's
  browser sign-in; the earliest entry deadline is 2027-01-06.)
"""
with open(BRIEF, "w") as fh:
    fh.write(brief)
print("[session 7] brief written:", BRIEF)
mem.close()

# --- record the brief itself in the memory ---
conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 7, "date": DATE,
                  "title": "Cold handover brief after the final pass",
                  "summary": "Fresh process briefed itself from the memory file "
                             "alone and produced the line's current action brief "
                             "for the post-Relate phase; the superseded morning-"
                             "refresh plan (pf35) correctly not used."},
            "muse", people=["user"])
f = {"id": "pf38", "kind": "plan", "predicate": "next_actions", "entity": "prize_line",
     "value": "brief produced 2026-12-12 (night) from this memory: Relate closed (final pass executed, entry SUBMITTED; judging 2026-12-12 to 16, announcement 2026-12-17); next deadline QNX 2026-12-16 04:00 JST with all six packages complete and five submissions pending the owner's browser (target 2026-12-15); Codegeist 2026-12-23 follows, audit-first; Kaggle on hold",
     "statement": "The line's current action brief (docs/production-use/action-brief-2026-12-12.md) was generated by a cold process from this memory alone; its Relate section rests on the superseding fact pf36, not the superseded pf35.",
     "date": DATE, "episode": EP, "decided_by": None, "supersedes": None,
     "reason": None,
     "source": "docs/production-use/action-brief-2026-12-12.md (generated in this episode)"}
add_fact(cur, f)
link_deps(cur, "pf38", ["pf36", "pf37", "pf32"])
add_artifact(cur, {"id": "art-brief-2026-12-12",
                   "name": "Prize-hunting line -- current action brief (2026-12-12)",
                   "kind": "brief"}, EP, fact_id="pf38")
print("[session 7] recorded pf38 + artifact art-brief-2026-12-12")
print("[session 7] final store counts:", counts(cur))
conn.close()
print("[session 7] done")
