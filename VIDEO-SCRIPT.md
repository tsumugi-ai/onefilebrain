# Demo video — frame-by-frame shooting script (≤ 2:00)

> **Status: RECORDED (2026-12-09)** — `assets/demo-video.mp4`,
> 1:47. The recording was made programmatically: headless Chrome
> driven over CDP against the local demo server, executing this
> script's exact clicks on the real demo; narration synthesized
> locally (Piper TTS, en_US-ryan-medium); on-screen text burned in.
> Segment timings follow the narration as recorded and differ by a
> few seconds from the plan below; no segment was cut, and Segment 4
> (the handover) is intact. This file remains the authoritative
> script if a human re-recording is ever wanted.

Total narration: ~270 words ≈ 1:55 at a calm 140 words/minute. Every
click below is a real button in the shipped demo; nothing is mocked.
Record in one take per segment and stitch, or straight through.

## Before you press record

1. `make demo` in the repo root; open <http://localhost:8765>.
2. Browser window 1280×720, zoom 100%. Wait for the header badge to
   read **"Real Relate WASM engine"** and the stats bar to show
   **74 nodes / 166 relationships** before starting.
3. Screen-record at 1080p if possible. Keep the mouse slow and
   deliberate; pause 1 second after each click before speaking on.
4. Optional lower-third text overlays are given per segment
   ("ON-SCREEN TEXT"). They are editing aids, not required.

---

## Segment 1 — The problem (0:00–0:16)

- **SCREEN:** Any text editor (or a notes app) showing a plain notes
  file. Type or pre-type these three lines, then highlight the first:
  `We use PostgreSQL.` / `Pricing: per-seat.` / `Discount approved: 40%.`
- **CLICKS:** none. Slow zoom onto the highlighted line.
- **ON-SCREEN TEXT:** "Agent memory today: a pile of text chunks"
- **NARRATION (38 words):** "Your agent's memory is a pile of text.
  This chunk says the project uses PostgreSQL. The decision changed
  two months ago — but the chunk never died. Text memory goes stale,
  loses the reasons, and can't say who wrote what."

## Segment 2 — The baseline, measured failing (0:16–0:36)

- **SCREEN:** Switch to the browser demo tab. Scroll the graph into
  view, then cut to the repo README scoreboard table (or
  `benchmark/results.md`) with the Lantern row visible: 25/25 vs 8/25.
- **CLICKS:** one slow scroll. Highlight (selection drag) the flat
  column's **8/25**.
- **ON-SCREEN TEXT:** "Same facts. BM25 text memory: 8/25"
- **NARRATION (41 words):** "We measured it. Twenty-five questions
  over a real project history — what was decided, why, what it
  depended on, what replaced it. A BM25 text memory over the identical
  facts gets eight right. It answers with the stale database, and it
  returns a hallucinated discount as fact."

## Segment 3 — Ask the memory (0:36–0:50)

- **SCREEN:** Demo, "Ask the memory" panel.
- **CLICKS:** Click **Q1 · What database does the project use now,
  and what did it replace?** Wait for the answer card: CockroachDB,
  the SUPERSEDES reason, and the **yellow proof path** in the graph.
- **ON-SCREEN TEXT:** "Answers are traversals — the path is the proof"
- **NARRATION (29 words):** "OneFileBrain stores the whole memory as a
  graph in one Relate file. Ask what the database is now, and the
  answer comes back as a path: CockroachDB, what it replaced, and why —
  highlighted, inspectable, proven."

## Segment 4 — The handover (0:50–1:12) — the centrepiece

- **SCREEN:** Demo, handover panel.
- **CLICKS:** Click **"Hand the file to a NEW agent"**. Let the log
  lines roll (Atlas session ended → memory.rl, one file → new agent
  Beacon opens the file). The fresh engine answers the episode-5
  question; the proof path highlights.
- **ON-SCREEN TEXT:** "New agent. Zero prior state. Same one file."
- **NARRATION (42 words):** "Now the moment text can't do. Atlas
  worked seven sessions and exited. This is Beacon — a different
  agent, a brand-new engine instance, zero prior state. It opens the
  same single file… and answers questions about sessions it never
  attended, showing the exact graph path as proof."

## Segment 5 — The poison catch (1:12–1:28)

- **SCREEN:** Demo, integrity check panel.
- **CLICKS:** Click **"Run integrity check"**. The f31/f11 conflict
  highlights; the correction f32 is shown.
- **ON-SCREEN TEXT:** "Poisoned fact: caught by structure, not by luck"
- **NARRATION (33 words):** "And the poisoned discount? The graph
  caught it. Two facts, one conflict group, overlapping validity
  windows, different values — flagged as a contradiction, then
  retracted by a correction. The full trail is preserved; recall
  returns the retraction, never the poison."

## Segment 6 — The numbers (1:28–1:46)

- **SCREEN:** `benchmark/results.md` totals tables, in order:
  Lantern 25/25 vs 8/25 → real-world 304/304 vs 90/304 → agent tasks
  7/7 vs 1/7. (Or the README scoreboard, same order.)
- **CLICKS:** slow scroll; pause on each total row.
- **ON-SCREEN TEXT:** "304/304 vs 90/304 on 583 real-world facts"
- **NARRATION (43 words):** "On five hundred eighty-three
  real-world facts — prime ministers, popes, CEOs, software
  versions, champions — the graph scores three hundred four out of
  three hundred four. The text memory: ninety, including zero out of
  thirty-eight on 'what replaced what'. Every question set was
  sealed by SHA-256 before its run."

## Segment 7 — Why Relate / close (1:46–2:00)

- **SCREEN:** Four quick cuts or one split screen: the Python API,
  the Relate CLI, the MCP config (mcp/README.md), and the browser
  demo — all opening `memory.rl`. End on the demo graph, full frame.
- **CLICKS:** none (pre-arranged tabs).
- **ON-SCREEN TEXT:** "OneFileBrain — one agent's memory. One file."
- **NARRATION (36 words):** "This only works because Relate is an
  embedded graph in a single file: the same memory opens in Python,
  in the CLI, over MCP, and in this browser tab. OneFileBrain: one
  agent's memory, one file, any agent can pick it up."

---

## If a segment runs long

Cut order: Segment 2's second sentence → Segment 6's last sentence →
Segment 3's last clause. Never cut Segment 4 (the handover) or the
numbers in Segment 6.
