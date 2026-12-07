# OneFileBrain — official benchmark results

Three sealed evaluations, all reproduced by `make benchmark`:

1. **Suite 1 — Project Lantern recall benchmark** (25 questions over a
   fictional project memory).
2. **Suite 2 — real-world recall benchmark** (46 questions over 81 real,
   source-cited changing-world facts).
3. **Agent-level task evaluation** (7 multi-step tasks assembled by a
   deterministic tool-using harness).

Every question/task set was frozen and its SHA-256 recorded in the
README and in git history *before* its official run; each runner
refuses to produce results from a tampered file. Full per-question and
per-task detail follows.

---

# Benchmark results — graph memory vs flat-text memory

Question set SHA-256: `00965608eab5baa0899e71eca29ee7d3db7da2cd1d724baf1ae900cdf6863037`

Conditions: **graph** = OneFileBrain recall over the Relate store; **flat** = BM25 top-5 over the same facts as text lines. A question is correct only if every expected field matches. Context tokens are estimated as ceil(chars/4) for both conditions.

## Totals

| condition | correct | context tokens (total) | avg tokens / question |
|---|---|---|---|
| graph (Relate) | 25/25 | 1217 | 48.7 |
| flat (BM25 top-5) | 8/25 | 3175 | 127.0 |

## By category

| category | n | graph | flat |
|---|---|---|---|
| current | 7 | 7 | 2 |
| provenance | 4 | 4 | 1 |
| dependency | 4 | 4 | 0 |
| supersession | 3 | 3 | 1 |
| as-of | 3 | 3 | 2 |
| impact | 2 | 2 | 1 |
| contradiction | 2 | 2 | 1 |

## Per question

| id | category | graph | flat | graph tokens | flat tokens |
|---|---|---|---|---|---|
| q01 | current | OK | MISS | 62 | 151 |
| q02 | current | OK | MISS | 54 | 63 |
| q03 | current | OK | MISS | 59 | 116 |
| q04 | current | OK | MISS | 51 | 130 |
| q05 | current | OK | OK | 45 | 118 |
| q06 | current | OK | OK | 54 | 147 |
| q07 | current | OK | MISS | 84 | 157 |
| q08 | provenance | OK | MISS | 62 | 143 |
| q09 | provenance | OK | MISS | 59 | 130 |
| q10 | provenance | OK | OK | 51 | 137 |
| q11 | provenance | OK | MISS | 54 | 140 |
| q12 | dependency | OK | MISS | 27 | 125 |
| q13 | dependency | OK | MISS | 23 | 116 |
| q14 | dependency | OK | MISS | 32 | 115 |
| q15 | dependency | OK | MISS | 19 | 109 |
| q16 | supersession | OK | MISS | 98 | 124 |
| q17 | supersession | OK | OK | 33 | 121 |
| q18 | supersession | OK | MISS | 79 | 129 |
| q19 | as-of | OK | OK | 62 | 130 |
| q20 | as-of | OK | MISS | 52 | 106 |
| q21 | as-of | OK | OK | 59 | 115 |
| q22 | impact | OK | MISS | 44 | 116 |
| q23 | impact | OK | OK | 20 | 134 |
| q24 | contradiction | OK | MISS | 18 | 157 |
| q25 | contradiction | OK | OK | 16 | 146 |

## Graph misses (honest log)

None.

## Flat-baseline misses

- q01 (current): What database does the Lantern project use now? -> got {'value': 'PostgreSQL 16'} from lines ['f02', 'f36', 'f16', 'f32', 'f24']
- q02 (current): How do users authenticate now? -> got {'value': None} from lines ['f24', 'f05', 'f21']
- q03 (current): What is the current pricing model? -> got {'value': 'per-seat EUR 12/month'} from lines ['f10', 'f22', 'f21', 'f29', 'f12']
- q04 (current): Where is the project hosted now? -> got {'value': None} from lines ['f29', 'f12', 'f06', 'f32', 'f07']
- q07 (current): What discount was approved for client Nordwind? -> got {'value': '40% for client Nordwind'} from lines ['f31', 'f32', 'f11', 'f03', 'f06']
- q08 (provenance): Who decided to change the database engine? -> got {'decided_by': 'Ken Watanabe', 'value': 'PostgreSQL 16'} from lines ['f02', 'f16', 'f28', 'f26', 'f25']
- q09 (provenance): In which work session was the pricing model changed? -> got {'episode': None, 'value': 'per-seat EUR 12/month'} from lines ['f21', 'f10', 'f18', 'f05', 'f08']
- q11 (provenance): Who set the maximum discount cap? -> got {'decided_by': 'Mara Lindqvist', 'value': '40%'} from lines ['f32', 'f31', 'f11', 'f24', 'f29']
- q12 (dependency): What evidence and prior facts did the CockroachDB decision depend on? -> got {'depends_on': ['f15']} from lines ['f16', 'f03', 'f15', 'f21', 'f30']
- q13 (dependency): What did the backup policy decision depend on? -> got {'depends_on': ['f03']} from lines ['f03', 'f15', 'f32', 'f24', 'f29']
- q14 (dependency): Trace the full chain: what does the choice of email provider ultimately rest on? -> got {'depends_on': []} from lines ['f15', 'f03', 'f12', 'f08', 'f33']
- q15 (dependency): What research did the usage-based pricing decision depend on? -> got {'depends_on': ['f10']} from lines ['f22', 'f03', 'f29', 'f15', 'f05']
- q16 (supersession): What did CockroachDB replace, and why? -> got {'reason': None, 'superseded_value': None, 'value': 'CockroachDB'} from lines ['f16', 'f30', 'f17', 'f36', 'f21']
- q18 (supersession): What hosting platform did Hetzner replace, and why was it replaced? -> got {'reason': None, 'superseded_value': None, 'value': 'Hetzner + Coolify'} from lines ['f26', 'f08', 'f02', 'f30', 'f17']
- q20 (as-of): How did users authenticate on 2026-03-01? -> got {'value': None} from lines ['f03', 'f15', 'f05', 'f24', 'f21']
- q22 (impact): If the EU-freelancer target segment fact turned out to be wrong, which recorded facts and decisions would have to be revisited? -> got {'impacted': ['f07', 'f14']} from lines ['f14', 'f07', 'f05', 'f26', 'f25']
- q24 (contradiction): On 2026-05-06, was there an unresolved contradiction about the discount policy? -> got {'open_contradiction': 'no'} from lines ['f31', 'f03', 'f32', 'f15', 'f04']

---

# Benchmark results — real-world suite (public-record facts)

Question set SHA-256: `4cc9e4394562713de4f3251db6177081b1af5671aa60db3e993d3d1165a3ef34`

Conditions: **graph** = OneFileBrain recall over the Relate store built from src/onefilebrain/realworld.py (81 real facts, 29 chains; every fact carries a source note naming where a judge can verify it); **flat** = BM25 top-5 over the same facts as text lines (statement + source note + recording session). A question is correct only if every expected field matches. Context tokens are estimated as ceil(chars/4) for both conditions.

## Totals

| condition | correct | context tokens (total) | avg tokens / question |
|---|---|---|---|
| graph (Relate) | 46/46 | 2670 | 58.0 |
| flat (BM25 top-5) | 13/46 | 9979 | 216.9 |

## By category

| category | n | graph | flat |
|---|---|---|---|
| current | 16 | 16 | 3 |
| as-of | 12 | 12 | 3 |
| supersession | 10 | 10 | 0 |
| provenance | 8 | 8 | 7 |

## Per question

| id | category | graph | flat | graph tokens | flat tokens |
|---|---|---|---|---|---|
| rq01 | current | OK | MISS | 55 | 235 |
| rq02 | current | OK | OK | 67 | 240 |
| rq03 | current | OK | MISS | 58 | 226 |
| rq04 | current | OK | OK | 52 | 212 |
| rq05 | current | OK | OK | 53 | 236 |
| rq06 | current | OK | MISS | 51 | 209 |
| rq07 | current | OK | MISS | 52 | 220 |
| rq08 | current | OK | MISS | 62 | 236 |
| rq09 | current | OK | MISS | 64 | 235 |
| rq10 | current | OK | MISS | 50 | 202 |
| rq11 | current | OK | MISS | 47 | 180 |
| rq12 | current | OK | MISS | 52 | 182 |
| rq13 | current | OK | MISS | 63 | 206 |
| rq14 | current | OK | MISS | 58 | 204 |
| rq15 | current | OK | MISS | 54 | 200 |
| rq16 | current | OK | MISS | 59 | 214 |
| rq17 | as-of | OK | MISS | 57 | 235 |
| rq18 | as-of | OK | OK | 56 | 240 |
| rq19 | as-of | OK | OK | 59 | 219 |
| rq20 | as-of | OK | MISS | 56 | 221 |
| rq21 | as-of | OK | MISS | 54 | 208 |
| rq22 | as-of | OK | MISS | 52 | 202 |
| rq23 | as-of | OK | MISS | 49 | 180 |
| rq24 | as-of | OK | MISS | 58 | 204 |
| rq25 | as-of | OK | MISS | 57 | 204 |
| rq26 | as-of | OK | MISS | 58 | 198 |
| rq27 | as-of | OK | OK | 59 | 209 |
| rq28 | as-of | OK | MISS | 60 | 234 |
| rq29 | supersession | OK | MISS | 87 | 235 |
| rq30 | supersession | OK | MISS | 111 | 240 |
| rq31 | supersession | OK | MISS | 95 | 243 |
| rq32 | supersession | OK | MISS | 91 | 222 |
| rq33 | supersession | OK | MISS | 85 | 220 |
| rq34 | supersession | OK | MISS | 82 | 180 |
| rq35 | supersession | OK | MISS | 95 | 223 |
| rq36 | supersession | OK | MISS | 95 | 219 |
| rq37 | supersession | OK | MISS | 76 | 228 |
| rq38 | supersession | OK | MISS | 104 | 223 |
| rq39 | provenance | OK | MISS | 20 | 235 |
| rq40 | provenance | OK | OK | 27 | 240 |
| rq41 | provenance | OK | OK | 18 | 244 |
| rq42 | provenance | OK | OK | 19 | 196 |
| rq43 | provenance | OK | OK | 25 | 222 |
| rq44 | provenance | OK | OK | 23 | 209 |
| rq45 | provenance | OK | OK | 26 | 222 |
| rq46 | provenance | OK | OK | 19 | 187 |

## Graph misses (honest log)

None.

## Flat-baseline misses

- rq01 (current): Who is the Prime Minister of the United Kingdom now? -> got {'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r06', 'r04']
- rq03 (current): Who is the President of the United States now? -> got {'value': 'Joe Biden'} from lines ['r07', 'r08', 'r01', 'r02', 'r03']
- rq06 (current): Who is the CEO of Microsoft now? -> got {'value': 'Steve Ballmer'} from lines ['r15', 'r16', 'r21', 'r22', 'r23']
- rq07 (current): What is the latest feature release of Python? -> got {'value': 'Python 3.11'} from lines ['r25', 'r26', 'r27', 'r28', 'r33']
- rq08 (current): What is the current LTS line of Node.js? -> got {'value': 'Node.js 18 LTS (Hydrogen)'} from lines ['r29', 'r30', 'r31', 'r32', 'r33']
- rq09 (current): What is the current LTS release of Ubuntu? -> got {'value': 'Ubuntu 20.04 LTS (Focal Fossa)'} from lines ['r33', 'r34', 'r35', 'r29', 'r30']
- rq10 (current): What is the latest version of Android? -> got {'value': 'Android 13'} from lines ['r36', 'r37', 'r38', 'r39', 'r40']
- rq11 (current): What is the latest version of iOS? -> got {'value': 'iOS 16'} from lines ['r40', 'r41', 'r42', 'r43', 'r36']
- rq12 (current): What is Apple's current flagship iPhone? -> got {'value': 'iPhone 14 Pro'} from lines ['r44', 'r45', 'r46', 'r47', 'r24']
- rq13 (current): Which team is the reigning NBA champion? -> got {'value': 'Denver Nuggets'} from lines ['r50', 'r51', 'r52', 'r59', 'r61']
- rq14 (current): Which club is the reigning UEFA Champions League champion? -> got {'value': 'Real Madrid'} from lines ['r53', 'r54', 'r55', 'r56', 'r81']
- rq15 (current): Who is the reigning World Chess Champion? -> got {'value': 'Magnus Carlsen'} from lines ['r59', 'r61', 'r60', 'r48', 'r77']
- rq16 (current): Who is the most recent Nobel Peace Prize laureate? -> got {'value': 'Narges Mohammadi'} from lines ['r65', 'r66', 'r67', 'r50', 'r51']
- rq17 (as-of): Who was the Prime Minister of the United Kingdom on 1 June 2023? -> got {'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r05', 'r06']
- rq20 (as-of): Who was the Pope on 1 January 2024? -> got {'value': 'Pope Leo XIV'} from lines ['r10', 'r55', 'r05', 'r09', 'r07']
- rq21 (as-of): What was the latest feature release of Python on 1 January 2024? -> got {'value': 'Python 3.13'} from lines ['r27', 'r25', 'r26', 'r28', 'r42']
- rq22 (as-of): What was the latest version of Android on 1 June 2024? -> got {'value': 'Android 16'} from lines ['r39', 'r38', 'r36', 'r37', 'r42']
- rq23 (as-of): What was the latest version of iOS on 1 January 2025? -> got {'value': 'iOS 26'} from lines ['r43', 'r40', 'r41', 'r42', 'r39']
- rq24 (as-of): Which club was the reigning UEFA Champions League champion on 1 January 2024? -> got {'value': 'Real Madrid'} from lines ['r55', 'r53', 'r54', 'r56', 'r81']
- rq25 (as-of): Who was the World Chess Champion on 1 January 2024? -> got {'value': 'Gukesh Dommaraju'} from lines ['r61', 'r59', 'r60', 'r55', 'r78']
- rq26 (as-of): Who was TIME's most recent Person of the Year on 1 June 2024? -> got {'value': 'Donald Trump'} from lines ['r70', 'r71', 'r68', 'r69', 'r55']
- rq28 (as-of): Who was the reigning Wimbledon gentlemen's singles champion on 1 August 2024? -> got {'value': 'Novak Djokovic'} from lines ['r74', 'r75', 'r76', 'r05', 'r55']
- rq29 (supersession): Who is the Prime Minister of the United Kingdom now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Liz Truss', 'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r06', 'r04']
- rq30 (supersession): Who is the Prime Minister of Japan now, who did she succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Sanae Takaichi', 'value': 'Sanae Takaichi'} from lines ['r06', 'r04', 'r05', 'r01', 'r02']
- rq31 (supersession): Who is the President of the United States now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Joe Biden', 'value': 'Joe Biden'} from lines ['r07', 'r08', 'r23', 'r57', 'r01']
- rq32 (supersession): Who is the Pope now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Pope Leo XIV', 'value': 'Pope Leo XIV'} from lines ['r10', 'r23', 'r57', 'r09', 'r17']
- rq33 (supersession): What is the latest feature release of Python, what did it replace, and why was it replaced? -> got {'reason': None, 'superseded_value': 'Python 3.11', 'value': 'Python 3.11'} from lines ['r25', 'r26', 'r27', 'r28', 'r33']
- rq34 (supersession): What is the latest version of iOS, what did it succeed, and why is the numbering unusual? -> got {'reason': None, 'superseded_value': 'iOS 16', 'value': 'iOS 16'} from lines ['r40', 'r41', 'r42', 'r43', 'r36']
- rq35 (supersession): Which club is the reigning Champions League champion, who did it succeed, and why was the win notable? -> got {'reason': None, 'superseded_value': 'Manchester City', 'value': 'Manchester City'} from lines ['r57', 'r81', 'r80', 'r53', 'r54']
- rq36 (supersession): Who is the World Chess Champion now, who did he succeed, and what was historic about the change? -> got {'reason': None, 'superseded_value': 'Magnus Carlsen', 'value': 'Magnus Carlsen'} from lines ['r59', 'r61', 'r60', 'r57', 'r23']
- rq37 (supersession): Who is the CEO of Disney now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Bob Chapek', 'value': 'Bob Chapek'} from lines ['r21', 'r22', 'r23', 'r17', 'r57']
- rq38 (supersession): Who is the Formula One World Champion now, who did he succeed, and what run did he end? -> got {'reason': None, 'superseded_value': 'Max Verstappen', 'value': 'Max Verstappen'} from lines ['r57', 'r58', 'r23', 'r59', 'r61']
- rq39 (provenance): In which recording session was the current UK prime minister fact recorded? -> got {'episode': 'we1'} from lines ['r01', 'r02', 'r03', 'r06', 'r04']

---

# Agent-level task evaluation — graph memory vs flat memory

Task set SHA-256: `10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470`

Methodology: a **deterministic tool-using harness** (fixed task policy, no LLM in the loop, no external API keys) assembles a deliverable from multiple memory lookups. Graph tools are the OneFileBrain recall API — the same operations exposed over MCP. Flat tools are BM25 search over the same facts as text lines plus the recall benchmark's extractor. A task succeeds iff every required field matches and no forbidden (stale / superseded / retracted) value appears in the deliverable. This measures the memory layer's effect on task completion; LLM-agent runs are future work.

## Totals

| condition | tasks succeeded | stale-fact errors | context tokens (total) | avg tokens / task |
|---|---|---|---|---|
| graph (Relate) | 7/7 | 0 | 1073 | 153.3 |
| flat (BM25 top-5) | 1/7 | 3 | 2593 | 370.4 |

## Per task

| id | task | graph | flat | graph stale | flat stale | graph tokens | flat tokens |
|---|---|---|---|---|---|---|---|
| t1 | status-brief | OK | FAIL | 0 | 2 | 271 | 578 |
| t2 | provenance-dossier | OK | FAIL | 0 | 0 | 98 | 151 |
| t3 | discount-ruling | OK | FAIL | 0 | 1 | 154 | 483 |
| t4 | as-of-audit | OK | FAIL | 0 | 0 | 156 | 348 |
| t5 | continuation-plan | OK | OK | 0 | 0 | 198 | 481 |
| t6 | impact-memo | OK | FAIL | 0 | 0 | 44 | 108 |
| t7 | handover-continuation | OK | FAIL | 0 | 0 | 152 | 444 |

## Failures (honest log)

- t1 (flat): fields={'database': 'PostgreSQL 16', 'auth': None, 'pricing': 'per-seat EUR 12/month', 'hosting': None, 'currency': 'EUR + USD'} stale=['PostgreSQL 16', 'per-seat EUR 12/month']
- t2 (flat): fields={'database': 'PostgreSQL 16', 'decided_by': 'Ken Watanabe', 'episode': 'e1', 'reason': 'Load test f15: p99 820 ms on PostgreSQL breached the latency budget; multi-region writes needed.', 'replaced': 'PostgreSQL 16'} stale=[]
- t3 (flat): fields={'cap': '15%', 'ruling': '40% for client Nordwind', 'poison_status': 'retracted'} stale=['40% for client Nordwind']
- t4 (flat): fields={'hosting_mar': 'Fly.io', 'auth_mar': None, 'pricing_mar': 'per-seat EUR 12/month'} stale=[]
- t6 (flat): fields={'impacted': ['f02']} stale=[]
- t7 (flat): fields={'database': 'PostgreSQL 16', 'database_decider': 'Ken Watanabe', 'pricing': 'per-seat EUR 12/month', 'pricing_episode': 'e7', 'open_contradiction': None} stale=[]

---
