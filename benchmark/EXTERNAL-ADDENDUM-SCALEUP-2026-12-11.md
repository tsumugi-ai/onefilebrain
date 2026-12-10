# External benchmark - addendum: full set + budgeted traversal (pre-registered)

Committed 2026-12-11, BEFORE either run below was executed and
before any result from either was seen. The original protocol
(EXTERNAL.md, N=50) and the N=100 addendum stand untouched; their
results stand as published. This addendum registers two further
runs on the same exam. Both were decided after the 2026-12-11
independent audit named the two weaknesses of the N=100 result:
(i) graph-session's margin is narrow and rests on one benchmark
family, and (ii) it spends ~8x the flat baseline's context
tokens (10,060 vs 1,261 average per question). Both runs attack
one of those named weaknesses. Both results will be published
as-is, whichever way they land.

Common to both runs: same dataset file, same pinned revision
and SHA-256 as EXTERNAL.md (`longmemeval_s`, 278,025,796 bytes,
SHA-256 08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894);
same memory construction and same deterministic
answer-evidence-recall scoring as the earlier runs; the full
per-instance table is published with each result.

## Run A - full set (evidence breadth)

- Subset rule: **every instance by file order - indices
  0..499 - N=500**, the entire `longmemeval_s` set and a strict
  superset of the N=100 subset. No instance was added or
  removed after seeing any result.
- Conditions: the same three as before (flat, graph-window,
  graph-session), unchanged.
- Runner: `external_eval_full.py`, a copy of
  `external_eval_n100.py` with only the STRIDE constant changed
  (5 -> 1), the header text adjusted to this subset, and the
  default output changed to `external_results_full.md`.
- Question: does the N=100 ordering (graph-session ahead of
  flat, margin concentrated in multi-session questions) hold
  on the full set, or was it a subset artefact?

## Run B - graph-budget (a new condition: traversal under a token cap)

- New condition **graph-budget**, run on the same N=100 subset
  as the previous addendum (every 5th instance), alongside the
  same three conditions, unchanged, for comparison.
- Construction: the same BM25 top-5 seed turns as every other
  condition. Candidate turns are admitted in this fixed
  priority order: (1) the seed turns themselves, in BM25 rank
  order; (2) the remaining turns of the seed turns' sessions,
  ordered by distance in turns from the nearest seed turn in
  that session, ties broken by session order, then turn index.
  A candidate is admitted only if the estimated token count of
  the final context (the admitted turns joined chronologically,
  estimated with this repo's `estimate_tokens`, the same
  accounting used for every condition) stays at or under the
  cap; a candidate that does not fit is skipped and later
  candidates are still considered. The context is rendered in
  chronological order, as in the other conditions.
- **Cap: 3,000 tokens, fixed here before the condition was
  implemented.** Basis: flat's published N=100 average is 1,261
  tokens and graph-session's is 10,060; 3,000 is ~2.4x flat and
  ~0.3x graph-session. The cap was not fitted to any
  graph-budget result - none exists yet.
- Runner: `external_eval_budget.py`, a copy of
  `external_eval_n100.py` with the graph-budget condition added
  and the default output changed to
  `external_results_budget.md`.
- Question: how much of graph-session's lead survives when
  traversal is held to a strict token budget? A retained lead
  at ~3,000 tokens would answer the audit's cost objection; a
  lost lead bounds the claim the other way, and will be
  reported as such.

## Outcome

_To be filled in after the runs, exactly as measured._
