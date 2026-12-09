"""Production-use session 3 (separate OS process).

Cold handover: this process never ran sessions 1-2. It briefs itself
from the memory file alone (onefilebrain.recall) and produces the
prize-hunting line's current action brief as a real artifact
(action-brief-2026-12-09.md), then records the brief in the memory
(fact pf25 + Artifact node).

The load-bearing checks: the current QNX target must be the
niche-only decision (pf18), not session 1's full-pool candidate
(pf06); the current Kaggle status must be the hold (pf16), not the
active pillar (pf04). Planning from either stale value would have
produced a wrong action -- a grand-prize app build in a 4-day
window, or Kaggle work against a direct user order during the
Relate submission crunch.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_artifact, add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
BRIEF = os.path.join(HERE, "action-brief-2026-12-09.md")
DATE = "2026-12-09"
EP = "pe3"

mem = Memory(STORE)

def cur(entity, pred):
    a = mem.current_fact(entity, pred)
    return a.fields.get("fact_id"), a.fields.get("value")

qnx_t = cur("qnx", "target")
kag_t = cur("kaggle", "status")
assert qnx_t[0] == "pf18" and "NICHE ONLY" in qnx_t[1], f"QNX target wrong: {qnx_t}"
assert kag_t[0] == "pf16" and "ON HOLD" in kag_t[1], f"Kaggle status wrong: {kag_t}"
assert mem.fact_status("pf06").fields["status"] == "superseded"
assert mem.fact_status("pf04").fields["status"] == "superseded"
print("[session 3] stale-fact checks passed: pf06 and pf04 are superseded;")
print("[session 3] current values are pf18 (QNX niche-only) and pf16 (Kaggle hold).")

qnx_sup = mem.supersession("qnx", "target")
kag_sup = mem.supersession("kaggle", "status")
ves_sup = mem.supersession("vesuvius", "first_letters")
print("[session 3] qnx.target supersedes:", qnx_sup.fields.get("superseded_id"),
      "| reason:", qnx_sup.fields.get("reason"))
print("[session 3] kaggle.status supersedes:", kag_sup.fields.get("superseded_id"),
      "| reason:", kag_sup.fields.get("reason"))

rows = {
    "line_status": cur("prize_line", "status"),
    "strategy": cur("prize_line", "strategy"),
    "approval_rule": cur("prize_line", "approval_rule"),
    "qnx_target": qnx_t,
    "qnx_deadline": cur("qnx", "deadline"),
    "qnx_window": cur("qnx", "work_window"),
    "qnx_prep": cur("qnx", "prep"),
    "codegeist": cur("codegeist", "deadline"),
    "amplify": cur("amplify", "deadline"),
    "cloud9": cur("cloud9", "deadline"),
    "twilio": cur("twilio", "deadline"),
    "kaggle": kag_t,
    "kaggle_target": cur("kaggle", "first_target"),
    "vesuvius_prog": cur("vesuvius", "progress_awards"),
    "vesuvius_gp": cur("vesuvius", "grand_prize"),
    "vesuvius_fl": cur("vesuvius", "first_letters"),
    "vesuvius_new": cur("vesuvius", "new_prize"),
    "vesuvius_dl": cur("vesuvius", "progress_deadline"),
    "lablab": cur("lablab", "status"),
}
for k, v in rows.items():
    print(f"  {k}: [{v[0]}] {v[1]}")

brief = f"""# Prize-hunting line -- current action brief (2026-12-09)

Produced by production-use session 3 from the OneFileBrain memory
file alone (`docs/production-use/prize-line-memory.rl`); the session
had no other access to the line's state. Fact ids in brackets are
the memory's proof references.

## Where the line stands

- Status: {rows['line_status'][1]} [{rows['line_status'][0]}]
- Strategy: {rows['strategy'][1]} [{rows['strategy'][0]}]
- Rule: {rows['approval_rule'][1]} [{rows['approval_rule'][0]}]

## Next actions, in deadline order

1. **QNX Global Hackathon -- deadline {rows['qnx_deadline'][1]} [{rows['qnx_deadline'][0]}]**
   - Target: {rows['qnx_target'][1]} [{rows['qnx_target'][0]}]
   - Window: {rows['qnx_window'][1]} [{rows['qnx_window'][0]}]
   - Immediate action (the only QNX work allowed before 2026-12-12):
     {rows['qnx_prep'][1]} [{rows['qnx_prep'][0]}]
   - NOT the plan: session 1's full-pool candidate (pf06, superseded)
     would have aimed a 4-day build at the grand prize -- the user
     ruled that out on 2026-12-09.
2. **Codegeist 2026 -- {rows['codegeist'][1]} [{rows['codegeist'][0]}]**
   The main track/bonus harvest target after QNX.
3. **Amplify Your Ideas -- {rows['amplify'][1]} [{rows['amplify'][0]}]**
4. **Cloud9 x JetBrains -- {rows['cloud9'][1]} [{rows['cloud9'][0]}]**
5. **Twilio Voice AI -- {rows['twilio'][1]} [{rows['twilio'][0]}]**

## Held / watch-only

- **Kaggle: {rows['kaggle'][1]} [{rows['kaggle'][0]}]**
  Scouted target kept on file, unworked: {rows['kaggle_target'][1]} [{rows['kaggle_target'][0]}]
- **lablab.ai: {rows['lablab'][1]} [{rows['lablab'][0]}]**

## Vesuvius (pillar C, monthly)

- {rows['vesuvius_prog'][1]} [{rows['vesuvius_prog'][0]}]
- {rows['vesuvius_gp'][1]} [{rows['vesuvius_gp'][0]}]
- First Letters, current figure: {rows['vesuvius_fl'][1]} [{rows['vesuvius_fl'][0]}]
  (session 1's 10-scroll figure, pf13, was superseded by the official
  page's current listing.)
- {rows['vesuvius_new'][1]} [{rows['vesuvius_new'][0]}]
- Deadline handling: {rows['vesuvius_dl'][1]} [{rows['vesuvius_dl'][0]}]
"""
with open(BRIEF, "w") as fh:
    fh.write(brief)
print("[session 3] brief written:", BRIEF)
mem.close()

# --- record the brief itself in the memory ---
conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 3, "date": DATE,
                  "title": "Prize-hunting line: cold handover brief",
                  "summary": "Fresh process briefed itself from the memory file "
                             "alone and produced the line's current action brief; "
                             "stale QNX/Kaggle values correctly not used."},
            "muse", people=["user"])
f = {"id": "pf25", "kind": "plan", "predicate": "next_actions", "entity": "prize_line",
     "value": "brief produced 2026-12-09 from this memory: next deadline QNX 2026-12-16 04:00 JST (niche slots only; production starts 2026-12-12); immediate action = QNX prep candidate selection; Codegeist 2026-12-23 is the main track-harvest target; Kaggle on hold",
     "statement": "The line's current action brief (docs/production-use/action-brief-2026-12-09.md) was generated by a cold process from this memory alone; its QNX and Kaggle sections rest on the superseding facts pf18/pf16, not the superseded pf06/pf04.",
     "date": DATE, "episode": EP, "decided_by": None, "supersedes": None,
     "reason": None,
     "source": "docs/production-use/action-brief-2026-12-09.md (generated in this episode)"}
add_fact(cur, f)
link_deps(cur, "pf25", ["pf18", "pf19", "pf16", "pf08"])
add_artifact(cur, {"id": "art-brief",
                   "name": "Prize-hunting line -- current action brief (2026-12-09)",
                   "kind": "brief"}, EP, fact_id="pf25")
print("[session 3] recorded pf25 + artifact art-brief")
print("[session 3] final store counts:", counts(cur))
conn.close()
print("[session 3] done")
