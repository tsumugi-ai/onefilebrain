"""Graph recall over a OneFileBrain Relate store.

Every recall returns an Answer: the structured fields, the traversable
paths that prove them (node-id chains), and a compact text serialization
of exactly the subgraph that was used — that serialization is what would
be handed to an LLM as context, and it is what the benchmark measures.
"""

from dataclasses import dataclass, field

from .model import connect, rows
from .tokens import estimate_tokens


@dataclass
class Answer:
    fields: dict = field(default_factory=dict)
    paths: list = field(default_factory=list)      # list of [node_id, ...]
    context_text: str = ""

    @property
    def context_tokens(self):
        return estimate_tokens(self.context_text)


def _fact_line(f):
    return (f"Fact {f['id']} [{f.get('entity', '?')}.{f['predicate']} = {f['value']}] "
            f"valid {f.get('valid_from') or ''}..{f.get('valid_to') or 'now'}: {f['statement']}")


class Memory:
    def __init__(self, path):
        self.path = path
        self.conn = connect(path)
        self.cur = self.conn.cursor()

    def close(self):
        self.conn.close()

    # -- raw helpers ------------------------------------------------------
    def _facts(self, where, params):
        return rows(self.cur,
                    "MATCH (f:Fact)-[:ABOUT]->(e:Entity) WHERE " + where +
                    " RETURN f.id AS id, f.kind AS kind, f.predicate AS predicate,"
                    " f.value AS value, f.statement AS statement,"
                    " toString(f.valid_from) AS valid_from, toString(f.valid_to) AS valid_to,"
                    " e.id AS entity", params)

    def _episode_of(self, fact_id):
        r = rows(self.cur,
                 "MATCH (f:Fact {id:$fid})-[:RECORDED_IN]->(e:Episode)-[:BY_AGENT]->(a:Agent)"
                 " RETURN e.id AS episode, e.title AS title, toString(e.date) AS date, a.id AS agent",
                 {"fid": fact_id})
        return r[0] if r else {}

    def _decider_of(self, fact_id):
        r = rows(self.cur,
                 "MATCH (f:Fact {id:$fid})-[:DECIDED_BY]->(p:Person) RETURN p.name AS name",
                 {"fid": fact_id})
        return r[0]["name"] if r else None

    def _enrich(self, ans, fact):
        ep = self._episode_of(fact["id"])
        decider = self._decider_of(fact["id"])
        ans.fields.update({
            "value": fact["value"], "fact_id": fact["id"],
            "episode": ep.get("episode"), "agent": ep.get("agent"),
            "decided_by": decider,
        })
        lines = [_fact_line({**fact, "entity": fact["entity"]})]
        if ep:
            lines.append(f"  recorded in Episode {ep['episode']} ({ep['date']}) by agent {ep['agent']}")
        if decider:
            lines.append(f"  decided by {decider}")
        ans.context_text = "\n".join(lines)
        ans.paths = [[fact["id"], ep.get("episode", "?")]]
        return ans

    # -- recall operations --------------------------------------------------
    def current_fact(self, entity, predicate):
        """The fact about (entity, predicate) that is valid now."""
        found = self._facts(
            "e.id = $entity AND f.predicate = $pred AND f.valid_to IS NULL",
            {"entity": entity, "pred": predicate})
        ans = Answer()
        if found:
            self._enrich(ans, found[0])
        return ans

    def fact_as_of(self, entity, predicate, on_date):
        """Bi-temporal recall: the fact valid on a given date."""
        found = self._facts(
            "e.id = $entity AND f.predicate = $pred AND f.valid_from <= date($d)"
            " AND (f.valid_to IS NULL OR f.valid_to > date($d))",
            {"entity": entity, "pred": predicate, "d": on_date})
        ans = Answer()
        if found:
            self._enrich(ans, found[0])
        return ans

    def history(self, entity, predicate):
        """Full supersession chain for (entity, predicate), newest first."""
        chain = rows(self.cur,
                     "MATCH (f:Fact)-[:ABOUT]->(e:Entity)"
                     " WHERE e.id = $entity AND f.predicate = $pred"
                     " RETURN f.id AS id, f.value AS value,"
                     " toString(f.valid_from) AS valid_from, toString(f.valid_to) AS valid_to"
                     " ORDER BY f.valid_from DESC",
                     {"entity": entity, "pred": predicate})
        ans = Answer(fields={"chain": [c["id"] for c in chain],
                             "values": [c["value"] for c in chain]})
        ans.context_text = "\n".join(
            f"Fact {c['id']} = {c['value']} (valid {c['valid_from']}..{c['valid_to'] or 'now'})"
            for c in chain)
        ans.paths = [[c["id"] for c in chain]]
        return ans

    def supersession(self, entity, predicate):
        """Current fact + what it superseded + the recorded reason."""
        ans = self.current_fact(entity, predicate)
        if not ans.fields:
            return ans
        r = rows(self.cur,
                 "MATCH (n:Fact {id:$fid})-[s:SUPERSEDES]->(o:Fact)"
                 " RETURN o.id AS old_id, o.value AS old_value, s.reason AS reason",
                 {"fid": ans.fields["fact_id"]})
        if r:
            ans.fields.update({"superseded_id": r[0]["old_id"],
                               "superseded_value": r[0]["old_value"],
                               "reason": r[0]["reason"]})
            ans.context_text += (f"\n  supersedes Fact {r[0]['old_id']} = {r[0]['old_value']}"
                                 f"\n  reason: {r[0]['reason']}")
            ans.paths.append([ans.fields["fact_id"], r[0]["old_id"]])
        return ans

    def depends_on(self, fact_id, transitive=False):
        """Facts the given fact was based on (direct, or the full closure)."""
        rel = "DEPENDS_ON*1.." if transitive else "DEPENDS_ON"
        r = rows(self.cur,
                 f"MATCH (f:Fact {{id:$fid}})-[:{rel}]->(d:Fact)"
                 " RETURN DISTINCT d.id AS id, d.value AS value, d.predicate AS predicate",
                 {"fid": fact_id})
        ans = Answer(fields={"depends_on": sorted(x["id"] for x in r)})
        ans.context_text = "\n".join(
            [f"Fact {fact_id} depends on:"] +
            [f"  Fact {x['id']} [{x['predicate']} = {x['value']}]" for x in r])
        ans.paths = [[fact_id, x["id"]] for x in r]
        return ans

    def impact(self, fact_id):
        """Everything that transitively depends on a fact: what breaks /
        must be revisited if this fact changes."""
        r = rows(self.cur,
                 "MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:$fid})"
                 " RETURN DISTINCT d.id AS id, d.value AS value, d.predicate AS predicate",
                 {"fid": fact_id})
        ans = Answer(fields={"impacted": sorted(x["id"] for x in r)})
        ans.context_text = "\n".join(
            [f"Facts depending on {fact_id}:"] +
            [f"  Fact {x['id']} [{x['predicate']} = {x['value']}]" for x in r])
        ans.paths = [[x["id"], fact_id] for x in r]
        return ans

    def contradictions(self, on_date=None):
        """Contradiction pairs. With on_date, only pairs whose validity
        windows both cover that date (i.e. the conflict was open then)."""
        r = rows(self.cur,
                 "MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact)"
                 " WHERE a.id < b.id"
                 " RETURN a.id AS a, b.id AS b, a.value AS av, b.value AS bv,"
                 " toString(a.valid_from) AS a_from, toString(a.valid_to) AS a_to,"
                 " toString(b.valid_from) AS b_from, toString(b.valid_to) AS b_to", {})
        pairs = []
        for row in r:
            if on_date:
                def covers(frm, to):
                    return frm <= on_date and (to is None or to > on_date)
                if not (covers(row["a_from"], row["a_to"]) and covers(row["b_from"], row["b_to"])):
                    continue
            pairs.append(row)
        ans = Answer(fields={"pairs": [[p["a"], p["b"]] for p in pairs]})
        ans.context_text = "\n".join(
            f"CONTRADICTION: Fact {p['a']} = {p['av']}  vs  Fact {p['b']} = {p['bv']}"
            for p in pairs)
        ans.paths = [[p["a"], p["b"]] for p in pairs]
        return ans

    def fact_source(self, fact_id):
        """Provenance of one fact: its source note (where a judge can
        verify it), the episode that recorded it, and the agent that ran
        that episode. Facts without a source note return source=None."""
        r = rows(self.cur,
                 "MATCH (f:Fact {id:$fid})-[:RECORDED_IN]->(e:Episode)-[:BY_AGENT]->(a:Agent)"
                 " RETURN f.source AS source, e.id AS episode, a.id AS agent",
                 {"fid": fact_id})
        ans = Answer()
        if r:
            ans.fields = {"fact_id": fact_id, "source": r[0]["source"],
                          "episode": r[0]["episode"], "agent": r[0]["agent"]}
            ans.context_text = (f"Fact {fact_id} recorded in Episode {r[0]['episode']} "
                                f"by agent {r[0]['agent']}; source: {r[0]['source']}")
            ans.paths = [[fact_id, r[0]["episode"]]]
        return ans

    def fact_status(self, fact_id):
        """Is this fact current, superseded, or retracted — and by what?"""
        r = rows(self.cur,
                 "MATCH (f:Fact {id:$fid}) RETURN f.value AS value,"
                 " toString(f.valid_to) AS valid_to", {"fid": fact_id})
        ans = Answer()
        if not r:
            return ans
        status = "current" if r[0]["valid_to"] is None else "superseded"
        by = rows(self.cur,
                  "MATCH (n:Fact)-[:SUPERSEDES]->(f:Fact {id:$fid})"
                  " RETURN n.id AS by_id, n.kind AS by_kind", {"fid": fact_id})
        ans.fields = {"status": status, "value": r[0]["value"]}
        if by:
            ans.fields["superseded_by"] = by[0]["by_id"]
            if by[0]["by_kind"] == "correction":
                ans.fields["status"] = "retracted"
        ans.context_text = (f"Fact {fact_id} = {r[0]['value']} is {ans.fields['status']}"
                            + (f" (by Fact {by[0]['by_id']})" if by else ""))
        ans.paths = [[fact_id] + ([by[0]["by_id"]] if by else [])]
        return ans
