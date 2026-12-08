# Case study — a real overturned decision: PEP 632 and the removal of distutils

OneFileBrain's shipped suites are a fictional project and a
public-record corpus. This case study is the third shape of
evidence: a **real engineering decision record** — a Python
Enhancement Proposal, the Python ecosystem's ADR equivalent —
whose decision was later overturned, encoded both as a graph
and as flat text, and asked the same questions. It is a case
study, not a benchmark: six questions, hand-built, unsealed.

The decision chain (PEP 632, Steve Dower, created 2020-09-03;
sources: peps.python.org/pep-0632, checked 2026-12-09;
Python 3.10 released 2021-10-04, 3.12 released 2023-10-02):

- **a1** — distutils is a standard-library module (its docs
  already recommend setuptools).
- **a5** — setuptools 48 vendors a complete copy of distutils
  and no longer depends on the standard library's copy — the
  fact that made removal possible (a2 DEPENDS_ON a5).
- **a2** — Python 3.10 (2021-10-04): distutils formally
  deprecated; `import distutils` warns. Supersedes a1.
- **a3** — Python 3.12 (2023-10-02): distutils removed; code
  importing it no longer works. Supersedes a2.
- **a4** — migration target: setuptools (or a PEP 517 backend).

## Results

Graph: **6/6**. Flat (BM25 + extractor over the same facts
as text lines): **2/6** — the flat condition is only scored
on the value questions (c1–c3, c5); it has no operation for
history (c4) or rationale (c6) at all, which is itself part of
the finding.

| id | question | graph | flat |
|---|---|---|---|
| c1 | What is the status of distutils in the standard library now? | OK | OK |
| c2 | What was the status of distutils on 2021-01-01? | OK | FAIL |
| c3 | What was the status of distutils on 2022-06-01? | OK | FAIL |
| c4 | How did the distutils decision evolve? | OK | no operation |
| c5 | What should projects use instead of distutils? | OK | OK |
| c6 | What made the deprecation of distutils possible? | OK | no operation |

Where flat fails is time: it has no as-of operation, so the
two dated questions get whichever line matches best today —
c2 (status in January 2021) is answered 'deprecated' (a status
that only began in October 2021) and c3 (June 2022) is
answered 'removed' (an event of October 2023). Both wrong, in
opposite directions. The graph answers from the validity
windows, and can also show the whole chain (c4) and the fact
that made the overturn possible (c6) — the two questions a
team actually asks when a decision record is reopened.

Reproduce: `.venv/bin/python benchmark/adr_case.py`
(builds the mini-store in a temp dir; writes this file).
