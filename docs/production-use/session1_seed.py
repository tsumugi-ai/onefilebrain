"""Production-use session 1 (separate OS process).

Captures the prize-hunting line's state exactly as surveyed in
~/workspace/hackathon-relate/PRIZE-HUNTING.md (2026-12-09): the
4-pillar rotation, per-competition deadlines/targets, and line rules.
This is the state later sessions inherit -- including two values the
same day's update wash and user decisions were about to replace
(Kaggle as an active pillar; QNX as a full-pool candidate).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import (add_agent, add_entity, add_episode, add_fact,
                       add_person, counts, link_deps, open_store)

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "prize-line-memory.rl")
DATE = "2026-12-09"
EP = "pe1"

if os.path.exists(STORE):
    os.remove(STORE)

conn, cur = open_store(STORE)

add_agent(cur, {"id": "muse", "name": "Muse agent session", "kind": "ai-agent"})
add_person(cur, {"id": "user", "name": "Line owner (user)", "role": "decision maker"})
for e in [
    {"id": "prize_line", "name": "AI prize-hunting line", "kind": "project"},
    {"id": "qnx", "name": "QNX Global Hackathon", "kind": "competition"},
    {"id": "codegeist", "name": "Codegeist 2026 (Atlassian)", "kind": "competition"},
    {"id": "amplify", "name": "Amplify Your Ideas (AWS)", "kind": "competition"},
    {"id": "twilio", "name": "Twilio Voice AI Hackathon", "kind": "competition"},
    {"id": "vesuvius", "name": "Vesuvius Challenge", "kind": "competition"},
    {"id": "kaggle", "name": "Kaggle (Featured competitions)", "kind": "competition"},
    {"id": "lablab", "name": "lablab.ai", "kind": "competition"},
    {"id": "cloud9", "name": "Cloud9 x JetBrains: Sky's The Limit", "kind": "competition"},
]:
    add_entity(cur, e)

add_episode(cur, {"id": EP, "n": 1, "date": DATE,
                  "title": "Prize-hunting line: survey state capture",
                  "summary": "State of the prize-hunting line as surveyed in "
                             "PRIZE-HUNTING.md (2026-12-09): rotation, deadlines, "
                             "targets, line rules."},
            "muse", people=["user"])

FACTS = [
    {"id": "pf01", "kind": "state", "predicate": "status", "entity": "prize_line",
     "value": "active - 4-pillar rotation adopted (Devpost large cash / Kaggle Featured / Vesuvius progress awards / lablab cash-only)",
     "statement": "The prize-hunting line runs a 4-pillar rotation: (A) Devpost large cash hackathons, track/bonus harvest; (B) Kaggle Featured, one niche competition at a time; (C) Vesuvius Challenge monthly progress awards; (D) lablab.ai, cash rounds >= $10,000 only.",
     "source": "PRIZE-HUNTING.md (2026-12-09 survey), conclusion and rotation chapters"},
    {"id": "pf02", "kind": "estimate", "predicate": "ev_estimate", "entity": "prize_line",
     "value": "year-1 EV estimate $5,000-$50,000 total (median scenario $10,000-$20,000); zero-income months are normal",
     "statement": "Prize income is power-law distributed (0.332% of Kaggle teams historically win anything); with AI driving marginal cost to near zero the line is +EV but is an overlay, not a living. Numerai is excluded: it stakes the operator's own money.",
     "source": "PRIZE-HUNTING.md (2026-12-09), conclusion and ch.10 EV reasoning"},
    {"id": "pf03", "kind": "rule", "predicate": "approval_rule", "entity": "prize_line",
     "value": "no entry or submission on any platform without per-case user approval",
     "statement": "Investigation and preparation may proceed; entries and submissions wait for the user's per-case approval. Account/KYC/phone steps are the user's own actions, reported not performed.",
     "decided_by": "user",
     "source": "line brief in the AI-prize-hunting chat (2026-12-09); PRIZE-HUNTING-UPDATE-2026-12-09, procedures section"},
    {"id": "pf04", "kind": "state", "predicate": "status", "entity": "kaggle",
     "value": "active pillar (B) - work the scouted first target now",
     "statement": "Kaggle Featured is an active pillar: one niche competition, worked deeply, doubling as a title-line entry.",
     "source": "PRIZE-HUNTING.md (2026-12-09), Kaggle chapter and rotation"},
    {"id": "pf05", "kind": "target", "predicate": "first_target", "entity": "kaggle",
     "value": "Santa 2026 - The Elf Calculator (Google); deadline 2027-01-28; scout estimate bronze 55-70%, silver 15-25%, gold <5%",
     "statement": "Recommended first competition: deterministic optimisation, no public/private split, public-notebook frontier already at the bronze line; attack plan is a local exact validator, per-puzzle best-merge, then nightly automated search.",
     "source": "KAGGLE-SCOUT.md (2026-12-08)"},
    {"id": "pf06", "kind": "target", "predicate": "target", "entity": "qnx",
     "value": "entry candidate across the full $50,000 pool, incl. grand prize $10,000 and five $4,000 category prizes",
     "statement": "QNX Global Hackathon listed as the next deadline: $50,000 pool (GP $10,000, categories $4,000 x5, runners-up $2,000, bonuses $3,500 x2, honourable mentions $1,000 x3); requires a new project on/targeting QNX 8.0, public OSS repo, demo under 3 minutes.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 1 (pre-decision candidate table)"},
    {"id": "pf07", "kind": "deadline", "predicate": "deadline", "entity": "qnx",
     "value": "2026-12-16 04:00 JST",
     "statement": "QNX Global Hackathon submission deadline.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 1"},
    {"id": "pf08", "kind": "deadline", "predicate": "deadline", "entity": "codegeist",
     "value": "2026-12-23 05:00 JST - pool $120,000, 33 cash slots; track/bonus harvest is the main play",
     "statement": "Codegeist 2026 (Atlassian): categories $15,000/$8,000/$5,000 x3 tracks plus 24 x $1,500 bonus prizes; requires a Forge app integrated with Jira/Confluence/Rovo, public demo video under 5 minutes, install link.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 1"},
    {"id": "pf09", "kind": "deadline", "predicate": "deadline", "entity": "amplify",
     "value": "2027-01-16 16:59 JST - cash $100,000 across 10 slots, plus $5,000 credits per category",
     "statement": "Amplify Your Ideas (AWS): five category winners $15,000, five runners-up $5,000; requires deployment on the Amplify free tier, public URL, public GitHub, demo under 3 minutes, 500+ word article.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 1"},
    {"id": "pf10", "kind": "deadline", "predicate": "deadline", "entity": "twilio",
     "value": "2027-01-26 10:00 JST - pool $30,000, 10 paid slots",
     "statement": "Twilio Voice AI Hackathon: per-track $7,500/$3,000 plus 6 x $1,500 honourable mentions; comparatively small registrant pool; requires a working voice AI on a real phone number, public OSS, demo under 3 minutes.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 1"},
    {"id": "pf11", "kind": "state", "predicate": "progress_awards", "entity": "vesuvius",
     "value": "monthly progress awards: Best Submission of the Month $20,000 guaranteed; tiers $250-$20,000; open prize pool $2,290,000",
     "statement": "Vesuvius progress awards are evaluated monthly and pay for small, real, open-source improvements to scroll unfolding / ink detection - the only structure in the field that buys small monthly increments.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 3 (official Open Prizes page, crawled 2026-12-08)"},
    {"id": "pf12", "kind": "deadline", "predicate": "grand_prize", "entity": "vesuvius",
     "value": "Grand Prize $1,000,000 (1st place $800,000); deadline 2027-06-25 23:59 Pacific",
     "statement": "Vesuvius Challenge 2027 Grand Prize terms as listed on the official prizes page.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 3"},
    {"id": "pf13", "kind": "state", "predicate": "first_letters", "entity": "vesuvius",
     "value": "up to 10 scrolls x $50,000 (max $500,000)",
     "statement": "First Letters prizes as recorded in the original survey: up to ten scrolls at $50,000 each.",
     "source": "PRIZE-HUNTING.md, Vesuvius chapter (survey figure, 2026-12-09)"},
    {"id": "pf14", "kind": "state", "predicate": "status", "entity": "lablab",
     "value": "active pillar (D) - enter only rounds paying >= $10,000 in cash",
     "statement": "lablab.ai pays a mix of cash and credits with weaker payment terms than Devpost; the line's rule is cash-only rounds at $10,000 or more.",
     "source": "PRIZE-HUNTING.md (2026-12-09), lablab chapter"},
    {"id": "pf15", "kind": "deadline", "predicate": "deadline", "entity": "cloud9",
     "value": "2027-01-13 04:00 JST - pool $25,000",
     "statement": "Cloud9 x JetBrains 'Sky's The Limit': VALORANT/LoL scouting and draft tools on GRID data; category winners $6,000 x3 plus GDC trips.",
     "source": "PRIZE-HUNTING-UPDATE-2026-12-09, section 1"},
]

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)

print(f"[session 1] wrote {len(FACTS)} facts in episode {EP}")
print("[session 1] store counts:", counts(cur))
conn.close()
print("[session 1] store closed:", STORE)
