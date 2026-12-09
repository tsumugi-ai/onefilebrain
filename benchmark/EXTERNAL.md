# External benchmark — protocol (pre-registered)

This file was committed **before** the external run it describes. The
subset rule, the memory construction, and the scoring rule below were
fixed before any result was seen. The runner
(`benchmark/external_eval.py`) refuses to produce results from a data
file whose SHA-256 differs from the pinned value below.

## Why this exists

Every other evaluation in this repo is self-authored: we wrote the
questions, and an independent audit (2026-12-09,
`docs/independent-audit-2026-12-09.md`) correctly identified that as
the entry's core evidentiary weakness. This benchmark exists to put
the same two memory conditions in front of questions and answers
written by somebody else.

## Dataset (used as-is)

- **LongMemEval** — Wu et al., "LongMemEval: Benchmarking Chat
  Assistants on Long-Term Interactive Memory" (ICLR 2025).
- Official repo: https://github.com/xiaowu0162/LongMemEval
- Data: the `longmemeval_s` file of the Hugging Face dataset
  `xiaowu0162/longmemeval`, pinned at dataset revision
  `2ec2a557f339b6c0369619b1ed5793734cc87533`:
  https://huggingface.co/datasets/xiaowu0162/longmemeval/resolve/2ec2a557f339b6c0369619b1ed5793734cc87533/longmemeval_s
- File: 278,025,796 bytes, 500 instances,
  SHA-256 `08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894`.
- No question, answer, or history was edited, filtered, or reworded.
  The dataset file itself is not committed (278 MB); fetch it from
  the URL above and check the hash.
- Disclosure: the Hugging Face card marks this dataset deprecated in
  favour of the same authors' `longmemeval-cleaned` (which removes
  noisy history sessions). We use the original because it is the
  version the published benchmark reports on; the noise caveat cuts
  against both conditions equally and is noted in the results.

## Subset rule (fixed before running)

**Every 10th instance by file order — indices 0, 10, 20, …, 490 —
N = 50.** The file is sorted by `question_type` (verified from the
file's metadata before any scoring), so a contiguous first-50 block
would be 50/50 single-session-user — the easiest category — and
would look, and be, unrepresentative. The stride sample covers all
six types: single-session-user 7, single-session-assistant 5,
single-session-preference 3, multi-session 14, knowledge-update 8,
temporal-reasoning 13 (full set: 70 / 56 / 30 / 133 / 78 / 133).

## Memory construction (identical content, both conditions)

Each instance's haystack is a list of dated chat sessions; each
session is a list of turns (`role`, `content`). Both conditions are
built from exactly the same turns, rendered as lines
`[{session_date}] {role}: {content}`.

- **Flat (the baseline):** BM25 top-5 turns, using this repo's own
  from-scratch BM25 (`src/onefilebrain/baseline.py`) — the same
  baseline implementation as the sealed suites. Context = the 5
  retrieved lines.
- **Graph (OneFileBrain):** a per-instance Relate store holding the
  same turns as nodes — `(Turn)-[:IN_SESSION]->(Session)`,
  `(Turn)-[:NEXT]->(Turn)` within a session, and
  `(Session)-[:NEXT_SESSION]->(Session)` in haystack order. Seed
  retrieval is the *same* BM25 top-5 (shared, disclosed); the graph
  condition's only added machinery is traversal from those seeds.
  Two pre-registered context policies:
  - **graph-window:** each seed expanded along `NEXT` edges to
    ±2 turns within its session;
  - **graph-session:** each seed expanded to its whole session.
  Contexts are deduplicated and ordered chronologically.

No fact extraction is performed on the chat text, and no
question-specific structure is used: this benchmark tests the memory
layer's *context assembly over episodes*, a weaker use of the graph
than suites 1–2 (which run over extracted bi-temporal facts). That
scoping is deliberate and is part of the result.

## Scoring (deterministic, no LLM — the sealed suites' protocol)

The official LongMemEval scoring uses an LLM judge (GPT-4o). Ours is
the protocol of this repo's sealed suites: deterministic, no LLM in
the loop, identical for every condition. A question counts as
**correct iff the gold answer appears in the context the condition
would hand to a model**, after normalising both sides (lowercase;
punctuation → space; commas inside digit groups removed; whitespace
collapsed; a leading article stripped from the answer). We call this
**answer-evidence recall**: it measures whether the memory surfaces
the evidence containing the answer, which is the memory layer's job;
it is *not* the official judge accuracy and the numbers are not
comparable to published LongMemEval scores. It is strict — a
paraphrased answer in the context scores 0 — and it is equally
strict for all conditions.

Reported, whatever the outcome: raw correct counts overall and per
question type for flat / graph-window / graph-session, total and
average context tokens per condition (same estimator as the sealed
suites, ceil(chars/4)), and the per-instance miss lists. If the
graph conditions lose, the results file says so and analyses why.
