# Memory lint — integrity report

One command: `python -m onefilebrain.lint data/memory.rl data/real_memory.rl`.
Metrics are defined in `src/onefilebrain/lint.py`; the score formula is printed in full.

| store | facts | current | staleness load | open contradictions | no provenance | isolated | **score** |
|---|---|---|---|---|---|---|---|
| data/memory.rl | 36 | 30 | 16.7% | 0 | 0 | 4 | **96.7 / 100** |
| data/real_memory.rl | 397 | 158 | 60.2% | 0 | 0 | 33 | **97.5 / 100** |

## data/memory.rl

**Verdict: PASS — no open contradictions; every fact carries provenance. 16.7% of the store is closed history a flat memory would still quote as current truth.**

- Facts: **36** (30 current, 6 closed by supersession)
- Staleness load: **16.7%** of facts are closed history (a flat memory cannot tell these from current truth)
- Open contradictions: **0** pair(s) in 0 unresolved group(s), of 1 conflict group(s) total
- Orphaned provenance: **0** fact(s) with no recording episode
- Isolated facts: **4** fact(s) in no DEPENDS_ON / SUPERSEDES / CONTRADICTS edge
- **Memory integrity score: 96.7 / 100** (= 100 x [0.40 x 1.00 contradiction-free + 0.30 x 1.00 provenance coverage + 0.30 x 0.89 rationale linkage])

## data/real_memory.rl

**Verdict: PASS — no open contradictions; every fact carries provenance. 60.2% of the store is closed history a flat memory would still quote as current truth.**

- Facts: **397** (158 current, 239 closed by supersession)
- Staleness load: **60.2%** of facts are closed history (a flat memory cannot tell these from current truth)
- Open contradictions: **0** pair(s) in 0 unresolved group(s), of 0 conflict group(s) total
- Orphaned provenance: **0** fact(s) with no recording episode
- Isolated facts: **33** fact(s) in no DEPENDS_ON / SUPERSEDES / CONTRADICTS edge
- **Memory integrity score: 97.5 / 100** (= 100 x [0.40 x 1.00 contradiction-free + 0.30 x 1.00 provenance coverage + 0.30 x 0.92 rationale linkage])
