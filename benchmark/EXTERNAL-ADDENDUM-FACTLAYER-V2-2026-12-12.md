# External benchmark - addendum v2: widening the fact layer's reach (pre-registered)

Written 2026-12-12, BEFORE the v2 runner below was executed and
before any v2 result was seen. This addendum lives in the
working copy `factlayer-v2/`; `entry/` is untouched by this run.
The v1 protocol (`EXTERNAL-ADDENDUM-FACTLAYER-2026-12-11.md`),
its runner and its published results stand untouched; this run
does not replace them.

## Why this run exists

The v1 full-500 run established that the bi-temporal machinery
(extraction into a real store, SUPERSEDES chains,
`Memory.fact_as_of`) was correct in every case it was reached -
and that it was reached almost nowhere: routed 8/500, fired
3/500, mechanism-correct 3/3. The v1 outcome named the
bottleneck in order: the router first (8 questions matched at
all), then extraction coverage (105/500 instances with >= 1
typed fact, 128 typed facts, 110 of them residence; chains in
18/500). The 2026-12-12 independent audit repeated the point
as the Relate deduction: the fact layer fires on too narrow a
slice of external data.

This run tests whether reach can be widened by broadening the
two deterministic front ends - the extractor's pattern library
and the question router - while the machinery behind them
(store, chains, as-of query, scoring) stays exactly as it was.
**It is a mechanism demonstration, not a benchmark condition.**
No win/loss claim on hit rate is registered, and none will be
made from its results, whichever way they land.

## What changes, and what does not

Unchanged, by construction:

- Dataset: the same pinned `longmemeval_s` file (SHA-256
  08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894);
  the runner refuses to run on a hash mismatch. All 500
  instances, in file order. No subset.
- Scoring: the repo's external-benchmark metric, unchanged -
  deterministic answer-evidence recall (`answer_key(gold)` in
  the normalized context). The gold answers, the metric and
  every win/loss definition are exactly v1's.
- Store and query path: a real OneFileBrain `.rl` store per
  instance, built with the repo's own Cypher shapes, queried
  through the repo's own `onefilebrain.recall.Memory`
  (`fact_as_of` at the question date, `history` for
  past-marked questions), unmodified.
- Statement facts: the statement layer (user sentences
  >= 30 chars, deduped) is **not** changed. The fact-stmt
  route is therefore a built-in control: it is expected to
  reproduce v1's 170/500 hits and 358.8 average tokens
  exactly. If it does not, the run is invalid and will be
  reported as such.
- User turns only, as in v1 (assistant turns excluded by
  design; the limitation stands).

Changed (v2 front ends only), in
`benchmark/external_eval_factlayer_v2.py`:

- **Extractor v2** - the v1 pattern set kept verbatim, plus
  additional deterministic patterns of the same kind, written
  from the dataset's six question *types* and from generic
  first-person / third-person statement forms - not from
  per-instance gold answers:
  - adverb and contraction variants of the v1 predicates
    ("I've moved to", "I'm living in", "I now work at",
    "my salary is $X", "my new car is a X", "pre-approved
    for up to $X", "my dog's/cat's name is X", ...);
  - the same predicates for named persons and for kinship
    subjects ("X works at Y", "X works as a Y", "my sister
    moved to Y", "my brother lives in Y"), where v1 covered
    named-person residence only;
  - personal-best times stated as "best time" / "fastest
    time" in a race context, not only "personal best";
  - new changeable-or-checkable user attributes of the same
    shape: hometown ("originally from", "grew up in",
    "my hometown is"), university ("went to / studied at /
    graduated from"), degree ("majored in", "degree in"),
    spouse name, son/daughter name, allergy ("allergic to"),
    age ("N years old", "turned N"), birthday ("my birthday
    is", "I was born on").
- **Router v2** - the v1 question patterns kept, plus
  question-side patterns for the same attribute families:
  adverb-tolerant person-residence forms ("Where does X
  currently live?"), kinship residence ("Where does my
  sister live?"), the user's own move ("Where did I move
  to?"), what-city forms, person employer / job title
  ("Where does X work?", "What does X do for a living?"),
  user job-title forms ("What do I do for a living?",
  "What is my current job?"), and routes for the new
  predicates (hometown, university, degree, spouse/child
  names, allergy, age, birthday). The router remains a
  deterministic question parser: it reads the question text
  only, never the haystack or the gold answer.

No pattern in either list was written from a specific
instance's gold answer, and none will be edited after any v2
result of this run is seen. Any further change would be a v3
under its own addendum.

## Measurements and success criteria, registered in advance

Reported for all 500, in the same shape as v1, with v1's
published numbers beside them:

1. **Typed route**: routed count, fired count, scored hits,
   value hits, mechanism-correct count over checked as-of
   answers, average context tokens over fired instances.
   - **Primary reach criterion: fired >= 12/500** (4x v1's 3).
   - **Mechanism criterion: mechanism-correct rate is
     maintained - mech_ok == mech_checked (100%)** over
     as-of answers, as in v1 (3/3). Any mechanism-incorrect
     as-of answer is reported by instance, not averaged away.
   - Scored hits and value hits are reported as measured;
     no threshold is claimed for them.
2. **Regression cases**: the three v1 named cases -
   `852ce960` (mortgage chain), `6a1eabeb` (5K personal
   best), `830ce83f` (Rachel residence) - must still fire
   and remain mechanism-correct. `6a1eabeb` is expected to
   remain a scored MISS for the v1-stated metric-format
   reason; that expectation is registered here, not
   discovered afterwards.
3. **Coverage**: instances with >= 1 typed fact (v1:
   105/500, 21.0%), total typed facts (v1: 128), predicate
   distribution, instances with a supersession chain
   (v1: 18/500, 3.6%), chains and SUPERSEDES edges
   (v1: 18 / 19). Criterion: both headline coverage numbers
   exceed v1's.
4. **Control**: fact-stmt reproduces v1 exactly
   (170/500 hits, 358.8 avg tokens). A mismatch invalidates
   the comparison and will be reported as a failed control,
   with the v2 typed numbers still published as measured.

Whatever the outcome - including if the reach criteria miss -
the full per-instance table and the comparison are published
as measured. No number will be adjusted to look better, and
no criterion above will be edited after the run.

## Non-interference

This run happens entirely in the `factlayer-v2/` copy. The
sealed benchmarks are not re-run and not touched: the copy's
`benchmark/results.md` must remain byte-identical to
`entry/`'s, and the copy's test suite (`make test`) must
pass, before and after the v2 changes. Integration of any
v2 material into `entry/` is a separate decision, not part
of this run.

## Outcome (run executed 2026-12-12, published as pre-registered)

Runner `external_eval_factlayer_v2.py`; full table in
`benchmark/external_results_factlayer_v2.md`. No pattern was
edited after any v2 result was seen.

**Control passed.** fact-stmt reproduced v1 exactly -
170/500 hits, 358.8 average tokens - so the comparison below
is valid.

**Typed route, all 500:** routed **18/500** (v1: 8), fired
**4/500** (v1: 3), scored hits **3** (v1: 2), value hits **3**
(v1: 2), mechanism-correct **4/4** as-of answers checked
(v1: 3/3), average context 69.5 tokens over fired instances.

**The registered criteria, one by one:**

1. **Primary reach criterion - MISSED.** Fired 4/500 against
   the registered >= 12. The router widened (8 -> 18 routed)
   and one previously routed-but-unfired instance now fires
   (`0862e8bf`, pet cat name, via the v2 "my cat's name is"
   pattern - a scored hit, value hit, mechanism-correct).
   But 14 of the 18 routed questions still found no extracted
   fact for the asked pair, and the structural reason is the
   one v1's prototype already named: most LongMemEval
   questions are aggregations, yes/no verdicts, preferences
   and temporal computations, which no (entity, predicate)
   router of this shape reaches, however wide its patterns.
2. **Mechanism criterion - MET.** Mechanism-correct 4/4
   (100%), the rate maintained at v1's level.
3. **Regression cases - MET.** `852ce960`, `6a1eabeb` and
   `830ce83f` all still fire and remain mechanism-correct;
   `6a1eabeb` remains a scored MISS, as registered in
   advance, for the metric-format reason.
4. **Coverage criteria - MET as registered, with a material
   qualification that is part of this outcome.** Headline:
   instances with >= 1 typed fact **405/500 (81.0%)**
   (v1: 105, 21.0%), typed facts **1,015** (v1: 128),
   instances with a chain **234/500 (46.8%)** (v1: 18, 3.6%),
   247 chains / 467 SUPERSEDES edges (v1: 18 / 19). The
   qualification: one v2 pattern family - `university`
   ("I went to / studied at / graduated from / attended
   ...") - is over-broad. Its verbs match everyday motion
   and attendance, not education: 802 of the 1,015 typed
   facts carry this predicate, and its most frequent values
   are "recently" (20), "last month" (18), "last week" (16),
   "the store at 6 pm" (6) - 497 distinct values, i.e. noise,
   and most of the v2 "chains" are chains of that noise.
   Excluding the university predicate, the same run measures:
   **163/500 (32.6%)** instances with >= 1 typed fact and
   **27/500 (5.4%)** instances with a chain - still above
   v1's 105 and 18, so the coverage gain is real but far
   smaller than the headline, and the headline must never be
   quoted without this decomposition. Per this addendum the
   pattern is not edited and the run is not re-done; fixing
   it would be a v3 under its own addendum.

**What this establishes, as registered and no more:** with
wider deterministic front ends, the machinery stays correct
in every case it is reached (4/4, including both v1 money /
time chains and one new pet-name fact), extraction coverage
genuinely rises (163/500 ex-noise, chains 27/500 ex-noise),
and the firing bottleneck narrows only slightly (3 -> 4)
because it sits in the intersection of question shape and
per-instance extraction, not in either front end alone.
Reach on this exam remains the fact layer's open problem.

**Non-interference, verified:** `make test` in the copy -
53 passed before the v2 changes and 53 passed after; the
copy's `benchmark/results.md` is byte-identical to
`entry/`'s (md5 a8f9bbe8dd9a25460073241efc35f35e);
`entry/` itself was not modified by this run.
