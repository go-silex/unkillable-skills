---
name: connect
description: Define which source owns a type of business fact in a brain when a team adopts, changes or drops an app or shared workspace. Not a general audit or connector installation.
---

# Connect a tool

Settle which source owns each business fact and record it in the brain when a team adopts, changes or drops an app or shared workspace. Talk in the user's language. Content in the language `AGENTS.md` sets.

**Needs:** Brain instructions, the user's ownership decisions, and an approved connector for the optional test read.

## 1. Identify the tool

- Read the root `AGENTS.md`, including the Brain map, sources table, routing and confidentiality rules. Resolve ambiguous or conflicting ownership with the user.
- Identify the tool or workspace and confirm the account with the user if there are several.
- If an approved connector is available and the account is confirmed, optionally test one harmless read and say whether it works. Do not read an account while the choice is unresolved. A source can be registered without a connector; explain what the user must update by hand.

## 2. Settle what it owns

Propose, then let the user correct. Typical splits:

| Tool | Owns | The brain keeps |
|---|---|---|
| CRM (Attio, HubSpot, Pipedrive, Folk) | contact details, company records, deal stage, owner | who the person is, how to talk to them, history of the relationship, a link to the record |
| Mail | written exchanges | nothing copied; a decision or a commitment found in a mail goes to its note |
| Calendar | who, when | meeting notes |
| Meeting recorder (Granola, Claap, Fathom) | what was said | the summary that matters, decisions, person updates |
| Task tool (Notion, Linear, Asana, Spark) | tasks, owner, due date, status | no task lists; a link |
| Drive, signed documents | contracts, statutes, board packs | a link in the note's `## Sources` |
| Chat (Slack, WhatsApp) | conversations | nothing copied; what matters goes to its note |

Ask one grouped question: "Does <tool> own <facts>? Does anything else it holds count as the truth?" Wait for the answer.

## 3. Update the brain

Show the exact changes and destinations, apply on a yes. For an external destination, also show the audience and obtain explicit approval of content, destination and audience. Verify all approved brain changes against the intended source and routing rows before reporting. If a mapped destination is unreadable or unwritable, report it and stop that update; do not substitute a local folder.

1. **Sources of truth** table in the root `AGENTS.md` (any heading containing "truth" or "Sources"): one row per fact the tool owns, in the table's existing columns. If the table has an `Owner` column, use its external value (often `externe` or `external`). If the table is missing, create `## Sources of truth` with `Fact | Source of truth | Does not count`.
2. **Overlaps**: if a brain role covers the same thing (People and a CRM), add one line to that folder's `AGENTS.md` or `README.md`: what the tool owns, what the note keeps, and the field that links them (for example `crm:` in the person frontmatter).
3. **Routing**: if the tool changes where something goes (tasks now go to the task tool), update that routing row.
4. **Source ranking**: if `AGENTS.md` ranks sources ("when two sources disagree"), ask where the new tool sits.

## 4. Close

Three lines at most: rows added, what changes in practice ("`person` will now offer to update Attio; `welcome` will read your calendar"), and whether the test read worked.

## Disconnect

The user drops a tool: show the proposed rows marked "(disconnected YYYY-MM-DD)" and their destination, obtain approval, apply and verify the changes, then ask what owns those facts now. Apply the external-write gate above when applicable. Never delete the rows silently.

## Rules

- Never copy records or other data from the tool into the brain while registering it.
- Never write into the tool here. This skill only reads, to test.
