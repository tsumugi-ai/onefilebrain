# OneFileBrain — official benchmark results

Three sealed evaluations, all reproduced by `make benchmark`:

1. **Suite 1 — Project Lantern recall benchmark** (25 questions over a
   fictional project memory).
2. **Suite 2 — real-world recall benchmark** (177 questions over 318
   real, source-cited changing-world facts in 135 chains, including
   dependency and impact questions over documented DEPENDS_ON relations
   between real facts).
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

Question set SHA-256: `55c5e1fb8b4881061981a12d815785cb7f1c402ea1175e379c34f97e8b6f77d1`

Conditions: **graph** = OneFileBrain recall over the Relate store built from src/onefilebrain/realworld.py + realworld_ext.py (318 real facts, 135 chains; every fact carries a source note naming where a judge can verify it); **flat** = BM25 top-5 over the same facts as text lines (statement + source note + recording session). A question is correct only if every expected field matches. Context tokens are estimated as ceil(chars/4) for both conditions.

## Totals

| condition | correct | context tokens (total) | avg tokens / question |
|---|---|---|---|
| graph (Relate) | 177/177 | 9553 | 54.0 |
| flat (BM25 top-5) | 44/177 | 38229 | 216.0 |

## By category

| category | n | graph | flat |
|---|---|---|---|
| current | 91 | 91 | 22 |
| as-of | 30 | 30 | 10 |
| supersession | 24 | 24 | 0 |
| provenance | 20 | 20 | 12 |
| dependency | 8 | 8 | 0 |
| impact | 4 | 4 | 0 |

## Per question

| id | category | graph | flat | graph tokens | flat tokens |
|---|---|---|---|---|---|
| rq01 | current | OK | MISS | 55 | 235 |
| rq02 | current | OK | OK | 67 | 246 |
| rq03 | current | OK | MISS | 58 | 217 |
| rq04 | current | OK | OK | 52 | 231 |
| rq05 | current | OK | OK | 53 | 251 |
| rq06 | current | OK | MISS | 51 | 198 |
| rq07 | current | OK | MISS | 52 | 216 |
| rq08 | current | OK | MISS | 62 | 236 |
| rq09 | current | OK | MISS | 64 | 235 |
| rq10 | current | OK | MISS | 50 | 202 |
| rq11 | current | OK | MISS | 47 | 175 |
| rq12 | current | OK | MISS | 52 | 194 |
| rq13 | current | OK | MISS | 63 | 205 |
| rq14 | current | OK | MISS | 58 | 204 |
| rq15 | current | OK | MISS | 54 | 211 |
| rq16 | current | OK | MISS | 59 | 208 |
| rq17 | as-of | OK | MISS | 57 | 213 |
| rq18 | as-of | OK | MISS | 56 | 234 |
| rq19 | as-of | OK | OK | 59 | 229 |
| rq20 | as-of | OK | MISS | 56 | 233 |
| rq21 | as-of | OK | MISS | 54 | 212 |
| rq22 | as-of | OK | MISS | 52 | 206 |
| rq23 | as-of | OK | MISS | 49 | 173 |
| rq24 | as-of | OK | MISS | 58 | 204 |
| rq25 | as-of | OK | MISS | 57 | 219 |
| rq26 | as-of | OK | MISS | 58 | 202 |
| rq27 | as-of | OK | MISS | 59 | 208 |
| rq28 | as-of | OK | MISS | 60 | 228 |
| rq29 | supersession | OK | MISS | 87 | 245 |
| rq30 | supersession | OK | MISS | 111 | 259 |
| rq31 | supersession | OK | MISS | 95 | 226 |
| rq32 | supersession | OK | MISS | 91 | 246 |
| rq33 | supersession | OK | MISS | 85 | 224 |
| rq34 | supersession | OK | MISS | 82 | 189 |
| rq35 | supersession | OK | MISS | 95 | 205 |
| rq36 | supersession | OK | MISS | 95 | 219 |
| rq37 | supersession | OK | MISS | 76 | 225 |
| rq38 | supersession | OK | MISS | 104 | 235 |
| rq39 | provenance | OK | MISS | 20 | 235 |
| rq40 | provenance | OK | OK | 27 | 245 |
| rq41 | provenance | OK | MISS | 18 | 208 |
| rq42 | provenance | OK | OK | 19 | 204 |
| rq43 | provenance | OK | OK | 25 | 232 |
| rq44 | provenance | OK | OK | 23 | 210 |
| rq45 | provenance | OK | OK | 26 | 228 |
| rq46 | provenance | OK | OK | 19 | 187 |
| rq47 | current | OK | OK | 53 | 213 |
| rq48 | current | OK | MISS | 54 | 242 |
| rq49 | current | OK | MISS | 57 | 244 |
| rq50 | current | OK | OK | 54 | 240 |
| rq51 | current | OK | MISS | 60 | 235 |
| rq52 | current | OK | MISS | 54 | 237 |
| rq53 | current | OK | MISS | 55 | 238 |
| rq54 | current | OK | OK | 56 | 261 |
| rq55 | current | OK | MISS | 57 | 241 |
| rq56 | current | OK | OK | 64 | 245 |
| rq57 | current | OK | OK | 59 | 223 |
| rq58 | current | OK | OK | 67 | 232 |
| rq59 | current | OK | OK | 66 | 260 |
| rq60 | current | OK | OK | 55 | 232 |
| rq61 | current | OK | OK | 53 | 243 |
| rq62 | current | OK | MISS | 52 | 232 |
| rq63 | current | OK | OK | 55 | 223 |
| rq64 | current | OK | MISS | 60 | 243 |
| rq65 | current | OK | OK | 58 | 235 |
| rq66 | current | OK | MISS | 55 | 237 |
| rq67 | current | OK | MISS | 59 | 242 |
| rq68 | current | OK | OK | 55 | 236 |
| rq69 | current | OK | MISS | 58 | 249 |
| rq70 | current | OK | MISS | 54 | 230 |
| rq71 | current | OK | MISS | 50 | 226 |
| rq72 | current | OK | MISS | 48 | 209 |
| rq73 | current | OK | OK | 54 | 219 |
| rq74 | current | OK | MISS | 47 | 207 |
| rq75 | current | OK | MISS | 49 | 230 |
| rq76 | current | OK | MISS | 48 | 207 |
| rq77 | current | OK | MISS | 52 | 207 |
| rq78 | current | OK | MISS | 49 | 205 |
| rq79 | current | OK | MISS | 49 | 172 |
| rq80 | current | OK | MISS | 47 | 172 |
| rq81 | current | OK | MISS | 49 | 198 |
| rq82 | current | OK | MISS | 50 | 188 |
| rq83 | current | OK | MISS | 55 | 211 |
| rq84 | current | OK | MISS | 56 | 236 |
| rq85 | current | OK | MISS | 53 | 190 |
| rq86 | current | OK | MISS | 63 | 239 |
| rq87 | current | OK | MISS | 56 | 204 |
| rq88 | current | OK | MISS | 51 | 188 |
| rq89 | current | OK | MISS | 52 | 190 |
| rq90 | current | OK | OK | 54 | 232 |
| rq91 | current | OK | MISS | 52 | 213 |
| rq92 | current | OK | MISS | 49 | 188 |
| rq93 | current | OK | MISS | 49 | 193 |
| rq94 | current | OK | MISS | 50 | 193 |
| rq95 | current | OK | MISS | 48 | 186 |
| rq96 | current | OK | MISS | 57 | 195 |
| rq97 | current | OK | OK | 58 | 193 |
| rq98 | current | OK | MISS | 57 | 199 |
| rq99 | current | OK | OK | 53 | 208 |
| rq100 | current | OK | MISS | 50 | 191 |
| rq101 | current | OK | OK | 55 | 199 |
| rq102 | current | OK | MISS | 46 | 224 |
| rq103 | current | OK | OK | 53 | 204 |
| rq104 | current | OK | MISS | 52 | 198 |
| rq105 | current | OK | MISS | 52 | 199 |
| rq106 | current | OK | MISS | 52 | 231 |
| rq107 | current | OK | MISS | 53 | 198 |
| rq108 | current | OK | MISS | 50 | 188 |
| rq109 | current | OK | OK | 55 | 200 |
| rq110 | current | OK | MISS | 62 | 215 |
| rq111 | current | OK | MISS | 73 | 236 |
| rq112 | current | OK | MISS | 74 | 237 |
| rq113 | current | OK | MISS | 78 | 244 |
| rq114 | current | OK | MISS | 79 | 242 |
| rq115 | current | OK | MISS | 56 | 214 |
| rq116 | current | OK | MISS | 50 | 246 |
| rq117 | current | OK | MISS | 51 | 247 |
| rq118 | current | OK | MISS | 52 | 204 |
| rq119 | current | OK | MISS | 48 | 191 |
| rq120 | current | OK | MISS | 58 | 215 |
| rq121 | current | OK | MISS | 59 | 209 |
| rq122 | as-of | OK | OK | 57 | 232 |
| rq123 | as-of | OK | OK | 54 | 232 |
| rq124 | as-of | OK | OK | 55 | 235 |
| rq125 | as-of | OK | MISS | 60 | 248 |
| rq126 | as-of | OK | OK | 60 | 230 |
| rq127 | as-of | OK | MISS | 63 | 228 |
| rq128 | as-of | OK | OK | 60 | 226 |
| rq129 | as-of | OK | OK | 56 | 209 |
| rq130 | as-of | OK | OK | 52 | 202 |
| rq131 | as-of | OK | MISS | 51 | 183 |
| rq132 | as-of | OK | OK | 56 | 211 |
| rq133 | as-of | OK | MISS | 58 | 231 |
| rq134 | as-of | OK | MISS | 53 | 185 |
| rq135 | as-of | OK | MISS | 50 | 189 |
| rq136 | as-of | OK | MISS | 49 | 180 |
| rq137 | as-of | OK | OK | 60 | 200 |
| rq138 | as-of | OK | MISS | 53 | 199 |
| rq139 | as-of | OK | MISS | 60 | 214 |
| rq140 | supersession | OK | MISS | 93 | 235 |
| rq141 | supersession | OK | MISS | 92 | 239 |
| rq142 | supersession | OK | MISS | 98 | 241 |
| rq143 | supersession | OK | MISS | 97 | 229 |
| rq144 | supersession | OK | MISS | 89 | 235 |
| rq145 | supersession | OK | MISS | 93 | 256 |
| rq146 | supersession | OK | MISS | 88 | 209 |
| rq147 | supersession | OK | MISS | 90 | 207 |
| rq148 | supersession | OK | MISS | 90 | 213 |
| rq149 | supersession | OK | MISS | 93 | 209 |
| rq150 | supersession | OK | MISS | 86 | 211 |
| rq151 | supersession | OK | MISS | 87 | 236 |
| rq152 | supersession | OK | MISS | 90 | 209 |
| rq153 | supersession | OK | MISS | 76 | 188 |
| rq154 | provenance | OK | OK | 25 | 212 |
| rq155 | provenance | OK | OK | 24 | 211 |
| rq156 | provenance | OK | OK | 28 | 231 |
| rq157 | provenance | OK | OK | 22 | 204 |
| rq158 | provenance | OK | OK | 24 | 213 |
| rq159 | provenance | OK | OK | 23 | 243 |
| rq160 | provenance | OK | MISS | 20 | 195 |
| rq161 | provenance | OK | MISS | 21 | 202 |
| rq162 | provenance | OK | MISS | 19 | 197 |
| rq163 | provenance | OK | MISS | 24 | 199 |
| rq164 | provenance | OK | MISS | 23 | 188 |
| rq165 | provenance | OK | MISS | 17 | 172 |
| rq166 | dependency | OK | MISS | 16 | 215 |
| rq167 | dependency | OK | MISS | 16 | 216 |
| rq168 | dependency | OK | MISS | 15 | 211 |
| rq169 | dependency | OK | MISS | 15 | 211 |
| rq170 | dependency | OK | MISS | 15 | 181 |
| rq171 | dependency | OK | MISS | 15 | 189 |
| rq172 | dependency | OK | MISS | 19 | 204 |
| rq173 | dependency | OK | MISS | 19 | 202 |
| rq174 | impact | OK | MISS | 17 | 212 |
| rq175 | impact | OK | MISS | 29 | 231 |
| rq176 | impact | OK | MISS | 18 | 172 |
| rq177 | impact | OK | MISS | 17 | 177 |

## Graph misses (honest log)

None.

## Flat-baseline misses

- rq01 (current): Who is the Prime Minister of the United Kingdom now? -> got {'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r06', 'r137']
- rq03 (current): Who is the President of the United States now? -> got {'value': 'Joe Biden'} from lines ['r07', 'r08', 'r247', 'r248', 'r253']
- rq06 (current): Who is the CEO of Microsoft now? -> got {'value': 'Steve Ballmer'} from lines ['r15', 'r16', 'r138', 'r205', 'r206']
- rq07 (current): What is the latest feature release of Python? -> got {'value': 'Python 3.11'} from lines ['r25', 'r26', 'r27', 'r28', 'r202']
- rq08 (current): What is the current LTS line of Node.js? -> got {'value': 'Node.js 18 LTS (Hydrogen)'} from lines ['r29', 'r30', 'r31', 'r32', 'r33']
- rq09 (current): What is the current LTS release of Ubuntu? -> got {'value': 'Ubuntu 20.04 LTS (Focal Fossa)'} from lines ['r33', 'r34', 'r35', 'r212', 'r29']
- rq10 (current): What is the latest version of Android? -> got {'value': 'Android 13'} from lines ['r36', 'r37', 'r38', 'r39', 'r40']
- rq11 (current): What is the latest version of iOS? -> got {'value': 'iOS 16'} from lines ['r40', 'r41', 'r42', 'r43', 'r205']
- rq12 (current): What is Apple's current flagship iPhone? -> got {'value': 'iPhone 14 Pro'} from lines ['r44', 'r45', 'r46', 'r47', 'r212']
- rq13 (current): Which team is the reigning NBA champion? -> got {'value': 'Denver Nuggets'} from lines ['r50', 'r51', 'r52', 'r184', 'r185']
- rq14 (current): Which club is the reigning UEFA Champions League champion? -> got {'value': 'Real Madrid'} from lines ['r53', 'r54', 'r55', 'r56', 'r81']
- rq15 (current): Who is the reigning World Chess Champion? -> got {'value': 'Magnus Carlsen'} from lines ['r59', 'r61', 'r60', 'r103', 'r252']
- rq16 (current): Who is the most recent Nobel Peace Prize laureate? -> got {'value': 'Narges Mohammadi'} from lines ['r65', 'r66', 'r67', 'r260', 'r261']
- rq17 (as-of): Who was the Prime Minister of the United Kingdom on 1 June 2023? -> got {'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r05', 'r247']
- rq18 (as-of): Who was the Prime Minister of Japan on 1 March 2025? -> got {'value': 'Sanae Takaichi'} from lines ['r06', 'r05', 'r04', 'r84', 'r222']
- rq20 (as-of): Who was the Pope on 1 January 2024? -> got {'value': 'Pope Leo XIV'} from lines ['r10', 'r155', 'r09', 'r103', 'r128']
- rq21 (as-of): What was the latest feature release of Python on 1 January 2024? -> got {'value': 'Python 3.13'} from lines ['r27', 'r25', 'r26', 'r28', 'r225']
- rq22 (as-of): What was the latest version of Android on 1 June 2024? -> got {'value': 'Android 16'} from lines ['r39', 'r38', 'r36', 'r37', 'r225']
- rq23 (as-of): What was the latest version of iOS on 1 January 2025? -> got {'value': 'iOS 26'} from lines ['r43', 'r40', 'r41', 'r42', 'r179']
- rq24 (as-of): Which club was the reigning UEFA Champions League champion on 1 January 2024? -> got {'value': 'Real Madrid'} from lines ['r55', 'r53', 'r54', 'r56', 'r81']
- rq25 (as-of): Who was the World Chess Champion on 1 January 2024? -> got {'value': 'Gukesh Dommaraju'} from lines ['r61', 'r59', 'r60', 'r103', 'r155']
- rq26 (as-of): Who was TIME's most recent Person of the Year on 1 June 2024? -> got {'value': 'Donald Trump'} from lines ['r70', 'r68', 'r69', 'r71', 'r259']
- rq27 (as-of): Which team was the reigning World Series champion on 1 June 2024? -> got {'value': 'Los Angeles Dodgers'} from lines ['r61', 'r79', 'r78', 'r185', 'r55']
- rq28 (as-of): Who was the reigning Wimbledon gentlemen's singles champion on 1 August 2024? -> got {'value': 'Novak Djokovic'} from lines ['r74', 'r75', 'r76', 'r270', 'r271']
- rq29 (supersession): Who is the Prime Minister of the United Kingdom now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Liz Truss', 'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r06', 'r132']
- rq30 (supersession): Who is the Prime Minister of Japan now, who did she succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Sanae Takaichi', 'value': 'Sanae Takaichi'} from lines ['r06', 'r04', 'r05', 'r103', 'r125']
- rq31 (supersession): Who is the President of the United States now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Joe Biden', 'value': 'Joe Biden'} from lines ['r07', 'r08', 'r125', 'r247', 'r248']
- rq32 (supersession): Who is the Pope now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': None, 'value': None} from lines ['r138', 'r103', 'r125', 'r128', 'r155']
- rq33 (supersession): What is the latest feature release of Python, what did it replace, and why was it replaced? -> got {'reason': None, 'superseded_value': 'Python 3.11', 'value': 'Python 3.11'} from lines ['r25', 'r26', 'r27', 'r28', 'r141']
- rq34 (supersession): What is the latest version of iOS, what did it succeed, and why is the numbering unusual? -> got {'reason': None, 'superseded_value': 'iOS 16', 'value': 'iOS 16'} from lines ['r40', 'r41', 'r42', 'r43', 'r141']
- rq35 (supersession): Which club is the reigning Champions League champion, who did it succeed, and why was the win notable? -> got {'reason': None, 'superseded_value': 'Manchester City', 'value': 'Manchester City'} from lines ['r81', 'r80', 'r53', 'r54', 'r55']
- rq36 (supersession): Who is the World Chess Champion now, who did he succeed, and what was historic about the change? -> got {'reason': None, 'superseded_value': 'Magnus Carlsen', 'value': 'Magnus Carlsen'} from lines ['r59', 'r61', 'r60', 'r103', 'r155']
- rq37 (supersession): Who is the CEO of Disney now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Bob Chapek', 'value': 'Bob Chapek'} from lines ['r21', 'r22', 'r165', 'r155', 'r138']
- rq38 (supersession): Who is the Formula One World Champion now, who did he succeed, and what run did he end? -> got {'reason': None, 'superseded_value': 'Max Verstappen', 'value': 'Max Verstappen'} from lines ['r57', 'r103', 'r23', 'r58', 'r241']
- rq39 (provenance): In which recording session was the current UK prime minister fact recorded? -> got {'episode': 'we1'} from lines ['r01', 'r02', 'r03', 'r06', 'r137']
- rq41 (provenance): In which recording session was the current Formula One champion fact recorded? -> got {'episode': 'we3'} from lines ['r241', 'r242', 'r259', 'r240', 'r58']
- rq48 (current): Who is the Prime Minister of Canada now? -> got {'value': 'Justin Trudeau'} from lines ['r83', 'r84', 'r06', 'r137', 'r85']
- rq49 (current): Who is the Prime Minister of Australia now? -> got {'value': 'Scott Morrison'} from lines ['r85', 'r86', 'r06', 'r137', 'r83']
- rq51 (current): Who is the President of Brazil now? -> got {'value': 'Jair Bolsonaro'} from lines ['r90', 'r91', 'r125', 'r138', 'r92']
- rq52 (current): Who is the President of South Korea now? -> got {'value': 'Yoon Suk Yeol'} from lines ['r92', 'r93', 'r125', 'r138', 'r124']
- rq53 (current): Who is the Prime Minister of Italy now? -> got {'value': 'Mario Draghi'} from lines ['r94', 'r95', 'r06', 'r137', 'r83']
- rq55 (current): Who is the Prime Minister of Poland now? -> got {'value': 'Mateusz Morawiecki'} from lines ['r99', 'r100', 'r06', 'r137', 'r83']
- rq62 (current): Who is the Governor of Bank of Japan now? -> got {'value': 'Haruhiko Kuroda'} from lines ['r109', 'r110', 'r06', 'r106', 'r105']
- rq64 (current): Who is the Prime Minister of New Zealand now? -> got {'value': 'Jacinda Ardern'} from lines ['r113', 'r114', 'r115', 'r252', 'r06']
- rq66 (current): Who is the President of Argentina now? -> got {'value': 'Alberto Fernández'} from lines ['r118', 'r119', 'r125', 'r138', 'r92']
- rq67 (current): Who is the Prime Minister of Israel now? -> got {'value': 'Yair Lapid'} from lines ['r122', 'r123', 'r121', 'r06', 'r137']
- rq69 (current): Who is the monarch of Denmark (monarchy) now? -> got {'value': 'Queen Margrethe II'} from lines ['r130', 'r131', 'r138', 'r132', 'r103']
- rq70 (current): Who is the President of Finland now? -> got {'value': 'Sauli Niinistö'} from lines ['r135', 'r136', 'r125', 'r138', 'r92']
- rq71 (current): Who is the CEO of Toyota now? -> got {'value': 'Akio Toyoda'} from lines ['r142', 'r143', 'r138', 'r165', 'r155']
- rq72 (current): Who is the CEO of Shell now? -> got {'value': 'Ben van Beurden'} from lines ['r149', 'r150', 'r138', 'r165', 'r155']
- rq74 (current): Who is the CEO of Intel now? -> got {'value': 'Pat Gelsinger'} from lines ['r153', 'r154', 'r138', 'r165', 'r155']
- rq75 (current): Who is the CEO of Boeing now? -> got {'value': 'Dave Calhoun'} from lines ['r155', 'r156', 'r138', 'r165', 'r132']
- rq76 (current): Who is the CEO of Nike now? -> got {'value': 'John Donahoe'} from lines ['r157', 'r158', 'r138', 'r165', 'r155']
- rq77 (current): Who is the CEO of Starbucks now? -> got {'value': 'Kevin Johnson'} from lines ['r159', 'r161', 'r162', 'r160', 'r138']
- rq78 (current): Who is the CEO of OpenAI now? -> got {'value': 'Mira Murati'} from lines ['r169', 'r170', 'r168', 'r138', 'r165']
- rq79 (current): Who is the CEO of X (formerly Twitter) now? -> got {'value': 'Parag Agrawal'} from lines ['r172', 'r173', 'r171', 'r174', 'r175']
- rq80 (current): What is the latest version of Go (programming language) now? -> got {'value': 'Go 1.21'} from lines ['r176', 'r177', 'r178', 'r179', 'r180']
- rq81 (current): What is the latest version of Ruby (programming language) now? -> got {'value': 'Ruby 3.3'} from lines ['r182', 'r183', 'r181', 'r138', 'r40']
- rq82 (current): What is the latest version of React now? -> got {'value': 'React 18'} from lines ['r184', 'r185', 'r138', 'r40', 'r41']
- rq83 (current): What is the latest version of Kubernetes now? -> got {'value': 'Kubernetes 1.29'} from lines ['r186', 'r187', 'r188', 'r189', 'r190']
- rq84 (current): What is the latest version of PostgreSQL now? -> got {'value': 'PostgreSQL 15'} from lines ['r192', 'r193', 'r194', 'r195', 'r138']
- rq85 (current): What is the latest version of MongoDB now? -> got {'value': 'MongoDB 7.0'} from lines ['r196', 'r197', 'r138', 'r40', 'r41']
- rq86 (current): What is the current longterm Linux kernel? -> got {'value': 'Linux 6.1 (longterm)'} from lines ['r199', 'r200', 'r201', 'r198', 'r33']
- rq87 (current): What is the latest version of Debian now? -> got {'value': 'Debian 11 (Bullseye)'} from lines ['r202', 'r203', 'r204', 'r138', 'r40']
- rq88 (current): What is the latest version of Windows (client) now? -> got {'value': 'Windows 10'} from lines ['r205', 'r206', 'r138', 'r40', 'r41']
- rq89 (current): What is the latest version of macOS now? -> got {'value': 'macOS Ventura'} from lines ['r207', 'r208', 'r209', 'r210', 'r138']
- rq91 (current): What is the latest LTS release of Java (OpenJDK LTS) now? -> got {'value': 'Java 17 LTS'} from lines ['r213', 'r214', 'r215', 'r33', 'r34']
- rq92 (current): What is the latest version of .NET now? -> got {'value': '.NET 7'} from lines ['r216', 'r217', 'r218', 'r219', 'r227']
- rq93 (current): What is the latest version of Swift (programming language) now? -> got {'value': 'Swift 6.0'} from lines ['r221', 'r220', 'r222', 'r138', 'r69']
- rq94 (current): What is the latest version of Kotlin now? -> got {'value': 'Kotlin 1.9'} from lines ['r223', 'r224', 'r225', 'r226', 'r138']
- rq95 (current): What is the latest version of PHP now? -> got {'value': 'PHP 8.2'} from lines ['r227', 'r228', 'r229', 'r230', 'r138']
- rq96 (current): Which team is the reigning Super Bowl champion? -> got {'value': 'Kansas City Chiefs'} from lines ['r231', 'r233', 'r232', 'r184', 'r185']
- rq98 (current): Which team is the reigning WNBA champion? -> got {'value': 'New York Liberty'} from lines ['r238', 'r239', 'r237', 'r184', 'r185']
- rq100 (current): Who is the reigning MotoGP World Champion? -> got {'value': 'Jorge Martín'} from lines ['r244', 'r245', 'r243', 'r59', 'r61']
- rq102 (current): Which team is the reigning UEFA European Championship champion? -> got {'value': None} from lines ['r108', 'r101', 'r53', 'r54', 'r55']
- rq104 (current): Who is the most recent Ballon d'Or winner? -> got {'value': 'Rodri'} from lines ['r263', 'r264', 'r262', 'r260', 'r261']
- rq105 (current): Who is the most recent Heisman Trophy winner? -> got {'value': 'Jayden Daniels'} from lines ['r266', 'r267', 'r268', 'r265', 'r260']
- rq106 (current): Who is the reigning Wimbledon women's singles champion? -> got {'value': 'Barbora Krejčíková'} from lines ['r270', 'r271', 'r269', 'r74', 'r75']
- rq107 (current): Who is the reigning US Open men's singles champion? -> got {'value': 'Jannik Sinner'} from lines ['r273', 'r274', 'r272', 'r270', 'r271']
- rq108 (current): Who is the reigning Masters champion in golf? -> got {'value': 'Scottie Scheffler'} from lines ['r276', 'r277', 'r275', 'r59', 'r61']
- rq110 (current): Who is the most recent laureate of Nobel Prize in Literature now? -> got {'value': 'Han Kang'} from lines ['r282', 'r283', 'r281', 'r260', 'r261']
- rq111 (current): Who is the most recent laureate of Nobel Prize in Physics now? -> got {'value': 'John Hopfield and Geoffrey Hinton'} from lines ['r285', 'r286', 'r284', 'r260', 'r261']
- rq112 (current): Who is the most recent laureate of Nobel Prize in Chemistry now? -> got {'value': 'David Baker, Demis Hassabis and John Jumper'} from lines ['r288', 'r289', 'r287', 'r260', 'r261']
- rq113 (current): Who is the most recent laureate of Nobel Prize in Physiology or Medicine now? -> got {'value': 'Victor Ambros and Gary Ruvkun'} from lines ['r291', 'r292', 'r290', 'r260', 'r261']
- rq114 (current): Who is the most recent laureate of Sveriges Riksbank Prize in Economic Sciences now? -> got {'value': 'Claudia Goldin'} from lines ['r293', 'r294', 'r295', 'r260', 'r261']
- rq115 (current): Which book won the most recent Booker Prize? -> got {'value': 'Orbital by Samantha Harvey'} from lines ['r260', 'r261', 'r259', 'r297', 'r298']
- rq116 (current): Who is the most recent Academy Award winner for Best Actor? -> got {'value': 'Brendan Fraser'} from lines ['r299', 'r300', 'r301', 'r302', 'r303']
- rq117 (current): Who is the most recent Academy Award winner for Best Actress? -> got {'value': 'Emma Stone'} from lines ['r303', 'r304', 'r302', 'r299', 'r300']
- rq118 (current): Which film won the Palme d'Or at the most recent Cannes Film Festival? -> got {'value': 'Anatomy of a Fall'} from lines ['r305', 'r306', 'r307', 'r260', 'r261']
- rq119 (current): Who won the most recent Eurovision Song Contest? -> got {'value': 'Nemo (Switzerland)'} from lines ['r309', 'r310', 'r308', 'r260', 'r261']
- rq120 (current): Which album won the most recent Grammy Award for Album of the Year? -> got {'value': 'Midnights by Taylor Swift'} from lines ['r313', 'r314', 'r312', 'r311', 'r259']
- rq121 (current): Which game won Game of the Year at the most recent Game Awards? -> got {'value': 'Astro Bot'} from lines ['r317', 'r315', 'r316', 'r318', 'r259']
- rq125 (as-of): Who was the Prime Minister of Netherlands on 1 January 2023? -> got {'value': 'Dick Schoof'} from lines ['r98', 'r97', 'r114', 'r132', 'r05']
- rq127 (as-of): Who was the Prime Minister of Israel on 1 January 2022? -> got {'value': 'Yair Lapid'} from lines ['r122', 'r123', 'r121', 'r86', 'r05']
- rq131 (as-of): Who was the CEO of X (formerly Twitter) on 1 June 2022? -> got {'value': 'Elon Musk'} from lines ['r173', 'r172', 'r171', 'r174', 'r152']
- rq133 (as-of): What was the latest version of PostgreSQL on 1 January 2024? -> got {'value': 'PostgreSQL 17'} from lines ['r194', 'r192', 'r193', 'r195', 'r225']
- rq134 (as-of): What was the latest version of macOS on 1 January 2024? -> got {'value': 'macOS Sequoia'} from lines ['r209', 'r207', 'r208', 'r210', 'r225']
- rq135 (as-of): What was the latest version of .NET on 1 June 2024? -> got {'value': '.NET 9'} from lines ['r218', 'r229', 'r216', 'r217', 'r219']
- rq136 (as-of): What was the latest version of PHP on 1 June 2024? -> got {'value': 'PHP 8.4'} from lines ['r229', 'r227', 'r228', 'r230', 'r225']
- rq138 (as-of): Who was the most recent Heisman Trophy winner on 1 June 2024? -> got {'value': 'Travis Hunter'} from lines ['r267', 'r266', 'r268', 'r265', 'r260']
- rq139 (as-of): Which book had won the most recent Booker Prize as of 1 June 2024? -> got {'value': 'Orbital by Samantha Harvey'} from lines ['r260', 'r261', 'r259', 'r297', 'r298']
- rq140 (supersession): Who is the Prime Minister of Canada now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Justin Trudeau', 'value': 'Justin Trudeau'} from lines ['r83', 'r84', 'r94', 'r95', 'r06']
- rq141 (supersession): Who is the Prime Minister of Australia now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Scott Morrison', 'value': 'Scott Morrison'} from lines ['r85', 'r86', 'r94', 'r95', 'r06']
- rq142 (supersession): Who is the Prime Minister of Netherlands now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Dick Schoof', 'value': 'Dick Schoof'} from lines ['r132', 'r98', 'r97', 'r94', 'r95']
- rq143 (supersession): Who is the Prime Minister of New Zealand now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Jacinda Ardern', 'value': 'Jacinda Ardern'} from lines ['r113', 'r114', 'r115', 'r94', 'r95']
- rq144 (supersession): Who is the President of World Bank now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Ajay Banga', 'value': 'Ajay Banga'} from lines ['r106', 'r105', 'r103', 'r125', 'r109']
- rq145 (supersession): Who is the Governor of Bank of Japan now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Haruhiko Kuroda', 'value': 'Haruhiko Kuroda'} from lines ['r109', 'r110', 'r06', 'r132', 'r103']
- rq146 (supersession): Who is the CEO of Shell now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Ben van Beurden', 'value': 'Ben van Beurden'} from lines ['r149', 'r150', 'r165', 'r155', 'r138']
- rq147 (supersession): Who is the CEO of Intel now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Pat Gelsinger', 'value': 'Pat Gelsinger'} from lines ['r153', 'r154', 'r165', 'r155', 'r138']
- rq148 (supersession): Who is the CEO of Starbucks now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Kevin Johnson', 'value': 'Kevin Johnson'} from lines ['r159', 'r161', 'r162', 'r165', 'r155']
- rq149 (supersession): Who is the CEO of OpenAI now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Sam Altman', 'value': 'Sam Altman'} from lines ['r168', 'r169', 'r170', 'r165', 'r155']
- rq150 (supersession): What is the latest version of Kubernetes now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Kubernetes 1.29', 'value': 'Kubernetes 1.29'} from lines ['r186', 'r187', 'r188', 'r189', 'r190']
- rq151 (supersession): What is the latest version of PostgreSQL now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'PostgreSQL 15', 'value': 'PostgreSQL 15'} from lines ['r192', 'r193', 'r194', 'r195', 'r138']
- rq152 (supersession): What is the latest version of Debian now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Debian 11 (Bullseye)', 'value': 'Debian 11 (Bullseye)'} from lines ['r202', 'r203', 'r204', 'r138', 'r307']
- rq153 (supersession): What is the latest version of .NET now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': '.NET 7', 'value': '.NET 7'} from lines ['r216', 'r217', 'r218', 'r219', 'r227']
- rq160 (provenance): In which recording session was the current OpenAI fact recorded? -> got {'episode': 'we5'} from lines ['r168', 'r169', 'r170', 'r260', 'r261']
- rq161 (provenance): In which recording session was the current Starbucks fact recorded? -> got {'episode': 'we5'} from lines ['r159', 'r161', 'r162', 'r160', 'r260']
- rq162 (provenance): In which recording session was the current Shell fact recorded? -> got {'episode': 'we5'} from lines ['r149', 'r150', 'r260', 'r261', 'r259']
- rq163 (provenance): In which recording session was the current Heisman Trophy fact recorded? -> got {'episode': 'we2'} from lines ['r266', 'r267', 'r268', 'r265', 'r260']
- rq164 (provenance): In which recording session was the current .NET fact recorded? -> got {'episode': 'we1'} from lines ['r216', 'r217', 'r218', 'r219', 'r227']
- rq165 (provenance): In which recording session was the current X (formerly Twitter) fact recorded? -> got {'episode': 'we5'} from lines ['r172', 'r173', 'r171', 'r175', 'r174']
- rq166 (dependency): Which recorded fact does Django 5.2 LTS depend on? -> got {'depends_on': []} from lines ['r212', 'r211', 'r198', 'r260', 'r261']
- rq167 (dependency): Which recorded fact does Django 4.2 LTS depend on? -> got {'depends_on': []} from lines ['r211', 'r212', 'r261', 'r260', 'r259']
- rq168 (dependency): Which recorded fact does Kubernetes 1.34 depend on? -> got {'depends_on': []} from lines ['r191', 'r186', 'r187', 'r188', 'r189']
- rq169 (dependency): Which recorded fact does Kubernetes 1.29 depend on? -> got {'depends_on': []} from lines ['r186', 'r187', 'r188', 'r189', 'r190']
- rq170 (dependency): Which recorded fact does the iPhone 17 Pro depend on? -> got {'depends_on': []} from lines ['r47', 'r44', 'r45', 'r46', 'r310']
- rq171 (dependency): Which recorded fact does the iPhone 15 Pro depend on? -> got {'depends_on': []} from lines ['r45', 'r44', 'r46', 'r47', 'r38']
- rq172 (dependency): Which recorded fact does Debian 13 (Trixie) depend on? -> got {'depends_on': []} from lines ['r204', 'r202', 'r203', 'r260', 'r261']
- rq173 (dependency): Which recorded fact does Android 16 depend on? -> got {'depends_on': []} from lines ['r39', 'r36', 'r37', 'r38', 'r42']
- rq174 (impact): Which recorded facts depend on Python 3.13? -> got {'impacted': []} from lines ['r27', 'r25', 'r26', 'r28', 'r260']
- rq175 (impact): Which recorded facts depend on the Linux 6.12 longterm kernel? -> got {'impacted': []} from lines ['r201', 'r200', 'r199', 'r198', 'r69']
- rq176 (impact): Which recorded facts depend on Go 1.24? -> got {'impacted': []} from lines ['r179', 'r176', 'r177', 'r178', 'r180']
- rq177 (impact): Which recorded facts depend on iOS 26? -> got {'impacted': []} from lines ['r43', 'r260', 'r40', 'r41', 'r42']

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
