# External benchmark - addendum: scale-up to N=100 (pre-registered)

Committed 2026-12-11, BEFORE the run it describes and before any
N=100 result was seen. The original protocol (EXTERNAL.md, N=50,
every 10th instance) stands untouched and its results stand as
published. This addendum registers a second, larger run:

- Same dataset file, same pinned revision and SHA-256 as
  EXTERNAL.md (`longmemeval_s`, 278,025,796 bytes,
  SHA-256 08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894).
- Subset rule: **every 5th instance by file order - indices
  0, 5, 10, ..., 495 - N=100**, a strict superset of the original
  50. No instance was added or removed after seeing any result.
- Runner: `external_eval_n100.py`, a byte-copy of
  `external_eval.py` with only the STRIDE constant changed
  (10 -> 5) and the default output file changed to
  `external_results_n100.md`. Memory construction and scoring
  are identical.
- Purpose: the N=50 run was a draw (flat 27/50, graph-window
  27/50, graph-session 28/50). Whether that holds at twice the
  scale is an open empirical question; the result will be
  published as-is, whichever way it lands.
