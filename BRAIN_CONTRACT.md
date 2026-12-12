# Brain contract

What the Unkillable skills expect from a second brain. Any brain that follows this contract works with the plugin, whatever its folder names. A brain builder records the Brain map and sources of truth in the root `AGENTS.md`.

## 1. Instructions

- The root `AGENTS.md` holds the shared brain instructions. A folder that needs its own rules gets its own `AGENTS.md`.
- Hosts load instructions differently. For Claude Code, retain or set up a `CLAUDE.md` bridge containing `@AGENTS.md` when needed; do not assume it loads `AGENTS.md` on its own. Preserve existing `CLAUDE.md` and `CLAUDE.local.md` content and resolve conflicts with the user, without overwriting or archiving either.
- Respect instructions already supplied by the host. Do not scan parent folders for instruction files.

## 2. `## Brain map`

The map locates resources by **role**. The sources table below says **who owns a fact**. Resolve both before applying a default:

1. Look up the fact or template in the sources table and use the role to locate it. A named template takes precedence over a generic folder. If two sources claim the same authority, ask the owner to resolve the conflict.
2. Read the current source with the user's permissions. Use an approved connector for external locations. If a required source is missing or inaccessible, identify it and stop the affected step. Flag unavailable optional context and omit what depends on it.
3. Use a documented local default only if neither a mapping nor a source governs the role. Never turn a failed read into a new local master. A different team changes these references, not the skill.

| Role | What it holds | Default if absent |
|---|---|---|
| Inbox | Raw captures waiting to be filed | `00_IMPORT/` |
| Cockpit | Steering notes, reviews, interview progress | `00_COCKPIT/` |
| Journal | One entry per work session, newest first | `00_COCKPIT/Journal.md` |
| Memory | Where things stand, next steps, recent decisions | `_System/MEMORY.md` |
| Context | Who the user is, the business, priorities | `_System/Context.md` |
| Decisions | One note per decision subject (current decision + dated history), plus `Decisions_Log.md` | `00_COCKPIT/Decisions/` |
| People | One note per person | `People/` |
| Templates | Note templates (`Person.md`, `Decision.md`, `Meeting.md`...) | `_System/Templates/` |
| Voice | How the user writes (optional) | `_System/Voice.md` |
| Brand | Brand kit, logos, deck template (optional) | `_System/Brand/` |

Extra roles are allowed. A skill ignores a role it does not use. Personal notes and rituals may remain local; team-owned templates, brand assets and business facts belong in the team's approved source, not in the plugin or a second local master.

For example, a team can map Templates to `Company Drive / Shared / Templates` and add a sources row `Meeting template | Company Drive / Shared / Templates / Meeting.md`. Read that reference through the approved connector; do not create `_System/Templates/Meeting.md` as a replacement if it is unavailable.

## 3. Sources of truth

A table that says which place owns each fact. Any heading works if it contains "truth" or "Sources" (for example `## Where the truth is`). Expected columns: `Fact | Source of truth`, optionally `Owner` and `Does not count`.

- A row whose source is a folder of the brain: the brain owns the fact.
- A row whose source is a tool (CRM, mail, calendar, task tool, drive): the tool owns the fact. The brain keeps a link and reads the source rather than maintaining a second master. A connector supplies access, not approval.
- Before an external write or publication, show the exact destination, content and audience, obtain explicit approval, then verify the result. Recheck version and access before updating an existing artifact. A mismatch stops the update. A skill may forbid the action entirely.
- A new tool gets connected: the `connect` skill proposes its rows. `brain-check` flags relevant connected tools missing from the table.

## 4. Conventions the skills respect

When `AGENTS.md` (or a folder's `AGENTS.md`) states a rule, it beats the skill's default:

- language of the content (the skills always talk to the user in the user's language);
- file names and date formats (default: `YYYY-MM-DD_Short_Title.md`, no accents, no spaces);
- ritual days (weekly review day, interview window);
- routing (where each kind of note goes);
- confidentiality rules.

## 5. Frontmatter the skills write

Every note a skill creates has `type` and `created: YYYY-MM-DD`. Other fields only when known, never guessed.

| `type` | Fields |
|---|---|
| `capture` | `kind`, `source`, `people`, `related`, `due`, `status: to-file` |
| `decision` | `status` (active, replaced), `area`, `updated` |
| `person` | `updated`, `company`, `role`, `emails`, `crm` (link to the CRM record if a CRM owns contacts) |
| `meeting`, `project`, `process`, `source`, `reference` | `source`, `people`, `related` |

An authoritative template replaces this table for its type. Apply the resolution rules above. If no template is required and none exists in the resolved location, use the skill's format. A missing required template or an unreadable mapped source blocks template-dependent work.
