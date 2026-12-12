---
name: interview
description: Interview a brain's owner one question at a time, filing answers across a seven-day plan and later sessions; not a meeting debrief.
---

# Interview

Ask the owner, one question at a time, and file every answer where it belongs. Talk in the user's language; file content in the language `AGENTS.md` sets, keeping the user's quotes verbatim.

**Needs:** A conversation with the owner, readable brain instructions and mapped destinations, and approved connectors for required external sources.

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states.

- Paths from its `## Brain map`. Progress file: `<Cockpit>/Interview_Progress.md` (default Cockpit `00_COCKPIT/` only if the role is absent and no governing source specifies it).
- Routing: the table "If it is… / It goes to…" of `AGENTS.md`, or each folder's `AGENTS.md` or `README.md`. Answers are filed with it, never by guess.
- Confidentiality rules of `AGENTS.md` apply to every answer.
- Templates: for each new note type, resolve its specific named template row in the sources table first, then the mapped Templates role if no specific row exists, then `_System/Templates/` only if neither is set. A missing required template, conflicting mapping or unreadable authoritative source blocks the affected step: ask for resolution or access, never create a substitute. A missing default template permits a skill's own format only when no template is required.
- Sources of truth: resolve each fact to its authoritative source, using the map for note roles. A connected tool is not proof of ownership. Confirm ambiguous or conflicting ownership or routing with the user.
- If a mapped or authoritative source is unreadable, ask for access and leave the affected step pending; never substitute a local copy. Default paths apply only to absent roles with no governing source. Optional unavailable context may be flagged and omitted.
- Before any write outside local work, show the exact destination, content and audience, obtain explicit approval, and verify the write.

## Day 1: create the progress file

If `Interview_Progress.md` does not exist:

1. Read Context and Memory and any authoritative sources needed to learn the user's role, company, team size and tools. If required context is unavailable, ask for access before tailoring the plan.
2. Adapt the seven generic themes to that profile (a solo consultant has no "team" day; a CEO of two companies gets one theme per company):

| Day | Generic theme |
|---|---|
| J1 | Your role and your company |
| J2 | Your team |
| J3 | Your typical week |
| J4 | Your projects |
| J5 | Your network |
| J6 | How you decide |
| J7 | What you want to stop |

3. Show the seven themes in one message and ask for a yes or changes. Then write the file:

```markdown
---
updated: YYYY-MM-DD
window: YYYY-MM-DD to YYYY-MM-DD
---

# Interview progress

> The `interview` skill asks 5 to 10 questions a day on one theme. Answers are routed with the routing of the root `AGENTS.md`, tagged `(interview Jn)`.
> Never ask twice: before a question, check the brain and the day's "Already known".

| Day | Date | Theme | Status |
|---|---|---|---|
| J1 | <date> | <theme> | to do |
...

---

## J1 · <theme> (<date>)

Already known (do not ask): <what the brain already says on this theme, with its source>

- [ ] <question>

Log:
```

Write the questions of J1 only. Each later day's questions are written the day it starts, so they use what was learned. A file that already holds questions for later days (prepared by a coach) is kept as is: use its questions, still checked against the brain.

Dates follow the user's working days; `AGENTS.md` may set the window. Status values: `to do`, `in progress`, `done`.

## Each day: run the session

1. Open the progress file. Today's day is the first one not `done` (a missed calendar day does not skip a theme). Set it `in progress`.
2. Before asking, refresh "Already known": search the brain for each question's answer (Context, People, project notes, decisions, previous days' logs). A question already answered is ticked with "(already known: <where>)" and skipped. Questions carried over from the previous day come first.
3. Ask **one question at a time**:
   - One sentence, one thing asked, no sub-questions, no jargon.
   - Easy to answer by voice: "Who are the three people you work with most, and what does each do?" rather than a form.
   - Number it: "3/8 ·".
4. When the answer comes:
   - Clean the dictation lightly, keep the user's words.
   - Resolve each piece by fact ownership and routing: relationship context → person note, a priority → its authoritative source, a project → its note, a rule about how to work with them → `AGENTS.md` (show the line, ask first). One answer can feed several places. Do not copy externally owned facts into a second master.
   - For an important choice, confirm with the user that it is decided, then hand the choice, rationale, date and source to the `decision` skill. Resolve and supply its authoritative template as above before its dependent write. Respect its approval and external-write gates. Verify the decision note's Current and dated History, `Decisions_Log.md` and Memory agree before marking it filed. If the skill is unavailable or any required step is blocked, leave the decision pending and report it as such.
   - Tag each fact filed in a brain note `(interview Jn)`; follow the external source's own format for approved writes.
   - Reply in one short line: where it went or what remains pending. Then the next question.
5. The user says "skip": move on. "Stop" or "later": end the session; unanswered questions move to the next day under "Carried over".
6. End of day: tick the answered questions, write one line per answer in "Log" (`<question> → <where it was filed or what is pending>`), set the day `done` (or `in progress` if questions remain), update `updated:`. Close with: how many answered, where things went, any pending filing, tomorrow's theme.

## After the seven days

When every planned day is `done`, `interview` keeps working in open mode. Find the gaps, in this order:

1. Unanswered and carried-over questions in the progress file.
2. Marks in the brain: "to confirm", "open", "unknown", "TODO", "?" in `AGENTS.md`, Context, person notes.
3. Thin parts: roles of the Brain map with few notes, person notes with empty sections, people met recently (calendar or journal) with no note.
4. What changed: a new project, client or tool seen in the journal since the last interview.

Add a section `## Extra · YYYY-MM-DD · <theme of the gaps>` with 5 to 10 questions, add a row to the table, and run it the same way.

## Rules

- Never ask what the brain already knows. If unsure, quote what the brain says and ask "still true?".
- One question per message. Never a list of questions to answer at once.
- Never invent an answer or complete one. A vague answer is filed as said, with "to confirm".
- Never write sensitive answers (health, family, deals under NDA, legal) anywhere `AGENTS.md` does not allow.
