# Snapshot compatibility — verification record

The finding (from `benchmark/llm_agent_results.md`): relate-db 1.6.0
writes snapshot format **v9**; the Relate CLI v1.5.0 cannot open it
(`storage error: unsupported snapshot version 9`). During the
LLM-agent evaluation the store was rebuilt from the shipped Cypher
export by hand. `src/onefilebrain/compat.py` turns that manual path
into a detected, one-command, fingerprint-verified operation.

## What the tool does

- `compat inspect <store.rl>` — opens the store with the installed
  relate; if the engine refuses, it parses the snapshot version out
  of the engine's own error and prints the remedy.
- `compat port --cypher <export> --out <new.rl> --verify <manifest>`
  — rebuilds the store from the shipped Cypher export using the
  *installed* relate, producing a snapshot in that version's format,
  then checks the result against a content manifest
  (`data/memory.digest.json`, `data/real_memory.digest.json`).
- The manifest fingerprint is a SHA-256 over the canonical multiset
  of every node's labels + properties and every relationship's
  type + endpoint contents + properties — independent of internal
  ids and of the engine version that wrote the file. Same
  fingerprint ⇒ same store contents.

## Cross-version run (2026-12-09, recorded)

Environment: this repo's `.venv` (relate-db 1.6.0) and a scratch
venv with `relate-db==1.5.0` (the CLI-side version), same machine.

1. **Detection.** Under relate-db 1.5.0:
   `compat inspect data/memory.rl` →
   `opens_with_installed_relate: false, snapshot_version: 9`, with
   the port command printed as the hint. (Raw error reproduced
   directly: `OperationalError: storage error: unsupported snapshot
   version 9`.)
2. **Port under 1.5.0.** `compat port --cypher data/world.cypher
   --out port15.rl --verify data/memory.digest.json` →
   74 nodes / 166 relationships, **manifest check: PASS**
   (sha256 `4b8571ddf12a8d79…`, identical to the v9 original).
3. **The ported store opens under 1.5.0** and returns
   74 nodes / 166 relationships.
4. **Same-version control.** Port under 1.6.0 also PASSes for both
   stores (Lantern 74/166, real-world 563/1057 against
   `data/real_memory.digest.json`).

Unit coverage: `tests/test_compat.py` (fingerprint stability,
port reproduces the identical fingerprint, overwrite refusal,
inspect on an openable store, error-message parsing, manifest
round-trip). The 1.5.0 half of the loop is environment-dependent
and is therefore recorded here rather than asserted in the suite.

## Addendum — v3 real-world store re-verified (2026-12-09)

The corpus extension (583 facts / 225 chains) rebuilt the
real-world store; the full 1.5.0 loop was re-run against it:
`compat inspect` under relate-db 1.5.0 detects snapshot v9 and
refuses to open; `compat port --cypher data/real_world.cypher
--verify data/real_memory.digest.json` rebuilds **817 nodes /
1565 relationships** under 1.5.0, **manifest check: PASS**
(sha256 `ade2c1ac5449ca33…`), and the ported store opens under
1.5.0 with identical contents.
