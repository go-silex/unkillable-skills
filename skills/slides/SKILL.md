---
name: slides
description: Create a branded 16:9 HTML slide deck from a brief, notes or a reference presentation. Use for a new deck or “présentation à notre charte”, not for in-place PowerPoint edits.
---

# Slides

Build an HTML deck in the audience's language; talk to the user in theirs. The supplied chassis provides a 1920 × 1080 stage, navigation and print layout. Preserve `assets/chassis.html`, `assets/sample_deck.html` and their visual design.

## 1. Find the current source

Read the root `AGENTS.md` if present. Resolve the Brand role in `## Brain map` and check the sources-of-truth table for the template owner and current location. If no Brand role is mapped, look for an existing personal kit in `_System/Brand/`. A mapped Drive, SharePoint or business tool takes precedence over a local default. Read the selected sources afresh for each deck. If access fails, name the unreadable source and ask for access. If several brands could apply and the routing is unclear, ask which one.

Distinguish these before building:

- Communications owns the visual rules and editable template, not necessarily the facts or prices. Read each source in place; do not create a second master.
- `assets/chassis.html` is a generic HTML engine, not the user's brand template.
- An approved HTML template is the branded starting point when the authoritative source identifies one. Read its current version and apply its rules.
- A raw reference, including a PDF, PPT or Google Slides presentation, supplies examples or facts only. Do not claim to edit a PPT or Google Slides file: this workflow produces HTML.

If no approved brand or template is mapped, ask for the authoritative source. A solo user who explicitly opts to establish a brand and template can follow `references/solo-setup.md`; do not create a local kit by default or replace an existing master. Ask about missing goal, audience, length or content together; use facts and prices only from the user or current authoritative sources.

## 2. Build

1. Read `references/layouts.md` for the supplied chassis. For an approved HTML template, follow its own layout and brand rules instead. Plan one idea per slide; show the `layout → idea` plan and obtain approval for decks over eight slides.
2. Copy the approved HTML template into the local deliverable folder, or use the supplied chassis with the selected brand rules when no approved HTML template exists. Keep the master untouched. Resolve every relative logo, image, stylesheet and font URL against its original source before moving the copy, then rewrite or copy the needed assets into the deliverable so they resolve from its new location. Do not copy the brand master into another store. Respect access and licensing restrictions on assets.
3. For the supplied chassis, fill the brand tokens, `{{LANG}}`, `{{FOOTER}}`, `{{LOGO}}` and `{{DECK_TITLE}}`. Set `{{FONTS_URL}}` or remove the optional stylesheet link. Replace `<!-- SLIDES -->` with the selected blocks, including the logo on cover and closing slides. Use short titles, at most three lines and one accent per slide. Check the wording with `de-ai-ify` if available. Mark unknown facts visibly in the draft; resolve them before distribution.

## 3. QA and local delivery

Run `python3 <skill>/scripts/embed.py --check <deck>` for decks using the supplied chassis. Fix errors and assess every warning; exit 0 can still include warnings and is not visual approval. The check covers only its documented rules and local `<img src>` and CSS `url()` references, not all browser dependencies. For other templates, apply equivalent checks appropriate to their structure. If Python is unavailable, perform those checks manually and report that the automated check was not run.

Open the actual deliverable in a browser and inspect every slide: overflow, overlap, contrast, logos, first slide and navigation/counter. Check all assets and fonts in the delivery environment. If browser QA is unavailable, say so and identify the unverified slides; never report visual QA as passed.

Deliver locally with the deck path and slide plan. For a single-file copy, `python3 <skill>/scripts/embed.py <deck>` writes `-standalone.html`, embedding local `<img src>` and CSS `url()` references only. It leaves remote URLs and other reference types, such as linked stylesheets, untouched; inspect remaining dependencies and include them with the delivery or make them portable. Recheck the actual output, including offline fonts and images, before calling it standalone. For PDF, use browser print to PDF in landscape without margins and inspect the resulting pages.

## 4. Optional publication

Local delivery is not publication. Only if the user requests Forge, use its MCP workflow and obtain explicit approval for the exact export files and intended audience, including existing groups and share-link holders. For an update, inspect and confirm the current revision and access baseline before writing; recheck it immediately before publication and use that revision as the write precondition. Stop on conflict or unclear access. Verify the resulting revision, files, URL and audience against the approved result. Do not post, create sharing links or change access implicitly; each external action requires its own approval.
