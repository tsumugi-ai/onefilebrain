# Audit reports — Damage Report and Belief Diff

One command each: `python -m onefilebrain.audit damage <store>` and `python -m onefilebrain.audit diff <store> <date-a> <date-b>`. Generated from the shipped stores; the numbers below are the tool's own output, reproduced in tests/test_audit.py.

## Damage report — data/memory.rl

**6 of 36 facts are dead** (1 retracted by a correction, 5 superseded). Their combined blast radius is **4 dependent fact(s)**; **2 dead fact(s) still have live dependents** — work recorded as built on a premise that no longer stands.

| dead fact | value | closed by | kind | blast radius (dependents) | live dependents |
|---|---|---|---|---|---|
| f02 | PostgreSQL 16 | f16 | superseded | — | — |
| f03 | Fly.io | f26 | superseded | f13, f27 | f13, f27 |
| f06 | email + password | f19 | superseded | — | — |
| f07 | EUR only | f30 | superseded | f08, f36 | f08, f36 |
| f10 | per-seat EUR 12/month | f22 | superseded | — | — |
| f31 | 40% for client Nordwind | f32 | retracted | — | — |

- f02 → f16: Load test f15: p99 820 ms on PostgreSQL breached the latency budget; multi-region writes needed.
- f03 → f26: Cost projection f25: Fly.io would cost EUR 1900/month at launch scale.
- f06 → f19: Password resets caused 31% of support tickets (f18).
- f07 → f30: Waitlist data f29: 38% of demand is US-based.
- f10 → f22: Beta research f21: solo freelancers found per-seat pricing confusing.
- f31 → f32: Re-reading the source email showed it concerned delivery timelines; f31 was a misreading.

## Damage report — data/real_memory.rl

**358 of 583 facts are dead** (0 retracted by a correction, 358 superseded). Their combined blast radius is **32 dependent fact(s)**; **4 dead fact(s) still have live dependents** — work recorded as built on a premise that no longer stands.

| dead fact | value | closed by | kind | blast radius (dependents) | live dependents |
|---|---|---|---|---|---|
| r01 | Liz Truss | r02 | superseded | — | — |
| r02 | Rishi Sunak | r03 | superseded | — | — |
| r04 | Fumio Kishida | r05 | superseded | — | — |
| r05 | Shigeru Ishiba | r06 | superseded | — | — |
| r07 | Joe Biden | r08 | superseded | — | — |
| r09 | Pope Francis | r10 | superseded | — | — |
| r105 | David Malpass | r106 | superseded | — | — |
| r109 | Haruhiko Kuroda | r110 | superseded | — | — |
... (358 dead facts in the full table; the command prints all of them)

## Belief diff — data/memory.rl: 2026-03-01 → 2026-05-19

Beliefs held: **14** on 2026-03-01 → **30** on 2026-05-19. **5 changed, 16 gained, 0 lost.**

### Changed beliefs

| slot | believed on 2026-03-01 | believed on 2026-05-19 |
|---|---|---|
| auth.method | email + password (f06) | magic link + passkeys (f19) |
| currency.support | EUR only (f07) | EUR + USD (f30) |
| database.engine | PostgreSQL 16 (f02) | CockroachDB (f16) |
| hosting.platform | Fly.io (f03) | Hetzner + Coolify (f26) |
| pricing.model | per-seat EUR 12/month (f10) | usage-based EUR 0.40 per invoice (f22) |

### Gained beliefs


## Belief diff — data/real_memory.rl: 2023-06-01 → 2026-01-01

Beliefs held: **189** on 2023-06-01 → **225** on 2026-01-01. **120 changed, 36 gained, 0 lost.**

### Changed beliefs

| slot | believed on 2023-06-01 | believed on 2026-01-01 |
|---|---|---|
| academy-awards.best_picture | Everything Everywhere All at Once (r62) | Anora (r64) |
| academy-awards-director.best_director | Daniel Kwan and Daniel Scheinert (r569) | Sean Baker (r571) |
| android.latest_version | Android 13 (r36) | Android 16 (r39) |
| argentina.president | Alberto Fernández (r118) | Javier Milei (r119) |
| austria.chancellor | Karl Nehammer (r425) | Christian Stocker (r427) |
| basf.ceo | Martin Brudermüller (r507) | Markus Kamieth (r508) |
| belgium.prime_minister | Alexander De Croo (r319) | Bart De Wever (r320) |
| boeing.ceo | Dave Calhoun (r155) | Kelly Ortberg (r156) |
| bp.ceo | Bernard Looney (r475) | Murray Auchincloss (r476) |
| bundesliga.champion | Bayern Munich (r346) | Bayern Munich (r348) |
| cambodia.prime_minister | Hun Sen (r443) | Hun Manet (r444) |
| canada.prime_minister | Justin Trudeau (r83) | Mark Carney (r84) |
| cannes.latest_winner | Anatomy of a Fall (r305) | It Was Just an Accident (r307) |
| chess.world_champion | Ding Liren (r60) | Gukesh Dommaraju (r61) |
| copa-america.reigning_champion | Argentina (r257) | Argentina (r258) |
| cricket-world-cup.reigning_champion | England (r249) | Australia (r250) |
| darts-world.world_champion | Michael Smith (r564) | Luke Littler (r566) |
| debian.latest_version | Debian 11 (Bullseye) (r202) | Debian 13 (Trixie) (r204) |
| denmark-monarchy.monarch | Queen Margrethe II (r130) | King Frederik X (r131) |
| django.current_lts | Django 4.2 LTS (r211) | Django 5.2 LTS (r212) |
| docker.latest_version | Docker Engine 24 (r554) | Docker Engine 28 (r556) |
| dotnet.latest_version | .NET 7 (r216) | .NET 10 (r219) |
