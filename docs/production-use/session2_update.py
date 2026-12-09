"""Production-use session 2 (separate OS process).

Cold-opens the store written by session 1, briefs itself from the
memory file alone (via onefilebrain.recall), then applies the real
2026-12-09 update wash (PRIZE-HUNTING-UPDATE-2026-12-09) and the
user's decisions of the same day as new facts -- four of them
superseding session 1's now-stale values:

  pf04 Kaggle 'active pillar'      -> pf16 ON HOLD (user order)
  pf06 QNX 'full-pool candidate'   -> pf18 NICHE ONLY (user decision)
  pf13 Vesuvius '10 scrolls'       -> pf21 '5 scrolls' (official page)
  pf14 lablab 'active pillar'      -> pf23 'no qualifying round now'
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import add_episode, add_fact, counts, link_deps, open_store
from onefilebrain.recall import Memory

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
DATE = "2026-12-09"
EP = "pe2"

# --- cold open: brief from memory alone, before writing anything ---
mem = Memory(STORE)
print("[session 2] cold-open briefing from session 1's file:")
for entity, pred in [("prize_line", "status"), ("kaggle", "status"),
                     ("qnx", "target"), ("vesuvius", "first_letters"),
                     ("lablab", "status")]:
    ans = mem.current_fact(entity, pred)
    print(f"  {entity}.{pred} = {ans.fields.get('value')}  [{ans.fields.get('fact_id')}]")
mem.close()

# --- apply the update wash + user decisions ---
conn, cur = open_store(STORE)
add_episode(cur, {"id": EP, "n": 2, "date": DATE,
                  "title": "Prize-hunting line: update wash + user decisions",
                  "summary": "PRIZE-HUNTING-UPDATE-2026-12-09 wash and the user's "
                             "2026-12-09 decisions applied: Kaggle hold, QNX "
                             "niche-only, all-line niche strategy, Vesuvius "
                             "corrections, lablab wash."},
            "muse", people=["user"])

FACTS = [
    {"id": "pf16", "kind": "decision", "predicate": "status", "entity": "kaggle",
     "value": "ON HOLD - user order 2026-12-09: no Kaggle work until the user's explicit signal; the Santa 2026 scout stays on file",
     "statement": "The user ordered Kaggle deferred while all effort goes to the Relate hackathon submission (night of 2026-12-11). The Santa 2026 recommendation and attack plan are kept, unworked.",
     "decided_by": "user", "supersedes": "pf04",
     "reason": "User's explicit order on 2026-12-09: focus on the hackathon now; Kaggle waits.",
     "source": "User decision 2026-12-09; PRIZE-HUNTING-UPDATE-2026-12-09, section 2"},
    {"id": "pf17", "kind": "decision", "predicate": "strategy", "entity": "prize_line",
     "value": "niche strategy on every competition (user decision 2026-12-09): harvest under-subscribed track / bonus / tutorial slots instead of headline prizes",
     "statement": "Across all lines, do not contest crowded headline prizes; take the slots that tend to be left over - tracks, bonuses, tutorial/codelab and porting categories.",
     "decided_by": "user",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, decision section (2026-12-09 05:08)"},
    {"id": "pf18", "kind": "decision", "predicate": "target", "entity": "qnx",
     "value": "NICHE ONLY (user decision 2026-12-09): Best Codelab/Tutorial $3,500 and OSS Contribution & Ports $4,000 (runner-up $2,000); grand prize and main app prizes explicitly out of scope",
     "statement": "For QNX, enter only the two niche slots. The grand prize and the main application prizes are explicitly not contested.",
     "decided_by": "user", "supersedes": "pf06",
     "reason": "Only four working days (2026-12-12 to 2026-12-15) remain after the Relate submission night; headline prizes are not realistically winnable in that window.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, decision section (2026-12-09 05:08)"},
    {"id": "pf19", "kind": "plan", "predicate": "work_window", "entity": "qnx",
     "value": "production 2026-12-12 to 2026-12-15; before 2026-12-12 only candidate-selection prep",
     "statement": "QNX production starts the day after the Relate submission and runs four days to the 2026-12-16 04:00 JST deadline.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, decision section"},
    {"id": "pf20", "kind": "plan", "predicate": "prep", "entity": "qnx",
     "value": "prep approved by user: choose the port-target library and codelab topic candidates before 2026-12-12, so production starts immediately on 2026-12-12",
     "statement": "Only the candidate selection (port target + codelab topic) is done ahead; no production work before 2026-12-12.",
     "decided_by": "user",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, decision section"},
    {"id": "pf21", "kind": "state", "predicate": "first_letters", "entity": "vesuvius",
     "value": "up to 5 scrolls x $50,000",
     "statement": "First Letters prizes as now listed on the official Open Prizes page: a maximum of five scrolls at $50,000 each.",
     "supersedes": "pf13",
     "reason": "Official Open Prizes page re-checked 2026-12-09: First Letters reduced from 10 scrolls to a maximum of 5; the survey figure is superseded.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 3"},
    {"id": "pf22", "kind": "state", "predicate": "new_prize", "entity": "vesuvius",
     "value": "3D Ink Detection Prize $150,000 newly listed on the official prizes page",
     "statement": "A new $150,000 3D Ink Detection Prize appears in the current official Open Prizes listing.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 3"},
    {"id": "pf23", "kind": "state", "predicate": "status", "entity": "lablab",
     "value": "no qualifying round at present - AMD AI League ($10k+) ended 2026-12-02; Dark Factory (2026-12-14 to 21) pays $3,500, below the cash threshold: watch only",
     "statement": "The 2026-12-09 wash found no lablab round meeting the line's >= $10,000-cash rule; pillar D is watch-only until one appears.",
     "supersedes": "pf14",
     "reason": "Wash of 2026-12-09: the only recent >= $10k round has ended and the next round is below threshold.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 4"},
    {"id": "pf24", "kind": "state", "predicate": "progress_deadline", "entity": "vesuvius",
     "value": "no fixed published date - December round presumed month-end; the submission-form URL changes every round and must be re-fetched from the official prizes page in the submission month",
     "statement": "Operational caution for pillar C: the official prizes page states no fixed monthly date (an official GitHub source still shows an old 'next deadline Nov 30, 2026'); each round's form must be picked up fresh in its month.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 3"},
]

DEPS = {"pf16": ["pf05"], "pf18": ["pf17", "pf07"], "pf19": ["pf18"], "pf20": ["pf19"]}

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)
for fid, deps in DEPS.items():
    link_deps(cur, fid, deps)

print(f"[session 2] wrote {len(FACTS)} facts in episode {EP} (4 supersessions)")
print("[session 2] store counts:", counts(cur))
conn.close()

# --- verify in a fresh connection of the same process ---
mem = Memory(STORE)
k = mem.current_fact("kaggle", "status")
q = mem.current_fact("qnx", "target")
print("[session 2] post-write check:")
print(f"  kaggle.status now [{k.fields.get('fact_id')}]: {k.fields.get('value')}")
print(f"  qnx.target now [{q.fields.get('fact_id')}]: {q.fields.get('value')}")
print("  pf04 status:", mem.fact_status("pf04").fields)
print("  pf06 status:", mem.fact_status("pf06").fields)
mem.close()
print("[session 2] done")
