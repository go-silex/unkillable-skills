---
name: weekly-review
description: Review the week's business progress and priorities, then offer brain hygiene; not a session briefing or a client recap for posting.
---

# Weekly review

Step back on the week, leader to leader, then offer to keep the brain clean. Talk in the user's language; content in the language `AGENTS.md` sets.

**Needs:** Brain instructions, the week's authoritative sources and review destination, plus approved connectors where those sources are external.

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states (review day, folders, confidentiality).

- Paths from its `## Brain map`: Cockpit, Journal, Memory, Context, Decisions, Inbox. For a role missing from the map only: `00_COCKPIT/`, `00_COCKPIT/Journal.md`, `_System/MEMORY.md`, `_System/Context.md`, `00_COCKPIT/Decisions/`, `00_IMPORT/`.
- Resolve business facts using the sources-of-truth rows and note roles using the Brain map; confirm ambiguous or conflicting ownership with the user. Defaults apply only to absent roles without a governing source.
- Reviews go to `<Cockpit>/Reviews/` unless `AGENTS.md` names another place. Resolve the review template from a specific named template row in the sources table first, then the mapped Templates role if no specific row exists, then `_System/Templates/` only if neither is set. A missing required template, conflicting mapping or unreadable authoritative source blocks the affected write: ask for resolution or access, never create a substitute. A missing default template permits the format below only when no template is required.
- Report unreadable mapped or authoritative sources and ask for access, never substitute local copies. Missing required evidence blocks the affected conclusion or write; flag and omit optional unavailable context.
- Before a write outside local work, show the exact destination, content and audience, obtain explicit approval, and verify the result.
- No review day set in `AGENTS.md`: after the first review, ask which day suits the user and offer to write it in `AGENTS.md`.

## Part 1: the business review

1. Read Context (priorities) and Memory (where things stand).
2. Read the journal entries of the last 7 days, the decisions log of the week, and the notes modified in the last 7 days. Read the notes, not only their titles.
3. Read the authoritative calendar for the week's meetings and next week's big ones when available. Mark the calendar context unavailable if it cannot be read.
4. Find: what really moved, what is stuck and why, what drifts without anyone looking.

Write `<Reviews>/YYYY-Www.md` (add to it if it exists), using the resolved template when present, otherwise the permitted format below:

```markdown
---
type: review
created: YYYY-MM-DD
---

# Week Www review · YYYY-MM-DD

## What moved
- <facts, not impressions>

## What is stuck
- <the block, and what it takes to unblock it>

## Blind spot
- <what drifts or is being avoided>

## Next week's priorities
1. <the one thing that matters most, and why now>
2.
3.
```

Then three lines in the chat: the verdict of the week and priority number one. Sober and honest: if something is wrong, say it.

## Part 2: hygiene pass (ask first)

Ask: "Shall I do the hygiene pass?" If yes:

1. Inbox not empty: process it with the `inbox` method (plan, yes, file).
2. Memory: refresh `Where things stand`, `Next steps`, `Recent decisions`; prune what is stale.
3. Links: find 3 to 5 recent notes with no `[[link]]` and connect them.
4. Sources: a tool used this week that is not in the sources-of-truth table: suggest `connect`.
5. Folder instructions: a folder that changed a lot gets a proposed update to its `AGENTS.md` or `README.md`.
6. Context: something structural changed (offer, big project, pivot): propose the change, wait for a yes.

Add a line at the end of the review recording the hygiene actually completed, including counts and any pending updates. Apply the external-write approval and verification gate to each affected destination.

## Rules

- No flattery, no invented facts. A week with little progress is reported as such.
