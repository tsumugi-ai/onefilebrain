"""Production-use store 2, session 1 (separate OS process), 2026-12-10.

Creates the QNX line's own OneFileBrain store (qnx-line-memory.rl),
following the same conventions as the prize-line store: writes go
through onefilebrain.model via ofb_write; reads use
onefilebrain.recall. This session captures the QNX line's state as
of 2026-12-10: the deadline, the verified BearSSL port, and the
then-current niche-first plan -- the plan session 2 replaces.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from ofb_write import (add_agent, add_entity, add_episode, add_fact,
                       add_person, counts, open_store)

HERE = os.path.dirname(__file__)
STORE = os.path.join(HERE, "qnx-line-memory.rl")
DATE = "2026-12-10"
EP = "qe1"

if os.path.exists(STORE):
    os.remove(STORE)

conn, cur = open_store(STORE)

add_agent(cur, {"id": "muse", "name": "Muse agent session", "kind": "ai-agent"})
add_person(cur, {"id": "user", "name": "Line owner (user)", "role": "decision maker"})
for e in [
    {"id": "qnx_line", "name": "QNX Global Hackathon line", "kind": "project"},
    {"id": "bearssl", "name": "BearSSL on QNX 8.0 (Ports)", "kind": "entry"},
    {"id": "pulseguard", "name": "PulseGuard (Robotics & Medical)", "kind": "entry"},
    {"id": "watchdog", "name": "WatchdogMgr (Low-level)", "kind": "entry"},
    {"id": "forge", "name": "QNX Forge (Tooling)", "kind": "entry"},
    {"id": "cellguard", "name": "CellGuard BMS Supervisor (Automotive)", "kind": "entry"},
    {"id": "zeromq", "name": "ZeroMQ + qnx:// transport (Ports redo)", "kind": "entry"},
]:
    add_entity(cur, e)

add_episode(cur, {"id": EP, "n": 1, "date": DATE,
                  "title": "QNX line: state capture - BearSSL verified, niche-first plan",
                  "summary": "State of the QNX line as of 2026-12-10: deadline "
                             "2026-12-16 04:00 JST; the BearSSL QNX 8.0 port "
                             "verified against the host baseline; the plan at "
                             "the time was niche-first (Ports + codelab bonus)."},
            "muse", people=["user"])

FACTS = [
    {"id": "qf01", "kind": "deadline", "predicate": "deadline", "entity": "qnx_line",
     "value": "QNX Global Hackathon submission deadline 2026-12-16 04:00 JST; total pool $50,000 (Grand Prize $10,000; category Best $4,000 x5; Runner-Up $2,000 x5; Honorable Mention $1,000 x3; Best Codelab $3,500; Best use of QNX-specific Technologies $3,500); official rules explicitly allow multiple substantially different submissions",
     "statement": "Deadline and prize structure as confirmed on the official rules page on 2026-12-11; judging 2027-01-15 to 29, winners announced around 2027-02-04.",
     "source": "QNX Global Hackathon official rules (confirmed 2026-12-11); qnx-competitive-analysis-2026-12-11.md"},
    {"id": "qf02", "kind": "state", "predicate": "status", "entity": "bearssl",
     "value": "BearSSL port to QNX 8.0 verified: guest results match the host baseline exactly (testcrypto 99 suites, 0 failures; testx509 53 OK, 0 failures; mutual-TLS demo passes); the port itself is a single new file conf/QNX.mk with zero upstream changes; GitHub repo public (ryosuke2011/bearssl-qnx) and official qnx-ports PR #371 filed; aarch64 cross-builds but execution is x86_64 only (free SDP ships no aarch64 startup), stated in the README",
     "statement": "The port is complete and verified; what remained on 2026-12-10 was the submission packaging (Devpost entry + demo video).",
     "source": "qnx-bearssl records; production-use-log.md session 5 (pf33); qnx-early-publish-2026-12-10.md"},
    {"id": "qf03", "kind": "decision", "predicate": "strategy", "entity": "qnx_line",
     "value": "NICHE-FIRST plan (as of 2026-12-10): contest the BearSSL Ports entry plus the mutual-TLS codelab bonus slot; no full-category sweep planned",
     "statement": "The line's working plan on 2026-12-10, before the owner's 2026-12-11 full-sweep order replaced it (recorded in session 2 of this store).",
     "decided_by": "user",
     "source": "qnx-early-publish-2026-12-10.md; prize-line store pf18 (niche-only decision)"},
]

for f in FACTS:
    f.setdefault("date", DATE)
    f.setdefault("episode", EP)
    f.setdefault("decided_by", None)
    f.setdefault("supersedes", None)
    f.setdefault("reason", None)
    add_fact(cur, f)

print(f"[qnx session 1] wrote {len(FACTS)} facts in episode {EP}")
print("[qnx session 1] store counts:", counts(cur))
conn.close()
print("[qnx session 1] store closed:", STORE)
