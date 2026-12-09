# Demo video — frame-by-frame shooting script (≤ 2:00)

> **Status: RECORDED (2026-12-09) — `assets/demo-video.mp4`, 1:59.**
> The current recording follows this revised script exactly: the
> signature sequence ("Kill the agent. Keep the memory.") opens,
> the poison is injected and retracted **live**, and the
> time-travel finale closes the demo beats. All visuals are
> captures of the actual shipped demo (`demo/deploy/`) driven in a
> real browser — every state (death, resurrection, CONTRADICTS
> flag, damage report, scrubber endpoints 189 → 225 beliefs /
> 120 changed) was produced by the real Relate WASM engine at
> capture time. Narration is AI TTS (Piper, en_US-amy-medium) of
> the script text below, timed to the segments; on-screen text
> overlays are burned in. All numbers are the current sealed ones
> (304 questions / 583 facts / 225 chains / 817 nodes /
> 86,016-byte file); no figure from the previous 177/397 run
> appears.

Total narration: ~276 words ≈ 1:58 at a calm 140 words/minute. Every
click below is a real button in the shipped demo; nothing is mocked,
and every number the narration quotes is computed live on screen by
the real Relate WASM engine at click time.

## Before you press record

1. `make demo` in the repo root; open <http://localhost:8765>.
2. Browser window 1280×720, zoom 100%. Wait for the header badge to
   read **"Real Relate WASM engine"**, the stats bar to show
   **74 nodes / 166 relationships**, and the signature card's file
   panel to show the measured size (**86,016 bytes** + SHA-256).
3. Screen-record at 1080p if possible. Keep the mouse slow and
   deliberate; pause 1 second after each click before speaking on.
4. Run the signature sequence once before recording (Beat 1 → 2 →
   3) so the timings are in your hands, then press **"Reset the
   sequence"** to restore the shipped memory before the take.
5. Optional lower-third text overlays are given per segment
   ("ON-SCREEN TEXT"). They are editing aids, not required.

---

## Segment 1 — The signature: kill the agent, keep the memory (0:00–0:27)

- **SCREEN (0:00–0:07):** A text editor showing three stale lines:
  `We use PostgreSQL.` / `Pricing: per-seat.` / `Discount approved: 40%.`
- **CLICKS (0:07–0:15):** Cut to the demo's signature card. Click
  **Beat 1 · Kill the agent**. Atlas's card greys out, the graph
  empties, the file card lights up as the only survivor.
- **CLICKS (0:15–0:27):** Click **Beat 2 · A stranger opens the
  file**. Beacon's fresh instance rebuilds the graph and answers the
  episode-5 question; the proof path highlights.
- **ON-SCREEN TEXT:** "Kill the agent. Keep the memory."
- **NARRATION (64 words):** "Your agent's memory is a pile of text.
  Text goes stale, loses the reasons, dies with the session. Watch:
  Atlas is dead. Its engine, its context, everything in RAM — gone.
  What survives is one file: eighty-six kilobytes. Now a stranger —
  Beacon: different agent, different model, zero prior state. It
  opens that file, and answers about sessions it never attended,
  with the graph path as proof."

## Segment 2 — The baseline, measured failing (0:27–0:42)

- **SCREEN:** The repo README scoreboard (or `benchmark/results.md`)
  with the Lantern row visible: 25/25 vs 8/25. Highlight (selection
  drag) the flat column's **8/25**.
- **CLICKS:** one slow scroll.
- **ON-SCREEN TEXT:** "Same facts. BM25 text memory: 8/25"
- **NARRATION (35 words):** "We measured it. Twenty-five questions —
  what was decided, why, what it depended on, what replaced it. BM25
  text memory over the identical facts: eight right. The stale
  database. A hallucinated discount, returned as fact."

## Segment 3 — Ask the memory (0:42–0:55)

- **SCREEN:** Demo, "Ask the memory" panel.
- **CLICKS:** Click **Q1 · What database does the project use now,
  and what did it replace?** Wait for the answer card: CockroachDB,
  the SUPERSEDES reason, and the **yellow proof path** in the graph.
- **ON-SCREEN TEXT:** "Answers are traversals — the path is the proof"
- **NARRATION (30 words):** "Ask what the database is now, and the
  answer is a traversal: CockroachDB, what it replaced, and why —
  the path highlighted in the graph. Every answer carries its
  evidence."

## Segment 4 — The poison, caught live (0:55–1:14)

- **SCREEN:** Demo, signature card, Beat 3.
- **CLICKS:** Click **Beat 3 · Inject a plausible lie — live**. The
  60%-discount fact and the quote built on it enter the graph; the
  derived CONTRADICTS flag against the 15% cap appears. Then click
  **Retract it — show the damage report**: the correction lands, the
  lie's window closes, its blast radius is named.
- **ON-SCREEN TEXT:** "Injected live. Caught by structure, not by luck"
- **NARRATION (45 words):** "Now poison it — live. A chat message
  claims a sixty-percent discount, a quote drafted on top. The graph
  catches it by structure — same conflict group, overlapping windows,
  different values — flags it, and the damage report names what was
  built on the lie."

## Segment 5 — Time travel: the real world (1:14–1:30)

- **SCREEN:** Signature card, Beat 4. The 817-node real-world store
  loads; the scrubber panel appears.
- **CLICKS:** Click **Beat 4 · Time travel**, then drag the slider
  slowly from 2023-06 to 2026-01. Beliefs rewire (orange rings);
  the marquee flips — Sunak → Starmer, Francis → Leo XIV — and the
  counter lands on **120 changed**.
- **ON-SCREEN TEXT:** "583 real facts. 120 beliefs changed — counted live"
- **NARRATION (38 words):** "The second file is the real world: five
  hundred eighty-three facts. Drag twenty twenty-three to twenty
  twenty-six — prime ministers, popes, champions rewire, and the
  counter lands on one hundred twenty beliefs changed, counted live
  from validity windows."

## Segment 6 — The numbers (1:30–1:45)

- **SCREEN:** `benchmark/results.md` totals tables, in order:
  Lantern 25/25 vs 8/25 → real-world 304/304 vs 90/304 → agent tasks
  7/7 vs 1/7. (Or the README scoreboard, same order.)
- **CLICKS:** slow scroll; pause on each total row.
- **ON-SCREEN TEXT:** "304/304 vs 90/304 on 583 real-world facts"
- **NARRATION (34 words):** "Three sealed evaluations. Lantern:
  twenty-five of twenty-five, against eight. Real world: three
  hundred four of three hundred four, against ninety. Agent tasks:
  seven of seven, against one. All sealed by SHA-256 before their
  runs."

## Segment 7 — Why Relate / close (1:45–1:58)

- **SCREEN:** Four quick cuts or one split screen: the Python API,
  the Relate CLI, the MCP config (mcp/README.md), and the browser
  demo — all opening `memory.rl`. End on the signature card's file
  panel, full frame.
- **CLICKS:** none (pre-arranged tabs).
- **ON-SCREEN TEXT:** "OneFileBrain — one agent's memory. One file."
- **NARRATION (30 words):** "Because Relate is an embedded graph,
  the same memory opens in Python, the CLI, over MCP, in this tab.
  OneFileBrain: one agent's memory. One file. Any agent can pick
  it up."

---

## If a segment runs long

Cut order: Segment 3's last sentence → Segment 2's last sentence →
Segment 5's last clause. Never cut Segment 1's death/resurrection
or the numbers in Segment 6.
