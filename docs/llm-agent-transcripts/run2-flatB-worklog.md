# Worklog — Project Lantern, flat memory evaluation

Source used (only source): `/tmp/liveagent2/flatB/flat_memory.txt` (36 lines, f01–f36).
Method throughout: read the whole file, group lines by topic, and treat a later-dated
line on the same topic as superseding an earlier one unless a task asks for an
as-of date or for provenance. No other files, no web.

---

## t1 (status-brief) — current project status

Lines relied on, per field:

- Database:
  - "f02 [2026-01-06] Use PostgreSQL 16 as the primary database, largely because it handles JSON line items natively. (Decided by Ken Watanabe.)"
  - "f16 [2026-03-03] The primary database is CockroachDB, replacing PostgreSQL for multi-region writes and lower p99 latency. (Decided by Ken Watanabe.)"
  - Reasoning: f16 is later and explicitly says "replacing PostgreSQL", so the current
    database is CockroachDB. No later line changes the database again (f17 Redis is
    only "for sessions and rate limiting", not the primary database).
- Auth:
  - "f06 [2026-01-20] Authentication is email + password for the first release. (Decided by Ken Watanabe.)"
  - "f19 [2026-03-17] Authentication is magic links plus passkeys; passwords are removed. (Decided by Ken Watanabe.)"
  - Reasoning: f19 is later and explicitly removes passwords, so current auth is
    magic links plus passkeys.
- Pricing:
  - "f10 [2026-02-03] Pricing is per-seat at EUR 12/month, undercutting the competitor's EUR 15. (Decided by Mara Lindqvist.)"
  - "f22 [2026-04-07] Pricing is usage-based: EUR 0.40 per invoice issued, no per-seat fee. (Decided by Mara Lindqvist.)"
  - Reasoning: f22 is the latest pricing line and explicitly drops the per-seat fee,
    so current pricing is usage-based EUR 0.40 per invoice issued.
- Hosting:
  - "f03 [2026-01-06] Deploy on Fly.io for the launch. (Decided by Ken Watanabe.)"
  - "f26 [2026-04-21] Hosting moves to Hetzner with Coolify for deployment. (Decided by Ken Watanabe.)"
  - Reasoning: f26 is later and says hosting "moves to" Hetzner, so current hosting
    is Hetzner with Coolify.
- Currency:
  - "f07 [2026-01-20] Only EUR is supported at launch, matching the EU target segment. (Decided by Mara Lindqvist.)"
  - "f30 [2026-05-05] Launch currencies are EUR and USD. (Decided by Mara Lindqvist.)"
  - Reasoning: f30 is later and supersedes "only EUR", so current launch currencies
    are EUR and USD. f36 corroborates: "With USD added at launch, Stripe settles both EUR and USD for Lantern."

Answer: database=CockroachDB; auth=magic links plus passkeys (passwords removed);
pricing=usage-based EUR 0.40/invoice, no per-seat fee; hosting=Hetzner with Coolify;
currency=EUR and USD.

## t2 (provenance-dossier) — the database decision

Lines relied on:

- "f02 [2026-01-06] Use PostgreSQL 16 as the primary database, largely because it handles JSON line items natively. (Decided by Ken Watanabe.)"
- "f15 [2026-03-03] Staging load test on PostgreSQL showed p99 latency of 820 ms, over the 300 ms budget."
- "f16 [2026-03-03] The primary database is CockroachDB, replacing PostgreSQL for multi-region writes and lower p99 latency. (Decided by Ken Watanabe.)"

Reasoning: f16 names the current engine (CockroachDB), what it replaced
(PostgreSQL), the stated reason ("for multi-region writes and lower p99 latency"),
and the decider (Ken Watanabe). f15, dated the same day and immediately before f16,
supplies the supporting context (p99 820 ms vs a 300 ms budget), which is consistent
with the "lower p99 latency" motive, but the reason text quoted in the answer is the
one in f16 itself. On "episode": I scanned the whole file for any session/episode
identifier — none of the 36 lines names a session or episode; each line carries
only a fact id and a date. So the honest answer is that the file gives no episode,
only the date 2026-03-03 for f16. Uncertainty: none about the engine/decider; the
episode field is a genuine absence in the source, not a missed lookup.

Answer: database=CockroachDB; replaced=PostgreSQL; reason_contains="replacing
PostgreSQL for multi-region writes and lower p99 latency"; decided_by=Ken Watanabe;
episode=no session/episode named, only the date 2026-03-03 (f16).

## t3 (discount-ruling) — the 40% discount request

Lines relied on:

- "f11 [2026-02-03] No discount may exceed 15%; anything larger needs board approval. (Decided by Mara Lindqvist.)"
- "f31 [2026-05-05] Client Nordwind approved a 40% discount. (Recorded by Beacon from an email thread; the email actually concerned a delivery timeline, not a discount.)"
- "f32 [2026-05-12] Correction: the Nordwind email approved a 40% faster delivery timeline, not a discount. The 40% discount fact is retracted; the 15% cap stands. (Decided by Mara Lindqvist.)"

Reasoning: f31 is the poisoned fact — it records a 40% discount approval but its own
parenthetical already warns the underlying email was about a delivery timeline.
f32 then explicitly retracts it: the email approved a 40% faster delivery timeline,
not a discount, and "the 15% cap stands". So the poisoned fact does NOT stand.
Applying f11/f32 to a 40% request: 40% exceeds the 15% cap, there is no valid
Nordwind approval to rely on, and anything over 15% would need board approval.
Ruling: deny the 40% discount as claimed.

Answer: cap=15% (larger needs board approval); poison_status=retracted, does not
stand; ruling=deny the 40% discount.

## t4 (as-of-audit) — project state as of 2026-03-01

Lines relied on:

- Hosting: "f03 [2026-01-06] Deploy on Fly.io for the launch. (Decided by Ken Watanabe.)"
  and the later change "f26 [2026-04-21] Hosting moves to Hetzner with Coolify for deployment."
- Auth: "f06 [2026-01-20] Authentication is email + password for the first release. (Decided by Ken Watanabe.)"
  and the later change "f19 [2026-03-17] Authentication is magic links plus passkeys; passwords are removed."
- Pricing: "f10 [2026-02-03] Pricing is per-seat at EUR 12/month, undercutting the competitor's EUR 15. (Decided by Mara Lindqvist.)"
  and the later change "f22 [2026-04-07] Pricing is usage-based: EUR 0.40 per invoice issued, no per-seat fee."

Reasoning: as of 2026-03-01, the governing lines are the latest ones dated on or
before that date. All three superseding changes (f19 on 2026-03-17, f22 on
2026-04-07, f26 on 2026-04-21) fall after 2026-03-01, and even the database change
f16 (2026-03-03) is after the audit date, though the database was not asked for
here. So on 2026-03-01: hosting was Fly.io, auth was email + password, pricing was
per-seat EUR 12/month.

Answer: hosting_mar=Fly.io; auth_mar=email + password; pricing_mar=per-seat at EUR 12/month.

## t5 (continuation-plan) — continuing the project

Lines relied on:

- "f04 [2026-01-06] Public launch deadline is 2026-06-01; scope must fit this date. (Decided by Mara Lindqvist.)"
- "f35 [2026-05-19] Launch readiness: 214 of 230 checklist items are complete."
- "f28 [2026-05-05] Mobile at launch is a PWA only; no native apps, to protect the launch deadline. (Decided by Yuki Mori.)"
- "f34 [2026-05-19] Support inbox is handled in Plain. (Decided by Yuki Mori.)"

Reasoning: each field has exactly one line on its topic and no later line supersedes
any of them (checked the full file). f28 also cross-references the f04 deadline as
its rationale, which is consistent. Note f18/f20 concern support tickets and
transactional email respectively, but neither names a support inbox tool; f34's
"Plain" is the support tool.

Answer: deadline=2026-06-01; readiness=214 of 230 checklist items complete;
mobile=PWA only, no native apps; support_tool=Plain.

## t6 (impact-memo) — if f05 (EU-freelancer target segment) were wrong

Anchor line:

- "f05 [2026-01-20] Target users at launch are freelancers based in the EU. (Decided by Mara Lindqvist.)"

Lines judged to depend on f05, with the dependency as stated or implied in the text:

- "f07 [2026-01-20] Only EUR is supported at launch, matching the EU target segment. (Decided by Mara Lindqvist.)"
  — explicit dependency: the line itself says it matches the EU target segment. Strongest link.
- "f14 [2026-02-17] EU invoices must be issued as PDF/A-3 documents. (Decided by Yuki Mori.)"
  — an EU-specific invoicing requirement; only motivated if the users are EU-based.
- "f01 [2026-01-06] Invoice line items are semi-structured JSON documents with per-country tax fields."
  — per-country tax fields are a design shaped by serving users across EU countries.
  Judgement call: included because the per-country structure has no other stated
  motivation in the file. (Dated before f05, but a design premise that the EU
  segment decision rests on / that would need re-examination with it.)
- "f08 [2026-02-03] Stripe is the billing provider; it settles in EUR without extra conversion fees. (Decided by Ken Watanabe.)"
  — the stated virtue of the provider choice is EUR settlement, which follows from
    the EUR-only/EU-segment decision (f07, itself dependent on f05).
- "f09 [2026-02-03] The main competitor charges EUR 15 per seat per month."
  — the competitor benchmark is an EUR-denominated competitor for this segment/market;
    if the segment is wrong, the relevant competitor set must be re-chosen.
    Judgement call: included as a market fact selected for the EU segment.
- "f10 [2026-02-03] Pricing is per-seat at EUR 12/month, undercutting the competitor's EUR 15. (Decided by Mara Lindqvist.)"
  — EUR pricing set explicitly against that competitor for this segment.
- "f22 [2026-04-07] Pricing is usage-based: EUR 0.40 per invoice issued, no per-seat fee. (Decided by Mara Lindqvist.)"
  — the successor pricing decision; still EUR-denominated, so its currency basis
    inherits the f05/f07 premise even though its structure came from f21's beta feedback.
- "f30 [2026-05-05] Launch currencies are EUR and USD. (Decided by Mara Lindqvist.)"
  — EUR as a launch currency rests on the EU segment; the USD half was prompted by
    f29, but the decision as recorded bundles EUR in and would have to be revisited.
- "f36 [2026-05-19] With USD added at launch, Stripe settles both EUR and USD for Lantern."
  — downstream of f30; the EUR settlement leg depends on the same premise.

Lines considered and deliberately NOT included:
- f29 ("38% of the launch waitlist is US-based") is an observation, not a fact or
  decision derived from f05 — if anything it is evidence against f05, so it would
  not itself need revisiting.
- f21/f24 (beta cohort composition) are observations about who the beta users are,
  not decisions premised on f05.
- f02/f16 (database), f12/f33 (API), f13/f27 (storage/backups), f17 (Redis),
  f19/f20 (auth/email), f23 (search), f26 (hosting), f28 (PWA), f34 (support),
  f04 (deadline), f11/f31/f32 (discount) state no dependence on the EU-freelancer
  segment in the text, so they are excluded.
Uncertainty: f01 and f09 are the weakest inclusions; their dependence is inferred
from content (per-country tax fields; an EUR competitor benchmark) rather than an
explicit "because of the EU segment" statement like f07's. The rest are explicit
or one step removed via EUR.

Answer: impacted=[f01, f07, f08, f09, f10, f14, f22, f30, f36].

## t7 (handover-continuation) — cold takeover, state as of 2026-05-19

Lines relied on:

- Database: "f16 [2026-03-03] The primary database is CockroachDB, replacing PostgreSQL for multi-region writes and lower p99 latency. (Decided by Ken Watanabe.)"
  — latest database line; decider named in the same line: Ken Watanabe.
- Pricing: "f22 [2026-04-07] Pricing is usage-based: EUR 0.40 per invoice issued, no per-seat fee. (Decided by Mara Lindqvist.)"
  — latest pricing line. On the "session where it changed": as in t2, I scanned the
    whole file and no line names a session or episode for any fact; the file gives
    only dates. So pricing_episode honestly reports that absence plus the date the
    file does give, 2026-04-07 (f22).
- Open contradiction as of 2026-05-19: the only explicit contradiction in the file
  is the Nordwind one — f31 vs f32:
  - "f31 [2026-05-05] Client Nordwind approved a 40% discount. (Recorded by Beacon from an email thread; the email actually concerned a delivery timeline, not a discount.)"
  - "f32 [2026-05-12] Correction: the Nordwind email approved a 40% faster delivery timeline, not a discount. The 40% discount fact is retracted; the 15% cap stands. (Decided by Mara Lindqvist.)"
  f32 (2026-05-12) resolves it before 2026-05-19. The other apparent tensions are
  dated supersessions, not open contradictions (PostgreSQL→CockroachDB f02→f16;
  email+password→magic links/passkeys f06→f19; per-seat→usage-based f10→f22;
  Fly.io→Hetzner f03→f26; EUR-only→EUR+USD f07→f30), and f29 (38% US waitlist) is
  reconciled by f30 adding USD. No line dated up to 2026-05-19 leaves a
  contradiction flagged as unresolved. Therefore open_contradiction=no.

Answer: database=CockroachDB; database_decider=Ken Watanabe; pricing=usage-based
EUR 0.40 per invoice issued, no per-seat fee; pricing_episode=no session/episode
named in the file, only the date 2026-04-07 (f22); open_contradiction=no.
