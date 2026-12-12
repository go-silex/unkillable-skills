---
name: decision
description: Record a confirmed important choice and its history in the brain; use for "log this decision" or "on a décidé". To test an undecided idea, use challenge.
---

# Decision

Keep the memory of important choices, simply. Talk in the user's language; content in the language `AGENTS.md` sets.

**Needs:** A confirmed important choice, access to Decisions and Memory, relevant sources of truth and the authoritative `Decision.md` template source when governed.

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states.

- Paths: use project routing and sources of truth, then `## Brain map` roles Decisions and Memory. Only if neither governs a role, use `00_COCKPIT/Decisions/` or `_System/MEMORY.md` respectively. Before writing outside local work, show the exact destination, content and audience, obtain explicit approval, and verify the result.
- Follow the Decisions folder's instructions. For `Decision.md`, first use its specific project sources-of-truth row, then the explicit Templates role, and only if neither governs it look in `_System/Templates/`. Stop the affected write if a required template is missing or its authoritative source is unreadable or conflicting. Use the format below only when no template is required and none exists.
- Resolve business facts using source-of-truth rows and locations by Brain map role. Ask about ambiguous or conflicting ownership; report inaccessible mapped or authoritative sources and stop affected writes rather than substituting local copies.

## Is it a decision?

Log it only if it changes direction, money, people, a commitment to someone outside, or would be costly to undo. "Send the email to Michel" is a task: say so and offer `capture`. Something only said or still open is not decided: write "said on <date>" where it belongs.

## One note per subject

A decision is filed under its **subject**, not its date: `Price_Offer_X.md`, `Felix_Role.md`, `Weekly_Review_Day.md`. When the subject comes back, the same note is updated:

- `## Current` is rewritten: what holds today, and why in one or two lines.
- `## History` gets one dated line on top. History is never rewritten.

So one note shows the decision in force and every change before it. A new note only for a new subject.

```markdown
---
type: decision
created: YYYY-MM-DD
status: active
area: <a company, a stream, a project>
updated: YYYY-MM-DD
---

# <Subject>

## Current
<what is decided>. Why: <one or two lines>. (<source, date>)

## History
- YYYY-MM-DD · <what was decided> · <why, source>
```

`status: replaced` when the subject itself is closed or merged into another note (link it).

## Steps

1. Find the decision: the user's words after the command, or what was decided in this conversation. Unclear: ask "Which decision do you want to log?".
2. Find the subject: search the Decisions folder and `Decisions_Log.md` for an existing note on it (same subject, other wording).
3. Missing reason: ask only "Why?", once. No answer: write "not stated".
4. Update the existing note (rewrite `Current`, add a `History` line, set `updated`), or create it.
5. Add a line at the top of the current year in `<Decisions>/Decisions_Log.md` (create it with `# Decisions log` and a `## YYYY` heading if missing): `- YYYY-MM-DD · <area> · <decision> ([[note]])`. The log gets a line at every change: it is the chronological view.
6. Add a line to `## Recent decisions` in the Memory (keep the 10 most recent).
7. Link existing related notes (project, person) with `[[links]]`. Check the current decision, dated history, log and memory line agree, and existing history remains intact. Report paths and any blocked or incomplete write; never claim a complete record if one failed.

## Rules

- Never invent a reason. A decision the user did not confirm is never logged.
- File names follow the brain's convention, without a date: the subject is the name.
