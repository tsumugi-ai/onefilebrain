# External benchmark - addendum: the fact layer itself, on external data (pre-registered)

Committed 2026-12-11, BEFORE the run below was executed and
before any full-set result from it was seen. The original
protocol (EXTERNAL.md), the N=100 addendum and the scale-up
addendum stand untouched; their results stand as published.

## Why this run exists, and what it is not

The 2026-12-11 independent audit held Relate & connected
context at 28/30. Its stated reason: the external runs
exercise traversal over raw turns, but the bi-temporal fact
layer that earns the sealed-suite scores - extracted facts,
supersession chains, as-of queries - "deliberately does not
exercise this machinery" on third-party data; the core
evidence remains self-authored.

This run answers that narrow point. It runs the fact layer
itself - deterministic rule extraction, a real OneFileBrain
store per instance, SUPERSEDES chains, `Memory.fact_as_of` -
on the same third-party exam. **It is a mechanism
demonstration, not a benchmark condition.** No win/loss claim
on hit rate is registered, and none will be made from its
results, whichever way they land: the hit counts are reported
as measured, including if the typed route's hit count is in
single digits.

Design and expectations come from a prototype run on
2026-12-11 over a 30-instance subset (15 knowledge-update +
15 multi-session, first in file order), reported in full -
failures included - in `factlayer-proto/REPORT.md` outside
this repo's entry tree. The prototype's findings, stated here
before the full run: the mechanism returned the correct
current value in both cases the typed route reached (one
scored hit, one metric-blocked); extraction coverage, not the
store or the query layer, is the bottleneck (typed chains for
the asked attribute in ~2/78 knowledge-update instances
dataset-wide); the typed route is expected to fire on
roughly 4-6% of instances and hit on roughly half of those -
single-digit to low-double-digit hits per 500.

## Protocol

- Same dataset file, same pinned revision and SHA-256 as
  EXTERNAL.md (`longmemeval_s`, 278,025,796 bytes, SHA-256
  08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894);
  the runner refuses to run on a hash mismatch. **All 500
  instances, in file order. No subset.**
- Extraction: the prototype's deterministic rule extractor,
  **unchanged** - 19 typed patterns over user turns only
  (assistant turns excluded by design), plus statement facts
  (user sentences >= 30 chars, deduped). No pattern was added,
  removed or edited after the prototype, and none will be
  edited after seeing any result of this run.
- Store: a real OneFileBrain `.rl` store per instance (Fact /
  Entity / Episode / Agent nodes; ABOUT / RECORDED_IN /
  BY_AGENT / SUPERSEDES edges), built with the repo's own
  Cypher shapes and queried through the repo's own
  `onefilebrain.recall.Memory` - the same code path as the
  product, unmodified.
- Answer routes (both from the prototype, as built):
  - **fact-typed**: a deterministic question -> (entity,
    predicate) router; the answer is `Memory.fact_as_of` at
    the question date (or `Memory.history` when the question
    carries past-markers). This is the route under
    demonstration.
  - **fact-stmt**: BM25 (the repo's `FlatMemory`) over the
    statement facts read back out of the store, top-5.
    Included because the prototype's answer path has it; it
    is a retrieval route over extracted statements, not the
    bi-temporal mechanism, and is reported as measured.
- Scoring: the repo's external-benchmark metric, unchanged -
  deterministic answer-evidence recall (`answer_key(gold)` in
  the normalized context). Not the official LLM-judge
  accuracy.
- Runner: `external_eval_factlayer.py` (the prototype's
  extractor and answer path, ported into `benchmark/`);
  output `external_results_factlayer.md`, with the full
  per-instance table published.

## Disclosure: a prototype bug, fixed before this run

The prototype found a defect in its own router and
deliberately did not fix it there (fixing after seeing the
subset would have been tuning on the test). The
person-residence patterns matched the question text
case-sensitively, so a question starting with capital
"Where" - e.g. "Where did Rachel move to after her recent
relocation?" (instance `830ce83f`) - never routed, and a
correctly extracted fact sat unused in the store.

**That bug is fixed in this runner, before this run, and the
fix is disclosed here in advance**: the two person-residence
patterns now match the leading "where" case-insensitively;
the name capture keeps its original case requirement. This
is the only deliberate deviation from the prototype besides
the subset (30 -> all 500). Any instance whose outcome
changes because of the fix will be visible in the published
per-instance table, and instance `830ce83f` will be examined
by name in the Outcome.

## Measurements registered in advance

1. **Typed route, all 500**: routed count (router returns an
   (entity, predicate) pair), fired count (routed AND >= 1
   extracted fact for that pair, so an as-of/history answer
   was produced), hit count (repo metric), value-hit count
   (gold key present in the returned value itself), average
   context tokens over fired instances.
2. **Typed coverage**: instances with >= 1 typed fact
   (count and %), total typed facts, per-type breakdown,
   predicate distribution. The prototype's extraction-only
   pass over the same 500 instances measured 105/500 (21%)
   with >= 1 typed fact, 128 typed facts in total; this run's
   coverage pass uses the identical extractor and is expected
   to reproduce those numbers exactly.
3. **Supersession**: number of (entity, predicate) chains of
   length >= 2, instances containing >= 1 chain, total
   SUPERSEDES edges. (Prototype extraction-only pass: 18/500
   instances with a chain.)
4. **Mechanism verification cases**: for every fired
   instance, the published results list the route, the
   extracted chain, the value the as-of query returned, the
   gold answer, and the scored hit/miss. Two cases are named
   in advance and will be reported in full:
   - `852ce960` (mortgage pre-approval, knowledge-update):
     the prototype extracted $350,000 @2023-08-11 and
     $400,000 @2023-11-30; the chain closed the first window
     and the as-of query at the question date returned
     $400,000 - a scored hit.
   - `6a1eabeb` (charity 5K personal best, knowledge-update):
     the prototype extracted 27:12 and 25:50; supersession
     resolved to 25:50, the semantically correct current
     value, which the benchmark metric scores MISS because
     the gold string's normalized form appears in no context.
     Mechanism-correct and scored hit are reported as two
     separate facts, here and in the results.
   For every fired as-of answer, the runner also checks the
   returned value against the chain's expected current value
   at the question date (greatest valid_from <= question
   date) and reports the mechanism-correct count separately
   from the scored hit count.
5. **fact-stmt route**: hits over all 500 and average context
   tokens, as measured.

## Outcome (run executed 2026-12-11, published as pre-registered)

Runner `external_eval_factlayer.py`; full table in
`benchmark/external_results_factlayer.md`.

**Typed route, all 500:** routed **8/500**, fired **3/500**,
hits **2**, value hits **2**, mechanism-correct **3/3** as-of
answers checked, average context 71.0 tokens over the 3 fired
instances. All three firings are knowledge-update questions:

- `852ce960` (mortgage pre-approval): chain $350,000
  @2023-08-11 -> $400,000 @2023-11-30; the as-of query at the
  question date returned **$400,000** - scored hit, value hit,
  mechanism-correct.
- `830ce83f` ("Where did Rachel move to ...?"): the
  pre-registered router fix routed the question; the single
  extracted fact (`rachel.residence = the suburbs`,
  2023-05-27) was returned - scored hit, value hit,
  mechanism-correct. In the prototype this instance's correct
  fact sat unused behind the case bug; the fix's effect is
  exactly this one instance, and it is visible as such.
- `6a1eabeb` (charity 5K personal best): chain 27:12 ->
  25:50; supersession resolved to **25:50**, the semantically
  correct current value - mechanism-correct, and scored
  **MISS**, because the gold string's normalized form appears
  in no context. As registered: the two facts are reported
  separately, and the miss stands in the count.

**The registered expectation missed, and that is recorded
too.** The prototype expected the typed route to fire on
roughly 4-6% of instances; it fired on 3/500 (0.6%), and the
router matched only 8 questions at all. The extrapolation
came from a knowledge-update + multi-session subset - the
two question families the router's patterns were written
from - and does not hold over the full exam. The narrowest
gate is the router itself, then extraction: the mechanism
was correct in 3 of 3 cases it was reached, and it was
reached almost nowhere.

**Coverage reproduced the prototype's extraction-only pass
exactly**: 105/500 instances (21.0%) with >= 1 typed fact,
128 typed facts, 292,880 statement facts, predicate
distribution unchanged (residence 110 of 128). Supersession:
18/500 instances (3.6%) contain a chain - 18 chains,
19 SUPERSEDES edges in total.

**fact-stmt route:** 170/500 hits at 358.8 average context
tokens - below flat's published 221/500 on the same set, as
the prototype's subset already indicated. Reported as
measured; no claim is made from it.

**What this establishes, as registered and no more:** the
bi-temporal machinery - extraction into a real store,
supersession chains, as-of resolution - operates correctly
on third-party data in every case it was reached (3/3,
including a two-value money chain resolved at the question
date). Reach is the bottleneck: extraction coverage 21%,
chains 3.6%, router firing 0.6%. This is a mechanism
demonstration with its coverage table, not a benchmark
condition, and no hit-rate claim follows from it.
