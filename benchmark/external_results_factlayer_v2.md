# External benchmark — the fact layer on LongMemEval, v2 (mechanism demonstration)

Protocol: `benchmark/EXTERNAL-ADDENDUM-FACTLAYER-V2-2026-12-12.md` (written before this run).
Data file SHA-256 verified: `08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894`

Dataset: **LongMemEval** (`longmemeval_s`, Wu et al., ICLR 2025),
used as-is; all 500 instances, in file order.

**This is a mechanism demonstration, not a benchmark condition.**
It runs the bi-temporal fact layer itself - deterministic rule
extraction into a real OneFileBrain store per instance,
SUPERSEDES chains, `Memory.fact_as_of` - on third-party data,
and reports what the mechanism does there. No win/loss claim
on hit rate is registered or made; the hit counts below are
reported exactly as measured. Metric: deterministic
**answer-evidence recall** (the gold answer string appears in
the context the route produces) - not the official LLM-judge
accuracy. Context tokens: ceil(chars/4), as everywhere in
this repo.

v2 changes only the two deterministic front ends, as
pre-registered in the v2 addendum: the extractor's pattern
library and the question router are broadened (v1 patterns
kept verbatim; additions written from the dataset's question
types and generic statement forms, not from per-instance
gold answers). The store build, the query path, the
statement layer and the scoring are unchanged from v1; the
fact-stmt route is the built-in control.

## Typed route (the mechanism under demonstration)

| measure | count |
|---|---|
| instances | 500 |
| routed (router returned an (entity, predicate) pair) | 18 |
| fired (routed AND >= 1 extracted fact for the pair) | 4 |
| hits (repo metric, over fired) | 3 |
| value hits (gold key in the returned value itself) | 3 |
| mechanism-correct as-of answers (returned value = chain's current value at the question date) | 4/4 checked |
| avg context tokens over fired instances | 69.5 |

## fact-stmt route (retrieval over extracted statement facts)

Hits: **170/500**; avg context tokens 358.8 per question.

## Extraction coverage (all 500, extraction only)

| type | n | with >=1 typed fact | typed facts | statement facts | with a supersession chain | chains | SUPERSEDES edges |
|---|---|---|---|---|---|---|---|
| single-session-user | 70 | 59 | 141 | 40853 | 32 | 33 | 58 |
| multi-session | 133 | 107 | 270 | 77839 | 65 | 70 | 122 |
| single-session-preference | 30 | 22 | 50 | 17523 | 11 | 12 | 21 |
| temporal-reasoning | 133 | 111 | 296 | 77884 | 65 | 69 | 147 |
| knowledge-update | 78 | 60 | 145 | 45960 | 36 | 36 | 68 |
| single-session-assistant | 56 | 46 | 113 | 32821 | 25 | 27 | 51 |
| **all** | **500** | **405 (81.0%)** | **1015** | **292880** | **234 (46.8%)** | **247** | **467** |

Typed-fact predicates: university 802, residence 121, age 41, job_title 13, employer 10, hometown 8, car 5, pet_cat_name 4, mortgage_preapproval 3, personal_best_time 3, allergy 2, salary 2, degree 1.

## Named mechanism cases (registered in advance)

### 852ce960

Mortgage pre-approval. Registered expectation: two extracted values forming a chain; the as-of query at the question date returns the later value.

- Question (2023-12-18): What was the amount I was pre-approved for when I got my mortgage from Wells Fargo?
- Gold answer: '$400,000'
- Route: user.mortgage_preapproval; fired: yes
- Extracted chain for the routed pair:
  - $350,000 (valid 2023-08-11 .. 2023-11-30)
  - $400,000 (valid 2023-11-30 .. now)
- Answer path: as_of; returned value: '$400,000'
- Scored hit: OK; value hit: OK; mechanism-correct: OK

### 6a1eabeb

Charity 5K personal best. Registered expectation: supersession resolves to the later time; the benchmark metric may still score MISS on the gold string's format. Mechanism-correct and scored hit are separate facts.

- Question (2023-06-25): What was my personal best time in the charity 5K run?
- Gold answer: '25 minutes and 50 seconds (or 25:50)'
- Route: user.personal_best_time; fired: yes
- Extracted chain for the routed pair:
  - 27:12 (valid 2023-05-23 .. 2023-05-30)
  - 25:50 (valid 2023-05-30 .. now)
- Answer path: as_of; returned value: '25:50'
- Scored hit: MISS; value hit: MISS; mechanism-correct: OK

### 830ce83f

The disclosed router-bug instance ("Where did Rachel move to ...?"). Included to make the effect of the pre-registered fix visible, whichever way it lands.

- Question (2023-06-13): Where did Rachel move to after her recent relocation?
- Gold answer: 'the suburbs'
- Route: rachel.residence; fired: yes
- Extracted chain for the routed pair:
  - the suburbs (valid 2023-05-27 .. now)
- Answer path: as_of; returned value: 'the suburbs'
- Scored hit: OK; value hit: OK; mechanism-correct: OK

## Every firing of the typed route

| id | type | route | facts for pair | returned value | gold | scored | value hit | mechanism-correct |
|---|---|---|---|---|---|---|---|---|
| 0862e8bf | single-session-user | user.pet_cat_name | 1 | Luna | Luna | OK | OK | OK |
| 6a1eabeb | knowledge-update | user.personal_best_time | 2 | 25:50 | 25 minutes and 50 seconds (or 25:50) | MISS | MISS | OK |
| 830ce83f | knowledge-update | rachel.residence | 1 | the suburbs | the suburbs | OK | OK | OK |
| 852ce960 | knowledge-update | user.mortgage_preapproval | 2 | $400,000 | $400,000 | OK | OK | OK |

## Per instance

| id | type | typed facts | chain | route | fact-typed | fact-stmt | typed tok | stmt tok |
|---|---|---|---|---|---|---|---|---|
| e47becba | single-session-user | 3 | Y | - | - | OK | 0 | 306 |
| 118b2229 | single-session-user | 0 | - | - | - | OK | 0 | 272 |
| 51a45a95 | single-session-user | 0 | - | - | - | MISS | 0 | 338 |
| 58bf7951 | single-session-user | 1 | - | - | - | MISS | 0 | 365 |
| 1e043500 | single-session-user | 5 | Y | - | - | OK | 0 | 334 |
| c5e8278d | single-session-user | 0 | - | - | - | OK | 0 | 397 |
| 6ade9755 | single-session-user | 0 | - | - | - | OK | 0 | 269 |
| 6f9b354f | single-session-user | 0 | - | - | - | OK | 0 | 267 |
| 58ef2f1c | single-session-user | 2 | - | - | - | MISS | 0 | 388 |
| f8c5f88b | single-session-user | 3 | Y | - | - | OK | 0 | 336 |
| 5d3d2817 | single-session-user | 2 | - | - | - | OK | 0 | 330 |
| 7527f7e2 | single-session-user | 2 | Y | - | - | OK | 0 | 279 |
| c960da58 | single-session-user | 3 | - | - | - | OK | 0 | 282 |
| 3b6f954b | single-session-user | 2 | Y | - | - | MISS | 0 | 289 |
| 726462e0 | single-session-user | 3 | Y | - | - | OK | 0 | 396 |
| 94f70d80 | single-session-user | 3 | Y | - | - | OK | 0 | 288 |
| 66f24dbb | single-session-user | 3 | Y | user.birthday | - | OK | 0 | 571 |
| ad7109d1 | single-session-user | 1 | - | - | - | MISS | 0 | 266 |
| af8d2e46 | single-session-user | 2 | - | - | - | OK | 0 | 319 |
| dccbc061 | single-session-user | 2 | Y | - | - | OK | 0 | 363 |
| c8c3f81d | single-session-user | 1 | - | - | - | OK | 0 | 235 |
| 8ebdbe50 | single-session-user | 2 | Y | - | - | OK | 0 | 308 |
| 6b168ec8 | single-session-user | 4 | Y | - | - | OK | 0 | 335 |
| 75499fd8 | single-session-user | 0 | - | - | - | MISS | 0 | 204 |
| 21436231 | single-session-user | 1 | - | - | - | OK | 0 | 372 |
| 95bcc1c8 | single-session-user | 2 | - | - | - | OK | 0 | 259 |
| 0862e8bf | single-session-user | 4 | Y | user.pet_cat_name | OK | OK | 65 | 295 |
| 853b0a1d | single-session-user | 1 | - | - | - | OK | 0 | 330 |
| a06e4cfe | single-session-user | 1 | - | - | - | OK | 0 | 307 |
| 37d43f65 | single-session-user | 2 | - | - | - | OK | 0 | 314 |
| b86304ba | single-session-user | 2 | Y | - | - | MISS | 0 | 300 |
| d52b4f67 | single-session-user | 2 | - | - | - | OK | 0 | 359 |
| 25e5aa4f | single-session-user | 0 | - | - | - | MISS | 0 | 305 |
| caf9ead2 | single-session-user | 3 | Y | - | - | OK | 0 | 337 |
| 8550ddae | single-session-user | 1 | - | - | - | OK | 0 | 313 |
| 60d45044 | single-session-user | 1 | - | - | - | OK | 0 | 270 |
| 3f1e9474 | single-session-user | 2 | - | - | - | OK | 0 | 313 |
| 86b68151 | single-session-user | 0 | - | - | - | OK | 0 | 285 |
| 577d4d32 | single-session-user | 3 | Y | - | - | OK | 0 | 362 |
| ec81a493 | single-session-user | 3 | Y | - | - | OK | 0 | 355 |
| 15745da0 | single-session-user | 3 | Y | - | - | OK | 0 | 300 |
| e01b8e2f | single-session-user | 3 | Y | - | - | OK | 0 | 326 |
| bc8a6e93 | single-session-user | 7 | Y | user.birthday | - | OK | 0 | 352 |
| ccb36322 | single-session-user | 2 | Y | - | - | OK | 0 | 313 |
| 001be529 | single-session-user | 1 | - | - | - | MISS | 0 | 265 |
| b320f3f8 | single-session-user | 0 | - | - | - | OK | 0 | 302 |
| 19b5f2b3 | single-session-user | 5 | Y | - | - | MISS | 0 | 342 |
| 4fd1909e | single-session-user | 2 | Y | - | - | OK | 0 | 319 |
| 545bd2b5 | single-session-user | 1 | - | - | - | OK | 0 | 319 |
| 8a137a7f | single-session-user | 1 | - | - | - | OK | 0 | 317 |
| 76d63226 | single-session-user | 4 | Y | - | - | OK | 0 | 341 |
| 86f00804 | single-session-user | 1 | - | - | - | MISS | 0 | 376 |
| 8e9d538c | single-session-user | 1 | - | - | - | OK | 0 | 304 |
| 311778f1 | single-session-user | 2 | Y | - | - | OK | 0 | 451 |
| c19f7a0b | single-session-user | 3 | Y | - | - | OK | 0 | 390 |
| 4100d0a0 | single-session-user | 4 | Y | - | - | MISS | 0 | 281 |
| 29f2956b | single-session-user | 1 | - | - | - | OK | 0 | 354 |
| 1faac195 | single-session-user | 3 | Y | - | - | OK | 0 | 314 |
| faba32e5 | single-session-user | 1 | - | - | - | OK | 0 | 370 |
| f4f1d8a4 | single-session-user | 2 | - | user.birthday | - | OK | 0 | 360 |
| c14c00dd | single-session-user | 0 | - | - | - | MISS | 0 | 301 |
| 36580ce8 | single-session-user | 2 | Y | - | - | OK | 0 | 265 |
| 3d86fd0a | single-session-user | 2 | - | - | - | OK | 0 | 284 |
| a82c026e | single-session-user | 4 | Y | - | - | OK | 0 | 398 |
| 0862e8bf_abs | single-session-user | 5 | Y | - | - | MISS | 0 | 265 |
| 15745da0_abs | single-session-user | 2 | Y | - | - | MISS | 0 | 386 |
| bc8a6e93_abs | single-session-user | 5 | Y | user.birthday | - | MISS | 0 | 329 |
| 19b5f2b3_abs | single-session-user | 0 | - | - | - | MISS | 0 | 320 |
| 29f2956b_abs | single-session-user | 1 | - | - | - | MISS | 0 | 275 |
| f4f1d8a4_abs | single-session-user | 1 | - | user.birthday | - | MISS | 0 | 333 |
| 0a995998 | multi-session | 0 | - | - | - | OK | 0 | 273 |
| 6d550036 | multi-session | 3 | Y | - | - | OK | 0 | 276 |
| gpt4_59c863d7 | multi-session | 0 | - | - | - | MISS | 0 | 285 |
| b5ef892d | multi-session | 2 | Y | - | - | MISS | 0 | 414 |
| e831120c | multi-session | 2 | Y | - | - | MISS | 0 | 264 |
| 3a704032 | multi-session | 1 | - | - | - | OK | 0 | 328 |
| gpt4_d84a3211 | multi-session | 0 | - | - | - | MISS | 0 | 341 |
| aae3761f | multi-session | 0 | - | - | - | MISS | 0 | 383 |
| gpt4_f2262a51 | multi-session | 1 | - | - | - | MISS | 0 | 271 |
| dd2973ad | multi-session | 5 | Y | - | - | MISS | 0 | 340 |
| c4a1ceb8 | multi-session | 2 | Y | - | - | OK | 0 | 333 |
| gpt4_a56e767c | multi-session | 1 | - | - | - | MISS | 0 | 385 |
| 6cb6f249 | multi-session | 2 | Y | - | - | MISS | 0 | 253 |
| 46a3abf7 | multi-session | 3 | Y | - | - | OK | 0 | 323 |
| 36b9f61e | multi-session | 4 | Y | - | - | MISS | 0 | 346 |
| 28dc39ac | multi-session | 2 | Y | - | - | MISS | 0 | 388 |
| gpt4_2f8be40d | multi-session | 1 | - | - | - | MISS | 0 | 261 |
| 2e6d26dc | multi-session | 3 | Y | - | - | OK | 0 | 337 |
| gpt4_15e38248 | multi-session | 1 | - | - | - | OK | 0 | 367 |
| 88432d0a | multi-session | 2 | Y | - | - | MISS | 0 | 333 |
| 80ec1f4f | multi-session | 2 | - | - | - | OK | 0 | 270 |
| d23cf73b | multi-session | 2 | Y | - | - | OK | 0 | 326 |
| gpt4_7fce9456 | multi-session | 4 | Y | - | - | MISS | 0 | 415 |
| d682f1a2 | multi-session | 3 | - | - | - | OK | 0 | 344 |
| 7024f17c | multi-session | 4 | Y | - | - | MISS | 0 | 400 |
| gpt4_5501fe77 | multi-session | 4 | Y | - | - | OK | 0 | 353 |
| gpt4_2ba83207 | multi-session | 1 | - | - | - | MISS | 0 | 440 |
| 2318644b | multi-session | 2 | Y | - | - | MISS | 0 | 381 |
| 2ce6a0f2 | multi-session | 3 | Y | - | - | OK | 0 | 262 |
| gpt4_d12ceb0e | multi-session | 2 | - | - | - | MISS | 0 | 354 |
| 00ca467f | multi-session | 3 | Y | - | - | OK | 0 | 264 |
| b3c15d39 | multi-session | 0 | - | - | - | MISS | 0 | 510 |
| gpt4_31ff4165 | multi-session | 2 | Y | - | - | OK | 0 | 318 |
| eeda8a6d | multi-session | 1 | - | - | - | MISS | 0 | 328 |
| 2788b940 | multi-session | 0 | - | - | - | OK | 0 | 309 |
| 60bf93ed | multi-session | 3 | Y | - | - | MISS | 0 | 297 |
| 9d25d4e0 | multi-session | 2 | - | - | - | OK | 0 | 286 |
| 129d1232 | multi-session | 1 | - | - | - | MISS | 0 | 402 |
| 60472f9c | multi-session | 0 | - | - | - | OK | 0 | 340 |
| gpt4_194be4b3 | multi-session | 2 | Y | - | - | MISS | 0 | 317 |
| a9f6b44c | multi-session | 0 | - | - | - | OK | 0 | 586 |
| d851d5ba | multi-session | 2 | Y | - | - | MISS | 0 | 436 |
| 5a7937c8 | multi-session | 3 | Y | - | - | MISS | 0 | 422 |
| gpt4_ab202e7f | multi-session | 4 | Y | - | - | MISS | 0 | 269 |
| gpt4_e05b82a6 | multi-session | 2 | Y | - | - | MISS | 0 | 394 |
| gpt4_731e37d7 | multi-session | 14 | Y | - | - | MISS | 0 | 441 |
| edced276 | multi-session | 2 | - | - | - | MISS | 0 | 295 |
| 10d9b85a | multi-session | 2 | - | - | - | MISS | 0 | 330 |
| e3038f8c | multi-session | 1 | - | - | - | MISS | 0 | 356 |
| 2b8f3739 | multi-session | 3 | Y | - | - | MISS | 0 | 432 |
| 1a8a66a6 | multi-session | 4 | Y | - | - | OK | 0 | 263 |
| c2ac3c61 | multi-session | 2 | - | - | - | OK | 0 | 384 |
| bf659f65 | multi-session | 3 | Y | - | - | OK | 0 | 271 |
| gpt4_372c3eed | multi-session | 3 | Y | - | - | MISS | 0 | 443 |
| gpt4_2f91af09 | multi-session | 1 | - | - | - | OK | 0 | 396 |
| 81507db6 | multi-session | 1 | - | - | - | OK | 0 | 314 |
| 88432d0a_abs | multi-session | 2 | - | - | - | MISS | 0 | 324 |
| 80ec1f4f_abs | multi-session | 2 | Y | - | - | MISS | 0 | 270 |
| eeda8a6d_abs | multi-session | 1 | - | - | - | MISS | 0 | 332 |
| 60bf93ed_abs | multi-session | 0 | - | - | - | MISS | 0 | 272 |
| edced276_abs | multi-session | 1 | - | - | - | MISS | 0 | 264 |
| gpt4_372c3eed_abs | multi-session | 3 | Y | - | - | MISS | 0 | 401 |
| 8a2466db | single-session-preference | 3 | Y | - | - | MISS | 0 | 299 |
| 06878be2 | single-session-preference | 2 | Y | - | - | MISS | 0 | 265 |
| 75832dbd | single-session-preference | 1 | - | - | - | MISS | 0 | 317 |
| 0edc2aef | single-session-preference | 1 | - | - | - | MISS | 0 | 309 |
| 35a27287 | single-session-preference | 0 | - | - | - | MISS | 0 | 288 |
| 32260d93 | single-session-preference | 3 | Y | - | - | MISS | 0 | 301 |
| 195a1a1b | single-session-preference | 2 | Y | - | - | MISS | 0 | 235 |
| afdc33df | single-session-preference | 0 | - | - | - | MISS | 0 | 343 |
| caf03d32 | single-session-preference | 3 | Y | - | - | MISS | 0 | 226 |
| 54026fce | single-session-preference | 1 | - | - | - | MISS | 0 | 297 |
| 06f04340 | single-session-preference | 2 | - | - | - | MISS | 0 | 295 |
| 6b7dfb22 | single-session-preference | 0 | - | - | - | MISS | 0 | 322 |
| 1a1907b4 | single-session-preference | 2 | - | - | - | MISS | 0 | 312 |
| 09d032c9 | single-session-preference | 1 | - | - | - | MISS | 0 | 408 |
| 38146c39 | single-session-preference | 2 | Y | - | - | MISS | 0 | 298 |
| d24813b1 | single-session-preference | 2 | - | - | - | MISS | 0 | 363 |
| 57f827a0 | single-session-preference | 4 | Y | - | - | MISS | 0 | 372 |
| 95228167 | single-session-preference | 2 | - | - | - | MISS | 0 | 291 |
| 505af2f5 | single-session-preference | 2 | Y | - | - | MISS | 0 | 339 |
| 75f70248 | single-session-preference | 0 | - | - | - | MISS | 0 | 305 |
| d6233ab6 | single-session-preference | 1 | - | - | - | MISS | 0 | 238 |
| 1da05512 | single-session-preference | 7 | Y | - | - | MISS | 0 | 289 |
| fca70973 | single-session-preference | 1 | - | - | - | MISS | 0 | 281 |
| b6025781 | single-session-preference | 5 | Y | - | - | MISS | 0 | 369 |
| a89d7624 | single-session-preference | 0 | - | - | - | MISS | 0 | 285 |
| b0479f84 | single-session-preference | 0 | - | - | - | MISS | 0 | 258 |
| 1d4e3b97 | single-session-preference | 0 | - | - | - | MISS | 0 | 340 |
| 07b6f563 | single-session-preference | 0 | - | - | - | MISS | 0 | 236 |
| 1c0ddc50 | single-session-preference | 1 | - | - | - | MISS | 0 | 328 |
| 0a34ad58 | single-session-preference | 2 | Y | - | - | MISS | 0 | 245 |
| d3ab962e | multi-session | 2 | - | - | - | MISS | 0 | 377 |
| 2311e44b | multi-session | 0 | - | - | - | MISS | 0 | 421 |
| cc06de0d | multi-session | 1 | - | - | - | OK | 0 | 296 |
| a11281a2 | multi-session | 1 | - | - | - | MISS | 0 | 364 |
| 4f54b7c9 | multi-session | 1 | - | - | - | OK | 0 | 441 |
| 85fa3a3f | multi-session | 4 | Y | - | - | MISS | 0 | 427 |
| 9aaed6a3 | multi-session | 1 | - | - | - | MISS | 0 | 257 |
| 1f2b8d4f | multi-session | 1 | - | - | - | MISS | 0 | 369 |
| e6041065 | multi-session | 2 | - | - | - | MISS | 0 | 396 |
| 51c32626 | multi-session | 3 | Y | - | - | MISS | 0 | 333 |
| d905b33f | multi-session | 5 | Y | - | - | OK | 0 | 374 |
| 7405e8b1 | multi-session | 3 | Y | - | - | MISS | 0 | 363 |
| f35224e0 | multi-session | 2 | Y | - | - | MISS | 0 | 353 |
| 6456829e | multi-session | 5 | Y | - | - | OK | 0 | 404 |
| a4996e51 | multi-session | 5 | Y | - | - | MISS | 0 | 279 |
| 3c1045c8 | multi-session | 0 | - | - | - | MISS | 0 | 393 |
| 60036106 | multi-session | 0 | - | - | - | MISS | 0 | 404 |
| 681a1674 | multi-session | 0 | - | - | - | OK | 0 | 326 |
| e25c3b8d | multi-session | 2 | Y | - | - | MISS | 0 | 291 |
| 4adc0475 | multi-session | 2 | Y | - | - | OK | 0 | 338 |
| 4bc144e2 | multi-session | 2 | Y | - | - | MISS | 0 | 314 |
| ef66a6e5 | multi-session | 4 | Y | - | - | MISS | 0 | 338 |
| 5025383b | multi-session | 0 | - | - | - | MISS | 0 | 394 |
| a1cc6108 | multi-session | 5 | Y | - | - | MISS | 0 | 334 |
| 9ee3ecd6 | multi-session | 3 | Y | - | - | MISS | 0 | 293 |
| 3fdac837 | multi-session | 3 | Y | - | - | MISS | 0 | 310 |
| 91b15a6e | multi-session | 2 | Y | - | - | MISS | 0 | 387 |
| 27016adc | multi-session | 0 | - | - | - | MISS | 0 | 371 |
| 720133ac | multi-session | 2 | Y | - | - | MISS | 0 | 310 |
| 77eafa52 | multi-session | 0 | - | - | - | MISS | 0 | 422 |
| 8979f9ec | multi-session | 1 | - | - | - | MISS | 0 | 334 |
| 0100672e | multi-session | 1 | - | - | - | MISS | 0 | 333 |
| a96c20ee | multi-session | 3 | Y | - | - | OK | 0 | 441 |
| 92a0aa75 | multi-session | 2 | Y | - | - | MISS | 0 | 356 |
| 3fe836c9 | multi-session | 1 | - | user.mortgage_preapproval | - | OK | 0 | 311 |
| 1c549ce4 | multi-session | 0 | - | - | - | MISS | 0 | 290 |
| 6c49646a | multi-session | 1 | - | - | - | MISS | 0 | 406 |
| 1192316e | multi-session | 3 | Y | - | - | MISS | 0 | 325 |
| 0ea62687 | multi-session | 1 | - | - | - | OK | 0 | 372 |
| 67e0d0f2 | multi-session | 0 | - | - | - | OK | 0 | 390 |
| bb7c3b45 | multi-session | 1 | - | - | - | MISS | 0 | 348 |
| ba358f49 | multi-session | 0 | - | - | - | MISS | 0 | 388 |
| 61f8c8f8 | multi-session | 5 | Y | - | - | MISS | 0 | 249 |
| 60159905 | multi-session | 2 | Y | - | - | MISS | 0 | 403 |
| ef9cf60a | multi-session | 2 | Y | - | - | MISS | 0 | 366 |
| 73d42213 | multi-session | 1 | - | - | - | MISS | 0 | 341 |
| bc149d6b | multi-session | 0 | - | - | - | MISS | 0 | 345 |
| 099778bb | multi-session | 9 | Y | - | - | OK | 0 | 438 |
| 09ba9854 | multi-session | 2 | Y | - | - | MISS | 0 | 318 |
| d6062bb9 | multi-session | 6 | Y | - | - | MISS | 0 | 450 |
| 157a136e | multi-session | 4 | Y | - | - | MISS | 0 | 245 |
| c18a7dc8 | multi-session | 1 | - | - | - | OK | 0 | 277 |
| a3332713 | multi-session | 3 | Y | - | - | MISS | 0 | 319 |
| 55241a1f | multi-session | 1 | - | - | - | MISS | 0 | 369 |
| a08a253f | multi-session | 0 | - | - | - | MISS | 0 | 267 |
| f0e564bc | multi-session | 2 | - | - | - | MISS | 0 | 392 |
| 078150f1 | multi-session | 2 | Y | - | - | OK | 0 | 307 |
| 8cf4d046 | multi-session | 2 | Y | - | - | MISS | 0 | 403 |
| a346bb18 | multi-session | 1 | - | - | - | MISS | 0 | 375 |
| 37f165cf | multi-session | 0 | - | - | - | MISS | 0 | 407 |
| 8e91e7d9 | multi-session | 4 | Y | - | - | OK | 0 | 215 |
| 87f22b4a | multi-session | 0 | - | - | - | OK | 0 | 341 |
| e56a43b9 | multi-session | 4 | Y | - | - | OK | 0 | 280 |
| efc3f7c2 | multi-session | 4 | Y | - | - | MISS | 0 | 270 |
| 21d02d0d | multi-session | 1 | - | - | - | OK | 0 | 322 |
| 2311e44b_abs | multi-session | 3 | Y | - | - | MISS | 0 | 363 |
| 6456829e_abs | multi-session | 0 | - | - | - | MISS | 0 | 258 |
| e5ba910e_abs | multi-session | 0 | - | - | - | MISS | 0 | 266 |
| a96c20ee_abs | multi-session | 2 | - | - | - | MISS | 0 | 441 |
| ba358f49_abs | multi-session | 0 | - | - | - | MISS | 0 | 394 |
| 09ba9854_abs | multi-session | 2 | - | - | - | MISS | 0 | 310 |
| gpt4_59149c77 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 343 |
| gpt4_f49edff3 | temporal-reasoning | 1 | - | user.birthday | - | MISS | 0 | 407 |
| 71017276 | temporal-reasoning | 0 | - | - | - | OK | 0 | 389 |
| b46e15ed | temporal-reasoning | 2 | Y | - | - | OK | 0 | 397 |
| gpt4_fa19884c | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 370 |
| 0bc8ad92 | temporal-reasoning | 2 | - | - | - | OK | 0 | 416 |
| af082822 | temporal-reasoning | 4 | Y | - | - | OK | 0 | 343 |
| gpt4_4929293a | temporal-reasoning | 3 | Y | - | - | OK | 0 | 400 |
| gpt4_b5700ca9 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 409 |
| 9a707b81 | temporal-reasoning | 7 | Y | user.birthday | - | MISS | 0 | 335 |
| gpt4_1d4ab0c9 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 332 |
| gpt4_e072b769 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 323 |
| 0db4c65d | temporal-reasoning | 1 | - | - | - | MISS | 0 | 374 |
| gpt4_1d80365e | temporal-reasoning | 5 | Y | - | - | MISS | 0 | 353 |
| gpt4_7f6b06db | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 459 |
| gpt4_6dc9b45b | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 286 |
| gpt4_8279ba02 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 266 |
| gpt4_18c2b244 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 330 |
| gpt4_a1b77f9c | temporal-reasoning | 0 | - | - | - | MISS | 0 | 464 |
| gpt4_1916e0ea | temporal-reasoning | 1 | - | - | - | MISS | 0 | 360 |
| gpt4_7a0daae1 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 367 |
| gpt4_468eb063 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 1012 |
| gpt4_7abb270c | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 277 |
| gpt4_1e4a8aeb | temporal-reasoning | 1 | - | - | - | MISS | 0 | 313 |
| gpt4_4fc4f797 | temporal-reasoning | 7 | Y | - | - | MISS | 0 | 449 |
| 4dfccbf7 | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 366 |
| gpt4_61e13b3c | temporal-reasoning | 5 | Y | - | - | MISS | 0 | 371 |
| gpt4_45189cb4 | temporal-reasoning | 9 | Y | - | - | MISS | 0 | 269 |
| 2ebe6c90 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 339 |
| gpt4_e061b84f | temporal-reasoning | 1 | - | - | - | MISS | 0 | 298 |
| 370a8ff4 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 351 |
| gpt4_d6585ce8 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 287 |
| gpt4_4ef30696 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 378 |
| gpt4_ec93e27f | temporal-reasoning | 2 | - | - | - | OK | 0 | 352 |
| 6e984301 | temporal-reasoning | 1 | - | - | - | OK | 0 | 430 |
| 8077ef71 | temporal-reasoning | 2 | - | - | - | MISS | 0 | 410 |
| gpt4_f420262c | temporal-reasoning | 2 | - | - | - | MISS | 0 | 386 |
| gpt4_8e165409 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 336 |
| gpt4_74aed68e | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 338 |
| bcbe585f | temporal-reasoning | 1 | - | - | - | OK | 0 | 411 |
| gpt4_21adecb5 | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 808 |
| 5e1b23de | temporal-reasoning | 7 | Y | - | - | OK | 0 | 306 |
| gpt4_98f46fc6 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 374 |
| gpt4_af6db32f | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 370 |
| eac54adc | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 360 |
| gpt4_7ddcf75f | temporal-reasoning | 1 | - | - | - | MISS | 0 | 339 |
| gpt4_a2d1d1f6 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 281 |
| gpt4_85da3956 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 413 |
| gpt4_b0863698 | temporal-reasoning | 10 | Y | - | - | MISS | 0 | 393 |
| gpt4_68e94287 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 426 |
| gpt4_e414231e | temporal-reasoning | 1 | - | - | - | MISS | 0 | 376 |
| gpt4_7ca326fa | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 411 |
| gpt4_7bc6cf22 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 377 |
| 2ebe6c92 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 384 |
| gpt4_e061b84g | temporal-reasoning | 0 | - | - | - | MISS | 0 | 382 |
| 71017277 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 325 |
| b46e15ee | temporal-reasoning | 4 | Y | - | - | OK | 0 | 509 |
| gpt4_d6585ce9 | temporal-reasoning | 5 | Y | - | - | MISS | 0 | 355 |
| gpt4_1e4a8aec | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 345 |
| gpt4_f420262d | temporal-reasoning | 1 | - | - | - | MISS | 0 | 411 |
| gpt4_59149c78 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 338 |
| gpt4_e414231f | temporal-reasoning | 2 | Y | - | - | OK | 0 | 352 |
| gpt4_4929293b | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 378 |
| gpt4_468eb064 | temporal-reasoning | 3 | Y | - | - | OK | 0 | 352 |
| gpt4_fa19884d | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 347 |
| 9a707b82 | temporal-reasoning | 2 | - | - | - | MISS | 0 | 363 |
| eac54add | temporal-reasoning | 2 | - | - | - | MISS | 0 | 343 |
| 4dfccbf8 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 319 |
| 0bc8ad93 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 436 |
| 6e984302 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 429 |
| gpt4_8279ba03 | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 274 |
| gpt4_b5700ca0 | temporal-reasoning | 7 | Y | - | - | OK | 0 | 329 |
| gpt4_68e94288 | temporal-reasoning | 2 | - | - | - | MISS | 0 | 257 |
| gpt4_2655b836 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 302 |
| gpt4_2487a7cb | temporal-reasoning | 1 | - | - | - | MISS | 0 | 499 |
| gpt4_76048e76 | temporal-reasoning | 3 | Y | - | - | OK | 0 | 374 |
| gpt4_2312f94c | temporal-reasoning | 1 | - | - | - | OK | 0 | 324 |
| 0bb5a684 | temporal-reasoning | 10 | Y | - | - | MISS | 0 | 483 |
| 08f4fc43 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 358 |
| 2c63a862 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 337 |
| gpt4_385a5000 | temporal-reasoning | 0 | - | - | - | OK | 0 | 420 |
| 2a1811e2 | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 280 |
| bbf86515 | temporal-reasoning | 2 | - | - | - | MISS | 0 | 423 |
| gpt4_5dcc0aab | temporal-reasoning | 2 | - | - | - | OK | 0 | 373 |
| gpt4_0b2f1d21 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 284 |
| f0853d11 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 386 |
| gpt4_6ed717ea | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 353 |
| gpt4_70e84552 | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 409 |
| a3838d2b | temporal-reasoning | 2 | Y | - | - | OK | 0 | 381 |
| gpt4_93159ced | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 347 |
| gpt4_2d58bcd6 | temporal-reasoning | 0 | - | - | - | OK | 0 | 489 |
| gpt4_65aabe59 | temporal-reasoning | 4 | Y | - | - | OK | 0 | 501 |
| 982b5123 | temporal-reasoning | 2 | - | - | - | MISS | 0 | 408 |
| b9cfe692 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 373 |
| gpt4_4edbafa2 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 420 |
| c8090214 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 412 |
| gpt4_483dd43c | temporal-reasoning | 6 | Y | - | - | OK | 0 | 353 |
| e4e14d04 | temporal-reasoning | 7 | Y | - | - | MISS | 0 | 511 |
| c9f37c46 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 394 |
| gpt4_2c50253f | temporal-reasoning | 0 | - | - | - | MISS | 0 | 479 |
| dcfa8644 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 399 |
| gpt4_b4a80587 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 360 |
| gpt4_9a159967 | temporal-reasoning | 1 | - | - | - | OK | 0 | 368 |
| cc6d1ec1 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 384 |
| gpt4_8c8961ae | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 365 |
| gpt4_d9af6064 | temporal-reasoning | 1 | - | - | - | OK | 0 | 349 |
| gpt4_7de946e7 | temporal-reasoning | 1 | - | - | - | OK | 0 | 342 |
| d01c6aa8 | temporal-reasoning | 3 | - | - | - | OK | 0 | 389 |
| 993da5e2 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 328 |
| a3045048 | temporal-reasoning | 1 | - | user.birthday | - | MISS | 0 | 335 |
| gpt4_d31cdae3 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 380 |
| gpt4_cd90e484 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 342 |
| gpt4_88806d6e | temporal-reasoning | 0 | - | - | - | MISS | 0 | 366 |
| gpt4_4cd9eba1 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 450 |
| gpt4_93f6379c | temporal-reasoning | 0 | - | - | - | OK | 0 | 417 |
| b29f3365 | temporal-reasoning | 3 | Y | - | - | MISS | 0 | 334 |
| gpt4_2f56ae70 | temporal-reasoning | 5 | Y | - | - | MISS | 0 | 287 |
| 6613b389 | temporal-reasoning | 1 | - | - | - | OK | 0 | 314 |
| gpt4_78cf46a3 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 349 |
| gpt4_0a05b494 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 355 |
| gpt4_1a1dc16d | temporal-reasoning | 1 | - | - | - | MISS | 0 | 396 |
| gpt4_2f584639 | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 451 |
| gpt4_213fd887 | temporal-reasoning | 0 | - | - | - | MISS | 0 | 304 |
| gpt4_5438fa52 | temporal-reasoning | 3 | Y | - | - | OK | 0 | 347 |
| gpt4_c27434e8 | temporal-reasoning | 1 | - | - | - | MISS | 0 | 378 |
| gpt4_fe651585 | temporal-reasoning | 0 | - | - | - | OK | 0 | 300 |
| 8c18457d | temporal-reasoning | 4 | Y | user.birthday | - | MISS | 0 | 317 |
| gpt4_70e84552_abs | temporal-reasoning | 1 | - | - | - | MISS | 0 | 528 |
| gpt4_93159ced_abs | temporal-reasoning | 1 | - | - | - | MISS | 0 | 304 |
| 982b5123_abs | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 326 |
| c8090214_abs | temporal-reasoning | 2 | Y | - | - | MISS | 0 | 386 |
| gpt4_c27434e8_abs | temporal-reasoning | 0 | - | - | - | MISS | 0 | 315 |
| gpt4_fe651585_abs | temporal-reasoning | 4 | Y | - | - | MISS | 0 | 286 |
| 6a1eabeb | knowledge-update | 2 | Y | user.personal_best_time | MISS | MISS | 55 | 336 |
| 6aeb4375 | knowledge-update | 4 | Y | - | - | MISS | 0 | 258 |
| 830ce83f | knowledge-update | 2 | - | rachel.residence | OK | MISS | 66 | 324 |
| 852ce960 | knowledge-update | 2 | Y | user.mortgage_preapproval | OK | OK | 92 | 368 |
| 945e3d21 | knowledge-update | 3 | Y | - | - | OK | 0 | 366 |
| d7c942c3 | knowledge-update | 0 | - | - | - | MISS | 0 | 372 |
| 71315a70 | knowledge-update | 0 | - | - | - | OK | 0 | 348 |
| 89941a93 | knowledge-update | 1 | - | - | - | MISS | 0 | 363 |
| ce6d2d27 | knowledge-update | 2 | Y | - | - | OK | 0 | 318 |
| 9ea5eabc | knowledge-update | 3 | Y | - | - | OK | 0 | 325 |
| 07741c44 | knowledge-update | 2 | Y | - | - | OK | 0 | 358 |
| a1eacc2a | knowledge-update | 0 | - | - | - | MISS | 0 | 367 |
| 184da446 | knowledge-update | 2 | Y | - | - | OK | 0 | 482 |
| 031748ae | knowledge-update | 2 | - | - | - | MISS | 0 | 346 |
| 4d6b87c8 | knowledge-update | 1 | - | - | - | OK | 0 | 269 |
| 0f05491a | knowledge-update | 3 | Y | - | - | MISS | 0 | 313 |
| 08e075c7 | knowledge-update | 2 | - | - | - | OK | 0 | 389 |
| f9e8c073 | knowledge-update | 1 | - | - | - | MISS | 0 | 276 |
| 41698283 | knowledge-update | 1 | - | - | - | OK | 0 | 363 |
| 2698e78f | knowledge-update | 4 | Y | - | - | MISS | 0 | 239 |
| b6019101 | knowledge-update | 6 | Y | - | - | OK | 0 | 347 |
| 45dc21b6 | knowledge-update | 4 | Y | - | - | OK | 0 | 314 |
| 5a4f22c0 | knowledge-update | 5 | Y | user.employer | - | OK | 0 | 354 |
| 6071bd76 | knowledge-update | 3 | Y | - | - | MISS | 0 | 379 |
| e493bb7c | knowledge-update | 0 | - | - | - | MISS | 0 | 439 |
| 618f13b2 | knowledge-update | 1 | - | - | - | OK | 0 | 394 |
| 72e3ee87 | knowledge-update | 4 | Y | - | - | OK | 0 | 301 |
| c4ea545c | knowledge-update | 3 | Y | - | - | MISS | 0 | 217 |
| 01493427 | knowledge-update | 1 | - | - | - | OK | 0 | 287 |
| 6a27ffc2 | knowledge-update | 1 | - | - | - | OK | 0 | 385 |
| 2133c1b5 | knowledge-update | 3 | Y | - | - | OK | 0 | 349 |
| 18bc8abd | knowledge-update | 1 | - | - | - | OK | 0 | 327 |
| db467c8c | knowledge-update | 3 | Y | - | - | OK | 0 | 437 |
| 7a87bd0c | knowledge-update | 0 | - | - | - | OK | 0 | 380 |
| e61a7584 | knowledge-update | 2 | Y | - | - | OK | 0 | 245 |
| 1cea1afa | knowledge-update | 2 | Y | - | - | MISS | 0 | 338 |
| ed4ddc30 | knowledge-update | 3 | Y | - | - | OK | 0 | 323 |
| 8fb83627 | knowledge-update | 1 | - | - | - | OK | 0 | 406 |
| b01defab | knowledge-update | 0 | - | - | - | MISS | 0 | 385 |
| 22d2cb42 | knowledge-update | 0 | - | - | - | OK | 0 | 324 |
| 0e4e4c46 | knowledge-update | 1 | - | - | - | OK | 0 | 314 |
| 4b24c848 | knowledge-update | 2 | Y | - | - | OK | 0 | 279 |
| 7e974930 | knowledge-update | 2 | - | user.salary | - | OK | 0 | 428 |
| 603deb26 | knowledge-update | 3 | Y | - | - | OK | 0 | 364 |
| 59524333 | knowledge-update | 1 | - | - | - | OK | 0 | 328 |
| 5831f84d | knowledge-update | 2 | Y | - | - | OK | 0 | 369 |
| eace081b | knowledge-update | 1 | - | user.birthday | - | OK | 0 | 359 |
| affe2881 | knowledge-update | 3 | Y | - | - | OK | 0 | 404 |
| 50635ada | knowledge-update | 0 | - | - | - | OK | 0 | 241 |
| e66b632c | knowledge-update | 2 | Y | user.personal_best_time | - | OK | 0 | 407 |
| 0ddfec37 | knowledge-update | 3 | Y | - | - | OK | 0 | 392 |
| f685340e | knowledge-update | 3 | Y | - | - | MISS | 0 | 329 |
| cc5ded98 | knowledge-update | 5 | Y | - | - | OK | 0 | 340 |
| dfde3500 | knowledge-update | 0 | - | - | - | OK | 0 | 266 |
| 69fee5aa | knowledge-update | 4 | Y | - | - | MISS | 0 | 304 |
| 7401057b | knowledge-update | 1 | - | - | - | OK | 0 | 323 |
| cf22b7bf | knowledge-update | 0 | - | - | - | OK | 0 | 310 |
| a2f3aa27 | knowledge-update | 0 | - | - | - | MISS | 0 | 276 |
| c7dc5443 | knowledge-update | 5 | Y | - | - | OK | 0 | 371 |
| 06db6396 | knowledge-update | 2 | - | - | - | OK | 0 | 287 |
| 3ba21379 | knowledge-update | 3 | Y | - | - | OK | 0 | 340 |
| 9bbe84a2 | knowledge-update | 3 | Y | - | - | MISS | 0 | 300 |
| 10e09553 | knowledge-update | 3 | Y | - | - | OK | 0 | 399 |
| dad224aa | knowledge-update | 3 | - | - | - | OK | 0 | 489 |
| ba61f0b9 | knowledge-update | 0 | - | - | - | OK | 0 | 389 |
| 42ec0761 | knowledge-update | 0 | - | - | - | MISS | 0 | 316 |
| 5c40ec5b | knowledge-update | 0 | - | - | - | OK | 0 | 356 |
| c6853660 | knowledge-update | 0 | - | - | - | MISS | 0 | 342 |
| 26bdc477 | knowledge-update | 0 | - | - | - | OK | 0 | 313 |
| 0977f2af | knowledge-update | 0 | - | - | - | MISS | 0 | 280 |
| 6aeb4375_abs | knowledge-update | 4 | Y | - | - | MISS | 0 | 280 |
| 031748ae_abs | knowledge-update | 1 | - | - | - | MISS | 0 | 383 |
| 2698e78f_abs | knowledge-update | 0 | - | - | - | MISS | 0 | 230 |
| 2133c1b5_abs | knowledge-update | 1 | - | - | - | MISS | 0 | 414 |
| 0ddfec37_abs | knowledge-update | 4 | Y | - | - | MISS | 0 | 395 |
| f685340e_abs | knowledge-update | 1 | - | - | - | MISS | 0 | 318 |
| 89941a94 | knowledge-update | 1 | - | - | - | MISS | 0 | 405 |
| 07741c45 | knowledge-update | 1 | - | - | - | MISS | 0 | 379 |
| 7161e7e2 | single-session-assistant | 4 | Y | - | - | MISS | 0 | 317 |
| c4f10528 | single-session-assistant | 2 | Y | - | - | MISS | 0 | 397 |
| 89527b6b | single-session-assistant | 6 | Y | - | - | MISS | 0 | 344 |
| e9327a54 | single-session-assistant | 4 | Y | - | - | MISS | 0 | 385 |
| 4c36ccef | single-session-assistant | 1 | - | - | - | MISS | 0 | 226 |
| 6ae235be | single-session-assistant | 3 | Y | - | - | MISS | 0 | 225 |
| 7e00a6cb | single-session-assistant | 2 | Y | - | - | MISS | 0 | 416 |
| 1903aded | single-session-assistant | 3 | Y | - | - | MISS | 0 | 313 |
| ceb54acb | single-session-assistant | 0 | - | - | - | MISS | 0 | 365 |
| f523d9fe | single-session-assistant | 0 | - | - | - | OK | 0 | 349 |
| 0e5e2d1a | single-session-assistant | 3 | Y | - | - | MISS | 0 | 353 |
| fea54f57 | single-session-assistant | 2 | Y | - | - | MISS | 0 | 397 |
| cc539528 | single-session-assistant | 1 | - | - | - | MISS | 0 | 305 |
| dc439ea3 | single-session-assistant | 2 | Y | - | - | MISS | 0 | 343 |
| 18dcd5a5 | single-session-assistant | 0 | - | - | - | OK | 0 | 331 |
| 488d3006 | single-session-assistant | 0 | - | - | - | MISS | 0 | 373 |
| 58470ed2 | single-session-assistant | 2 | Y | - | - | MISS | 0 | 482 |
| 8cf51dda | single-session-assistant | 4 | - | - | - | MISS | 0 | 327 |
| 1d4da289 | single-session-assistant | 2 | - | - | - | MISS | 0 | 359 |
| 8464fc84 | single-session-assistant | 5 | Y | - | - | MISS | 0 | 396 |
| 8aef76bc | single-session-assistant | 7 | Y | - | - | MISS | 0 | 316 |
| 71a3fd6b | single-session-assistant | 0 | - | - | - | MISS | 0 | 283 |
| 2bf43736 | single-session-assistant | 2 | - | - | - | MISS | 0 | 289 |
| 70b3e69b | single-session-assistant | 1 | - | - | - | MISS | 0 | 405 |
| 8752c811 | single-session-assistant | 2 | Y | - | - | MISS | 0 | 263 |
| 3249768e | single-session-assistant | 1 | - | - | - | MISS | 0 | 313 |
| 1b9b7252 | single-session-assistant | 1 | - | - | - | MISS | 0 | 265 |
| 1568498a | single-session-assistant | 7 | Y | - | - | MISS | 0 | 367 |
| 6222b6eb | single-session-assistant | 2 | Y | - | - | MISS | 0 | 322 |
| e8a79c70 | single-session-assistant | 4 | Y | - | - | MISS | 0 | 234 |
| d596882b | single-session-assistant | 1 | - | - | - | MISS | 0 | 323 |
| e3fc4d6e | single-session-assistant | 0 | - | - | - | MISS | 0 | 751 |
| 51b23612 | single-session-assistant | 1 | - | - | - | MISS | 0 | 394 |
| 3e321797 | single-session-assistant | 1 | - | - | - | MISS | 0 | 276 |
| e982271f | single-session-assistant | 6 | Y | - | - | MISS | 0 | 267 |
| 352ab8bd | single-session-assistant | 2 | Y | - | - | MISS | 0 | 348 |
| fca762bc | single-session-assistant | 3 | Y | - | - | MISS | 0 | 441 |
| 7a8d0b71 | single-session-assistant | 0 | - | - | - | MISS | 0 | 305 |
| a40e080f | single-session-assistant | 1 | - | - | - | MISS | 0 | 339 |
| 8b9d4367 | single-session-assistant | 0 | - | - | - | MISS | 0 | 402 |
| 5809eb10 | single-session-assistant | 1 | - | - | - | MISS | 0 | 459 |
| 41275add | single-session-assistant | 2 | Y | - | - | MISS | 0 | 280 |
| 4388e9dd | single-session-assistant | 0 | - | - | - | MISS | 0 | 380 |
| 4baee567 | single-session-assistant | 1 | - | - | - | MISS | 0 | 444 |
| 561fabcd | single-session-assistant | 2 | - | - | - | MISS | 0 | 305 |
| b759caee | single-session-assistant | 1 | - | - | - | MISS | 0 | 454 |
| ac031881 | single-session-assistant | 3 | Y | - | - | MISS | 0 | 319 |
| 28bcfaac | single-session-assistant | 1 | - | - | - | MISS | 0 | 439 |
| 16c90bf4 | single-session-assistant | 2 | Y | - | - | MISS | 0 | 265 |
| c8f1aeed | single-session-assistant | 1 | - | - | - | MISS | 0 | 337 |
| eaca4986 | single-session-assistant | 1 | - | - | - | MISS | 0 | 330 |
| c7cf7dfd | single-session-assistant | 1 | - | - | - | MISS | 0 | 306 |
| e48988bc | single-session-assistant | 0 | - | - | - | MISS | 0 | 302 |
| 1de5cff2 | single-session-assistant | 4 | Y | - | - | MISS | 0 | 310 |
| 65240037 | single-session-assistant | 1 | - | - | - | MISS | 0 | 279 |
| 778164c6 | single-session-assistant | 4 | Y | - | - | MISS | 0 | 5754 |

## Misses — fact-typed (fired but missed)

- 6a1eabeb (knowledge-update): What was my personal best time in the charity 5K run? -> gold: '25 minutes and 50 seconds (or 25:50)'; returned: '25:50'

## Mechanism-incorrect as-of answers

None.

## Comparison with v1 (published 2026-12-11)

v1 numbers are the published results of
`benchmark/external_results_factlayer.md` - same dataset,
same metric, same store and query path. v2 changes only
the extractor's pattern library and the question router.

| measure | v1 | v2 |
|---|---|---|
| routed | 8 | 18 |
| fired | 3 | 4 |
| scored hits (over fired) | 2 | 3 |
| value hits | 2 | 3 |
| mechanism-correct as-of answers | 3/3 | 4/4 |
| avg context tokens over fired | 71.0 | 69.5 |
| instances with >= 1 typed fact | 105 (21.0%) | 405 (81.0%) |
| typed facts | 128 | 1015 |
| instances with a supersession chain | 18 (3.6%) | 234 (46.8%) |
| chains / SUPERSEDES edges | 18 / 19 | 247 / 467 |
| fact-stmt hits (control) | 170 | 170 |
| fact-stmt avg context tokens (control) | 358.8 | 358.8 |
