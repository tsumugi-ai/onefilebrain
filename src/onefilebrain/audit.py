"""Memory audit — two operations a flat text memory cannot perform.

Both run entirely on the bi-temporal structure of the store: validity
windows (`valid_from` / `valid_to`), SUPERSEDES edges with their
recorded reasons, and the DEPENDS_ON rationale graph.

**Damage report** (`damage`) — for every fact that was later
superseded or retracted, list what replaced it, why, and its *blast
radius*: every fact recorded as depending on it (the reverse
DEPENDS_ON closure), split into dependents that are still current
(live exposure — work built on a premise that turned out wrong) and
dependents that are themselves dead (contained). A flat memory cannot
produce this report at all: its lines do not record what depends on
what, and it cannot even say which of its lines are dead.

**Belief diff** (`diff`) — given two dates, output exactly what the
agent's current-belief set gained and lost between them: for every
(entity, predicate) slot, the value believed on date A vs date B.
"Current" is not a flag here; it is a position inside a validity
window, so beliefs at *any* two moments can be compared mechanically.
A flat memory has no windows, so the question is unanswerable from
text without re-reading and re-judging every line by hand.

Usage:
    python -m onefilebrain.audit damage data/memory.rl [--out report.md]
    python -m onefilebrain.audit diff data/memory.rl 2026-03-01 2026-06-01
"""

import argparse
import sys

from .model import connect, rows
from .recall import Memory


# ----------------------------------------------------------------------
# Damage report
# ----------------------------------------------------------------------

def damage_report(store_path):
    """One entry per dead (superseded / retracted) fact, with its
    replacement, the recorded reason, and its blast radius."""
    mem = Memory(store_path)
    try:
        dead = rows(mem.cur,
                    "MATCH (f:Fact) WHERE f.valid_to IS NOT NULL "
                    "RETURN f.id AS id, f.value AS value, f.predicate AS predicate, "
                    "toString(f.valid_from) AS valid_from, toString(f.valid_to) AS valid_to "
                    "ORDER BY f.id")
        entries = []
        for d in dead:
            sup = rows(mem.cur,
                       "MATCH (n:Fact)-[s:SUPERSEDES]->(f:Fact {id:$fid}) "
                       "RETURN n.id AS by_id, n.value AS by_value, n.kind AS by_kind, "
                       "s.reason AS reason", {"fid": d["id"]})
            radius = mem.impact(d["id"]).fields["impacted"]
            live, contained = [], []
            for fid in radius:
                st = mem.fact_status(fid).fields
                (live if st.get("status") == "current" else contained).append(fid)
            entries.append({
                **d,
                "closed_by": sup[0]["by_id"] if sup else None,
                "closed_by_value": sup[0]["by_value"] if sup else None,
                "retracted": bool(sup and sup[0]["by_kind"] == "correction"),
                "reason": (sup[0]["reason"] or None) if sup else None,
                "blast_radius": radius,
                "live_dependents": live,
                "contained_dependents": contained,
            })
        total = rows(mem.cur, "MATCH (f:Fact) RETURN count(f) AS n")[0]["n"]
        return {
            "store": store_path, "facts": total, "entries": entries,
            "dead": len(entries),
            "retracted": sum(1 for e in entries if e["retracted"]),
            "exposed": sum(1 for e in entries if e["live_dependents"]),
            "total_blast": sum(len(e["blast_radius"]) for e in entries),
        }
    finally:
        mem.close()


def format_damage(rep):
    lines = [
        f"## Damage report — {rep['store']}",
        "",
        f"**{rep['dead']} of {rep['facts']} facts are dead** "
        f"({rep['retracted']} retracted by a correction, "
        f"{rep['dead'] - rep['retracted']} superseded). "
        f"Their combined blast radius is **{rep['total_blast']} dependent fact(s)**; "
        f"**{rep['exposed']} dead fact(s) still have live dependents** — "
        "work recorded as built on a premise that no longer stands.",
        "",
        "| dead fact | value | closed by | kind | blast radius (dependents) | live dependents |",
        "|---|---|---|---|---|---|",
    ]
    for e in rep["entries"]:
        radius = ", ".join(e["blast_radius"]) or "—"
        live = ", ".join(e["live_dependents"]) or "—"
        kind = "retracted" if e["retracted"] else "superseded"
        lines.append(
            f"| {e['id']} | {e['value']} | {e['closed_by'] or '—'} | {kind} | "
            f"{radius} | {live} |")
    lines.append("")
    for e in rep["entries"]:
        if e["reason"]:
            lines.append(f"- {e['id']} → {e['closed_by']}: {e['reason']}")
    lines.append("")
    return "\n".join(lines)


# ----------------------------------------------------------------------
# Belief diff
# ----------------------------------------------------------------------

def _belief_map(cur, on_date):
    """(entity, predicate) -> (fact_id, value) believed on a date:
    the fact whose validity window covers the date."""
    found = rows(cur,
                 "MATCH (f:Fact)-[:ABOUT]->(e:Entity) "
                 "WHERE f.valid_from <= date($d) "
                 "AND (f.valid_to IS NULL OR f.valid_to > date($d)) "
                 "RETURN e.id AS entity, f.predicate AS predicate, "
                 "f.id AS id, f.value AS value", {"d": on_date})
    return {(r["entity"], r["predicate"]): (r["id"], r["value"]) for r in found}


def belief_diff(store_path, date_a, date_b):
    """Exactly what the belief set gained / lost / changed between two
    dates. Gained: slot empty at A, filled at B. Lost: filled at A,
    empty at B. Changed: filled at both, different fact (value)."""
    conn = connect(store_path)
    cur = conn.cursor()
    try:
        a = _belief_map(cur, date_a)
        b = _belief_map(cur, date_b)
    finally:
        conn.close()
    gained, lost, changed = [], [], []
    for slot in sorted(set(a) | set(b)):
        va, vb = a.get(slot), b.get(slot)
        if va is None:
            gained.append({"entity": slot[0], "predicate": slot[1],
                           "fact_id": vb[0], "value": vb[1]})
        elif vb is None:
            lost.append({"entity": slot[0], "predicate": slot[1],
                         "fact_id": va[0], "value": va[1]})
        elif va[0] != vb[0]:
            changed.append({"entity": slot[0], "predicate": slot[1],
                            "from_id": va[0], "from_value": va[1],
                            "to_id": vb[0], "to_value": vb[1]})
    return {"store": store_path, "from_date": date_a, "to_date": date_b,
            "beliefs_at_a": len(a), "beliefs_at_b": len(b),
            "gained": gained, "lost": lost, "changed": changed}


def format_diff(d):
    lines = [
        f"## Belief diff — {d['store']}: {d['from_date']} → {d['to_date']}",
        "",
        f"Beliefs held: **{d['beliefs_at_a']}** on {d['from_date']} → "
        f"**{d['beliefs_at_b']}** on {d['to_date']}. "
        f"**{len(d['changed'])} changed, {len(d['gained'])} gained, "
        f"{len(d['lost'])} lost.**",
        "",
    ]
    if d["changed"]:
        lines += ["### Changed beliefs", "",
                  "| slot | believed on " + d["from_date"] + " | believed on " + d["to_date"] + " |",
                  "|---|---|---|"]
        for c in d["changed"]:
            lines.append(f"| {c['entity']}.{c['predicate']} | "
                         f"{c['from_value']} ({c['from_id']}) | "
                         f"{c['to_value']} ({c['to_id']}) |")
        lines.append("")
    if d["gained"]:
        lines += ["### Gained beliefs", "",
                  "| slot | value | fact |", "|---|---|---|"]
        for g in d["gained"]:
            lines.append(f"| {g['entity']}.{g['predicate']} | {g['value']} | {g['fact_id']} |")
        lines.append("")
    if d["lost"]:
        lines += ["### Lost beliefs", "",
                  "| slot | value | fact |", "|---|---|---|"]
        for g in d["lost"]:
            lines.append(f"| {g['entity']}.{g['predicate']} | {g['value']} | {g['fact_id']} |")
        lines.append("")
    if not (d["changed"] or d["gained"] or d["lost"]):
        lines += ["No belief changed between these two dates.", ""]
    return "\n".join(lines)


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(prog="onefilebrain.audit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_dmg = sub.add_parser("damage", help="blast radius of every dead fact")
    p_dmg.add_argument("store")
    p_dmg.add_argument("--out", default=None)
    p_dif = sub.add_parser("diff", help="belief-set diff between two dates")
    p_dif.add_argument("store")
    p_dif.add_argument("date_a")
    p_dif.add_argument("date_b")
    p_dif.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    if args.cmd == "damage":
        text = format_damage(damage_report(args.store))
    else:
        text = format_diff(belief_diff(args.store, args.date_a, args.date_b))
    print(text)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text if text.endswith("\n") else text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
