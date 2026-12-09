# OneFileBrain — official benchmark results

Three sealed evaluations, all reproduced by `make benchmark`:

1. **Suite 1 — Project Lantern recall benchmark** (25 questions over a
   fictional project memory).
2. **Suite 2 — real-world recall benchmark** (304 questions over 583
   real, source-cited changing-world facts in 225 chains, including
   dependency and impact questions over documented DEPENDS_ON relations
   between real facts).
3. **Agent-level task evaluation** (7 multi-step tasks assembled by a
   deterministic tool-using harness).

Every question/task set was frozen and its SHA-256 recorded in the
README and in git history *before* its official run; each runner
refuses to produce results from a tampered file.

## Methodological disclosures (read before the numbers)

- **All three sealed suites are self-authored.** Suite 2's 304
  questions were machine-generated from the corpus itself by
  `benchmark/extend_questions.py`, over author-curated facts, and the
  graph condition answers through the same structured representation
  the questions were generated from. The figure that carries weight
  is the *contrast* on identical questions (graph 304/304 vs flat
  90/304); the absolute 304/304 partly reflects generator alignment.
- **The hybrid entry point was tuned on the sealed test set.** Its
  slot ranking was revised once using error analysis on the sealed
  questions (documented in `benchmark/hybrid_results.md`). The
  mitigation is an unsealed, author-written paraphrase probe on
  phrasings the evaluation never showed it: hybrid 11/17 vs
  retrieval-only 6/17, failures printed in
  `benchmark/paraphrase_results.md`.
- **Live-agent runs:** strict sealed scores are graph 4/7 (run 1)
  and 5/7 (run 2); flat scored 0/7 in every attempt. Any higher
  "semantic" reading is the builders' own grading, not a sealed
  score.
- **The externally-authored check is section 4 below** (LongMemEval,
  third-party questions and answers, pre-registered subset): on raw
  chat histories with no fact extraction, the graph conditions tie
  the flat baseline (flat 27/50, graph-window 27/50, graph-session
  28/50) at several times the context tokens. The sealed suites'
  margins come from the extracted fact layer; section 4 bounds the
  claim accordingly.

Full per-question and per-task detail follows.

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

Question set SHA-256: `a919ac03caef083eb1d9cad374ef67af6afe6567071dd6e44a28b548f36d68d4`

Conditions: **graph** = OneFileBrain recall over the Relate store built from src/onefilebrain/realworld.py + realworld_ext.py + realworld_ext2.py + realworld_ext3.py (583 real facts, 225 chains; every fact carries a source note naming where a judge can verify it); **flat** = BM25 top-5 over the same facts as text lines (statement + source note + recording session). A question is correct only if every expected field matches. Context tokens are estimated as ceil(chars/4) for both conditions.

## Totals

| condition | correct | context tokens (total) | avg tokens / question |
|---|---|---|---|
| graph (Relate) | 304/304 | 15989 | 52.6 |
| flat (BM25 top-5) | 90/304 | 65942 | 216.9 |

## By category

| category | n | graph | flat |
|---|---|---|---|
| current | 158 | 158 | 41 |
| as-of | 46 | 46 | 22 |
| supersession | 38 | 38 | 0 |
| provenance | 28 | 28 | 20 |
| dependency | 24 | 24 | 7 |
| impact | 10 | 10 | 0 |

## Per question

| id | category | graph | flat | graph tokens | flat tokens |
|---|---|---|---|---|---|
| rq01 | current | OK | MISS | 55 | 224 |
| rq02 | current | OK | OK | 67 | 249 |
| rq03 | current | OK | MISS | 58 | 217 |
| rq04 | current | OK | OK | 52 | 223 |
| rq05 | current | OK | OK | 53 | 237 |
| rq06 | current | OK | MISS | 51 | 215 |
| rq07 | current | OK | MISS | 52 | 209 |
| rq08 | current | OK | MISS | 62 | 236 |
| rq09 | current | OK | MISS | 64 | 235 |
| rq10 | current | OK | MISS | 50 | 215 |
| rq11 | current | OK | MISS | 47 | 186 |
| rq12 | current | OK | MISS | 52 | 182 |
| rq13 | current | OK | MISS | 63 | 204 |
| rq14 | current | OK | MISS | 58 | 204 |
| rq15 | current | OK | MISS | 54 | 218 |
| rq16 | current | OK | MISS | 59 | 208 |
| rq17 | as-of | OK | MISS | 57 | 200 |
| rq18 | as-of | OK | MISS | 56 | 246 |
| rq19 | as-of | OK | OK | 59 | 227 |
| rq20 | as-of | OK | MISS | 56 | 229 |
| rq21 | as-of | OK | MISS | 54 | 210 |
| rq22 | as-of | OK | MISS | 52 | 210 |
| rq23 | as-of | OK | MISS | 49 | 173 |
| rq24 | as-of | OK | MISS | 58 | 204 |
| rq25 | as-of | OK | MISS | 57 | 220 |
| rq26 | as-of | OK | MISS | 58 | 202 |
| rq27 | as-of | OK | MISS | 59 | 205 |
| rq28 | as-of | OK | MISS | 60 | 228 |
| rq29 | supersession | OK | MISS | 87 | 238 |
| rq30 | supersession | OK | MISS | 111 | 264 |
| rq31 | supersession | OK | MISS | 95 | 226 |
| rq32 | supersession | OK | MISS | 91 | 255 |
| rq33 | supersession | OK | MISS | 85 | 224 |
| rq34 | supersession | OK | MISS | 82 | 186 |
| rq35 | supersession | OK | MISS | 95 | 205 |
| rq36 | supersession | OK | MISS | 95 | 219 |
| rq37 | supersession | OK | MISS | 76 | 225 |
| rq38 | supersession | OK | MISS | 104 | 235 |
| rq39 | provenance | OK | MISS | 20 | 226 |
| rq40 | provenance | OK | OK | 27 | 240 |
| rq41 | provenance | OK | MISS | 18 | 208 |
| rq42 | provenance | OK | OK | 19 | 204 |
| rq43 | provenance | OK | OK | 25 | 212 |
| rq44 | provenance | OK | OK | 23 | 208 |
| rq45 | provenance | OK | OK | 26 | 228 |
| rq46 | provenance | OK | OK | 19 | 187 |
| rq47 | current | OK | OK | 53 | 227 |
| rq48 | current | OK | MISS | 54 | 233 |
| rq49 | current | OK | MISS | 57 | 237 |
| rq50 | current | OK | OK | 54 | 249 |
| rq51 | current | OK | MISS | 60 | 240 |
| rq52 | current | OK | MISS | 54 | 244 |
| rq53 | current | OK | MISS | 55 | 231 |
| rq54 | current | OK | OK | 56 | 249 |
| rq55 | current | OK | MISS | 57 | 234 |
| rq56 | current | OK | OK | 64 | 250 |
| rq57 | current | OK | OK | 59 | 223 |
| rq58 | current | OK | OK | 67 | 223 |
| rq59 | current | OK | OK | 66 | 237 |
| rq60 | current | OK | OK | 55 | 231 |
| rq61 | current | OK | OK | 53 | 234 |
| rq62 | current | OK | MISS | 52 | 232 |
| rq63 | current | OK | OK | 55 | 223 |
| rq64 | current | OK | MISS | 60 | 231 |
| rq65 | current | OK | OK | 58 | 240 |
| rq66 | current | OK | MISS | 55 | 242 |
| rq67 | current | OK | MISS | 59 | 231 |
| rq68 | current | OK | OK | 55 | 241 |
| rq69 | current | OK | MISS | 58 | 235 |
| rq70 | current | OK | MISS | 54 | 235 |
| rq71 | current | OK | MISS | 50 | 226 |
| rq72 | current | OK | MISS | 48 | 209 |
| rq73 | current | OK | OK | 54 | 223 |
| rq74 | current | OK | MISS | 47 | 207 |
| rq75 | current | OK | MISS | 49 | 220 |
| rq76 | current | OK | MISS | 48 | 207 |
| rq77 | current | OK | MISS | 52 | 207 |
| rq78 | current | OK | OK | 49 | 209 |
| rq79 | current | OK | MISS | 49 | 172 |
| rq80 | current | OK | MISS | 47 | 172 |
| rq81 | current | OK | MISS | 49 | 208 |
| rq82 | current | OK | MISS | 50 | 215 |
| rq83 | current | OK | MISS | 55 | 211 |
| rq84 | current | OK | MISS | 56 | 236 |
| rq85 | current | OK | MISS | 53 | 217 |
| rq86 | current | OK | MISS | 63 | 240 |
| rq87 | current | OK | MISS | 56 | 217 |
| rq88 | current | OK | MISS | 51 | 215 |
| rq89 | current | OK | MISS | 52 | 190 |
| rq90 | current | OK | OK | 54 | 232 |
| rq91 | current | OK | MISS | 52 | 213 |
| rq92 | current | OK | MISS | 49 | 188 |
| rq93 | current | OK | MISS | 49 | 198 |
| rq94 | current | OK | MISS | 50 | 193 |
| rq95 | current | OK | MISS | 48 | 186 |
| rq96 | current | OK | MISS | 57 | 198 |
| rq97 | current | OK | OK | 58 | 193 |
| rq98 | current | OK | MISS | 57 | 202 |
| rq99 | current | OK | OK | 53 | 208 |
| rq100 | current | OK | MISS | 50 | 206 |
| rq101 | current | OK | OK | 55 | 200 |
| rq102 | current | OK | MISS | 46 | 212 |
| rq103 | current | OK | OK | 53 | 196 |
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
| rq122 | as-of | OK | OK | 57 | 230 |
| rq123 | as-of | OK | OK | 54 | 232 |
| rq124 | as-of | OK | OK | 55 | 242 |
| rq125 | as-of | OK | MISS | 60 | 249 |
| rq126 | as-of | OK | OK | 60 | 217 |
| rq127 | as-of | OK | MISS | 63 | 231 |
| rq128 | as-of | OK | OK | 60 | 208 |
| rq129 | as-of | OK | OK | 56 | 209 |
| rq130 | as-of | OK | OK | 52 | 200 |
| rq131 | as-of | OK | MISS | 51 | 172 |
| rq132 | as-of | OK | OK | 56 | 211 |
| rq133 | as-of | OK | MISS | 58 | 231 |
| rq134 | as-of | OK | MISS | 53 | 185 |
| rq135 | as-of | OK | MISS | 50 | 193 |
| rq136 | as-of | OK | MISS | 49 | 184 |
| rq137 | as-of | OK | OK | 60 | 200 |
| rq138 | as-of | OK | MISS | 53 | 199 |
| rq139 | as-of | OK | MISS | 60 | 214 |
| rq140 | supersession | OK | MISS | 93 | 250 |
| rq141 | supersession | OK | MISS | 92 | 255 |
| rq142 | supersession | OK | MISS | 98 | 259 |
| rq143 | supersession | OK | MISS | 97 | 240 |
| rq144 | supersession | OK | MISS | 89 | 225 |
| rq145 | supersession | OK | MISS | 93 | 248 |
| rq146 | supersession | OK | MISS | 88 | 209 |
| rq147 | supersession | OK | MISS | 90 | 207 |
| rq148 | supersession | OK | MISS | 90 | 216 |
| rq149 | supersession | OK | MISS | 93 | 209 |
| rq150 | supersession | OK | MISS | 86 | 211 |
| rq151 | supersession | OK | MISS | 87 | 236 |
| rq152 | supersession | OK | MISS | 90 | 209 |
| rq153 | supersession | OK | MISS | 76 | 188 |
| rq154 | provenance | OK | OK | 25 | 212 |
| rq155 | provenance | OK | OK | 24 | 211 |
| rq156 | provenance | OK | OK | 28 | 231 |
| rq157 | provenance | OK | OK | 22 | 204 |
| rq158 | provenance | OK | OK | 24 | 212 |
| rq159 | provenance | OK | OK | 23 | 243 |
| rq160 | provenance | OK | MISS | 20 | 195 |
| rq161 | provenance | OK | MISS | 21 | 202 |
| rq162 | provenance | OK | MISS | 19 | 193 |
| rq163 | provenance | OK | MISS | 24 | 199 |
| rq164 | provenance | OK | MISS | 23 | 188 |
| rq165 | provenance | OK | MISS | 17 | 172 |
| rq166 | dependency | OK | MISS | 16 | 214 |
| rq167 | dependency | OK | MISS | 16 | 208 |
| rq168 | dependency | OK | MISS | 15 | 211 |
| rq169 | dependency | OK | MISS | 15 | 211 |
| rq170 | dependency | OK | MISS | 15 | 186 |
| rq171 | dependency | OK | MISS | 15 | 186 |
| rq172 | dependency | OK | MISS | 19 | 204 |
| rq173 | dependency | OK | MISS | 19 | 206 |
| rq174 | impact | OK | MISS | 17 | 212 |
| rq175 | impact | OK | MISS | 29 | 231 |
| rq176 | impact | OK | MISS | 18 | 172 |
| rq177 | impact | OK | MISS | 17 | 177 |
| rq178 | current | OK | MISS | 52 | 232 |
| rq179 | current | OK | OK | 52 | 238 |
| rq180 | current | OK | MISS | 50 | 218 |
| rq181 | current | OK | MISS | 59 | 251 |
| rq182 | current | OK | MISS | 51 | 240 |
| rq183 | current | OK | OK | 50 | 219 |
| rq184 | current | OK | OK | 59 | 236 |
| rq185 | current | OK | MISS | 62 | 243 |
| rq186 | current | OK | MISS | 56 | 232 |
| rq187 | current | OK | MISS | 56 | 238 |
| rq188 | current | OK | MISS | 57 | 231 |
| rq189 | current | OK | MISS | 51 | 227 |
| rq190 | current | OK | OK | 55 | 226 |
| rq191 | current | OK | MISS | 56 | 235 |
| rq192 | current | OK | MISS | 52 | 234 |
| rq193 | current | OK | MISS | 52 | 238 |
| rq194 | current | OK | MISS | 58 | 244 |
| rq195 | current | OK | OK | 52 | 240 |
| rq196 | current | OK | OK | 64 | 247 |
| rq197 | current | OK | MISS | 62 | 241 |
| rq198 | current | OK | MISS | 59 | 235 |
| rq199 | current | OK | OK | 56 | 234 |
| rq200 | current | OK | OK | 55 | 231 |
| rq201 | current | OK | MISS | 55 | 228 |
| rq202 | current | OK | MISS | 53 | 226 |
| rq203 | current | OK | MISS | 58 | 244 |
| rq204 | current | OK | MISS | 54 | 228 |
| rq205 | current | OK | OK | 56 | 240 |
| rq206 | current | OK | OK | 52 | 208 |
| rq207 | current | OK | MISS | 53 | 207 |
| rq208 | current | OK | MISS | 50 | 206 |
| rq209 | current | OK | MISS | 47 | 201 |
| rq210 | current | OK | MISS | 50 | 213 |
| rq211 | current | OK | MISS | 49 | 207 |
| rq212 | current | OK | MISS | 53 | 217 |
| rq213 | current | OK | MISS | 54 | 205 |
| rq214 | current | OK | MISS | 46 | 205 |
| rq215 | current | OK | MISS | 51 | 209 |
| rq216 | current | OK | OK | 59 | 228 |
| rq217 | current | OK | OK | 51 | 224 |
| rq218 | current | OK | MISS | 49 | 214 |
| rq219 | current | OK | OK | 47 | 196 |
| rq220 | current | OK | OK | 50 | 223 |
| rq221 | current | OK | OK | 49 | 210 |
| rq222 | current | OK | OK | 58 | 222 |
| rq223 | current | OK | MISS | 50 | 210 |
| rq224 | current | OK | MISS | 48 | 208 |
| rq225 | current | OK | MISS | 54 | 207 |
| rq226 | current | OK | MISS | 52 | 209 |
| rq227 | current | OK | MISS | 53 | 191 |
| rq228 | current | OK | MISS | 57 | 214 |
| rq229 | current | OK | MISS | 53 | 207 |
| rq230 | current | OK | MISS | 53 | 199 |
| rq231 | current | OK | MISS | 49 | 178 |
| rq232 | current | OK | MISS | 54 | 229 |
| rq233 | current | OK | MISS | 50 | 190 |
| rq234 | current | OK | MISS | 54 | 219 |
| rq235 | current | OK | MISS | 57 | 213 |
| rq236 | current | OK | OK | 58 | 242 |
| rq237 | current | OK | MISS | 59 | 222 |
| rq238 | current | OK | MISS | 62 | 249 |
| rq239 | current | OK | OK | 59 | 212 |
| rq240 | current | OK | MISS | 54 | 246 |
| rq241 | current | OK | MISS | 54 | 196 |
| rq242 | current | OK | MISS | 58 | 193 |
| rq243 | current | OK | MISS | 49 | 195 |
| rq244 | current | OK | MISS | 55 | 212 |
| rq245 | as-of | OK | MISS | 54 | 218 |
| rq246 | as-of | OK | MISS | 55 | 216 |
| rq247 | as-of | OK | OK | 57 | 234 |
| rq248 | as-of | OK | OK | 60 | 238 |
| rq249 | as-of | OK | OK | 58 | 228 |
| rq250 | as-of | OK | OK | 60 | 238 |
| rq251 | as-of | OK | OK | 55 | 213 |
| rq252 | as-of | OK | OK | 59 | 233 |
| rq253 | as-of | OK | OK | 62 | 240 |
| rq254 | as-of | OK | MISS | 62 | 247 |
| rq255 | as-of | OK | OK | 56 | 223 |
| rq256 | as-of | OK | MISS | 55 | 220 |
| rq257 | as-of | OK | OK | 53 | 208 |
| rq258 | as-of | OK | OK | 51 | 197 |
| rq259 | as-of | OK | OK | 49 | 197 |
| rq260 | as-of | OK | OK | 56 | 207 |
| rq261 | supersession | OK | MISS | 93 | 230 |
| rq262 | supersession | OK | MISS | 94 | 224 |
| rq263 | supersession | OK | MISS | 98 | 245 |
| rq264 | supersession | OK | MISS | 100 | 246 |
| rq265 | supersession | OK | MISS | 97 | 262 |
| rq266 | supersession | OK | MISS | 81 | 240 |
| rq267 | supersession | OK | MISS | 101 | 213 |
| rq268 | supersession | OK | MISS | 95 | 207 |
| rq269 | supersession | OK | MISS | 105 | 206 |
| rq270 | supersession | OK | MISS | 88 | 207 |
| rq271 | supersession | OK | MISS | 117 | 228 |
| rq272 | supersession | OK | MISS | 94 | 223 |
| rq273 | supersession | OK | MISS | 89 | 207 |
| rq274 | supersession | OK | MISS | 81 | 191 |
| rq275 | provenance | OK | OK | 22 | 200 |
| rq276 | provenance | OK | OK | 25 | 210 |
| rq277 | provenance | OK | OK | 25 | 248 |
| rq278 | provenance | OK | OK | 20 | 194 |
| rq279 | provenance | OK | OK | 21 | 208 |
| rq280 | provenance | OK | OK | 20 | 207 |
| rq281 | provenance | OK | OK | 20 | 209 |
| rq282 | provenance | OK | OK | 26 | 242 |
| rq283 | dependency | OK | OK | 15 | 206 |
| rq284 | dependency | OK | OK | 15 | 206 |
| rq285 | dependency | OK | OK | 15 | 205 |
| rq286 | dependency | OK | OK | 15 | 206 |
| rq287 | dependency | OK | OK | 15 | 205 |
| rq288 | dependency | OK | OK | 15 | 208 |
| rq289 | dependency | OK | OK | 15 | 207 |
| rq290 | dependency | OK | MISS | 16 | 204 |
| rq291 | dependency | OK | MISS | 16 | 204 |
| rq292 | dependency | OK | MISS | 16 | 209 |
| rq293 | dependency | OK | MISS | 18 | 191 |
| rq294 | dependency | OK | MISS | 19 | 191 |
| rq295 | dependency | OK | MISS | 16 | 214 |
| rq296 | dependency | OK | MISS | 16 | 214 |
| rq297 | dependency | OK | MISS | 15 | 194 |
| rq298 | dependency | OK | MISS | 15 | 194 |
| rq299 | impact | OK | MISS | 28 | 207 |
| rq300 | impact | OK | MISS | 28 | 208 |
| rq301 | impact | OK | MISS | 27 | 189 |
| rq302 | impact | OK | MISS | 31 | 207 |
| rq303 | impact | OK | MISS | 27 | 180 |
| rq304 | impact | OK | MISS | 17 | 230 |

## Graph misses (honest log)

None.

## Flat-baseline misses

- rq01 (current): Who is the Prime Minister of the United Kingdom now? -> got {'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r447', 'r448']
- rq03 (current): Who is the President of the United States now? -> got {'value': 'Joe Biden'} from lines ['r07', 'r08', 'r247', 'r248', 'r253']
- rq06 (current): Who is the CEO of Microsoft now? -> got {'value': 'Steve Ballmer'} from lines ['r15', 'r16', 'r138', 'r155', 'r165']
- rq07 (current): What is the latest feature release of Python? -> got {'value': 'Python 3.11'} from lines ['r25', 'r26', 'r27', 'r28', 'r547']
- rq08 (current): What is the current LTS line of Node.js? -> got {'value': 'Node.js 18 LTS (Hydrogen)'} from lines ['r29', 'r30', 'r31', 'r32', 'r33']
- rq09 (current): What is the current LTS release of Ubuntu? -> got {'value': 'Ubuntu 20.04 LTS (Focal Fossa)'} from lines ['r33', 'r34', 'r35', 'r212', 'r29']
- rq10 (current): What is the latest version of Android? -> got {'value': 'Android 13'} from lines ['r36', 'r37', 'r38', 'r39', 'r326']
- rq11 (current): What is the latest version of iOS? -> got {'value': 'iOS 16'} from lines ['r40', 'r41', 'r42', 'r43', 'r326']
- rq12 (current): What is Apple's current flagship iPhone? -> got {'value': 'iPhone 14 Pro'} from lines ['r44', 'r45', 'r46', 'r47', 'r24']
- rq13 (current): Which team is the reigning NBA champion? -> got {'value': 'Denver Nuggets'} from lines ['r50', 'r51', 'r52', 'r575', 'r576']
- rq14 (current): Which club is the reigning UEFA Champions League champion? -> got {'value': 'Real Madrid'} from lines ['r53', 'r54', 'r55', 'r56', 'r81']
- rq15 (current): Who is the reigning World Chess Champion? -> got {'value': 'Magnus Carlsen'} from lines ['r59', 'r61', 'r60', 'r103', 'r326']
- rq16 (current): Who is the most recent Nobel Peace Prize laureate? -> got {'value': 'Narges Mohammadi'} from lines ['r65', 'r66', 'r67', 'r260', 'r261']
- rq17 (as-of): Who was the Prime Minister of the United Kingdom on 1 June 2023? -> got {'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r247', 'r358']
- rq18 (as-of): Who was the Prime Minister of Japan on 1 March 2025? -> got {'value': 'Sanae Takaichi'} from lines ['r06', 'r05', 'r04', 'r84', 'r440']
- rq20 (as-of): Who was the Pope on 1 January 2024? -> got {'value': 'Pope Leo XIV'} from lines ['r10', 'r155', 'r330', 'r09', 'r103']
- rq21 (as-of): What was the latest feature release of Python on 1 January 2024? -> got {'value': 'Python 3.13'} from lines ['r27', 'r25', 'r26', 'r28', 'r549']
- rq22 (as-of): What was the latest version of Android on 1 June 2024? -> got {'value': 'Android 16'} from lines ['r39', 'r38', 'r36', 'r37', 'r552']
- rq23 (as-of): What was the latest version of iOS on 1 January 2025? -> got {'value': 'iOS 26'} from lines ['r43', 'r40', 'r41', 'r42', 'r179']
- rq24 (as-of): Which club was the reigning UEFA Champions League champion on 1 January 2024? -> got {'value': 'Real Madrid'} from lines ['r55', 'r53', 'r54', 'r56', 'r81']
- rq25 (as-of): Who was the World Chess Champion on 1 January 2024? -> got {'value': 'Gukesh Dommaraju'} from lines ['r61', 'r59', 'r60', 'r103', 'r565']
- rq26 (as-of): Who was TIME's most recent Person of the Year on 1 June 2024? -> got {'value': 'Donald Trump'} from lines ['r70', 'r68', 'r69', 'r71', 'r259']
- rq27 (as-of): Which team was the reigning World Series champion on 1 June 2024? -> got {'value': 'Los Angeles Dodgers'} from lines ['r61', 'r79', 'r78', 'r59', 'r185']
- rq28 (as-of): Who was the reigning Wimbledon gentlemen's singles champion on 1 August 2024? -> got {'value': 'Novak Djokovic'} from lines ['r74', 'r75', 'r76', 'r270', 'r271']
- rq29 (supersession): Who is the Prime Minister of the United Kingdom now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Liz Truss', 'value': 'Liz Truss'} from lines ['r01', 'r02', 'r03', 'r132', 'r103']
- rq30 (supersession): Who is the Prime Minister of Japan now, who did she succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Sanae Takaichi', 'value': 'Sanae Takaichi'} from lines ['r06', 'r04', 'r05', 'r132', 'r103']
- rq31 (supersession): Who is the President of the United States now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Joe Biden', 'value': 'Joe Biden'} from lines ['r07', 'r08', 'r125', 'r247', 'r248']
- rq32 (supersession): Who is the Pope now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': None, 'value': None} from lines ['r103', 'r125', 'r128', 'r138', 'r132']
- rq33 (supersession): What is the latest feature release of Python, what did it replace, and why was it replaced? -> got {'reason': None, 'superseded_value': 'Python 3.11', 'value': 'Python 3.11'} from lines ['r25', 'r26', 'r27', 'r28', 'r141']
- rq34 (supersession): What is the latest version of iOS, what did it succeed, and why is the numbering unusual? -> got {'reason': None, 'superseded_value': 'iOS 16', 'value': 'iOS 16'} from lines ['r40', 'r41', 'r42', 'r43', 'r326']
- rq35 (supersession): Which club is the reigning Champions League champion, who did it succeed, and why was the win notable? -> got {'reason': None, 'superseded_value': 'Manchester City', 'value': 'Manchester City'} from lines ['r81', 'r80', 'r53', 'r54', 'r55']
- rq36 (supersession): Who is the World Chess Champion now, who did he succeed, and what was historic about the change? -> got {'reason': None, 'superseded_value': 'Magnus Carlsen', 'value': 'Magnus Carlsen'} from lines ['r59', 'r61', 'r60', 'r103', 'r155']
- rq37 (supersession): Who is the CEO of Disney now, who did he succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Bob Chapek', 'value': 'Bob Chapek'} from lines ['r155', 'r21', 'r22', 'r165', 'r138']
- rq38 (supersession): Who is the Formula One World Champion now, who did he succeed, and what run did he end? -> got {'reason': None, 'superseded_value': 'Max Verstappen', 'value': 'Max Verstappen'} from lines ['r57', 'r103', 'r23', 'r58', 'r241']
- rq39 (provenance): In which recording session was the current UK prime minister fact recorded? -> got {'episode': 'we1'} from lines ['r01', 'r02', 'r03', 'r06', 'r260']
- rq41 (provenance): In which recording session was the current Formula One champion fact recorded? -> got {'episode': 'we3'} from lines ['r241', 'r242', 'r259', 'r240', 'r58']
- rq48 (current): Who is the Prime Minister of Canada now? -> got {'value': 'Justin Trudeau'} from lines ['r83', 'r84', 'r447', 'r448', 'r449']
- rq49 (current): Who is the Prime Minister of Australia now? -> got {'value': 'Scott Morrison'} from lines ['r85', 'r86', 'r447', 'r448', 'r449']
- rq51 (current): Who is the President of Brazil now? -> got {'value': 'Jair Bolsonaro'} from lines ['r90', 'r91', 'r326', 'r325', 'r125']
- rq52 (current): Who is the President of South Korea now? -> got {'value': 'Yoon Suk Yeol'} from lines ['r92', 'r93', 'r125', 'r326', 'r325']
- rq53 (current): Who is the Prime Minister of Italy now? -> got {'value': 'Mario Draghi'} from lines ['r94', 'r95', 'r447', 'r448', 'r449']
- rq55 (current): Who is the Prime Minister of Poland now? -> got {'value': 'Mateusz Morawiecki'} from lines ['r99', 'r100', 'r447', 'r448', 'r449']
- rq62 (current): Who is the Governor of Bank of Japan now? -> got {'value': 'Haruhiko Kuroda'} from lines ['r109', 'r110', 'r106', 'r105', 'r06']
- rq64 (current): Who is the Prime Minister of New Zealand now? -> got {'value': 'Jacinda Ardern'} from lines ['r113', 'r114', 'r115', 'r252', 'r447']
- rq66 (current): Who is the President of Argentina now? -> got {'value': 'Alberto Fernández'} from lines ['r118', 'r119', 'r326', 'r325', 'r125']
- rq67 (current): Who is the Prime Minister of Israel now? -> got {'value': 'Yair Lapid'} from lines ['r122', 'r123', 'r121', 'r447', 'r448']
- rq69 (current): Who is the monarch of Denmark (monarchy) now? -> got {'value': 'Queen Margrethe II'} from lines ['r130', 'r131', 'r138', 'r326', 'r325']
- rq70 (current): Who is the President of Finland now? -> got {'value': 'Sauli Niinistö'} from lines ['r135', 'r136', 'r326', 'r325', 'r125']
- rq71 (current): Who is the CEO of Toyota now? -> got {'value': 'Akio Toyoda'} from lines ['r142', 'r143', 'r138', 'r155', 'r165']
- rq72 (current): Who is the CEO of Shell now? -> got {'value': 'Ben van Beurden'} from lines ['r149', 'r150', 'r138', 'r155', 'r165']
- rq74 (current): Who is the CEO of Intel now? -> got {'value': 'Pat Gelsinger'} from lines ['r153', 'r154', 'r138', 'r155', 'r165']
- rq75 (current): Who is the CEO of Boeing now? -> got {'value': 'Dave Calhoun'} from lines ['r155', 'r156', 'r138', 'r165', 'r326']
- rq76 (current): Who is the CEO of Nike now? -> got {'value': 'John Donahoe'} from lines ['r157', 'r158', 'r138', 'r155', 'r165']
- rq77 (current): Who is the CEO of Starbucks now? -> got {'value': 'Kevin Johnson'} from lines ['r159', 'r161', 'r162', 'r160', 'r138']
- rq79 (current): Who is the CEO of X (formerly Twitter) now? -> got {'value': 'Parag Agrawal'} from lines ['r172', 'r173', 'r171', 'r174', 'r175']
- rq80 (current): What is the latest version of Go (programming language) now? -> got {'value': 'Go 1.21'} from lines ['r176', 'r177', 'r178', 'r179', 'r180']
- rq81 (current): What is the latest version of Ruby (programming language) now? -> got {'value': 'Ruby 3.3'} from lines ['r182', 'r183', 'r526', 'r527', 'r528']
- rq82 (current): What is the latest version of React now? -> got {'value': 'React 18'} from lines ['r184', 'r185', 'r138', 'r326', 'r325']
- rq83 (current): What is the latest version of Kubernetes now? -> got {'value': 'Kubernetes 1.29'} from lines ['r186', 'r187', 'r188', 'r189', 'r190']
- rq84 (current): What is the latest version of PostgreSQL now? -> got {'value': 'PostgreSQL 15'} from lines ['r192', 'r193', 'r194', 'r195', 'r138']
- rq85 (current): What is the latest version of MongoDB now? -> got {'value': 'MongoDB 7.0'} from lines ['r196', 'r197', 'r138', 'r326', 'r325']
- rq86 (current): What is the current longterm Linux kernel? -> got {'value': 'Linux 6.1 (longterm)'} from lines ['r199', 'r200', 'r201', 'r198', 'r326']
- rq87 (current): What is the latest version of Debian now? -> got {'value': 'Debian 11 (Bullseye)'} from lines ['r202', 'r203', 'r204', 'r138', 'r326']
- rq88 (current): What is the latest version of Windows (client) now? -> got {'value': 'Windows 10'} from lines ['r205', 'r206', 'r138', 'r326', 'r325']
- rq89 (current): What is the latest version of macOS now? -> got {'value': 'macOS Ventura'} from lines ['r207', 'r208', 'r209', 'r210', 'r138']
- rq91 (current): What is the latest LTS release of Java (OpenJDK LTS) now? -> got {'value': 'Java 17 LTS'} from lines ['r213', 'r214', 'r215', 'r33', 'r34']
- rq92 (current): What is the latest version of .NET now? -> got {'value': '.NET 7'} from lines ['r216', 'r217', 'r218', 'r219', 'r227']
- rq93 (current): What is the latest version of Swift (programming language) now? -> got {'value': 'Swift 6.0'} from lines ['r221', 'r220', 'r222', 'r138', 'r313']
- rq94 (current): What is the latest version of Kotlin now? -> got {'value': 'Kotlin 1.9'} from lines ['r223', 'r224', 'r225', 'r226', 'r138']
- rq95 (current): What is the latest version of PHP now? -> got {'value': 'PHP 8.2'} from lines ['r227', 'r228', 'r229', 'r230', 'r138']
- rq96 (current): Which team is the reigning Super Bowl champion? -> got {'value': 'Kansas City Chiefs'} from lines ['r231', 'r233', 'r232', 'r260', 'r261']
- rq98 (current): Which team is the reigning WNBA champion? -> got {'value': 'New York Liberty'} from lines ['r238', 'r239', 'r237', 'r260', 'r261']
- rq100 (current): Who is the reigning MotoGP World Champion? -> got {'value': 'Jorge Martín'} from lines ['r244', 'r245', 'r243', 'r103', 'r59']
- rq102 (current): Which team is the reigning UEFA European Championship champion? -> got {'value': None} from lines ['r53', 'r54', 'r55', 'r56', 'r108']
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
- rq125 (as-of): Who was the Prime Minister of Netherlands on 1 January 2023? -> got {'value': 'Dick Schoof'} from lines ['r98', 'r97', 'r132', 'r114', 'r155']
- rq127 (as-of): Who was the Prime Minister of Israel on 1 January 2022? -> got {'value': 'Yair Lapid'} from lines ['r122', 'r123', 'r121', 'r86', 'r442']
- rq131 (as-of): Who was the CEO of X (formerly Twitter) on 1 June 2022? -> got {'value': 'Elon Musk'} from lines ['r173', 'r172', 'r171', 'r174', 'r175']
- rq133 (as-of): What was the latest version of PostgreSQL on 1 January 2024? -> got {'value': 'PostgreSQL 17'} from lines ['r194', 'r192', 'r193', 'r195', 'r225']
- rq134 (as-of): What was the latest version of macOS on 1 January 2024? -> got {'value': 'macOS Sequoia'} from lines ['r209', 'r207', 'r208', 'r210', 'r225']
- rq135 (as-of): What was the latest version of .NET on 1 June 2024? -> got {'value': '.NET 9'} from lines ['r218', 'r552', 'r229', 'r216', 'r217']
- rq136 (as-of): What was the latest version of PHP on 1 June 2024? -> got {'value': 'PHP 8.4'} from lines ['r229', 'r227', 'r228', 'r230', 'r552']
- rq138 (as-of): Who was the most recent Heisman Trophy winner on 1 June 2024? -> got {'value': 'Travis Hunter'} from lines ['r267', 'r266', 'r268', 'r265', 'r260']
- rq139 (as-of): Which book had won the most recent Booker Prize as of 1 June 2024? -> got {'value': 'Orbital by Samantha Harvey'} from lines ['r260', 'r261', 'r297', 'r259', 'r298']
- rq140 (supersession): Who is the Prime Minister of Canada now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Justin Trudeau', 'value': 'Justin Trudeau'} from lines ['r83', 'r84', 'r132', 'r103', 'r125']
- rq141 (supersession): Who is the Prime Minister of Australia now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Scott Morrison', 'value': 'Scott Morrison'} from lines ['r85', 'r86', 'r132', 'r103', 'r125']
- rq142 (supersession): Who is the Prime Minister of Netherlands now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Dick Schoof', 'value': 'Dick Schoof'} from lines ['r132', 'r98', 'r97', 'r103', 'r125']
- rq143 (supersession): Who is the Prime Minister of New Zealand now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Jacinda Ardern', 'value': 'Jacinda Ardern'} from lines ['r113', 'r114', 'r115', 'r252', 'r132']
- rq144 (supersession): Who is the President of World Bank now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Ajay Banga', 'value': 'Ajay Banga'} from lines ['r106', 'r105', 'r103', 'r109', 'r110']
- rq145 (supersession): Who is the Governor of Bank of Japan now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Haruhiko Kuroda', 'value': 'Haruhiko Kuroda'} from lines ['r109', 'r110', 'r132', 'r103', 'r125']
- rq146 (supersession): Who is the CEO of Shell now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Ben van Beurden', 'value': 'Ben van Beurden'} from lines ['r149', 'r150', 'r155', 'r165', 'r138']
- rq147 (supersession): Who is the CEO of Intel now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Pat Gelsinger', 'value': 'Pat Gelsinger'} from lines ['r153', 'r154', 'r155', 'r165', 'r138']
- rq148 (supersession): Who is the CEO of Starbucks now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Kevin Johnson', 'value': 'Kevin Johnson'} from lines ['r155', 'r165', 'r138', 'r159', 'r161']
- rq149 (supersession): Who is the CEO of OpenAI now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Sam Altman', 'value': 'Sam Altman'} from lines ['r168', 'r155', 'r169', 'r170', 'r165']
- rq150 (supersession): What is the latest version of Kubernetes now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Kubernetes 1.29', 'value': 'Kubernetes 1.29'} from lines ['r186', 'r187', 'r188', 'r189', 'r190']
- rq151 (supersession): What is the latest version of PostgreSQL now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'PostgreSQL 15', 'value': 'PostgreSQL 15'} from lines ['r192', 'r193', 'r194', 'r195', 'r138']
- rq152 (supersession): What is the latest version of Debian now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Debian 11 (Bullseye)', 'value': 'Debian 11 (Bullseye)'} from lines ['r202', 'r203', 'r204', 'r138', 'r307']
- rq153 (supersession): What is the latest version of .NET now, who or what did it succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': '.NET 7', 'value': '.NET 7'} from lines ['r216', 'r217', 'r218', 'r219', 'r227']
- rq160 (provenance): In which recording session was the current OpenAI fact recorded? -> got {'episode': 'we5'} from lines ['r168', 'r169', 'r170', 'r260', 'r261']
- rq161 (provenance): In which recording session was the current Starbucks fact recorded? -> got {'episode': 'we5'} from lines ['r159', 'r161', 'r162', 'r160', 'r260']
- rq162 (provenance): In which recording session was the current Shell fact recorded? -> got {'episode': 'we5'} from lines ['r149', 'r150', 'r260', 'r261', 'r313']
- rq163 (provenance): In which recording session was the current Heisman Trophy fact recorded? -> got {'episode': 'we2'} from lines ['r266', 'r267', 'r268', 'r265', 'r260']
- rq164 (provenance): In which recording session was the current .NET fact recorded? -> got {'episode': 'we1'} from lines ['r216', 'r217', 'r218', 'r219', 'r227']
- rq165 (provenance): In which recording session was the current X (formerly Twitter) fact recorded? -> got {'episode': 'we5'} from lines ['r172', 'r173', 'r171', 'r175', 'r174']
- rq166 (dependency): Which recorded fact does Django 5.2 LTS depend on? -> got {'depends_on': []} from lines ['r212', 'r211', 'r379', 'r378', 'r198']
- rq167 (dependency): Which recorded fact does Django 4.2 LTS depend on? -> got {'depends_on': []} from lines ['r211', 'r212', 'r378', 'r261', 'r379']
- rq168 (dependency): Which recorded fact does Kubernetes 1.34 depend on? -> got {'depends_on': []} from lines ['r191', 'r186', 'r187', 'r188', 'r189']
- rq169 (dependency): Which recorded fact does Kubernetes 1.29 depend on? -> got {'depends_on': []} from lines ['r186', 'r187', 'r188', 'r189', 'r190']
- rq170 (dependency): Which recorded fact does the iPhone 17 Pro depend on? -> got {'depends_on': []} from lines ['r47', 'r44', 'r45', 'r46', 'r260']
- rq171 (dependency): Which recorded fact does the iPhone 15 Pro depend on? -> got {'depends_on': []} from lines ['r45', 'r44', 'r46', 'r47', 'r260']
- rq172 (dependency): Which recorded fact does Debian 13 (Trixie) depend on? -> got {'depends_on': []} from lines ['r204', 'r202', 'r203', 'r260', 'r261']
- rq173 (dependency): Which recorded fact does Android 16 depend on? -> got {'depends_on': []} from lines ['r39', 'r36', 'r37', 'r38', 'r260']
- rq174 (impact): Which recorded facts depend on Python 3.13? -> got {'impacted': []} from lines ['r27', 'r25', 'r26', 'r28', 'r260']
- rq175 (impact): Which recorded facts depend on the Linux 6.12 longterm kernel? -> got {'impacted': []} from lines ['r201', 'r200', 'r199', 'r198', 'r370']
- rq176 (impact): Which recorded facts depend on Go 1.24? -> got {'impacted': []} from lines ['r179', 'r176', 'r177', 'r178', 'r180']
- rq177 (impact): Which recorded facts depend on iOS 26? -> got {'impacted': []} from lines ['r43', 'r260', 'r40', 'r41', 'r42']
- rq178 (current): Who is the President of Chile now? -> got {'value': 'Sebastián Piñera'} from lines ['r398', 'r399', 'r326', 'r325', 'r125']
- rq180 (current): Who is the President of Peru now? -> got {'value': 'Pedro Castillo'} from lines ['r402', 'r403', 'r404', 'r326', 'r325']
- rq181 (current): Who is the President of the Philippines now? -> got {'value': 'Rodrigo Duterte'} from lines ['r405', 'r406', 'r326', 'r325', 'r125']
- rq182 (current): Who is the President of Taiwan now? -> got {'value': 'Tsai Ing-wen'} from lines ['r407', 'r408', 'r326', 'r325', 'r125']
- rq185 (current): Who is the President of Sri Lanka now? -> got {'value': 'Gotabaya Rajapaksa'} from lines ['r417', 'r418', 'r419', 'r326', 'r325']
- rq186 (current): Who is the Prime Minister of Nepal now? -> got {'value': 'Pushpa Kamal Dahal'} from lines ['r420', 'r422', 'r421', 'r447', 'r448']
- rq187 (current): Who is the Prime Minister of Portugal now? -> got {'value': 'António Costa'} from lines ['r423', 'r424', 'r447', 'r448', 'r449']
- rq188 (current): Who is the Chancellor of Austria now? -> got {'value': 'Karl Nehammer'} from lines ['r425', 'r426', 'r427', 'r138', 'r310']
- rq189 (current): Who is the President of Romania now? -> got {'value': 'Ilie Bolojan'} from lines ['r429', 'r428', 'r430', 'r326', 'r325']
- rq191 (current): Who is the Prime Minister of Norway now? -> got {'value': 'Erna Solberg'} from lines ['r433', 'r434', 'r447', 'r448', 'r449']
- rq192 (current): Who is the President of Kenya now? -> got {'value': 'Uhuru Kenyatta'} from lines ['r435', 'r436', 'r326', 'r325', 'r125']
- rq193 (current): Who is the President of Nigeria now? -> got {'value': 'Muhammadu Buhari'} from lines ['r437', 'r438', 'r326', 'r325', 'r125']
- rq194 (current): Who is the Prime Minister of Malaysia now? -> got {'value': 'Mahathir Mohamad'} from lines ['r439', 'r440', 'r441', 'r442', 'r447']
- rq197 (current): Who is the Prime Minister of Iceland now? -> got {'value': 'Katrín Jakobsdóttir'} from lines ['r447', 'r448', 'r449', 'r326', 'r325']
- rq198 (current): Who is the Prime Minister of Lithuania now? -> got {'value': 'Ingrida Šimonytė'} from lines ['r450', 'r451', 'r452', 'r447', 'r448']
- rq201 (current): Who is the Prime Minister of Slovakia now? -> got {'value': 'Eduard Heger'} from lines ['r457', 'r458', 'r459', 'r447', 'r448']
- rq202 (current): Who is the Prime Minister of Serbia now? -> got {'value': 'Ana Brnabić'} from lines ['r460', 'r461', 'r462', 'r447', 'r448']
- rq203 (current): Who is the President of Cyprus now? -> got {'value': 'Nicos Anastasiades'} from lines ['r463', 'r464', 'r326', 'r325', 'r125']
- rq204 (current): Who is the Prime Minister of Malta now? -> got {'value': 'Joseph Muscat'} from lines ['r465', 'r466', 'r447', 'r448', 'r449']
- rq207 (current): Who is the CEO of Unilever now? -> got {'value': 'Alan Jope'} from lines ['r472', 'r473', 'r474', 'r138', 'r155']
- rq208 (current): Who is the CEO of BP now? -> got {'value': 'Bernard Looney'} from lines ['r475', 'r476', 'r138', 'r155', 'r165']
- rq209 (current): Who is the chairman of TSMC now? -> got {'value': 'Mark Liu'} from lines ['r477', 'r478', 'r138', 'r145', 'r326']
- rq210 (current): Who is the CEO of HSBC now? -> got {'value': 'Noel Quinn'} from lines ['r479', 'r480', 'r138', 'r155', 'r165']
- rq211 (current): Who is the CEO of UBS now? -> got {'value': 'Ralph Hamers'} from lines ['r481', 'r482', 'r138', 'r155', 'r165']
- rq212 (current): Who is the CEO of Rolls-Royce now? -> got {'value': 'Warren East'} from lines ['r483', 'r484', 'r138', 'r155', 'r165']
- rq213 (current): Who is the CEO of Lockheed Martin now? -> got {'value': 'Marillyn Hewson'} from lines ['r485', 'r486', 'r138', 'r507', 'r508']
- rq214 (current): Who is the CEO of Ford now? -> got {'value': 'Jim Hackett'} from lines ['r487', 'r488', 'r138', 'r155', 'r165']
- rq215 (current): Who is the CEO of Roche now? -> got {'value': 'Severin Schwan'} from lines ['r489', 'r490', 'r138', 'r155', 'r165']
- rq218 (current): Who is the CEO of Adidas now? -> got {'value': 'Kasper Rorsted'} from lines ['r495', 'r496', 'r138', 'r155', 'r165']
- rq223 (current): Who is the CEO of BASF now? -> got {'value': 'Kurt Bock'} from lines ['r506', 'r507', 'r508', 'r138', 'r155']
- rq224 (current): Who is the CEO of Bayer now? -> got {'value': 'Werner Baumann'} from lines ['r509', 'r510', 'r138', 'r155', 'r165']
- rq225 (current): What is the latest version of V8 (JavaScript engine) now? -> got {'value': 'V8 13.0'} from lines ['r511', 'r512', 'r513', 'r514', 'r515']
- rq226 (current): What is the latest version of Next.js now? -> got {'value': 'Next.js 14'} from lines ['r518', 'r519', 'r520', 'r29', 'r30']
- rq227 (current): What is the latest version of Angular now? -> got {'value': 'Angular 17'} from lines ['r521', 'r522', 'r523', 'r524', 'r525']
- rq228 (current): What is the latest version of Ruby on Rails now? -> got {'value': 'Ruby on Rails 7.1'} from lines ['r526', 'r527', 'r528', 'r529', 'r182']
- rq229 (current): What is the latest version of Laravel now? -> got {'value': 'Laravel 10'} from lines ['r530', 'r531', 'r532', 'r138', 'r326']
- rq230 (current): What is the latest version of PyTorch now? -> got {'value': 'PyTorch 2.3'} from lines ['r534', 'r535', 'r536', 'r537', 'r533']
- rq231 (current): What is the latest version of LLVM now? -> got {'value': 'LLVM 16'} from lines ['r538', 'r539', 'r540', 'r541', 'r542']
- rq232 (current): What is the latest version of GCC now? -> got {'value': 'GCC 13'} from lines ['r544', 'r545', 'r546', 'r138', 'r326']
- rq233 (current): What is the latest version of Git now? -> got {'value': 'Git 2.40'} from lines ['r547', 'r548', 'r549', 'r550', 'r138']
- rq234 (current): What is the latest version of Terraform now? -> got {'value': 'Terraform 1.5'} from lines ['r551', 'r552', 'r553', 'r138', 'r326']
- rq235 (current): What is the latest version of Docker Engine now? -> got {'value': 'Docker Engine 24'} from lines ['r554', 'r555', 'r556', 'r138', 'r326']
- rq237 (current): Which team is the reigning champion of The International (Dota 2)? -> got {'value': 'Team Spirit'} from lines ['r561', 'r562', 'r563', 'r104', 'r260']
- rq238 (current): Who is the reigning PDC World Darts Champion? -> got {'value': 'Luke Humphries'} from lines ['r565', 'r566', 'r564', 'r103', 'r59']
- rq240 (current): Who won the most recent Academy Award for Best Director? -> got {'value': None} from lines ['r299', 'r302', 'r300', 'r301', 'r303']
- rq241 (current): Who is the most recent NFL Most Valuable Player? -> got {'value': 'Lamar Jackson'} from lines ['r573', 'r574', 'r572', 'r575', 'r576']
- rq242 (current): Who is the most recent NBA Most Valuable Player? -> got {'value': 'Joel Embiid'} from lines ['r575', 'r576', 'r577', 'r573', 'r574']
- rq243 (current): Who is the most recent winner of the Giro d'Italia? -> got {'value': 'Primož Roglič'} from lines ['r578', 'r580', 'r579', 'r260', 'r261']
- rq244 (current): Who is the most recent winner of the Vuelta a España? -> got {'value': 'Sepp Kuss'} from lines ['r581', 'r582', 'r583', 'r259', 'r343']
- rq245 (as-of): Who was the President of Peru on 6 January 2023? -> got {'value': 'Pedro Castillo'} from lines ['r402', 'r403', 'r404', 'r155', 'r200']
- rq246 (as-of): Who was the President of Vietnam on 1 April 2023? -> got {'value': 'Nguyễn Xuân Phúc'} from lines ['r409', 'r410', 'r412', 'r411', 'r143']
- rq254 (as-of): Who was the Prime Minister of Lithuania on 11 January 2025? -> got {'value': 'Inga Ruginienė'} from lines ['r452', 'r450', 'r451', 'r06', 'r155']
- rq256 (as-of): Who was the Prime Minister of Serbia on 1 June 2024? -> got {'value': 'Ana Brnabić'} from lines ['r460', 'r461', 'r462', 'r05', 'r552']
- rq261 (supersession): Who is the President of Peru now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Pedro Castillo', 'value': 'Pedro Castillo'} from lines ['r125', 'r402', 'r403', 'r404', 'r132']
- rq262 (supersession): Who is the President of Vietnam now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Lương Cường', 'value': 'Lương Cường'} from lines ['r125', 'r412', 'r411', 'r409', 'r410']
- rq263 (supersession): Who is the Prime Minister of Pakistan now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Shehbaz Sharif', 'value': 'Shehbaz Sharif'} from lines ['r414', 'r413', 'r415', 'r416', 'r132']
- rq264 (supersession): Who is the Prime Minister of Nepal now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Pushpa Kamal Dahal', 'value': 'Pushpa Kamal Dahal'} from lines ['r420', 'r422', 'r421', 'r132', 'r103']
- rq265 (supersession): Who is the Chancellor of Austria now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Karl Nehammer', 'value': 'Karl Nehammer'} from lines ['r425', 'r426', 'r427', 'r132', 'r103']
- rq266 (supersession): Who is the President of Romania now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Ilie Bolojan', 'value': 'Ilie Bolojan'} from lines ['r125', 'r429', 'r428', 'r430', 'r132']
- rq267 (supersession): Who is the CEO of Nestlé now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Philipp Navratil', 'value': 'Philipp Navratil'} from lines ['r155', 'r165', 'r138', 'r471', 'r469']
- rq268 (supersession): Who is the CEO of Unilever now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Alan Jope', 'value': 'Alan Jope'} from lines ['r472', 'r473', 'r474', 'r155', 'r165']
- rq269 (supersession): Who is the CEO of BP now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Bernard Looney', 'value': 'Bernard Looney'} from lines ['r475', 'r476', 'r155', 'r165', 'r138']
- rq270 (supersession): Who is the CEO of UBS now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Ralph Hamers', 'value': 'Ralph Hamers'} from lines ['r481', 'r482', 'r155', 'r165', 'r138']
- rq271 (supersession): Who is the CEO of Novo Nordisk now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Maziar Mike Doustdar', 'value': 'Maziar Mike Doustdar'} from lines ['r492', 'r491', 'r155', 'r165', 'r138']
- rq272 (supersession): Who is the CEO of Paramount now, who did they succeed, and why did the change happen? -> got {'reason': None, 'superseded_value': 'Bob Bakish', 'value': 'Bob Bakish'} from lines ['r500', 'r501', 'r155', 'r165', 'r138']
- rq273 (supersession): What is the latest version of V8 (JavaScript engine) now, what did it replace, and why was it replaced? -> got {'reason': None, 'superseded_value': 'V8 13.0', 'value': 'V8 13.0'} from lines ['r511', 'r512', 'r513', 'r514', 'r515']
- rq274 (supersession): What is the latest version of Angular now, what did it replace, and why was it replaced? -> got {'reason': None, 'superseded_value': 'Angular 17', 'value': 'Angular 17'} from lines ['r521', 'r522', 'r523', 'r524', 'r525']
- rq290 (dependency): Which recorded fact does Next.js 14 depend on? -> got {'depends_on': []} from lines ['r518', 'r519', 'r520', 'r392', 'r29']
- rq291 (dependency): Which recorded fact does Next.js 15 depend on? -> got {'depends_on': []} from lines ['r519', 'r518', 'r520', 'r391', 'r29']
- rq292 (dependency): Which recorded fact does Next.js 16 depend on? -> got {'depends_on': []} from lines ['r520', 'r518', 'r519', 'r29', 'r30']
- rq293 (dependency): Which recorded fact does Angular 20 depend on? -> got {'depends_on': []} from lines ['r524', 'r521', 'r522', 'r523', 'r525']
- rq294 (dependency): Which recorded fact does Angular 21 depend on? -> got {'depends_on': []} from lines ['r525', 'r521', 'r522', 'r523', 'r524']
- rq295 (dependency): Which recorded fact does Ruby on Rails 8.0 depend on? -> got {'depends_on': ['r182']} from lines ['r528', 'r529', 'r526', 'r527', 'r182']
- rq296 (dependency): Which recorded fact does Ruby on Rails 8.1 depend on? -> got {'depends_on': ['r182']} from lines ['r529', 'r528', 'r526', 'r527', 'r182']
- rq297 (dependency): Which recorded fact does Laravel 11 depend on? -> got {'depends_on': []} from lines ['r531', 'r530', 'r532', 'r260', 'r261']
- rq298 (dependency): Which recorded fact does Laravel 12 depend on? -> got {'depends_on': []} from lines ['r531', 'r532', 'r530', 'r260', 'r261']
- rq299 (impact): Which recorded facts depend on V8 13.4? -> got {'impacted': ['r384', 'r385', 'r386', 'r387', 'r388']} from lines ['r513', 'r511', 'r512', 'r514', 'r515']
- rq300 (impact): Which recorded facts depend on V8 14.2? -> got {'impacted': ['r384', 'r385', 'r386', 'r389', 'r390']} from lines ['r512', 'r516', 'r517', 'r511', 'r513']
- rq301 (impact): Which recorded facts depend on React 19? -> got {'impacted': []} from lines ['r185', 'r184', 'r523', 'r47', 'r250']
- rq302 (impact): Which recorded facts depend on Ruby 3.2? -> got {'impacted': ['r526', 'r527']} from lines ['r181', 'r182', 'r183', 'r527', 'r526']
- rq303 (impact): Which recorded facts depend on PHP 8.2? -> got {'impacted': []} from lines ['r227', 'r228', 'r229', 'r230', 'r197']
- rq304 (impact): Which recorded facts depend on Node.js 22 LTS (Jod)? -> got {'impacted': []} from lines ['r31', 'r29', 'r30', 'r32', 'r393']

---

# Agent-level task evaluation — graph memory vs flat memory

Task set SHA-256: `10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470`

Methodology: a **deterministic tool-using harness** (fixed task policy, no LLM in the loop, no external API keys) assembles a deliverable from multiple memory lookups. Graph tools are the OneFileBrain recall API — the same operations exposed over MCP. Flat tools are BM25 search over the same facts as text lines plus the recall benchmark's extractor. A task succeeds iff every required field matches and no forbidden (stale / superseded / retracted) value appears in the deliverable. This measures the memory layer's effect on task completion. The same tasks have also been run by real LLM agents (via MCP for the graph condition): see `benchmark/llm_agent_results.md`.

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

## 4 — External evaluation (third-party authored, unsealed)

# External benchmark results — LongMemEval (third-party authored)

Protocol: `benchmark/EXTERNAL.md` (committed before this run).
Data file SHA-256 verified: `08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894`

Dataset: **LongMemEval** (`longmemeval_s`, Wu et al., ICLR 2025),
used as-is; subset = every 10th instance by file order, N = 50.
Metric: deterministic **answer-evidence recall** — the gold answer
string appears in the context the condition hands to a model.
Not the official LLM-judge accuracy; not comparable to published
LongMemEval scores. Context tokens: ceil(chars/4), as everywhere
in this repo.

## Totals

| condition | answer found | total context tokens | avg tokens / question |
|---|---|---|---|
| flat (BM25 top-5 turns) | 27/50 | 63088 | 1261.8 |
| graph-window (seeds + NEXT +/-2) | 27/50 | 236056 | 4721.1 |
| graph-session (seeds + whole session) | 28/50 | 506419 | 10128.4 |

## By question type

| type | n | flat | graph-window | graph-session |
|---|---|---|---|---|
| single-session-user | 7 | 6 | 6 | 6 |
| multi-session | 14 | 9 | 9 | 10 |
| single-session-preference | 3 | 0 | 0 | 0 |
| temporal-reasoning | 13 | 3 | 3 | 3 |
| knowledge-update | 8 | 6 | 6 | 6 |
| single-session-assistant | 5 | 3 | 3 | 3 |

## Per instance

| id | type | flat | graph-window | graph-session | flat tok | win tok | ses tok |
|---|---|---|---|---|---|---|---|
| e47becba | single-session-user | OK | OK | OK | 1286 | 5052 | 14798 |
| 5d3d2817 | single-session-user | OK | OK | OK | 1089 | 6034 | 9753 |
| c8c3f81d | single-session-user | OK | OK | OK | 2188 | 4556 | 6020 |
| b86304ba | single-session-user | MISS | MISS | MISS | 1460 | 5785 | 16119 |
| 15745da0 | single-session-user | OK | OK | OK | 1723 | 4896 | 9176 |
| 76d63226 | single-session-user | OK | OK | OK | 1006 | 3638 | 5497 |
| c14c00dd | single-session-user | OK | OK | OK | 1463 | 6317 | 12961 |
| 0a995998 | multi-session | OK | OK | OK | 1783 | 6090 | 13913 |
| c4a1ceb8 | multi-session | OK | OK | OK | 1832 | 6043 | 14811 |
| 80ec1f4f | multi-session | OK | OK | OK | 1554 | 4741 | 8805 |
| 00ca467f | multi-session | OK | OK | OK | 1984 | 7371 | 14161 |
| a9f6b44c | multi-session | OK | OK | OK | 1398 | 3740 | 8747 |
| 1a8a66a6 | multi-session | OK | OK | OK | 568 | 4977 | 15823 |
| edced276_abs | multi-session | MISS | MISS | MISS | 1469 | 6966 | 13832 |
| caf03d32 | single-session-preference | MISS | MISS | MISS | 263 | 5718 | 13482 |
| 505af2f5 | single-session-preference | MISS | MISS | MISS | 681 | 5925 | 9485 |
| 1c0ddc50 | single-session-preference | MISS | MISS | MISS | 371 | 5517 | 12126 |
| e6041065 | multi-session | MISS | MISS | MISS | 524 | 4970 | 13418 |
| e25c3b8d | multi-session | MISS | MISS | MISS | 1506 | 2418 | 2908 |
| 720133ac | multi-session | MISS | MISS | OK | 1241 | 5001 | 9590 |
| 0ea62687 | multi-session | OK | OK | OK | 1140 | 4939 | 11805 |
| 09ba9854 | multi-session | OK | OK | OK | 1110 | 4762 | 5489 |
| a346bb18 | multi-session | OK | OK | OK | 1679 | 5727 | 14843 |
| a96c20ee_abs | multi-session | MISS | MISS | MISS | 1816 | 5338 | 11216 |
| gpt4_4929293a | temporal-reasoning | OK | OK | OK | 927 | 3919 | 7821 |
| gpt4_18c2b244 | temporal-reasoning | MISS | MISS | MISS | 1771 | 4673 | 9847 |
| gpt4_45189cb4 | temporal-reasoning | MISS | MISS | MISS | 2833 | 4932 | 8341 |
| gpt4_8e165409 | temporal-reasoning | MISS | MISS | MISS | 1884 | 3744 | 7075 |
| gpt4_85da3956 | temporal-reasoning | MISS | MISS | MISS | 1361 | 2090 | 2656 |
| gpt4_d6585ce9 | temporal-reasoning | MISS | MISS | MISS | 1632 | 6255 | 16345 |
| 4dfccbf8 | temporal-reasoning | MISS | MISS | MISS | 1048 | 4491 | 17147 |
| 0bb5a684 | temporal-reasoning | MISS | MISS | MISS | 1073 | 4549 | 4549 |
| gpt4_70e84552 | temporal-reasoning | MISS | MISS | MISS | 1555 | 5295 | 12165 |
| e4e14d04 | temporal-reasoning | MISS | MISS | MISS | 499 | 5563 | 7438 |
| d01c6aa8 | temporal-reasoning | OK | OK | OK | 864 | 5134 | 9422 |
| 6613b389 | temporal-reasoning | OK | OK | OK | 1007 | 5660 | 11600 |
| gpt4_70e84552_abs | temporal-reasoning | MISS | MISS | MISS | 1438 | 2917 | 9554 |
| 945e3d21 | knowledge-update | OK | OK | OK | 535 | 5810 | 11543 |
| 4d6b87c8 | knowledge-update | OK | OK | OK | 629 | 4416 | 6987 |
| e493bb7c | knowledge-update | OK | OK | OK | 1173 | 4764 | 7796 |
| e61a7584 | knowledge-update | OK | OK | OK | 1317 | 4193 | 6758 |
| 59524333 | knowledge-update | OK | OK | OK | 955 | 3702 | 6033 |
| 69fee5aa | knowledge-update | MISS | MISS | MISS | 1465 | 5016 | 10965 |
| ba61f0b9 | knowledge-update | OK | OK | OK | 1403 | 4495 | 8256 |
| 0ddfec37_abs | knowledge-update | MISS | MISS | MISS | 773 | 3918 | 11757 |
| 7e00a6cb | single-session-assistant | OK | OK | OK | 620 | 2990 | 12753 |
| 58470ed2 | single-session-assistant | MISS | MISS | MISS | 1926 | 3649 | 11446 |
| 1b9b7252 | single-session-assistant | OK | OK | OK | 1233 | 2460 | 4051 |
| fca762bc | single-session-assistant | OK | OK | OK | 1572 | 3888 | 12961 |
| ac031881 | single-session-assistant | MISS | MISS | MISS | 461 | 1012 | 2375 |

## Misses — flat

- b86304ba (single-session-user): How much is the painting of a sunset worth in terms of the amount I paid for it? -> gold: 'The painting is worth triple what I paid for it.'
- edced276_abs (multi-session): How many days did I spend in total traveling in Hawaii and in Seattle? -> gold: 'The information provided is not enough. You mentioned traveling for 10 days in Hawaii but did not mention abything about the trip to Seattle.'
- caf03d32 (single-session-preference): I've been struggling with my slow cooker recipes. Any advice on getting better results? -> gold: 'The user would prefer responses that provide tips and advice specifically tailored to their slow cooker experiences, utilizing their recent success with beef stew and interest in making yogurt in the slow cooker. They might not prefer general slow cooker recipes or advice unrelated to their specific experiences and interests.'
- 505af2f5 (single-session-preference): I was thinking of trying a new coffee creamer recipe. Any recommendations? -> gold: 'The user would prefer responses that suggest variations on their existing almond milk, vanilla extract, and honey creamer recipe or new ideas that align with their goals of reducing sugar intake and saving money. They might not prefer responses that recommend commercial creamer products or recipes that are high in sugar or expensive.'
- 1c0ddc50 (single-session-preference): Can you suggest some activities I can do during my commute to work? -> gold: 'The user would prefer suggestions related to listening to new podcasts or audiobooks, especially the genre beyond true crime or self-improvement, such as history. They may not be interested in activities that require visual attention, such as reading or watching videos, as they are commuting. The user would not prefer general podcast topics such as true crime or self-improvement, as the user wants to explore other topics.'
- e6041065 (multi-session): What percentage of packed shoes did I wear on my last trip? -> gold: '40%'
- e25c3b8d (multi-session): How much did I save on the designer handbag at TK Maxx? -> gold: '$300'
- 720133ac (multi-session): What is the total cost of Lola's vet visit and flea medication? -> gold: '$75'
- a96c20ee_abs (multi-session): At which university did I present a poster for my undergrad course research project? -> gold: 'The information provided is not enough. You did not mention presenting a poster for your undergrad course research project.'
- gpt4_18c2b244 (temporal-reasoning): What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'? -> gold: 'First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.'
- gpt4_45189cb4 (temporal-reasoning): What is the order of the sports events I watched in January? -> gold: 'First, I attended a NBA game at the Staples Center, then I watched the College Football National Championship game, and finally, I watched the NFL playoffs.'
- gpt4_8e165409 (temporal-reasoning): How many days passed between the day I repotted the previous spider plant and the day I gave my neighbor, Mrs. Johnson, a few cuttings from my spider plant? -> gold: '14 days. 15 days (including the last day) is also acceptable.'
- gpt4_85da3956 (temporal-reasoning): How many weeks ago did I attend the 'Summer Nights' festival at Universal Studios Hollywood? -> gold: '3 weeks ago'
- gpt4_d6585ce9 (temporal-reasoning): Who did I go with to the music event last Saturday? -> gold: 'my parents'
- 4dfccbf8 (temporal-reasoning): What did I do with Rachel on the Wednesday two months ago? -> gold: 'I started taking ukulele lessons with Rachel.'
- 0bb5a684 (temporal-reasoning): How many days before the team meeting I was preparing for did I attend the workshop on 'Effective Communication in the Workplace'? -> gold: '7 days. 8 days (including the last day) is also acceptable.'
- gpt4_70e84552 (temporal-reasoning): Which task did I complete first, fixing the fence or trimming the goats' hooves? -> gold: 'Fixing the fence'
- e4e14d04 (temporal-reasoning): How long had I been a member of 'Book Lovers Unite' when I attended the meetup? -> gold: 'Two weeks'
- gpt4_70e84552_abs (temporal-reasoning): Which task did I complete first, fixing the fence or purchasing three cows from Peter? -> gold: 'The information provided is not enough. You mentioned fixing the fence but did not mention purchasing cows from Peter.'
- 69fee5aa (knowledge-update): How many pre-1920 American coins do I have in my collection? -> gold: '38'
- 0ddfec37_abs (knowledge-update): How many autographed football have I added to my collection in the first three months of collection? -> gold: 'The information provided is not enough. You mentioned collecting autographed baseball but not football.'
- 58470ed2 (single-session-assistant): I was going through our previous conversation about The Library of Babel, and I wanted to confirm - what did Borges say about the center and circumference of the Library? -> gold: "According to Borges, 'The Library is a sphere whose exact center is any one of its hexagons and whose circumference is inaccessible.'"
- ac031881 (single-session-assistant): I'm trying to recall what the designation on my jumpsuit was that helped me find the file number in the records room? -> gold: "The designation on your jumpsuit was 'LIV'."

## Misses — graph-window

- b86304ba (single-session-user): How much is the painting of a sunset worth in terms of the amount I paid for it? -> gold: 'The painting is worth triple what I paid for it.'
- edced276_abs (multi-session): How many days did I spend in total traveling in Hawaii and in Seattle? -> gold: 'The information provided is not enough. You mentioned traveling for 10 days in Hawaii but did not mention abything about the trip to Seattle.'
- caf03d32 (single-session-preference): I've been struggling with my slow cooker recipes. Any advice on getting better results? -> gold: 'The user would prefer responses that provide tips and advice specifically tailored to their slow cooker experiences, utilizing their recent success with beef stew and interest in making yogurt in the slow cooker. They might not prefer general slow cooker recipes or advice unrelated to their specific experiences and interests.'
- 505af2f5 (single-session-preference): I was thinking of trying a new coffee creamer recipe. Any recommendations? -> gold: 'The user would prefer responses that suggest variations on their existing almond milk, vanilla extract, and honey creamer recipe or new ideas that align with their goals of reducing sugar intake and saving money. They might not prefer responses that recommend commercial creamer products or recipes that are high in sugar or expensive.'
- 1c0ddc50 (single-session-preference): Can you suggest some activities I can do during my commute to work? -> gold: 'The user would prefer suggestions related to listening to new podcasts or audiobooks, especially the genre beyond true crime or self-improvement, such as history. They may not be interested in activities that require visual attention, such as reading or watching videos, as they are commuting. The user would not prefer general podcast topics such as true crime or self-improvement, as the user wants to explore other topics.'
- e6041065 (multi-session): What percentage of packed shoes did I wear on my last trip? -> gold: '40%'
- e25c3b8d (multi-session): How much did I save on the designer handbag at TK Maxx? -> gold: '$300'
- 720133ac (multi-session): What is the total cost of Lola's vet visit and flea medication? -> gold: '$75'
- a96c20ee_abs (multi-session): At which university did I present a poster for my undergrad course research project? -> gold: 'The information provided is not enough. You did not mention presenting a poster for your undergrad course research project.'
- gpt4_18c2b244 (temporal-reasoning): What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'? -> gold: 'First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.'
- gpt4_45189cb4 (temporal-reasoning): What is the order of the sports events I watched in January? -> gold: 'First, I attended a NBA game at the Staples Center, then I watched the College Football National Championship game, and finally, I watched the NFL playoffs.'
- gpt4_8e165409 (temporal-reasoning): How many days passed between the day I repotted the previous spider plant and the day I gave my neighbor, Mrs. Johnson, a few cuttings from my spider plant? -> gold: '14 days. 15 days (including the last day) is also acceptable.'
- gpt4_85da3956 (temporal-reasoning): How many weeks ago did I attend the 'Summer Nights' festival at Universal Studios Hollywood? -> gold: '3 weeks ago'
- gpt4_d6585ce9 (temporal-reasoning): Who did I go with to the music event last Saturday? -> gold: 'my parents'
- 4dfccbf8 (temporal-reasoning): What did I do with Rachel on the Wednesday two months ago? -> gold: 'I started taking ukulele lessons with Rachel.'
- 0bb5a684 (temporal-reasoning): How many days before the team meeting I was preparing for did I attend the workshop on 'Effective Communication in the Workplace'? -> gold: '7 days. 8 days (including the last day) is also acceptable.'
- gpt4_70e84552 (temporal-reasoning): Which task did I complete first, fixing the fence or trimming the goats' hooves? -> gold: 'Fixing the fence'
- e4e14d04 (temporal-reasoning): How long had I been a member of 'Book Lovers Unite' when I attended the meetup? -> gold: 'Two weeks'
- gpt4_70e84552_abs (temporal-reasoning): Which task did I complete first, fixing the fence or purchasing three cows from Peter? -> gold: 'The information provided is not enough. You mentioned fixing the fence but did not mention purchasing cows from Peter.'
- 69fee5aa (knowledge-update): How many pre-1920 American coins do I have in my collection? -> gold: '38'
- 0ddfec37_abs (knowledge-update): How many autographed football have I added to my collection in the first three months of collection? -> gold: 'The information provided is not enough. You mentioned collecting autographed baseball but not football.'
- 58470ed2 (single-session-assistant): I was going through our previous conversation about The Library of Babel, and I wanted to confirm - what did Borges say about the center and circumference of the Library? -> gold: "According to Borges, 'The Library is a sphere whose exact center is any one of its hexagons and whose circumference is inaccessible.'"
- ac031881 (single-session-assistant): I'm trying to recall what the designation on my jumpsuit was that helped me find the file number in the records room? -> gold: "The designation on your jumpsuit was 'LIV'."

## Misses — graph-session

- b86304ba (single-session-user): How much is the painting of a sunset worth in terms of the amount I paid for it? -> gold: 'The painting is worth triple what I paid for it.'
- edced276_abs (multi-session): How many days did I spend in total traveling in Hawaii and in Seattle? -> gold: 'The information provided is not enough. You mentioned traveling for 10 days in Hawaii but did not mention abything about the trip to Seattle.'
- caf03d32 (single-session-preference): I've been struggling with my slow cooker recipes. Any advice on getting better results? -> gold: 'The user would prefer responses that provide tips and advice specifically tailored to their slow cooker experiences, utilizing their recent success with beef stew and interest in making yogurt in the slow cooker. They might not prefer general slow cooker recipes or advice unrelated to their specific experiences and interests.'
- 505af2f5 (single-session-preference): I was thinking of trying a new coffee creamer recipe. Any recommendations? -> gold: 'The user would prefer responses that suggest variations on their existing almond milk, vanilla extract, and honey creamer recipe or new ideas that align with their goals of reducing sugar intake and saving money. They might not prefer responses that recommend commercial creamer products or recipes that are high in sugar or expensive.'
- 1c0ddc50 (single-session-preference): Can you suggest some activities I can do during my commute to work? -> gold: 'The user would prefer suggestions related to listening to new podcasts or audiobooks, especially the genre beyond true crime or self-improvement, such as history. They may not be interested in activities that require visual attention, such as reading or watching videos, as they are commuting. The user would not prefer general podcast topics such as true crime or self-improvement, as the user wants to explore other topics.'
- e6041065 (multi-session): What percentage of packed shoes did I wear on my last trip? -> gold: '40%'
- e25c3b8d (multi-session): How much did I save on the designer handbag at TK Maxx? -> gold: '$300'
- a96c20ee_abs (multi-session): At which university did I present a poster for my undergrad course research project? -> gold: 'The information provided is not enough. You did not mention presenting a poster for your undergrad course research project.'
- gpt4_18c2b244 (temporal-reasoning): What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'? -> gold: 'First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.'
- gpt4_45189cb4 (temporal-reasoning): What is the order of the sports events I watched in January? -> gold: 'First, I attended a NBA game at the Staples Center, then I watched the College Football National Championship game, and finally, I watched the NFL playoffs.'
- gpt4_8e165409 (temporal-reasoning): How many days passed between the day I repotted the previous spider plant and the day I gave my neighbor, Mrs. Johnson, a few cuttings from my spider plant? -> gold: '14 days. 15 days (including the last day) is also acceptable.'
- gpt4_85da3956 (temporal-reasoning): How many weeks ago did I attend the 'Summer Nights' festival at Universal Studios Hollywood? -> gold: '3 weeks ago'
- gpt4_d6585ce9 (temporal-reasoning): Who did I go with to the music event last Saturday? -> gold: 'my parents'
- 4dfccbf8 (temporal-reasoning): What did I do with Rachel on the Wednesday two months ago? -> gold: 'I started taking ukulele lessons with Rachel.'
- 0bb5a684 (temporal-reasoning): How many days before the team meeting I was preparing for did I attend the workshop on 'Effective Communication in the Workplace'? -> gold: '7 days. 8 days (including the last day) is also acceptable.'
- gpt4_70e84552 (temporal-reasoning): Which task did I complete first, fixing the fence or trimming the goats' hooves? -> gold: 'Fixing the fence'
- e4e14d04 (temporal-reasoning): How long had I been a member of 'Book Lovers Unite' when I attended the meetup? -> gold: 'Two weeks'
- gpt4_70e84552_abs (temporal-reasoning): Which task did I complete first, fixing the fence or purchasing three cows from Peter? -> gold: 'The information provided is not enough. You mentioned fixing the fence but did not mention purchasing cows from Peter.'
- 69fee5aa (knowledge-update): How many pre-1920 American coins do I have in my collection? -> gold: '38'
- 0ddfec37_abs (knowledge-update): How many autographed football have I added to my collection in the first three months of collection? -> gold: 'The information provided is not enough. You mentioned collecting autographed baseball but not football.'
- 58470ed2 (single-session-assistant): I was going through our previous conversation about The Library of Babel, and I wanted to confirm - what did Borges say about the center and circumference of the Library? -> gold: "According to Borges, 'The Library is a sphere whose exact center is any one of its hexagons and whose circumference is inaccessible.'"
- ac031881 (single-session-assistant): I'm trying to recall what the designation on my jumpsuit was that helped me find the file number in the records room? -> gold: "The designation on your jumpsuit was 'LIV'."

---

## Analysis (hand-written, appended after the run)

**The headline is a draw, and we publish it as one.** On raw,
unextracted chat histories, graph traversal expansion over BM25
seeds buys essentially nothing: graph-window ties flat exactly
(27/50) at 3.7x the context tokens, and graph-session nets a single
extra question (28/50) at 8.0x the tokens. Where the extra context
helps is the one place intuition says it should — multi-session
questions (graph-session 10/14 vs flat 9/14). Everywhere else it is
neutral: knowledge-update 6/8 for all three conditions,
single-session-user 6/7 for all three.

**Two categories defeat every condition, for metric reasons that
cut against all three equally.** Temporal-reasoning scores 3/13
across the board: those answers must be *computed* from dates and
durations, not located, so answer-string containment cannot credit
a context that contains the evidence but not the derived string.
Single-session-preference scores 0/3 across the board: the gold
answers are synthesised preference statements that appear nowhere
verbatim. The official LLM-judge scoring would credit some of
these; our deterministic protocol credits none, for anyone.

**What this bounds — and what it does not touch.** This run
deliberately uses none of OneFileBrain's fact machinery: no
extracted (entity, predicate, value) triples, no bi-temporal
windows, no supersession. Over raw chat, the graph degenerates to
"BM25 plus neighbourhood expansion", and neighbourhood expansion
mostly adds tokens, not answers. The sealed suites' margins
(304/304 vs 90/304; 7/7 vs 1/7 agent tasks) come from the extracted
fact layer — supersession closing stale windows instead of letting
stale chunks compete — which is precisely the layer this benchmark
cannot exercise, because LongMemEval histories are chat, not facts.
Read together, the two results say: the graph earns its keep when
memory is *structured as facts with validity*, and does not earn
it as a generic retrieval wrapper. We would rather publish that
boundary than a fourth self-authored win.

**It also validates the baseline.** Flat BM25 over 5 turns finds
the answer evidence in 27/50 third-party histories at ~1.3k tokens
per question. The flat baseline in our sealed suites is not a
strawman; on neutral ground it is genuinely strong, which is what
makes the sealed-suite contrast (same baseline, 90/304 there)
worth anything.

**Process note.** The first execution of this runner contained a
bug: Cypher relationship uniqueness in the chained `IN_SESSION`
pattern excluded each seed turn from its own session expansion
(graph-session initially read 26/50). The bug was found because
the result was non-monotonic, fixed with a regression test
(`tests/test_external_eval.py`), and the run repeated; the numbers
above are the corrected run. Both commits are in git history.
