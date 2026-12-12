---
name: save-context
description: Save a self-contained handover for another session, tool or colleague; use for "save context" or "passation". For the session journal ritual, use done.
---

# Save context

Write a handover document that stands on its own. Talk in the user's language; content in the language `AGENTS.md` sets.

**Needs:** The current conversation, a writable handover destination and Memory, and access to the authoritative `Context.md` or `Handover.md` template source when governed.

## Find your way

- Path: use project routing and sources of truth, then `## Brain map` role Cockpit. Only if neither governs it, use `00_COCKPIT/`. File: `<Cockpit>/Context/YYYY-MM-DD_Short_Title.md`, or the brain's naming convention. Create `Context/` if needed.
- For `Context.md` or `Handover.md`, first use the specific project sources-of-truth row, then the explicit Templates role, and only if neither governs either template look in `_System/Templates/`. Stop the affected write if a required template is missing or its authoritative source is unreadable or conflicting. Use the format below only when no template is required and none exists.
- Use source-of-truth rows for fact ownership. Ask about conflicting or ambiguous ownership; report an unreadable mapped or authoritative source and stop the affected write rather than substituting a stale local copy. For Memory, use the project source or routing, then its Brain map role; default to `_System/MEMORY.md` only if neither governs it.
- Before writing outside local work, show the exact destination, content and audience, obtain explicit approval, and verify the write.
- If the work belongs to a project or client folder that has its own `AGENTS.md`, ask whether the document should live there instead.

## 1. Compact the conversation

Keep what lasts, drop the chatter:

- Goal: what we are trying to achieve, and for whom.
- What was built or decided, and why.
- Exact references: files as `[[wikilinks]]`, URLs, tools, commands.
- Where secrets live ("API key in the password manager, item X"). **Never the values.**
- Open questions, next steps, traps met on the way.
- Preferences and conventions that matter for this topic.

Then check: what would someone starting from zero miss? Fill that gap.

## 2. Write it

Choose an unused path before writing; never overwrite an existing handover.

```markdown
---
type: reference
created: YYYY-MM-DD
source: session YYYY-MM-DD
related: []
---

# <short, explicit title>

**TL;DR**: <2-3 lines>

## Goal
## Where things stand
## Decisions and why
## References
## Next steps
- [ ] ...
## Traps
```

Omit an empty section. No "as said above": every line reads on its own.

## 3. Close

- Check the handover exists at the intended path, contains the goal, current state, references and actionable next steps that are known, and contains no secret values. Avoid overwriting an existing note.
- Add a line to `## Where things stand` in Memory pointing to the new note without removing existing content. If Memory is external, approve its exact content, destination and audience separately before writing, then verify it. Report any failed or blocked link.
- Reply with the path and one sentence the user can paste into a new conversation: "Read `<path>` and continue from there."

## Rules

- Never copy a password, token or key into the note.
- Facts from this conversation only. Mark anything uncertain as such.
