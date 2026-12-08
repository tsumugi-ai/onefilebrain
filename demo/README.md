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

`deploy/` is fully self-contained (13 files, ~7 MB — almost all of it
the vendored WASM engine): no build step, no CDN, and every reference
is relative, so it works from any subpath, including a project Pages
URL. The directory was verified by serving it over HTTP (all assets
200) and running `test_wasm.mjs` against the deploy tree itself —
ALL TESTS PASSED. Any static host works the same way: upload the
contents of `deploy/`.

> Serve over HTTP — do not open `index.html` via `file://`. Browsers refuse to
> load WASM ES modules from `file://` URLs.

## What you see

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
instance answers the episode-5 query. Expected tail: `ALL TESTS PASSED`.

## Files

| File | Purpose |
|---|---|
| `index.html` / `app.js` / `style.css` | The demo page (dark theme, no external resources) |
| `world.cypher` | The memory as a Cypher script (copy of `../data/world.cypher`) |
| `real_world.cypher` | The real-world store as a Cypher script (copy of `../data/real_world.cypher`); the store switch above the graph loads it into the same engine (563 nodes, 397 facts) |
| `vendor/` | `@relate/relate-wasm` v1.5.0: `relate.js`, `relate_bg.wasm`, `trap.js`, `opfs.js`, `snippets/…/opfs.js` (+ type defs) |
| `serve.sh` | `python3 -m http.server 8765` in this directory |
| `test_wasm.mjs` | Node verification test (not loaded by the page) |
| `make_deploy.sh` / `deploy/` | Assembles / holds the exact static site to publish (see "Deploy it") |
