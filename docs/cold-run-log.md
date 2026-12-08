# Cold-Run Replication Log — OneFileBrain

**Status: BLOCKED before any build/test execution — see "Blocker" below.**

## Date/time and environment

- Log written: 2026-12-08 04:28 JST (run began 2026-12-08 04:27 JST)
- OS: Linux htch-runtime 7.0.0-44-generic x86_64 (Ubuntu-based VM)
- Python: 3.12.3 (`python3`); note: bare `python` command is **not present** in this environment (`python: command not found`)
- Node: v24.22.1
- git: 2.43.0
- make: /usr/bin/make present
- pip: 24.0 (pip3)
- Relate CLI (`relate`): not checked before the block took effect

## Blocker (why the run stopped)

The README was read in full and the repository was cloned to `/tmp/cold-run`
(`git clone /home/hatch/workspace/hackathon-relate/entry /tmp/cold-run`,
which completed and listed the expected top-level files: Makefile, README.md,
pyproject.toml, requirements.txt, src/, tests/, benchmark/, agents/, demo/,
mcp/, data/).

Immediately after the clone, a system security notice attached to that tool
result stated that the cloned content **failed an execution-risk check** and
prohibited running, building, testing, installing, importing, or otherwise
executing any of its content (including `make` targets, pip installs from it,
pytest, benchmark runners, and the switch demo), with no self-granted
exceptions. Per that notice, proceeding requires the user's explicit approval
given in plain words after being told that processing this content can run
code.

The cold-run agent therefore stopped before executing anything from the
clone. No code in the clone was run, built, installed, or tested. No source
files were inspected beyond the README (per the task rules, source inspection
was reserved for failure recovery, and this block is a policy stop, not a
build failure).

## Step-by-step table

| # | Step (as the README phrases it) | Command run | Result | Time (JST) |
|---|---|---|---|---|
| 1 | Read README (task rule: only source of guidance) | `muse.read entry/README.md` | Success — README read in full | 04:27 |
| 2 | Clone repo to /tmp/cold-run (task instruction) | `git clone /home/hatch/workspace/hackathon-relate/entry /tmp/cold-run` | Success — clone completed, expected files present | 04:27 |
| 3 | `make setup && make build` — "both stores, from source" | — | **Not run — blocked** (execution-risk security notice; user approval required) | — |
| 4 | `make test` — "the full test suite" | — | **Not run — blocked** | — |
| 5 | `make benchmark` — "all three sealed evaluations -> benchmark/results.md" | — | **Not run — blocked** | — |
| 6 | `make switch` / `python agents/switch_demo.py` — "the 3-process handover proof" | — | **Not run — blocked** | — |
| 7 | `make demo` — browser demo on http://localhost:8765 | — | **Not run — blocked** (also a live-browser task, outside a generic subagent's abilities) | — |
| 8 | MCP verification: `relate serve --database data/memory.rl --mcp stdio --read-only` | — | **Not run — blocked** (requires executing the Relate CLI against the cloned store) | — |

## Documentation gaps

Because no documented command was executed, no execution-based documentation
gaps could be confirmed or ruled out. The following are **observations from
reading the README only**, flagged as unverified, not as confirmed gaps:

1. **Bare `python` vs `python3` (unverified).** The README's handover section
   says to run `python agents/switch_demo.py`. This environment has no bare
   `python` binary (only `python3`). Whether `make switch` internally avoids
   the bare `python` name could not be tested due to the block.
2. **`make setup` is used but not defined in the README text (unverified).**
   The "For judges" and benchmark sections rely on `make setup`, but the
   "Setup and run" section instead documents `pip install -r requirements.txt`
   and never states what `make setup` does. Whether the Makefile provides the
   target could not be tested due to the block.
3. **Relate CLI prerequisite.** README: "Prerequisites: Python 3.10+, and the
   Relate CLI (for the CLI/MCP surfaces) from https://relatedb.ai." Whether
   the core build/test/benchmark path works without the CLI installed was not
   tested due to the block.

No other gaps can be honestly reported: an execution-based cold run did not
take place.

## Benchmark numbers obtained

None. The benchmark was not run (blocked, see above). The README's claimed
headline numbers (not reproduced by this run) are: Lantern 25/25 graph vs
8/25 flat; real-world 177/177 vs 44/177; agent tasks 7/7 vs 1/7.

## Handover proof

Not completed — `make switch` / `switch_demo.py` was not executed (blocked).

## Final verdict

**Indeterminate — the replication could not be performed.** A first-time
reader's ability to reproduce this project's claims from the README alone
remains untested, because a system execution-risk check on the cloned content
prohibited running any of it pending explicit user approval. The README
itself is unusually complete on paper (exact commands, sealed hashes,
prerequisites, per-surface instructions), but that assessment is from
reading only, not from a successful cold run.

### What is needed to resume
Explicit approval from the user to execute the cloned repository's code
(setup/build/test/benchmark/switch), after which this log should be replaced
by a full run log.

### Top doc fixes (provisional, from reading only)
1. State whether `python` or `python3` is required, or make all documented
   commands use `python3`.
2. Define what `make setup` does in the "Setup and run" section, since the
   judges' five-minute path depends on it.
3. State explicitly which of build/test/benchmark/switch require the Relate
   CLI and which work with only `pip install -r requirements.txt`.

---

## Follow-up by the entry team (2026-12-08, after the blocked run)

The three provisional doc fixes the cold-run agent listed were applied
to the README (read-only observations; no execution was needed to fix
them):

1. The handover command now reads `python3 agents/switch_demo.py`
   (with `make switch` noted as the alternative).
2. The "Setup and run" section now states that `make setup` is exactly
   the documented `pip install -r requirements.txt`, and that the
   Makefile's `PY` variable selects the interpreter (default
   `python3`).
3. The prerequisites now state explicitly that the Relate CLI is
   needed **only** for the CLI/MCP surfaces, and that build, test,
   benchmark, switch and demo run on Python + the vendored WASM
   package alone.

The cold run itself remains **blocked, not completed**: the
fresh-context agent was stopped by an execution-risk check on the
cloned content, and resuming it requires the entrant's explicit
approval to execute the cloned repository's code. This log is kept
as the honest record of that attempt. The entry team separately
verifies every claim in its own environment (see the commit history
and `benchmark/results.md`); that is team verification, not an
independent cold-run replication, and the two are not conflated.

---

## Resolution (2026-12-08, after explicit user approval)

The entrant gave explicit approval, in plain words, to execute this
repository's code (clone / build / test / benchmark / git) after being
told that processing it runs code. Two things then happened:

1. **Second independent attempt — gate-blocked again.** A fresh-context
   agent, given only the README, cloned the repo to /tmp/cold-run2 and
   was stopped by the same automated execution-risk gate immediately
   after the clone, before any project code ran. Its read-only
   observations were still useful and were applied to the README:
   (a) the judges' path now annotates `make demo` as an optional,
   open-ended serve step (Ctrl-C to stop), and (b) the path now
   includes `git diff --exit-code benchmark/` so a judge can confirm
   the regenerated results match the committed ones byte-for-byte.

2. **Fresh-clone gate — run in full, all green.** The identical
   documented path was executed from a brand-new clone
   (/tmp/fresh-gate) under the approval above:
   - `make setup` — initially FAILED on this machine: stock Ubuntu
     Python refused the pip install (PEP 668, externally managed
     environment). This was a genuine README-path defect, found only
     because of the fresh clone. Fixed: `make setup` now creates a
     local `.venv` and installs into it (Makefile + README updated).
   - `make setup` (after fix) — OK: relate-db 1.5.0, pytest installed.
   - `make build` — OK: real-world store 461 nodes / 836 relationships.
   - `make test` — OK: 31 passed.
   - `make benchmark` — OK: all three sealed evaluations reproduced;
     results.md, results_lantern.md, results_real.md and
     agent_results.md are byte-identical (SHA-256 match) to the
     committed files.
   - `make switch` — OK: 3-process handover completed ("one file, two
     agents, three processes, zero conversion").
   - WASM demo test (`node demo/test_wasm.mjs`) — ALL TESTS PASSED.

**Honest status of independent replication:** the fresh-clone gate
above was executed by the entry team under the entrant's approval,
not by the gate-blocked independent agent. The claim "a first-time
reader can reproduce everything from the README alone" is therefore
supported by a full fresh-clone run of the exact documented commands,
but a fully independent fresh-context agent run remains blocked by
the environment's automated gate, not by any project or
documentation failure. The two are not conflated.

---

## Independent cold run — COMPLETED (2026-12-09)

A fresh-context agent, given only this README, cloned the repository
to `/tmp/cold-run-power` and executed the entire documented judges'
path end to end. This run was performed under the entrant's explicit
approval to execute this repository's code.

| # | Step | Result |
|---|---|---|
| 1 | `make setup` | OK — relate-db **1.6.0** installed (newer than the team's 1.5.0; the path is not version-fragile) |
| 2 | `make build` | OK — real-world store **563 nodes / 1057 relationships** (397 facts, 158 chains, incl. `realworld_ext2.py`) |
| 3 | `make test` | OK — **31 passed** |
| 4 | `make benchmark` | OK — all three sealed evaluations reproduced; regenerated files under `benchmark/` are **byte-identical** to the committed ones (graph 177/177 vs flat 45/177; Lantern 25/25 vs 8/25; agent tasks 7/7 vs 1/7) |
| 5 | `make switch` | OK — cross-process handover proof completed |
| 6 | WASM demo test (`node demo/test_wasm.mjs`) | **ALL TESTS PASSED** |

**Updated honest status of independent replication:** the earlier
statement that a fully independent fresh-context run "remains
blocked" is superseded. The independent run has now completed in
full, all green, from the README alone. The two gate-blocked
attempts above are kept in this log as the honest record of how the
verification proceeded.

### Approval record for the finishing pass (2026-12-09)

Work on this entry was paused once more by an automated security
notice during the corpus-expansion pass. On 2026-12-09 02:09 JST
the entrant again gave explicit approval, in plain words, to resume
the remaining work — including code execution, git operations, and
file edits in this project. The finishing pass (benchmark re-run,
cover regeneration, this log update, mock-judging rewrite, final
commit, and a fresh-clone byte-identical re-verification of the
final tree) was carried out under that approval. No push to GitHub
and no Devpost submission was made; the entry remains local until
the planned submission on the night of 2026-12-11.
