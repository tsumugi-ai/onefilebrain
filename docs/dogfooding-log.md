# Dogfooding log — OneFileBrain as the memory for real agent work

**What this is:** three real agent work sessions on a genuine task —
the improvement pass on this very hackathon entry (2026-12-08) — used
OneFileBrain itself (its Python surface: `relate-db` writes in the
project's model conventions, reads through `onefilebrain.recall`) as
their shared long-term memory. The memory file is committed beside
this log: [`dogfood/project-memory.rl`](dogfood/project-memory.rl)
(14 facts, 3 episodes, 1 entity, 1 agent). It is evidence of the
product being used for real work by its own builders — **not**
evidence of adoption by unaffiliated external users, and it is not
presented as such.

## Methodology

- Each session ran as a **separate OS process**; no state was carried
  between sessions except through the `.rl` file.
- Sessions recorded the *actual* state of the project at that moment
  (scores, gaps, decisions), including two real reversals that
  occurred during the work: the user rejecting the chosen brand name
  minutes after choosing it, and the "top gap" assessment becoming
  stale as the corpus grew.
- A fact is a **stale-fact incident** if a `current_fact` read returns
  a value that had already been superseded at read time.

## Sessions

| # | Episode | What happened | Result |
|---|---|---|---|
| 1 | ds1 "Improvement pass kickoff" | Wrote 9 facts: mock score 89, deadline, submission plan (depends_on deadline), genre, G2 bar ≈88, top gap (depends_on score + bar), improvement plan (depends_on gap + plan), and the brand-name pair: "ENISHI AI" superseded the same day by "UNDECIDED — rejected by the user", with the reason on the SUPERSEDES edge. Read back via the recall API: current brand = UNDECIDED, supersession chain and impact (top_gap → plan) correct. | 9 facts written; recall verified |
| 2 | ds2 "Improvement pass results" | A new process opened the file cold and correctly read session 1's score, gap, and plan. Appended 4 facts: the v2 benchmark result (177/177 vs 44/177), demo deploy-readiness, adoption verification, and a new top_gap fact **superseding** session 1's now-stale gap assessment. `fact_status(d08)` correctly reports the old gap fact as `superseded`. | 4 facts, 1 supersession; 0 stale incidents |
| 3 | ds3 "Mock re-judging and handover check" | A fresh process recorded the new mock score 91/100, superseding the 89 from session 1, then answered the six briefing questions a successor agent would ask — current score, deadline, current gap, benchmark result, demo status, adoption status — **from the memory file alone**. All six matched ground truth; the brand question correctly returned "UNDECIDED", not the rejected "ENISHI AI". | 6/6 handover answers correct; 0 stale incidents |

## Totals

- **Sessions:** 3 (all real work sessions on this project).
- **Facts written:** 14, of which 3 were supersessions of earlier
  facts (brand ×1, top gap ×1, mock score ×1).
- **Handover success:** session 3 briefing 6/6 correct from the file
  alone, across two process boundaries (ds1→ds2, ds2→ds3).
- **Stale-fact incidents:** 0. Every superseded value (ENISHI AI,
  "81 facts" gap, 89/100 score) remained queryable as history and was
  never returned as current.

## Honest limits

- The users here are the project's own builders (the AI agents doing
  the work, directed by the entrant). This demonstrates the workflow
  end-to-end; it does not demonstrate unaffiliated adoption, and the
  entry claims none.
- The dogfood store is small (14 facts) because the project state it
  tracks is small; the scale evidence lives in the sealed benchmarks,
  not here.
