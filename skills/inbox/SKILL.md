---
name: inbox
description: Triage and file captured brain inbox notes using the user's routing; use for "process my inbox" or "vide l'inbox".
---

# Inbox: empty the inbox

File captured items without losing their content. Talk in the user's language; content in the language `AGENTS.md` sets.

**Needs:** Read access to the Inbox, routing and relevant sources of truth, plus write access to approved destinations and any mapped Templates source.

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states.

- Inbox path: its `## Brain map`, role Inbox (default `00_IMPORT/` only if the map has none).
- Destinations: its routing (a table "If it is… / It goes to…" or a section per folder), then the `AGENTS.md` or `README.md` of the destination folder. Never guess a destination.
- Sources of truth: if a tool owns a fact, propose it there, not as a second master. Show the exact destination, content and audience, obtain explicit approval, and verify the write before archiving the capture. A connector is not approval.
- Templates: follow the mapped Templates source for the note type. If the role is absent, use `_System/Templates/`; a missing default folder or template permits the format below. If a mapped source is unreadable, report it and leave template-dependent items in the inbox.
- Use Brain map locations by role and source-of-truth rows by fact. If a mapped source is unavailable or ownership or routing conflicts, leave affected items untouched and ask for access or clarification; do not substitute a local copy or another owner.
- Confidentiality rules of `AGENTS.md` apply to where things go.

## 1. Read and plan

1. List the inbox (ignore hidden files and the inbox's own `README` or `AGENTS.md`).
2. Read each item fully, with its frontmatter (`kind`, `people`, `related`, `due` help routing).
3. For each one, decide: destination, title, final `type`, links, and whether it merges into an existing note (search for real: same topic, same person, same name variants).

## 2. Show the plan, wait for a yes

```
<n> items in the inbox

1. <title> → <destination> (<type>) · links: <...>
2. <title> → merge into [[Existing note]]
3. <title> → task in <project or cockpit>
4. <title> → stays in the inbox: <why>, could go to <suggestion>
...
Shall I file them? (yes / numbers to change / no)
```

Act only after the yes. The user may correct some lines: apply the corrections, then file. Skip the plan confirmation only if the user said so in the request ("trie sans me demander", "go ahead"). Approval of an external write still requires its exact content, destination and audience.

## 3. File

For each approved line:

- **Title** improved if vague. File name per the brain's convention (default `YYYY-MM-DD_Short_Title.md` for dated notes, `Title_Case.md` otherwise; no accents, no spaces).
- **Frontmatter**: `type` becomes what the note is now (table below); keep `created`; drop `status: to-file` and `kind`; keep `source`, `people`, `related`, `due`. Never fill a field you do not know.
- **Links**: `[[links]]` to existing notes (people, projects, clients), checked for real.
- **Merge**: add the content to the existing note under a dated line, then move the capture to the archive folder (or ask if there is none). Never delete.
- **Task**: `- [ ]` in the project note or the cockpit, or in the task tool if it owns tasks; then archive the capture.
- **Person mentioned with new information**: update their existing note only with sourced facts and according to its template and fact ownership.
- **Decision**: ask for confirmation before recording the choice and its dated history; unconfirmed choices stay in the inbox.
- **Unclassifiable or too thin**: leaves the inbox untouched (keeps `type: capture`).

| The note is | `type` |
|---|---|
| A meeting or call summary | `meeting` |
| An idea or a piece of work to carry | `project` |
| A choice that was made | `decision` |
| A reusable way of doing things | `process` |
| An article, PDF or reading (`source:` holds the URL or origin) | `source` |
| A lasting reference | `reference` |
| A person | `person` |

The brain's own conventions file or templates win over this table.

## 4. End check and report

- For each item, confirm the destination contains all source content and metadata that still applies before archiving or moving it. If a write or verification fails, retain the original in the inbox and report the partial result. Do not overwrite an existing note on a name collision.
- For each filed note, check its final type and removal of `status: to-file`; preserve `created` and applicable metadata.
- Report: `<n> filed` (title → destination, one line each), `<n> links`, `<n> people updated`, `<n> left in the inbox and why`.

## Rules

- Never delete without an explicit yes.
- Never change the meaning while cleaning.
