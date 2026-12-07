"""Build the persistent .rl store from the world definition, derive
CONTRADICTS edges, and export the identical graph as a Cypher script
(used by the browser demo, which runs the real Relate WASM engine).

Usage:
    python -m onefilebrain.ingest --out data/memory.rl --cypher data/world.cypher
"""

import argparse
import os

from . import world
from .model import connect, rows


def _fact_props(f, valid_to):
    props = {
        "id": f["id"], "kind": f["kind"], "predicate": f["predicate"],
        "value": f["value"], "statement": f["statement"],
        "valid_from": f["date"], "recorded_at": f["date"],
    }
    if valid_to:
        props["valid_to"] = valid_to
    if f.get("conflict_group"):
        props["conflict_group"] = f["conflict_group"]
    if f.get("value_num") is not None:
        props["value_num"] = f["value_num"]
    if f.get("source"):
        props["source"] = f["source"]
    return props


def _insert_fact(cur, f, valid_to):
    props = _fact_props(f, valid_to)
    stmt = ("CREATE (n:Fact {id:$id, kind:$kind, predicate:$predicate, value:$value,"
            " statement:$statement, valid_from:date($valid_from), recorded_at:date($recorded_at)")
    if "valid_to" in props:
        stmt += ", valid_to:date($valid_to)"
    if "conflict_group" in props:
        stmt += ", conflict_group:$conflict_group"
    if "value_num" in props:
        stmt += ", value_num:$value_num"
    if "source" in props:
        stmt += ", source:$source"
    stmt += "})"
    rows(cur, stmt, props)
    rows(cur, "MATCH (f:Fact {id:$fid}), (e:Entity {id:$eid}) CREATE (f)-[:ABOUT]->(e)",
         {"fid": f["id"], "eid": f["entity"]})
    rows(cur, "MATCH (f:Fact {id:$fid}), (e:Episode {id:$eid}) CREATE (f)-[:RECORDED_IN]->(e)",
         {"fid": f["id"], "eid": f["episode"]})
    if f["decided_by"]:
        rows(cur, "MATCH (f:Fact {id:$fid}), (p:Person {id:$pid}) CREATE (f)-[:DECIDED_BY]->(p)",
             {"fid": f["id"], "pid": f["decided_by"]})
    if f["supersedes"]:
        rows(cur,
             "MATCH (n:Fact {id:$nid}), (o:Fact {id:$oid}) CREATE (n)-[:SUPERSEDES {reason:$reason}]->(o)",
             {"nid": f["id"], "oid": f["supersedes"], "reason": f["reason"] or ""})
        # close the predecessor's validity window in case it already exists
        rows(cur, "MATCH (o:Fact {id:$oid}) SET o.valid_to = date($d)",
             {"oid": f["supersedes"], "d": f["date"]})


def _link_dependencies(cur, facts):
    """Create DEPENDS_ON edges in a separate pass, after every fact
    exists — a fact may depend on a fact that sorts later in the fact
    list (e.g. Android 16 -> the Linux 6.12 longterm kernel), and a
    MATCH against a not-yet-created node would silently drop the edge."""
    for f in facts:
        for dep in f["depends_on"]:
            rows(cur, "MATCH (f:Fact {id:$fid}), (d:Fact {id:$did}) CREATE (f)-[:DEPENDS_ON]->(d)",
                 {"fid": f["id"], "did": dep})


def _vt_for(facts):
    out = {}
    for f in facts:
        if f["supersedes"]:
            out[f["supersedes"]] = f["date"]
    return out


def build(path, episode_ids=None, wm=None):
    """Build a store. With episode_ids, only facts from those episodes are
    included (used by the switch-agent demo to grow one file in stages).
    wm is the world module to build from (default: the Lantern world;
    the real-world suite passes onefilebrain.realworld)."""
    wm = wm if wm is not None else world
    if os.path.exists(path):
        os.remove(path)
    facts = [f for f in wm.FACTS if episode_ids is None or f["episode"] in episode_ids]
    episodes = [e for e in wm.EPISODES if episode_ids is None or e["id"] in episode_ids]
    vt = _vt_for(facts)
    conn = connect(path)
    cur = conn.cursor()

    for a in wm.AGENTS:
        rows(cur, "CREATE (n:Agent {id:$id, name:$name, kind:$kind})", a)
    for p in wm.PEOPLE:
        rows(cur, "CREATE (n:Person {id:$id, name:$name, role:$role})", p)
    for e in wm.ENTITIES:
        rows(cur, "CREATE (n:Entity {id:$id, name:$name, kind:$kind})", e)
    for ep in episodes:
        rows(cur,
             "CREATE (n:Episode {id:$id, n:$n, date:date($date), title:$title, summary:$summary})",
             {"id": ep["id"], "n": ep["n"], "date": ep["date"],
              "title": ep["title"], "summary": ep["summary"]})
        rows(cur, "MATCH (e:Episode {id:$eid}), (a:Agent {id:$aid}) CREATE (e)-[:BY_AGENT]->(a)",
             {"eid": ep["id"], "aid": ep["agent"]})
        for pid in wm.EPISODE_PEOPLE.get(ep["id"], []):
            rows(cur, "MATCH (e:Episode {id:$eid}), (p:Person {id:$pid}) CREATE (e)-[:INVOLVES]->(p)",
                 {"eid": ep["id"], "pid": pid})

    for f in facts:
        _insert_fact(cur, f, vt.get(f["id"]))
    _link_dependencies(cur, facts)

    if episode_ids is None:
        for a in getattr(wm, "ARTIFACTS", []):
            rows(cur, "CREATE (n:Artifact {id:$id, name:$name, kind:$kind})",
                 {"id": a["id"], "name": a["name"], "kind": a["kind"]})
            rows(cur, "MATCH (a:Artifact {id:$aid}), (e:Episode {id:$eid}) CREATE (a)-[:PRODUCED_IN]->(e)",
                 {"aid": a["id"], "eid": a["episode"]})
            for fid in a["facts"]:
                rows(cur, "MATCH (f:Fact {id:$fid}), (a:Artifact {id:$aid}) CREATE (f)-[:DOCUMENTED_IN]->(a)",
                     {"fid": fid, "aid": a["id"]})

    n_contra = derive_contradictions(cur, facts, _vt_for(wm.FACTS))
    conn.close()
    return n_contra


def append_episodes(path, episode_ids):
    """Append the facts of later episodes to an existing store (a second
    agent continuing the same file). Returns contradiction edges added."""
    facts = [f for f in world.FACTS if f["episode"] in episode_ids]
    conn = connect(path)
    cur = conn.cursor()
    for ep in world.EPISODES:
        if ep["id"] not in episode_ids:
            continue
        rows(cur,
             "CREATE (n:Episode {id:$id, n:$n, date:date($date), title:$title, summary:$summary})",
             {"id": ep["id"], "n": ep["n"], "date": ep["date"],
              "title": ep["title"], "summary": ep["summary"]})
        rows(cur, "MATCH (e:Episode {id:$eid}), (a:Agent {id:$aid}) CREATE (e)-[:BY_AGENT]->(a)",
             {"eid": ep["id"], "aid": ep["agent"]})
        for pid in world.EPISODE_PEOPLE.get(ep["id"], []):
            rows(cur, "MATCH (e:Episode {id:$eid}), (p:Person {id:$pid}) CREATE (e)-[:INVOLVES]->(p)",
                 {"eid": ep["id"], "pid": pid})
    for f in facts:
        _insert_fact(cur, f, None)
    _link_dependencies(cur, facts)
    # contradictions are derived against the full world for determinism
    n_contra = derive_contradictions(cur, world.FACTS, _vt_for(world.FACTS))
    conn.close()
    return n_contra


def _overlaps(a_from, a_to, b_from, b_to):
    a_end = a_to or "9999-12-31"
    b_end = b_to or "9999-12-31"
    return a_from <= b_end and b_from <= a_end


def derive_contradictions(cur, facts=None, vt=None):
    """Two facts in one conflict_group whose validity windows overlap and
    whose values differ are in contradiction. Sequential (superseded) facts
    never overlap, so they are never flagged. Idempotent: existing
    CONTRADICTS edges are not duplicated."""
    facts = facts if facts is not None else world.FACTS
    if vt is None:
        vt = _vt_for(facts)
    groups = {}
    for f in facts:
        if f.get("conflict_group"):
            groups.setdefault(f["conflict_group"], []).append(f)
    made = 0
    for group, gfacts in groups.items():
        for i in range(len(gfacts)):
            for j in range(i + 1, len(gfacts)):
                a, b = gfacts[i], gfacts[j]
                if a["value"] == b["value"]:
                    continue
                if _overlaps(a["date"], vt.get(a["id"]), b["date"], vt.get(b["id"])):
                    later, earlier = (b, a) if b["date"] >= a["date"] else (a, b)
                    existing = rows(cur,
                                    "MATCH (x:Fact {id:$x})-[:CONTRADICTS]-(y:Fact {id:$y})"
                                    " RETURN count(*) AS c",
                                    {"x": later["id"], "y": earlier["id"]})
                    if existing and existing[0]["c"]:
                        continue
                    rows(cur,
                         "MATCH (x:Fact {id:$x}), (y:Fact {id:$y}) "
                         "CREATE (x)-[:CONTRADICTS {group:$g}]->(y)",
                         {"x": later["id"], "y": earlier["id"], "g": group})
                    made += 1
    return made


# --------------------------------------------------------------------------
# Cypher export (for the browser WASM demo and for CLI users)
# --------------------------------------------------------------------------

def _q(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"


def export_cypher(path_out, wm=None):
    wm = wm if wm is not None else world
    vt = _vt_for(wm.FACTS)
    label = "real-world suite" if wm.__name__.endswith("realworld") else "Project Lantern"
    lines = [f"// OneFileBrain demo world - {label} (generated by ingest.py)",
             "// Identical content to the corresponding .rl store; run with the Relate CLI or the WASM engine.", ""]
    for a in wm.AGENTS:
        lines.append(f"CREATE (n:Agent {{id:{_q(a['id'])}, name:{_q(a['name'])}, kind:{_q(a['kind'])}}});")
    for p in wm.PEOPLE:
        lines.append(f"CREATE (n:Person {{id:{_q(p['id'])}, name:{_q(p['name'])}, role:{_q(p['role'])}}});")
    for e in wm.ENTITIES:
        lines.append(f"CREATE (n:Entity {{id:{_q(e['id'])}, name:{_q(e['name'])}, kind:{_q(e['kind'])}}});")
    for ep in wm.EPISODES:
        lines.append(f"CREATE (n:Episode {{id:{_q(ep['id'])}, n:{ep['n']}, date:date({_q(ep['date'])}), title:{_q(ep['title'])}, summary:{_q(ep['summary'])}}});")
        lines.append(f"MATCH (e:Episode {{id:{_q(ep['id'])}}}), (a:Agent {{id:{_q(ep['agent'])}}}) CREATE (e)-[:BY_AGENT]->(a);")
        for pid in wm.EPISODE_PEOPLE.get(ep["id"], []):
            lines.append(f"MATCH (e:Episode {{id:{_q(ep['id'])}}}), (p:Person {{id:{_q(pid)}}}) CREATE (e)-[:INVOLVES]->(p);")
    # Two passes: every Fact node first, then every relationship — a
    # DEPENDS_ON edge may point at a fact created later in the list.
    rel_lines = []
    for f in wm.FACTS:
        props = [f"id:{_q(f['id'])}", f"kind:{_q(f['kind'])}", f"predicate:{_q(f['predicate'])}",
                 f"value:{_q(f['value'])}", f"statement:{_q(f['statement'])}",
                 f"valid_from:date({_q(f['date'])})", f"recorded_at:date({_q(f['date'])})"]
        if vt.get(f["id"]):
            props.append(f"valid_to:date({_q(vt[f['id']])})")
        if f.get("conflict_group"):
            props.append(f"conflict_group:{_q(f['conflict_group'])}")
        if f.get("value_num") is not None:
            props.append(f"value_num:{f['value_num']}")
        if f.get("source"):
            props.append(f"source:{_q(f['source'])}")
        lines.append("CREATE (n:Fact {" + ", ".join(props) + "});")
        rel_lines.append(f"MATCH (f:Fact {{id:{_q(f['id'])}}}), (e:Entity {{id:{_q(f['entity'])}}}) CREATE (f)-[:ABOUT]->(e);")
        rel_lines.append(f"MATCH (f:Fact {{id:{_q(f['id'])}}}), (e:Episode {{id:{_q(f['episode'])}}}) CREATE (f)-[:RECORDED_IN]->(e);")
        if f["decided_by"]:
            rel_lines.append(f"MATCH (f:Fact {{id:{_q(f['id'])}}}), (p:Person {{id:{_q(f['decided_by'])}}}) CREATE (f)-[:DECIDED_BY]->(p);")
        for dep in f["depends_on"]:
            rel_lines.append(f"MATCH (f:Fact {{id:{_q(f['id'])}}}), (d:Fact {{id:{_q(dep)}}}) CREATE (f)-[:DEPENDS_ON]->(d);")
        if f["supersedes"]:
            rel_lines.append(f"MATCH (n:Fact {{id:{_q(f['id'])}}}), (o:Fact {{id:{_q(f['supersedes'])}}}) CREATE (n)-[:SUPERSEDES {{reason:{_q(f['reason'] or '')}}}]->(o);")
    lines += rel_lines
    for a in getattr(wm, "ARTIFACTS", []):
        lines.append(f"CREATE (n:Artifact {{id:{_q(a['id'])}, name:{_q(a['name'])}, kind:{_q(a['kind'])}}});")
        lines.append(f"MATCH (a:Artifact {{id:{_q(a['id'])}}}), (e:Episode {{id:{_q(a['episode'])}}}) CREATE (a)-[:PRODUCED_IN]->(e);")
        for fid in a["facts"]:
            lines.append(f"MATCH (f:Fact {{id:{_q(fid)}}}), (a:Artifact {{id:{_q(a['id'])}}}) CREATE (f)-[:DOCUMENTED_IN]->(a);")
    # CONTRADICTS edges: same derivation as the Python builder
    vt2 = vt
    groups = {}
    for f in wm.FACTS:
        if f.get("conflict_group"):
            groups.setdefault(f["conflict_group"], []).append(f)
    for group, facts in groups.items():
        for i in range(len(facts)):
            for j in range(i + 1, len(facts)):
                a, b = facts[i], facts[j]
                if a["value"] == b["value"]:
                    continue
                if _overlaps(a["date"], vt2.get(a["id"]), b["date"], vt2.get(b["id"])):
                    later, earlier = (b, a) if b["date"] >= a["date"] else (a, b)
                    lines.append(f"MATCH (x:Fact {{id:{_q(later['id'])}}}), (y:Fact {{id:{_q(earlier['id'])}}}) CREATE (x)-[:CONTRADICTS {{group:{_q(group)}}}]->(y);")
    with open(path_out, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/memory.rl")
    ap.add_argument("--cypher", default="data/world.cypher")
    ap.add_argument("--world", choices=["lantern", "real"], default="lantern")
    args = ap.parse_args()
    wm = world
    if args.world == "real":
        from . import realworld
        wm = realworld
    n = build(args.out, wm=wm)
    export_cypher(args.cypher, wm=wm)
    conn = connect(args.out)
    cur = conn.cursor()
    nodes = rows(cur, "MATCH (n) RETURN count(n) AS c")[0]["c"]
    rels = rows(cur, "MATCH ()-[r]->() RETURN count(r) AS c")[0]["c"]
    conn.close()
    print(f"built {args.out}: {nodes} nodes, {rels} relationships, {n} contradiction edge(s)")
    print(f"exported {args.cypher}")


if __name__ == "__main__":
    main()
