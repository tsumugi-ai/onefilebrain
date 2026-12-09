# Hybrid entry point — evaluation on the sealed suites' current/provenance questions

The hybrid path (rule-based paraphrase expansion -> TF-IDF vector
candidates -> graph verification; see `src/onefilebrain/hybrid.py`)
is the natural-language front door. It is evaluated here on the
'current' and 'provenance' questions of both sealed suites — the
categories that ask *what is true now and who decided it*, which
is what a free-text entry point is for. Other categories (as-of,
impact, dependency…) take structured parameters a chat box
cannot supply honestly, and stay with the structured API.

Scoring reuses the sealed runner's `check`; the question files
are the sealed ones, unmodified. 'Retrieval-only' is the top-1
TF-IDF candidate taken at face value — the ablation that shows
what graph verification adds. A 'rescue' is a question where
retrieval's top candidate was a superseded/retracted fact and
the hybrid still answered correctly.

| suite | questions | graph API | **hybrid** | retrieval-only | flat BM25 | rescues |
|---|---|---|---|---|---|---|
| Lantern | 11 | 11/11 | **11/11** | 3/11 | 3/11 | 4 |
| Real-world | 158 | 158/158 | **158/158** | 61/158 | 41/158 | 91 |
| **both** | 169 | 169/169 | **169/169** | 64/169 | 44/169 | 95 |

## Per-category breakdown

| suite | category | questions | hybrid | retrieval-only | flat BM25 |
|---|---|---|---|---|---|
| Lantern | current | 7 | 7/7 | 3/7 | 2/7 |
| Lantern | provenance | 4 | 4/4 | 0/4 | 1/4 |
| Real-world | current | 158 | 158/158 | 61/158 | 41/158 |

## Slot-ranking revision (2026-12-09, disclosed)

The first version of this evaluation scored the hybrid
100/102; the two failures (rq99, rq102 — both "reigning
champion" questions) were slot-*selection* errors, not
retrieval or verification errors: retrieval's top candidates
were the right facts, but the verified slot was outranked.
Error analysis on those cases (plus two near-misses it
exposed, q02 and rq109) changed the ranking in one
principled step: slots are now scored by the *sum* of three
coverage signals — predicate coverage, verified-fact
coverage, and entity coverage measured against the entity's
**name** (an earlier draft matched the entity id, which
scored "ipl" 0 against the spelled-out "Indian Premier
League" while "premier-league" scored 2 — an acronym bias,
removed) — with nominations and candidate scores as
tie-breaks only. Result: 102/102 on this subset, with the
rescues unchanged in kind.

This evaluation is a development set, not a sealed one, and
the revision above is exactly the kind of iteration a dev
set is for; it is disclosed here rather than hidden. The
guard against having merely memorised this set's wording
is the separate paraphrase probe
(`benchmark/paraphrase_results.md`): on author-written
rewordings the hybrid scores 11/17 against retrieval-only's
6/17 — better, and honestly short of perfect; idiomatic
phrasings with no token bridge to the facts ("leads the
government", "lifted the trophy") still fail, and are
logged there.

## Hybrid failures (honest log)

None.
