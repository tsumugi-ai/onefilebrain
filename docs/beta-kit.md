# Invited beta kit — ready to run, not yet run

Status (2026-12-09): **prepared, zero testers.** No unaffiliated
developer has used OneFileBrain yet, and this kit does not pretend
otherwise. It exists so that the moment a real tester is named, the
beta starts in minutes instead of being improvised — and so the
barriers below are on record rather than discovered late.

## Why the beta has not run (the actual barriers)

1. **No authorised outreach channel.** Recruiting unaffiliated
   developers means contacting strangers. Public recruitment (a
   post, a forum call) breaks the entrant's stealth plan — nothing
   about this entry is public before submission night
   (2026-12-11). Private outreach needs a named person or a named
   channel, which only the entrant can supply.
2. **The repository is local-only until submission night.** A
   private beta before then requires the entrant to create the
   private GitHub repository early and personally invite the
   tester(s). That is a deliberate, reversible exception to the
   local-only rule — the entrant's call, not the builder's.
3. **A real session takes days, not minutes.** Useful evidence is
   a tester running their *own* project facts through the store
   across at least two sessions (ideally two different agents),
   not a skim of the README. Even with a tester named today, a
   completed, quotable session before the 12-11 submission is
   possible but tight.

If barrier 1 and 2 are lifted by the entrant, everything below is
ready to execute as-is.

## The invite (copy-paste)

> Subject: invited beta — OneFileBrain (agent memory in one file)
>
> Hi [name], I'm preparing a Relate by Neo4j hackathon entry and
> inviting a small number of developers to try it before it goes
> public. OneFileBrain stores an AI agent's long-term memory —
> facts, decisions, what replaced what — as a single Relate file
> that any agent (MCP-capable) can pick up and continue from.
>
> The ask: ~1 hour total, whenever suits you before [date].
> 1. `pip install .` from the repo I'll invite you to.
> 2. Run the Lantern demo questions, then point the MCP server at
>    the store (config in `mcp/README.md`, copy-paste).
> 3. Ingest 5–10 facts from a project of yours, close the session,
>    and ask a *different* agent (or a fresh session) to answer
>    from the file alone.
> 4. Fill in the short feedback form below — blunt is welcome;
>    breakage reports are the most valuable thing you can send.
>
> Your feedback may be quoted in the entry with your name/handle
> only if you tick the consent box; otherwise it is paraphrased
> anonymously or not used. The repo is private until submission;
> please don't share it before then.

## Feedback form (the evidence we would collect)

Environment: OS / Python / relate version / agent harness used.

1. Did install + first recall work on the first try? If not, where
   exactly did it stop? (paste the error)
2. The handover: did the second session answer correctly from the
   file alone? Which questions, which misses?
3. Did you hit the snapshot-version issue or any other friction?
   Did `onefilebrain.compat` resolve it?
4. Compared with how your agents remember things today (notes
   files, vector store, nothing), what would you trust this with,
   and what would you not?
5. One thing that would make you actually adopt it; one thing that
   would make you drop it.
6. [ ] You may quote my answers with my name/handle in the entry.
   [ ] Anonymous paraphrase only. [ ] Do not use my answers.

## Evidence rules (fixed in advance)

- Only real, dated sessions get logged in `docs/beta-log.md`,
  in the same format as `docs/dogfooding-log.md`, labelled with
  the tester's relationship to the project (unaffiliated /
  acquaintance / collaborator) — never upgraded after the fact.
- Quotes are verbatim and consented; failures and refusals are
  logged with the same prominence as praise.
- If no tester completes a session before submission, the entry
  keeps its current wording: external adoption is conceded as
  absent. A prepared kit is not usage evidence and will not be
  presented as any.
