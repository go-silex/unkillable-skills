---
name: person
description: Create or update a person's relationship note and offer CRM changes when needed; use for "fiche contact" or "update this person".
---

# Person

One note per person, answering "who is this" and "what should I know before talking to them". Talk in the user's language; content in the language `AGENTS.md` sets.

**Needs:** The person's identity and sourced information, access to People and any mapped Templates source, and access to the authoritative contact source when its facts are needed.

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states.

- People path from its `## Brain map` (role People). If the map has none: `People/`.
- Template: if the mapped Templates source holds `Person.md`, follow it exactly (sections, frontmatter, which sections are replaced and which are only added to). If the role is absent, use `_System/Templates/`; a missing default folder or template permits the format below. If the mapped source is unreadable, report it and stop rather than create a substitute. Read applicable People instructions.
- Sources of truth: find who owns contact details, company and deal stage by fact; use the Brain map for roles. If ownership or identity is ambiguous, ask before writing. If a mapped or authoritative source needed for the change is unreadable, report it and block the affected step rather than using a stale local copy. If a CRM owns facts, the note keeps the rest and a link (`crm:` field) to the record. For any write outside local work, show the exact destination, content and audience, obtain explicit approval, and verify the result.

## Steps

1. Identify the person. Search the People source and accessible brain for an existing note: name variants, first name only, email, aliases. If a possible match cannot be resolved, ask before creating or updating; never create a second note for the same person.
2. Gather the new information: from the user's message, this conversation, or the note they point to. Only facts that were said or written, each with a short source tag if the brain uses them (`(meeting 2026-11-20)`).
3. Create or update the note (template first; otherwise the format below). On update: replace what the template says to replace, add a dated line to the history, set `updated:` to today. Correct outdated facts rather than piling contradictions.
4. If a source note exists and is writable, link it to the person with `[[Firstname_Lastname]]`; otherwise report the missing link.
5. **CRM**: if a CRM owns contact facts and something it owns changed, show the exact record, changes and audience and ask for approval. On a yes, update through the connector, verify the result, then put its link in `crm:`. No connector: give the user the list to update by hand.
6. Check the note contains the sourced changes, retains unrelated history and has no invented fields. Confirm its path, what changed, and the CRM status, including any blocked step.

Default format, when the brain has no template:

```markdown
---
type: person
created: YYYY-MM-DD
updated: YYYY-MM-DD
company:
role:
emails: []
crm:
---

# Firstname Lastname

## Who they are
## Relationship
<how we know them, where things stand, last contact with a [[link]]>
## How to talk to them
<what they care about, how they decide, what they turned down, tone that works>
## History
- YYYY-MM-DD: <fact> ([[source]])
```

## Rules

- No speculation about personality, health, private life, or anything not shared in a work context.
- Deal or project status lives in its own note or in the CRM. The person note gets one line and a link.
- Never write in the CRM without a yes.
- File name per the brain's convention (default `Firstname_Lastname.md`, no accents, no spaces).
