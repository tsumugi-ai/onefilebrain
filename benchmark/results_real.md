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
