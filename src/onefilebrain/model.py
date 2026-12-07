"""Graph model for OneFileBrain agent memory.

Node labels
-----------
Agent    {id, name, kind}                 an agent harness that writes/reads memory
Person   {id, name, role}                  a human on the project
Episode  {id, n, date, title, summary}     one work session (transaction-time anchor)
Entity   {id, name, kind}                  a topic/component the memory is about
Fact     {id, kind, predicate, value, statement,
          valid_from, valid_to,           bi-temporal validity window
          recorded_at,                    transaction time (= episode date)
          conflict_group, value_num}      optional integrity-check slot
Artifact {id, name, kind}                  a document/report produced by an episode

Relationships
-------------
(Fact)-[:ABOUT]->(Entity)                  what the fact is about
(Fact)-[:RECORDED_IN]->(Episode)           provenance: the session that wrote it
(Episode)-[:BY_AGENT]->(Agent)             which harness ran that session
(Episode)-[:INVOLVES]->(Person)
(Fact)-[:DECIDED_BY]->(Person)             provenance: who decided / reported it
(Fact)-[:DEPENDS_ON]->(Fact)               rationale chain
(new)-[:SUPERSEDES {reason}]->(old)        replacement; closes the old fact's window
(Fact)-[:CONTRADICTS]->(Fact)              derived by the integrity check:
                                           same conflict_group, overlapping
                                           validity windows, different values
(Fact)-[:DOCUMENTED_IN]->(Artifact)
(Artifact)-[:PRODUCED_IN]->(Episode)

Design rule: a fact is *current* iff valid_to IS NULL. Supersession closes
the predecessor's window instead of deleting it, so history, provenance and
as-of queries keep working. Overlap of two open windows in one conflict
group is exactly what a contradiction means in this model.
"""

import relate

SCHEMA_STATEMENTS = [
    "CREATE CONSTRAINT fact_id IF NOT EXISTS FOR (f:Fact) REQUIRE f.id IS UNIQUE",
    "CREATE CONSTRAINT episode_id IF NOT EXISTS FOR (e:Episode) REQUIRE e.id IS UNIQUE",
    "CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE",
]


def connect(path, read_only=False):
    """Open a Relate store. read_only maps to a read-only connection if supported."""
    return relate.connect(path)


def run(cur, statement, params=None):
    cur.execute(statement, params or {})
    try:
        return cur.fetchall()
    except Exception:
        return []


def rows(cur, statement, params=None):
    cur.execute(statement, params or {})
    return cur.fetchall()
