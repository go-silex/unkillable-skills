---
name: done
description: Close a session with a local journal entry, confirmed decisions and updated memory; use for "done" or "fin de session". For a portable handover, use save-context.
---

# Done: end of session

Leave a clean trace of this session in the brain. Local only: nothing is sent anywhere. Talk in the user's language; write content in the language `AGENTS.md` sets.

**Needs:** This conversation, local Journal and Memory access, local Decisions access for confirmed decisions, and access to the authoritative `Journal_Entry.md` and, when needed, `Decision.md` template sources.

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states.

- Paths: use project routing and sources of truth, then `## Brain map` roles. Only if neither governs a role use Journal `00_COCKPIT/Journal.md`, Memory `_System/MEMORY.md`, Decisions `00_COCKPIT/Decisions/`, or Inbox `00_IMPORT/`. If the local journal does not exist, create it with the header `# Journal`. This ritual stays local: if any destination is external, report it and stop rather than writing there.
- For `Journal_Entry.md` and, when logging a decision, `Decision.md`, first use each specific project sources-of-truth row, then the explicit Templates role, and only if neither governs it look in `_System/Templates/`. Stop the affected write if a required template is missing or its authoritative source is unreadable or conflicting. Use the format below only when no journal template is required and none exists.
- Use source-of-truth rows for fact ownership and the Brain map for roles. If a required mapped destination is unreadable, external, or conflicts with the owning source, report it and stop the affected write; ask about ambiguous ownership. Never replace an unavailable source with local data.

## 1. Spot the important decisions

Go through the conversation and list the choices that were made. Keep only the **important** ones: a choice that changes direction, money, people, a commitment to someone outside, or that would be costly to undo.

Not a decision: a task ("send the email to Michel"), a preference for this session, an idea still open, something only said or suggested.

For each important one, ask in one message:

```
It looks like you decided:
1. <decision, one line>
2. ...
Shall I log them in the decisions? (yes / which ones / no)
```

On a yes, invoke the `decision` skill for each confirmed choice, passing the choice, rationale, date and source. Keep this ritual local: if any decision destination is external, do not write there, even with approval. Verify Current, dated History, `Decisions_Log.md` and Memory before reporting the decision logged. If a required detail is missing or any step is blocked, report it pending and do not claim completion. If none is important, skip this step silently.

## 2. Sum up the session

Keep only what lasts:

- **Done**: what changed, at most 5 bullets, one line each, plain words.
- **Decided**: the decisions recorded and verified in step 1, with a link to their note. Report blocked decisions as pending, not logged. Minor choices worth remembering can appear as "said, not decided".
- **Next time**: concrete next steps as checkboxes.
- **Files**: notes created or changed, as `[[wikilinks]]`, at most 6.

If nothing substantial happened, say "Nothing to log" and stop.

## 3. Add the entry at the top of the journal

```markdown
## YYYY-MM-DD · <one sentence that sums up the session>

**Done**
- ...

**Decided**
- ... ([[decision note]])

**Next time**
- [ ] ...

**Files**
- [[...]]

---
```

- Omit an empty section. Several sessions the same day: add ` (2)`, ` (3)` after the date.
- **Insert, never rewrite.** Insert the entry right after the header block (before the first `## ` entry) with a targeted edit. Check the entry is present and the prior entries remain intact. If insertion fails, report it and do not claim the session was logged.

## 4. Update the memory

- `## Where things stand`: rewrite to reflect now, 3 to 6 lines.
- `## Next steps`: replace with the current next steps.
- `## Recent decisions`: already updated in step 1; keep the 10 most recent.

Create a missing section rather than reshaping the file. Check the changed sections reflect this session and unrelated sections remain intact; report any failed or blocked write.

## 5. Close

One or two lines: the entry title and the journal path. If the inbox holds items: "<n> items in the inbox: run `inbox` next time."

## Rules

- Write only what happened in this conversation. Never invent a decision or a next step.
- Never log a decision without the user's yes.
