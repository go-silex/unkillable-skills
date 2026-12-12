---
name: brain-check
description: Audit or set up a second brain's instructions, map, sources and access. Use for a brain readiness check, not a session briefing.
---

# Brain check

Check that the brain is ready for the Unkillable skills, report what is wrong, fix it after a yes. Talk in the user's language.

**Needs:** Access to the brain root and host instructions; approved connectors for mapped external sources and tool checks.

## 1. Read, change nothing yet

- List the root two levels deep. Read the root `AGENTS.md`, and each top-level folder's `AGENTS.md` or `README.md`. Respect instructions supplied by the host; do not scan parent folders.
- Inspect root `CLAUDE.md` and `CLAUDE.local.md` if present; preserve their contents.

## 2. Run the checks

| # | Check | Pass when |
|---|---|---|
| 1 | Instructions | A root `AGENTS.md` exists. |
| 2 | Host instructions | Existing root `CLAUDE.md` and `CLAUDE.local.md` do not conflict with the brain instructions; a Claude Code bridge references `@AGENTS.md` when needed. |
| 3 | Brain map | `AGENTS.md` has a `## Brain map` table with the roles Inbox, Cockpit, Journal, Memory, Context, Decisions, People, Templates. Voice and Brand are optional. |
| 4 | Locations | Each mapped local path exists and each mapped external source is readable through its approved connector; report unavailable access separately. |
| 5 | Sources of truth | `AGENTS.md` has a table with a "Source of truth" column. |
| 6 | Connectors | Each relevant external tool connected in this session has its confirmed fact ownership in the table. List available tools; a connector alone does not establish ownership. |
| 7 | Routing | `AGENTS.md` says where each kind of note goes (a routing table or a section per folder). |
| 8 | Templates | For each relevant note type, check its specific named template row in the sources table first, then the mapped Templates role only if no specific row exists, then `_System/Templates/` only if neither is set. Report conflicting mappings, unavailable authoritative sources and missing required templates; do not create substitutes. |
| 9 | Folder instructions | Each top-level folder is described somewhere: its own `AGENTS.md` or `README.md`, or the routing of the root `AGENTS.md`. Only a folder described nowhere fails. |
| 10 | Inbox | Fewer than 15 items. No note outside the inbox still has `type: capture`. |
| 11 | Old commands | Compare the intent of commands in `.claude/commands/`, `.opencode/command/` or `.agents/workflows/` with installed skills. Flag actual overlaps, not names alone (a legacy `briefing` may overlap `welcome`, `triage` may overlap `inbox`). |

## 3. Report

```
Brain check: <n>/11 OK

To fix
- <check>: <what is wrong> → <proposed fix>

OK
- <checks that pass, one line>
```

Then ask: "Shall I apply these fixes?" Wait for a yes. The user can pick some.

## 4. Fixes

Apply only what was approved. Never delete, rename or overwrite a user's note. For any external write, show the exact content, destination and audience, obtain explicit approval, then verify the result. A connector supplies access, not approval.

- **No `AGENTS.md`**: create it with three sections: who the brain is for (left to fill), `## Brain map`, `## Sources of truth`. If folders already exist, map them as they are. If the user starts from nothing, propose the default tree below, and create it only on a yes.
- **Host instruction conflict**: show the conflicting lines and ask the user how to resolve them. Keep existing files and `@AGENTS.md` bridges intact; propose a non-destructive bridge if Claude Code needs one.
- **Role missing from the map**: find an existing local or approved external source for the role and propose its row. If none exists, propose the default local path and create it on a yes.
- **Location unavailable**: distinguish a missing local path from an unreadable external source. Ask for the correct location or access; never substitute a default for an unavailable mapped role. Resolve ambiguous or conflicting mappings with the user.
- **No sources table**: propose rows from the user's confirmed ownership and mapped sources, then ask what each relevant tool owns (`connect` skill). Do not assume a connected tool owns a fact.
- **Connected tool not in the table**: run the `connect` steps for it.
- **Template problem**: report the specific named source or mapped role, the missing required template, conflict or access failure, and ask the user or owner to resolve it. Template-dependent work stays blocked; never create a substitute. When neither source nor role is set, `_System/Templates/` is the local default; a missing default template permits a skill's own format only if the template is not required.
- **Folder without instructions**: write a 3-line `README.md` saying what goes there, drawn from the routing; ask if unclear.
- **Old commands**: show possible duplicates and ask before any change; preserve user instructions and host-specific commands.

Default tree, only when the user starts from nothing:

```
00_IMPORT/          Inbox
00_COCKPIT/         Cockpit, Journal.md, Decisions/
_System/            Context.md, MEMORY.md, Templates/
People/
```

## 5. Close

One line per fix applied, then the next skill to try: `welcome` to start a session, `interview` to fill the brain, `capture` to drop an idea.

## Rules

- Never invent business context. The Context file stays empty until the user fills it, or asks you to draft it from their notes.
- Never overwrite or archive existing host instruction files. Apply a bridge or conflict resolution only after approval.
