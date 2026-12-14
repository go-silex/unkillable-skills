---
name: onepage
description: Create a branded HTML page to read, scrolling or tabbed, for a roadmap, scoping note, proposal or recap. Use for “une page de synthèse à notre charte”, not for slide decks or landing pages.
---

# Onepage

Build one HTML document to read on a computer or a phone, in the audience's language; talk to the user in theirs. One JSON source renders two views: **one-page** scrolls, for a reading where order matters; **tabs** shows self-contained parts one at a time. A deck goes to the `slides` skill; a landing page with sales copy or a sign-up form is out of scope.

**Needs:** A brief, the current brand source and a confirmed local destination. Python 3.8+ (standard library only) renders the page; a browser is needed for visual approval. Brand web-font files, if any, are the page's only network requests. Publication requires an approved connector and a separate decision.

## 1. Find the current source

Follow the project instructions, including the root `AGENTS.md` when present. Resolve Brand in `## Brain map` and check the sources-of-truth table for the current brand, any approved one-page template and each business fact. Read the authoritative sources afresh. Only if neither a mapping nor a governing source exists, look for an existing personal kit in `_System/Brand/`. If sources conflict or a required source is unreadable, stop and ask for the correct reference or access.

The page takes the brand tokens of the `slides` skill's chassis: seven colors, display and body fonts, radius, plus the brand name, an optional logo and optional web-font files. Copy their current values into this page's JSON: that copy serves this page only, never as a new master. If no brand is mapped, ask for the authoritative source. A solo user who explicitly opts to establish one can follow that skill's `references/solo-setup.md`, which produces the same tokens; do not create a local kit by default.

An approved one-page template, an HTML frame derived from this skill's `assets/template.html` that wraps the page in the team's header, footer, styles and notices, is the branded starting point: render with its current version, read where the team keeps it. If the approved template is another format (a document or a mockup), carry its section order and mandatory notices into the JSON, and tell the user which of its visual elements the page does not reproduce.

Ask together for what is missing: audience, language, promise, expected decision or next step, content. Use facts and figures only from the user or current authoritative sources.

## 2. Plan the reading

Lead with the business thread: stake → priorities and their reasons → details useful to decide → limits and next steps. Distinguish a proposal from a commitment. Create no promise, figure or tracking link without a source.

Choose **one-page** when order matters, **tabs** to consult self-contained parts. Keep the same sections in the same order in either mode. Prefer short navigation labels to truncated section titles.

## 3. Build

1. Confirm the absolute destination folder of this deliverable before writing, even when the project folder is known. Keep real content out of the skill folder.
2. Check `python3 --version` in the agent's environment, or `py -3 --version` on Windows, and use the verified launcher. Without Python 3.8+, stop here and name the prerequisite: the page is only rendered by the script, never installed around or written by hand.
3. In the destination, write the JSON source following [the content contract and its example](examples/README.md). Write text, not HTML. Check HTTPS links before including them. A diagram is a `figure` block: an SVG next to the JSON, drawn with the contract's classes, without style or link. Place the logo file next to the JSON. Check the wording with `de-ai-ify` if available.
4. Run `python3 "<skill>/scripts/build.py" "<page>.json" --mode one-page -o "<absolute path of a new .html>"`, or `--mode tabs`, resolving `<skill>` from the folder of this loaded `SKILL.md`. With an approved HTML template, add `--template "<its current file>"`; if it lives only online, download its current version to a temporary file for this build. Fix errors in the source and rebuild to a new file; leave the output untouched.

## 4. QA and local delivery

- Open the actual HTML at 1440 and 390 px: title, logo, header and start of the content visible above the fold at 1440 px, sections readable, links usable, no horizontal page overflow; a table or a diagram uses the container width at 1440 px and scrolls in its frame at 390 px. Check text contrast against the brand colors, aiming for at least 4.5:1. Check that only the brand's font files and the template's own assets, if any, are requested, and that the page stays readable offline. With a team template, check that its own elements and notices appear and that none of its requests fail.
- One-page: the navigation reaches each section without hiding its title. Tabs: click another section and check that the panel title shows, including after scrolling to the bottom of a long tab, that the `#id` anchor follows the active tab and that focus stays on the tab; then test Left/Right arrows (wrapping) and Tab into the active content. With JavaScript off, all content stays reachable through the anchors.
- Reread scope, facts and names for the intended audience.

If browser QA is unavailable, say so and list what was not checked; never report visual QA as passed. Deliver the local HTML path, the JSON source path, the mode and the checks performed. If a check fails, fix it or state the limit before delivery.

## 5. Optional publication

Local delivery is not publication. Only if the user requests Forge, use its MCP workflow and obtain explicit approval for the exact export files and intended audience, including existing groups and share-link holders. Prepare a separate export: `index.html` for a new slug; for an update, keep the existing entry path. For an update, inspect and confirm the current revision and access baseline before writing; recheck it immediately before publication and use that revision as the write precondition. Stop on conflict or unclear access. Verify the resulting revision, files, URL and audience against the approved result. Do not post, create sharing links or change access implicitly; each external action requires its own approval.
