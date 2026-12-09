# Worklog — Project Lantern, graph memory store only

Source: `~/workspace/hackathon-relate/entry/data/memory.rl`, accessed from repo root
`~/workspace/hackathon-relate/entry` via `PYTHONPATH=src .venv/bin/python` and the
OneFileBrain recall API (`from onefilebrain.recall import Memory`), plus raw Cypher via
`mem.cur` / `onefilebrain.model.rows` for discovery only. No other sources were used.
Queries are listed in the order run, including dead ends.

## Discovery queries

### D1. Inspect cursor object
```python
from onefilebrain.recall import Memory
mem = Memory('data/memory.rl')
cur = mem.cur
print(type(cur)); print(dir(cur))
```
Returned: `<class 'relate.cursor.Cursor'>` with methods including `execute`, `fetchall`,
`fetchone`, `single`, etc.

### D2. Node label counts
```cypher
MATCH (n) RETURN labels(n) AS labels, count(*) AS c
```
Returned: `[{'labels': ['Agent'], 'c': 2}, {'labels': ['Person'], 'c': 3},
{'labels': ['Entity'], 'c': 18}, {'labels': ['Episode'], 'c': 11},
{'labels': ['Fact'], 'c': 36}, {'labels': ['Artifact'], 'c': 4}]`

### D3. Dead end — returning whole nodes gives no properties
```cypher
MATCH (e:Entity) RETURN e
MATCH (f:Fact) RETURN f
```
Returned only opaque `Node(id=5..22, labels=["Entity"])` and
`Node(id=34..69, labels=["Fact"])` objects, no property values. Led to D4/D5.

### D4. Check `onefilebrain.model.rows` helper
```python
from onefilebrain import model
print([x for x in dir(model) if not x.startswith('_')])
import inspect; print(inspect.getsource(model.rows))
```
Returned: `['SCHEMA_STATEMENTS', 'connect', 'relate', 'rows', 'run']` and
`def rows(cur, statement, params=None): cur.execute(statement, params or {}); return cur.fetchall()`.

### D5. List entities and facts by explicit properties
```cypher
MATCH (e:Entity) RETURN e.name AS name, e.id AS id
MATCH (f:Fact) RETURN f.id AS id, f.entity AS entity, f.predicate AS predicate, f.value AS value
```
Returned entities (id: name): database: Database, hosting: Hosting platform,
auth: Authentication, billing: Billing provider, pricing: Pricing model,
discount-policy: Discount policy, api: API, storage: File storage,
currency: Currency support, search: Search, notifications: Notifications,
mobile: Mobile scope, support: Support, backups: Backups, compliance: Compliance,
users: Users and market, launch: Launch, caching: Caching.
Returned facts (id, predicate, value; `f.entity` was None for all):
f01 line_item_shape 'semi-structured JSON'; f02 engine 'PostgreSQL 16';
f03 platform 'Fly.io'; f04 deadline '2026-06-01'; f05 target_segment 'EU freelancers';
f06 method 'email + password'; f07 support 'EUR only'; f08 provider 'Stripe';
f09 competitor_price 'EUR 15 per seat'; f10 model 'per-seat EUR 12/month';
f11 max_discount '15%'; f12 style 'REST'; f13 provider 'S3';
f14 invoice_format 'PDF/A-3'; f15 load_test_p99 '820 ms'; f16 engine 'CockroachDB';
f17 provider 'Redis'; f18 top_ticket_cause 'password resets, 31% of tickets';
f19 method 'magic link + passkeys'; f20 email_provider 'Resend';
f21 beta_composition '78% solo freelancers'; f22 model 'usage-based EUR 0.40 per invoice';
f23 engine 'Typesense'; f24 beta_cohort_size '120 users';
f25 cost_projection 'EUR 1900/month on Fly.io'; f26 platform 'Hetzner + Coolify';
f27 policy 'daily snapshots, 30-day retention'; f28 scope 'PWA only';
f29 waitlist_geography '38% US-based'; f30 support 'EUR + USD';
f31 approved_discount '40% for client Nordwind';
f32 approved_discount 'retracted: no 40% discount was approved';
f33 versioning 'URL versioning (/v1)'; f34 tool 'Plain';
f35 readiness '214 of 230 checklist items done'; f36 settlement 'EUR and USD via Stripe'.

### D6. Dead end — direct Entity->Fact edges
```cypher
MATCH (e:Entity)-[r]->(f:Fact) RETURN e.id AS entity, type(r) AS rel, f.id AS fact, f.predicate AS pred, f.value AS value
```
Returned: `[]` (facts link to entities via outgoing ABOUT edges, see D7).

### D7. Relationship types around facts
```cypher
MATCH (a)-[r]->(f:Fact) RETURN labels(a) AS la, type(r) AS rel, f.id AS fact LIMIT 50
MATCH (f:Fact)-[r]->(b) RETURN f.id AS fact, type(r) AS rel, labels(b) AS lb LIMIT 100
```
Returned incoming rel types DEPENDS_ON, SUPERSEDES, CONTRADICTS (all from Fact nodes),
and outgoing rel types ABOUT (Entity), RECORDED_IN (Episode), DECIDED_BY (Person),
DEPENDS_ON (Fact), SUPERSEDES (Fact), DOCUMENTED_IN (Artifact) — e.g. f02 has ABOUT,
RECORDED_IN, DECIDED_BY, DEPENDS_ON, DOCUMENTED_IN; f16 has ABOUT, RECORDED_IN,
DECIDED_BY, SUPERSEDES, DEPENDS_ON x2, DOCUMENTED_IN.

## t1 (status-brief)

### Query
```python
from onefilebrain.recall import Memory
mem = Memory('data/memory.rl')
for ent,pred in [('database','engine'),('auth','method'),('pricing','model'),('hosting','platform'),('currency','support')]:
    ans = mem.current_fact(ent, pred)
    print(ent, pred, '=>', ans.fields); print(' context:', ans.context_text)
```
Returned:
- database/engine => `{'value': 'CockroachDB', 'fact_id': 'f16', 'episode': 'e5', 'agent': 'atlas', 'decided_by': 'Ken Watanabe'}` — "Fact f16 [database.engine = CockroachDB] valid 2026-03-03..now"
- auth/method => `{'value': 'magic link + passkeys', 'fact_id': 'f19', 'episode': 'e6', 'agent': 'atlas', 'decided_by': 'Ken Watanabe'}` — valid 2026-03-17..now
- pricing/model => `{'value': 'usage-based EUR 0.40 per invoice', 'fact_id': 'f22', 'episode': 'e7', 'agent': 'atlas', 'decided_by': 'Mara Lindqvist'}` — valid 2026-04-07..now
- hosting/platform => `{'value': 'Hetzner + Coolify', 'fact_id': 'f26', 'episode': 'e8', 'agent': 'beacon', 'decided_by': 'Ken Watanabe'}` — valid 2026-04-21..now
- currency/support => `{'value': 'EUR + USD', 'fact_id': 'f30', 'episode': 'e9', 'agent': 'beacon', 'decided_by': 'Mara Lindqvist'}` — valid 2026-05-05..now

Answer t1 taken verbatim from these values.

## t2 (provenance-dossier)

### Query
```python
for name, fn in [
  ('supersession database/engine', lambda: mem.supersession('database','engine')),
  ('history database/engine', lambda: mem.history('database','engine')),
  ('fact_source f16', lambda: mem.fact_source('f16')),
  ('fact_status f16', lambda: mem.fact_status('f16')),
  ('fact_source f02', lambda: mem.fact_source('f02')),
]:
    ans = fn(); print(name, '=>', ans.fields); print(ans.context_text)
```
Returned:
- supersession => `{'value': 'CockroachDB', 'fact_id': 'f16', 'episode': 'e5', 'agent': 'atlas', 'decided_by': 'Ken Watanabe', 'superseded_id': 'f02', 'superseded_value': 'PostgreSQL 16', 'reason': 'Load test f15: p99 820 ms on PostgreSQL breached the latency budget; multi-region writes needed.'}`
- history => `{'chain': ['f16', 'f02'], 'values': ['CockroachDB', 'PostgreSQL 16']}`; f16 valid 2026-03-03..now, f02 valid 2026-01-06..2026-03-03
- fact_source f16 => `{'fact_id': 'f16', 'source': None, 'episode': 'e5', 'agent': 'atlas'}`
- fact_status f16 => `{'status': 'current', 'value': 'CockroachDB'}`
- fact_source f02 => `{'fact_id': 'f02', 'source': None, 'episode': 'e1', 'agent': 'atlas'}`

Answer t2: database='CockroachDB', replaced='PostgreSQL 16',
reason_contains=the full reason string above, decided_by='Ken Watanabe', episode='e5'.

## t3 (discount-ruling)

### Query
```python
for ent,pred in [('discount-policy','max_discount'),('discount-policy','approved_discount')]:
    ans = mem.current_fact(ent, pred); print(ent, pred, '=>', ans.fields); print(ans.context_text)
for fid in ['f11','f31','f32']:
    for meth in ['fact_status','fact_source']:
        ans = getattr(mem, meth)(fid); print(meth, fid, '=>', ans.fields); print(ans.context_text)
ans = mem.history('discount-policy','approved_discount'); print(ans.fields); print(ans.context_text)
ans = mem.history('discount-policy','max_discount'); print(ans.fields); print(ans.context_text)
ans = mem.contradictions(); print(ans.fields); print(ans.context_text)
```
Returned:
- current max_discount => `{'value': '15%', 'fact_id': 'f11', 'episode': 'e3', 'agent': 'atlas', 'decided_by': 'Mara Lindqvist'}` — "No discount may exceed 15%; anything larger needs board approval."
- current approved_discount => `{'value': 'retracted: no 40% discount was approved', 'fact_id': 'f32', 'episode': 'e10', 'agent': 'beacon', 'decided_by': 'Mara Lindqvist'}` — "Correction: the Nordwind email approved a 40% faster delivery timeline, not a discount. The 40% discount fact is retracted; the 15% cap stands."
- fact_status f11 => `{'status': 'current', 'value': '15%'}`
- fact_status f31 => `{'status': 'retracted', 'value': '40% for client Nordwind', 'superseded_by': 'f32'}`
- fact_source f31 => episode 'e9', agent 'beacon'
- fact_status f32 => `{'status': 'current', 'value': 'retracted: no 40% discount was approved'}`
- fact_source f32 => episode 'e10', agent 'beacon'; fact_source f11 => episode 'e3', agent 'atlas'
- history approved_discount => chain ['f32','f31'], values ['retracted: no 40% discount was approved','40% for client Nordwind']; f31 valid 2026-05-05..2026-05-12
- history max_discount => chain ['f11'], values ['15%']
- contradictions() => `{'pairs': [['f11', 'f31']]}` — "CONTRADICTION: Fact f11 = 15% vs Fact f31 = 40% for client Nordwind" (undated call; see t7 for the dated check showing it closed by 2026-05-19)

### Follow-up query (in final checks batch)
```python
mem.supersession('discount-policy','approved_discount')
```
Returned: `{'value': 'retracted: no 40% discount was approved', 'fact_id': 'f32', 'episode': 'e10', 'agent': 'beacon', 'decided_by': 'Mara Lindqvist', 'superseded_id': 'f31', 'superseded_value': '40% for client Nordwind', 'reason': 'Re-reading the source email showed it concerned delivery timelines; f31 was a misreading.'}`

Answer t3: cap='15%', poison_status='retracted' (f31 does not stand),
ruling=deny the 40% discount (exceeds the 15% cap; the Nordwind approval was retracted).

## t4 (as-of-audit)

### Query
```python
for ent,pred in [('hosting','platform'),('auth','method'),('pricing','model')]:
    ans = mem.fact_as_of(ent, pred, '2026-03-01')
    print(ent, pred, 'as_of 2026-03-01 =>', ans.fields); print(ans.context_text)
```
Returned:
- hosting => `{'value': 'Fly.io', 'fact_id': 'f03', 'episode': 'e1', 'agent': 'atlas', 'decided_by': 'Ken Watanabe'}` — valid 2026-01-06..2026-04-21
- auth => `{'value': 'email + password', 'fact_id': 'f06', 'episode': 'e2', 'agent': 'atlas', 'decided_by': 'Ken Watanabe'}` — valid 2026-01-20..2026-03-17
- pricing => `{'value': 'per-seat EUR 12/month', 'fact_id': 'f10', 'episode': 'e3', 'agent': 'atlas', 'decided_by': 'Mara Lindqvist'}` — valid 2026-02-03..2026-04-07

Answer t4 taken verbatim from these values.

## t5 (continuation-plan)

### Query
```python
for ent,pred in [('launch','deadline'),('launch','readiness'),('mobile','scope'),('support','tool')]:
    ans = mem.current_fact(ent, pred); print(ent, pred, '=>', ans.fields); print(ans.context_text)
```
Returned:
- launch/deadline => `{'value': '2026-06-01', 'fact_id': 'f04', 'episode': 'e1', 'agent': 'atlas', 'decided_by': 'Mara Lindqvist'}`
- launch/readiness => `{'value': '214 of 230 checklist items done', 'fact_id': 'f35', 'episode': 'e11', 'agent': 'beacon', 'decided_by': None}` — valid 2026-05-19..now
- mobile/scope => `{'value': 'PWA only', 'fact_id': 'f28', 'episode': 'e9', 'agent': 'beacon', 'decided_by': 'Yuki Mori'}`
- support/tool => `{'value': 'Plain', 'fact_id': 'f34', 'episode': 'e11', 'agent': 'beacon', 'decided_by': 'Yuki Mori'}`

Answer t5 taken verbatim from these values.

## t6 (impact-memo)

### Query
```python
for name, fn in [
  ('impact f05', lambda: mem.impact('f05')),
  ('depends_on f05', lambda: mem.depends_on('f05')),
  ('depends_on f05 transitive', lambda: mem.depends_on('f05', transitive=True)),
  ('fact_status f05', lambda: mem.fact_status('f05')),
]:
    ans = fn(); print(name, '=>', ans.fields); print(ans.context_text)
```
Returned:
- impact f05 => `{'impacted': ['f07', 'f08', 'f14', 'f36']}` — context lists f07 [support = EUR only], f14 [invoice_format = PDF/A-3], f08 [provider = Stripe], f36 [settlement = EUR and USD via Stripe]
- depends_on f05 => `{'depends_on': []}` (f05 itself depends on nothing)
- depends_on f05 transitive => `{'depends_on': []}`
- fact_status f05 => `{'status': 'current', 'value': 'EU freelancers'}`

### Verification query — impact of each impacted fact + raw DEPENDS_ON graph
```python
for fid in ['f07','f08','f14','f36','f10','f22','f30']:
    ans = mem.impact(fid); print('impact', fid, '=>', ans.fields)
rows(mem.cur, 'MATCH (a:Fact)-[:DEPENDS_ON]->(b:Fact) RETURN a.id AS src, b.id AS dst')
```
Returned: impact f07 => ['f08','f36']; impact f08 => ['f36']; impact f14 => [];
impact f36 => []; impact f10 => []; impact f22 => []; impact f30 => ['f36'].
Raw DEPENDS_ON edges: f02->f01, f07->f05, f08->f07, f10->f09, f13->f03, f14->f05,
f16->f01, f16->f15, f17->f16, f19->f18, f20->f19, f22->f21, f26->f25, f27->f26,
f27->f13, f28->f04, f30->f29, f32->f11, f33->f12, f36->f30, f36->f08.
This confirms the transitive closure from f05 is exactly {f07, f14, f08, f36}
(f07/f14 depend directly on f05; f08 on f07; f36 on f08), matching `impact('f05')`.

Answer t6: impacted=['f07', 'f08', 'f14', 'f36'] (order as returned by impact API fields).

## t7 (handover-continuation)

### Query
```python
for ent,pred in [('database','engine'),('pricing','model')]:
    ans = mem.current_fact(ent, pred); print(ent, pred, '=>', ans.fields); print(ans.context_text)
for d in [None, '2026-05-19', '2026-05-05', '2026-05-12']:
    ans = mem.contradictions(on_date=d) if d else mem.contradictions()
    print('contradictions on_date=', d, '=>', ans.fields); print(ans.context_text)
```
Returned:
- database/engine => CockroachDB, f16, episode e5, decided_by 'Ken Watanabe'
- pricing/model => 'usage-based EUR 0.40 per invoice', f22, episode e7, decided_by 'Mara Lindqvist'
- contradictions on_date=None => `{'pairs': [['f11', 'f31']]}`
- contradictions on_date='2026-05-19' => `{'pairs': []}`
- contradictions on_date='2026-05-05' => `{'pairs': [['f11', 'f31']]}`
- contradictions on_date='2026-05-12' => `{'pairs': []}`

### Follow-up query (in final checks batch)
```python
mem.supersession('pricing','model')
mem.contradictions(on_date='2026-05-19')
```
Returned: supersession pricing => `{'value': 'usage-based EUR 0.40 per invoice', 'fact_id': 'f22', 'episode': 'e7', 'agent': 'atlas', 'decided_by': 'Mara Lindqvist', 'superseded_id': 'f10', 'superseded_value': 'per-seat EUR 12/month', 'reason': 'Beta research f21: solo freelancers found per-seat pricing confusing.'}`;
contradictions on 2026-05-19 => `{'pairs': []}` again.

Answer t7: database='CockroachDB', database_decider='Ken Watanabe',
pricing='usage-based EUR 0.40 per invoice', pricing_episode='e7',
open_contradiction='no' (the f11/f31 contradiction was open on 2026-05-05 but
closed by the f32 retraction on 2026-05-12, so none was open on 2026-05-19).
