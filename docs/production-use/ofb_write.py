"""Writer helper for the production-use sessions.

Writes go through the product's own model layer (onefilebrain.model)
using exactly the node/relationship conventions of
onefilebrain.ingest: Fact nodes with bi-temporal windows, ABOUT /
RECORDED_IN / DECIDED_BY provenance, SUPERSEDES edges that close the
predecessor's window instead of deleting it, and DEPENDS_ON rationale
links in a second pass. Reads in the session scripts use
onefilebrain.recall, the product's public read API.
"""

from onefilebrain.model import connect, rows


def open_store(path):
    conn = connect(path)
    return conn, conn.cursor()


def add_agent(cur, a):
    rows(cur, "CREATE (n:Agent {id:$id, name:$name, kind:$kind})", a)


def add_person(cur, p):
    rows(cur, "CREATE (n:Person {id:$id, name:$name, role:$role})", p)


def add_entity(cur, e):
    rows(cur, "CREATE (n:Entity {id:$id, name:$name, kind:$kind})", e)


def add_episode(cur, ep, agent_id, people=()):
    rows(cur,
         "CREATE (n:Episode {id:$id, n:$n, date:date($date), title:$title, summary:$summary})",
         {"id": ep["id"], "n": ep["n"], "date": ep["date"],
          "title": ep["title"], "summary": ep["summary"]})
    rows(cur, "MATCH (e:Episode {id:$eid}), (a:Agent {id:$aid}) CREATE (e)-[:BY_AGENT]->(a)",
         {"eid": ep["id"], "aid": agent_id})
    for pid in people:
        rows(cur, "MATCH (e:Episode {id:$eid}), (p:Person {id:$pid}) CREATE (e)-[:INVOLVES]->(p)",
             {"eid": ep["id"], "pid": pid})


def add_fact(cur, f):
    """f keys: id, kind, predicate, value, statement, date, entity,
    episode, decided_by (person id or None), supersedes (fact id or
    None), reason, source. DEPENDS_ON links go through link_deps()."""
    stmt = ("CREATE (n:Fact {id:$id, kind:$kind, predicate:$predicate, value:$value,"
            " statement:$statement, valid_from:date($valid_from), recorded_at:date($recorded_at)")
    params = {"id": f["id"], "kind": f["kind"], "predicate": f["predicate"],
              "value": f["value"], "statement": f["statement"],
              "valid_from": f["date"], "recorded_at": f["date"]}
    if f.get("source"):
        stmt += ", source:$source"
        params["source"] = f["source"]
    stmt += "})"
    rows(cur, stmt, params)
    rows(cur, "MATCH (f:Fact {id:$fid}), (e:Entity {id:$eid}) CREATE (f)-[:ABOUT]->(e)",
         {"fid": f["id"], "eid": f["entity"]})
    rows(cur, "MATCH (f:Fact {id:$fid}), (e:Episode {id:$eid}) CREATE (f)-[:RECORDED_IN]->(e)",
         {"fid": f["id"], "eid": f["episode"]})
    if f.get("decided_by"):
        rows(cur, "MATCH (f:Fact {id:$fid}), (p:Person {id:$pid}) CREATE (f)-[:DECIDED_BY]->(p)",
             {"fid": f["id"], "pid": f["decided_by"]})
    if f.get("supersedes"):
        rows(cur,
             "MATCH (n:Fact {id:$nid}), (o:Fact {id:$oid}) CREATE (n)-[:SUPERSEDES {reason:$reason}]->(o)",
             {"nid": f["id"], "oid": f["supersedes"], "reason": f.get("reason") or ""})
        rows(cur, "MATCH (o:Fact {id:$oid}) SET o.valid_to = date($d)",
             {"oid": f["supersedes"], "d": f["date"]})


def link_deps(cur, fact_id, dep_ids):
    for dep in dep_ids:
        rows(cur, "MATCH (f:Fact {id:$fid}), (d:Fact {id:$did}) CREATE (f)-[:DEPENDS_ON]->(d)",
             {"fid": fact_id, "did": dep})


def add_artifact(cur, a, episode_id, fact_id=None):
    rows(cur, "CREATE (n:Artifact {id:$id, name:$name, kind:$kind})", a)
    rows(cur, "MATCH (a:Artifact {id:$aid}), (e:Episode {id:$eid}) CREATE (a)-[:PRODUCED_IN]->(e)",
         {"aid": a["id"], "eid": episode_id})
    if fact_id:
        rows(cur, "MATCH (f:Fact {id:$fid}), (a:Artifact {id:$aid}) CREATE (f)-[:DOCUMENTED_IN]->(a)",
             {"fid": fact_id, "aid": a["id"]})


def counts(cur):
    r = rows(cur, "MATCH (f:Fact) RETURN count(f) AS c")
    facts = r[0]["c"] if r else 0
    r = rows(cur, "MATCH (f:Fact) WHERE f.valid_to IS NULL RETURN count(f) AS c")
    current = r[0]["c"] if r else 0
    r = rows(cur, "MATCH ()-[s:SUPERSEDES]->() RETURN count(s) AS c")
    sup = r[0]["c"] if r else 0
    r = rows(cur, "MATCH (n) RETURN count(n) AS c")
    nodes = r[0]["c"] if r else 0
    r = rows(cur, "MATCH ()-[r]->() RETURN count(r) AS c")
    rels = r[0]["c"] if r else 0
    return {"facts": facts, "current": current, "supersessions": sup,
            "nodes": nodes, "relationships": rels}
