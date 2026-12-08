# Worklog — Project Lantern (graph memory)

- Query: `python3 mcp_call.py schema` — Takeaway: Graph has Fact (id, predicate, value, statement, valid_from, valid_to, conflict_group), Entity, Episode, Person; Fact links ABOUT, RECORDED_IN, DECIDED_BY, DEPENDS_ON, SUPERSEDES, CONTRADICTS.
- Query: `MATCH (f:Fact) RETURN f.id, f.kind, f.predicate, f.value, f.statement, f.valid_from, f.valid_to, f.conflict_group ORDER BY f.id` — Takeaway: 36 facts f01–f36; current values include CockroachDB, magic link + passkeys, usage-based EUR 0.40 per invoice, Hetzner + Coolify, EUR + USD.
- Query: `MATCH (f:Fact)-[r:SUPERSEDES]->(old:Fact) RETURN f.id, old.id, r.reason ORDER BY f.id` — Takeaway: f16 supersedes f02 with reason "Load test f15: p99 820 ms on PostgreSQL breached the latency budget; multi-region writes needed."; f32 supersedes/retracts f31.
- Query: `MATCH (f:Fact)-[:DECIDED_BY]->(p:Person) RETURN f.id, p.id, p.name, p.role ORDER BY f.id` — Takeaway: f16 (CockroachDB) decided by Ken Watanabe; f22 (pricing) decided by Mara Lindqvist.
- Query: `MATCH (f:Fact)-[:RECORDED_IN]->(e:Episode) RETURN f.id, e.id, e.title, e.date ORDER BY f.id` — Takeaway: f16 recorded in e5 "Load-test fallout"; f22 recorded in e7 "Pricing pivot".
- Query: `MATCH (f:Fact)-[:DEPENDS_ON]->(d:Fact) RETURN f.id, d.id ORDER BY f.id, d.id` — Takeaway: Direct dependency edges mapped, e.g. f07->f05, f08->f07, f14->f05, f36->f08/f30.
- Query: `MATCH (f:Fact)-[r:CONTRADICTS]->(o:Fact) RETURN f.id, o.id, r.group, f.valid_to, o.valid_to ORDER BY f.id` — Takeaway: Only contradiction is f31 CONTRADICTS f11 (group discount_percent); f31 has valid_to 2026-05-12, so it is closed/retracted.
- Query: `MATCH (f:Fact)-[:ABOUT]->(e:Entity) RETURN f.id, e.id, e.name, e.kind ORDER BY f.id` — Takeaway: Disambiguates predicates by entity: f16 is ABOUT Database, f23 (Typesense) is ABOUT Search, so the database answer is CockroachDB, not Typesense.
- Query: `MATCH (f:Fact) WHERE f.valid_to IS NULL RETURN f.id, f.predicate, f.value ORDER BY f.id` — Takeaway: Current facts confirm t1/t5/t7 current values (f16, f19, f22, f26, f30, f04, f28, f34, f35).
- Query: `MATCH (f:Fact) WHERE f.valid_from <= '2026-03-01' AND (f.valid_to IS NULL OR f.valid_to > '2026-03-01') RETURN ...` — Takeaway: Returned no rows (valid_from/valid_to are Temporal, string comparison does not work in this store); retried with date() below.
- Query: `MATCH (f:Fact)-[:DEPENDS_ON*1..]->(d:Fact {id:'f05'}) RETURN DISTINCT f.id ORDER BY f.id` — Takeaway: Facts transitively depending on f05 are f07, f08, f14, f36 — these are the t6 impacted facts.
- Query: `MATCH (f:Fact) WHERE f.valid_from <= date('2026-03-01') AND (f.valid_to IS NULL OR f.valid_to > date('2026-03-01')) RETURN f.id, f.predicate, f.value ORDER BY f.id` — Takeaway: As of 2026-03-01: hosting Fly.io (f03), auth email + password (f06), pricing per-seat EUR 12/month (f10).
- Query: `MATCH (a:Fact)-[:CONTRADICTS]->(b:Fact) WHERE a.valid_to IS NULL AND b.valid_to IS NULL RETURN a.id, b.id` — Takeaway: No rows — no contradiction is currently open (as of 2026-05-19 / current), so t7 open_contradiction = no.
- Query: `MATCH (e:Episode) RETURN e.id, e.n, e.title, e.date, e.summary ORDER BY e.n` — Takeaway: Episode titles/dates confirmed: e5 "Load-test fallout" (2026-03-03), e7 "Pricing pivot" (2026-04-07), e10 "Correction" confirms the poisoned discount fact was retracted.

## Notes on gaps
- Nothing required by the 7 tasks was missing from the graph; all answers are supported by fact values, SUPERSEDES reasons, DECIDED_BY, RECORDED_IN, DEPENDS_ON and CONTRADICTS edges above.
