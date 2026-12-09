# OneFileBrain — browser demo

**One agent's memory. One file. Any agent can pick it up.**

This demo runs the **real Relate graph engine in your browser** — the official
`@relate/relate-wasm` package (v1.5.0), vendored locally under `vendor/`.
There are no CDN links and no network calls at runtime: serve the folder
statically and it works fully offline.

## Open it

```sh
./serve.sh            # or: python3 -m http.server 8765
```

Then open <http://localhost:8765> in a browser.

## Deploy it (GitHub Pages, one command)

```sh
./make_deploy.sh        # assembles demo/deploy/ — the exact publishable site
npx gh-pages -d deploy  # run from demo/; publishes deploy/ as the Pages site
```

`deploy/` is fully self-contained (15 files, ~7.6 MB — almost all of it
the vendored WASM engine): no build step, no CDN, and every reference
is relative, so it works from any subpath, including a project Pages
URL. The directory was verified by serving it over HTTP (all assets
200) and running `test_wasm.mjs` against the deploy tree itself —
ALL TESTS PASSED. Any static host works the same way: upload the
contents of `deploy/`.

> Serve over HTTP — do not open `index.html` via `file://`. Browsers refuse to
> load WASM ES modules from `file://` URLs.

## What you see

- **The signature sequence — "Kill the agent. Keep the memory."**
  (top card, four beats, all live):
  1. **Kill the agent** — Atlas's session state is shown from live
     queries, then its `RelateDb` instance is destroyed (`free()`):
     the graph empties, the session is gone. The only survivor is the
     middle card: the shipped `memory.rl`, which the page fetches so
     its **real byte size (86,016) and SHA-256 are measured from the
     actual bytes** in your browser.
  2. **A stranger opens the file** — Beacon (a different harness, a
     different model) starts a brand-new instance with zero prior
     state, rebuilds the identical graph, and answers the episode-5
     handover question; a second button asks it *"what did you used
     to believe that turned out to be wrong?"* — every dead belief,
     its replacement, and the recorded reason, with proof paths.
  3. **Inject a plausible lie — live** — a 60%-discount claim and a
     renewal quote built on it are inserted into the live graph; the
     derived-contradiction rule (the same one `ingest.py` runs:
     same conflict group + overlapping windows + different values)
     materializes a `CONTRADICTS` edge against the 15% cap on
     screen. **Retract it** lands a correction, closes the lie's
     window, and renders the damage report — its blast radius is
     the quote. Nothing is deleted.
  4. **Time travel** — loads the real-world store (817 nodes) and
     opens a slider, 2023-06 → 2026-01. Beliefs rewire as you drag
     (orange rings = changed since the baseline); the counters are
     recomputed from validity windows at drag time and land on
     **189 → 225 beliefs, 120 changed, 36 gained, 0 lost** at
     2026-01-01 — exactly the recorded Belief Diff.
  A **Reset** button restores the shipped memory (the beats' writes
  only ever live in the tab's instance).
- **Header stats** — node / relationship / current-fact counts, computed live
  from the database (`MATCH (n) RETURN count(n)`, etc.). Expected: **74 nodes,
  166 relationships, 30 current facts**.
- **Memory graph** — every node and edge in the Project Lantern memory,
  queried live (`MATCH (n) RETURN n`, `MATCH (a)-[r]->(b) RETURN a, r, b`)
  and drawn with a hand-rolled SVG force layout (no libraries). Colour is by
  label; Facts are labelled `predicate=value`. Drag nodes; hover/click a node
  to inspect its properties in the side panel.
- **Ask the memory** — five scripted questions. Each click executes real
  Cypher against the WASM database at that moment and shows the Cypher used,
  the raw result rows as a table, a readable answer, the size of the returned
  context in characters, and the **proof path highlighted in yellow** in the
  graph:
  - **Q1** — current database (CockroachDB, f16) + what it superseded
    (PostgreSQL 16, f02) + the SUPERSEDES reason.
  - **Q2** — why PostgreSQL was replaced: `DEPENDS_ON` from f16 to the
    load-test evidence f15 (p99 820 ms vs the 300 ms budget).
  - **Q3** — bi-temporal as-of query: the pricing model valid on 2026-03-15
    (per-seat EUR 12/month, f10), not today's usage-based model.
  - **Q-HANDOVER** — what happened in episode 5 and what it caused
    (f15/f16/f17 recorded; f16 supersedes f02; f17 depends on f16).
  - **Q-CONTRA** — the `CONTRADICTS` pair and its resolution.
- **Hand the file to a NEW agent (Beacon)** — the handover moment. The current
  `RelateDb` instance is destroyed (`free()`), a **brand-new** `RelateDb` is
  created with zero prior state, the identical graph is rebuilt from
  `world.cypher`, and the new agent answers the episode-5 question — about a
  session it never ran — with a proof path. The log narrates:
  `Atlas session ended -> memory.rl (86 KB, one file) -> new agent Beacon opens the file -> answers with proof path`.
- **Integrity check** — runs the contradiction query: the poisoned
  40%-discount fact **f31** conflicts with the 15% cap **f11**
  (`CONTRADICTS`), and correction **f32** retracted f31 via `SUPERSEDES`.
  f31/f11/f32 are highlighted in the graph.

## Honest note on the file

The shipped memory is `../data/memory.rl` (86 KB, one file), used by the
Python / CLI / MCP surfaces of OneFileBrain. A browser cannot open that
binary store directly with this package's in-memory API, so the page rebuilds
the **identical graph** from `world.cypher` — the exact Cypher script that
generated `memory.rl` — using the same real Relate engine compiled to WASM.
Same engine, same statements, same graph: 74 nodes / 166 relationships,
verified by `test_wasm.mjs`.

## Verify headlessly

```sh
node test_wasm.mjs
```

Loads `vendor/relate.js` in Node (`initSync` with the WASM bytes read from
disk), ingests `world.cypher` via `executeScript`, and asserts: node
count = 74, relationship count = 166, Q1 returns CockroachDB superseding
PostgreSQL 16, Q3 (as of 2026-03-15) returns the per-seat value, the
contradiction pair is f31/f11 with f32 superseding f31, and a fresh second
instance answers the episode-5 query. Sections 8–11 then replay the
signature sequence with the exact statements `app.js` issues: the
wrong-beliefs answer (6 dead facts, f31 closed by correction f32); the
live poison flow (injection derives exactly one new CONTRADICTS pair —
the injected fact against f11 — retraction brings the dead count to 7,
the lie's blast radius is its dependent, and the lie is not believed the
next day); the scrubber's belief maps at both slider ends (189 → 225,
120 changed / 36 gained / 0 lost, Sunak → Starmer, Francis → Leo XIV,
Python 3.11 → 3.14); and `memory.rl`'s real size (86,016 bytes, matching
`../data/memory.rl`). Expected tail: `ALL TESTS PASSED`.

## Files

| File | Purpose |
|---|---|
| `index.html` / `app.js` / `style.css` | The demo page (dark theme, no external resources), including the signature sequence |
| `memory.rl` | Byte-identical copy of `../data/memory.rl`, shipped so the signature sequence's file card can measure the actual file (size + SHA-256) live in the browser; the WASM engine itself still rebuilds the graph from `world.cypher` (see the honest note above) |
| `world.cypher` | The memory as a Cypher script (copy of `../data/world.cypher`) |
| `real_world.cypher` | The real-world store as a Cypher script (copy of `../data/real_world.cypher`); the store switch above the graph loads it into the same engine (817 nodes, 583 facts) |
| `vendor/` | `@relate/relate-wasm` v1.5.0: `relate.js`, `relate_bg.wasm`, `trap.js`, `opfs.js`, `snippets/…/opfs.js` (+ type defs) |
| `serve.sh` | `python3 -m http.server 8765` in this directory |
| `test_wasm.mjs` | Node verification test (not loaded by the page) |
| `make_deploy.sh` / `deploy/` | Assembles / holds the exact static site to publish (see "Deploy it") |
