---
name: capture
description: Capture a raw thought, task or link in the brain's inbox without filing it; use for "capture" or "note ça".
---

# Capture

The user throws a raw thought, often dictated. Drop it cleanly into the inbox without filing it.

**Needs:** The user's text, Inbox write access, and access to the authoritative `Capture.md` template source when governed.

## Find your way

- Inbox path: use project routing and sources of truth, then the `## Brain map` role Inbox. Only if neither governs it, use `00_IMPORT/` (create it and say so). Before writing outside local work, show the exact destination, content and audience, obtain explicit approval, and verify the result.
- For `Capture.md`, first use its specific project sources-of-truth row, then the explicit Templates role, and only if neither governs it look in `_System/Templates/`. Stop the affected write if a required template is missing or its authoritative source is unreadable or conflicting. Use the format below only when no template is required and none exists.
- Apply project instructions and source-of-truth rows by fact; use the Brain map for roles. Resolve conflicting or ambiguous routing with the user. An unavailable mapped Inbox blocks the write, not a local fallback.
- File name and content language: what `AGENTS.md` says wins. Default name `YYYY-MM-DD_Short_Title.md`, no accents, no spaces.

## Steps

1. The text is what the user wrote after the command. If empty, ask "What do you want to capture?" and wait.
2. Clean it lightly: fix dictation errors, keep the user's words, add nothing. Keep the original wording of quotes.
3. Read only what the text makes obvious, never guess:
   - `kind`: idea, task, note, contact, link, meeting, decision (a decision captured here is still to confirm).
   - `source`: dictation, chat, email, meeting, url, photo. A URL goes in `source` as is.
   - `people`: names mentioned. Check the People folder by file name only: link `[[Firstname_Lastname]]` when a note exists, plain name otherwise.
   - `related`: a project, client or concept named in the text, linked if a note with that exact name exists.
   - `due`: only if a date or deadline is stated (`YYYY-MM-DD`).

   People and related-note lookups are optional: if their mapped sources are unavailable, keep the names as plain text and report the unavailable links.
4. Write `<Inbox>/YYYY-MM-DD_Short_Title.md` using the template if present:

```markdown
---
type: capture
created: YYYY-MM-DD
kind: idea
source: dictation
people: ["[[Firstname_Lastname]]"]
related: []
due:
status: to-file
---

# <short, clear title>

<cleaned content>

- [ ] <only if it is a task>
```

Leave out a field with nothing in it, except `type`, `created` and `status`.

5. Check every topic has its own note containing the original meaning and known metadata, without overwriting an existing note. Confirm the saved paths and titles in the user's language; report anything not saved.

## Rules

- Capture writes to the inbox only. Filing is the job of `inbox`.
- A long dump with several topics: one capture per topic, same timestamp, then one line listing them.
