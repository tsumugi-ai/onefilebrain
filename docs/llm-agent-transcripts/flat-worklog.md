# Worklog — Project Lantern (flat memory)

- Read `flat_memory.txt` in full (f01–f36) — established the whole fact pile, in recording order, with later facts superseding/retracting earlier ones by date and wording.
- grep "database|PostgreSQL|CockroachDB" — f02 chose PostgreSQL 16 (2026-01-06); f15 load test p99 820 ms over the 300 ms budget; f16 (2026-03-03) makes CockroachDB current, replacing PostgreSQL, decided by Ken Watanabe.
- grep "Authentication|magic links|password" — f06 email + password (2026-01-20) is superseded by f19 (2026-03-17): magic links plus passkeys, passwords removed.
- grep "Pricing|per-seat|usage-based" — f10 per-seat EUR 12/month (2026-02-03) is superseded by f22 (2026-04-07): usage-based EUR 0.40 per invoice issued, no per-seat fee.
- grep "Fly.io|Hetzner|Hosting|Deploy" — f03 Fly.io (2026-01-06) is superseded by f26 (2026-04-21): hosting moves to Hetzner with Coolify; f25 is the Fly.io cost projection prompting it.
- grep "currenc|EUR|USD" — f07 EUR-only (matching the EU segment) is superseded by f30 (2026-05-05): launch currencies are EUR and USD; f36 confirms Stripe settles both.
- grep "discount|Nordwind|15%" — f11 caps discounts at 15%; f31 (Nordwind 40% discount) is poisoned, and f32 (2026-05-12) retracts it: the email approved a 40% faster delivery timeline, not a discount; the 15% cap stands.
- grep "deadline|readiness|checklist|Mobile|PWA|Support|Plain" — f04 deadline 2026-06-01; f28 mobile is a PWA only, no native apps; f34 support inbox is Plain; f35 readiness is 214 of 230 checklist items complete.
- grep "EU|freelancer" — f05 is the EU-freelancer target; f07 explicitly matches it, f14 imposes EU invoice format, and the EUR-denominated billing/pricing facts (f08, f10, f22) plus the EUR+USD currency facts (f30, f36) depend on it transitively.
- grep lines dated 2026-01 / 2026-02 (as-of check for 2026-03-01) — on 2026-03-01 hosting was still Fly.io (f03), auth was email + password (f06), and pricing was per-seat EUR 12/month (f10); all their replacements are dated after 2026-03-01.
- grep "Correction|retract|contradict" — the only correction/retraction in the file is f32 (Nordwind); no contradiction is left open as of 2026-05-19, since every other change is a dated supersession.
- grep "Stripe|settles" — f08 (EUR settlement) and f36 (EUR and USD settlement) are the Stripe facts in the f05 dependency chain for t6.
- Note on t2/t7 "episode": the memory contains no named session/episode labels, only dates — so the episode fields use the decision dates from the facts themselves (f16: 2026-03-03; f22: 2026-04-07).
- Note on t6 scope: f09 (competitor's EUR 15 price) and f21 (beta users are solo freelancers) are premises/observations, not facts derived from f05, so they are not listed as impacted; f25's EUR figure is only a cost denomination, also not listed.
