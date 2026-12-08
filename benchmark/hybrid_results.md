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
| Real-world | 91 | 91/91 | **89/91** | 44/91 | 23/91 | 47 |
| **both** | 102 | 102/102 | **100/102** | 47/102 | 26/102 | 51 |

## Hybrid failures (honest log)

- Real-world rq99 (current): Which team is the reigning Formula One Constructors' Champion?
- Real-world rq102 (current): Which team is the reigning UEFA European Championship champion?
