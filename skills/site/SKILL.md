---
name: site
description: Builds a landing page or a small website in the user's own look, from what the second brain knows, then publishes it on the user's Cloudflare account after a yes. Asks five quick questions at most (none in fast mode), proposes visual directions when there is no brand yet, writes the user's DESIGN.md once, builds a static page around one signature moment that acts out the promise, checks it on desktop and phone with a script, and shows screenshots. Use when the user says "site", "landing", "landing page", "page de vente", "fais-moi un site", "fais-moi une landing", "make me a landing page", "one-page site", "page pour mon offre / mon événement / ma liste d'attente".
---

# Site

A landing page or a small site that looks like the user, not like an AI template. Talk in the user's language; the page is in the language of its audience.

## What ships with this skill

| File | Role |
|---|---|
| `references/brief.md` | The quick probe: five questions at most, fast mode, the facts rule. |
| `references/directions.md` | The visual bar every page clears, the banned defaults, page types by goal, seven directions, and per direction: section grammar, fonts, dark grounds. Read it fully before any design choice. |
| `references/signatures.md` | The signature moment: it acts out the promise. Recipes (dot screen with progress, living grid, slider, scroll story) and their pitfalls. |
| `references/images.md` | Where images come from and how they are treated so they look like one page. |
| `scripts/check.mjs` | Opens the page in a headless browser: first screens and every section on desktop and phone, the full page with JavaScript off and with reduced motion; reports script errors, overflow (with the likely culprit), broken or heavy images, low-contrast text, page weight, missing head tags, and the `[to fill]` and `#todo` links left to confirm; writes an Open Graph candidate. `shoot` mode screenshots one file or element at a given width after running your JavaScript (`--nojs`, `--reduce` for the other modes). Needs Node 22+ and Chrome (or Edge, Brave, Chromium). |
| `scripts/find_images.py` | Searches openly licensed images without an account (Openverse, Wikimedia Commons), writes a contact sheet, downloads the chosen ones as real JPEGs with retries, and fills `credits.md`. |
| `scripts/halftone.py` | Turns a picture into a dot screen as inline SVG (`--try` compares several gammas side by side; `--fill` fills an exact share from the top with a ragged edge). Pillow or macOS `sips`. |

## Find your way

Read the root `AGENTS.md` first; it wins over this skill on everything it states.

- Brand: `## Brain map`, role Brand (default `_System/Brand/`). Several brands: `AGENTS.md` says which one serves which site; otherwise ask.
- Content: the project note, offers, decisions, person notes, the assets folder. Facts come from there.
- Where the site lives: always a folder of its own, `site/`, inside the place where `AGENTS.md` routes the project's deliverables (often the project folder), or next to the project note. Inside it: `index.html`, `assets/`, `credits.md`, and `_src/` for anything used to make the page (brief, generators, source images), never published.
- No brain at all (a test, a demo): ask where to put it, or use `site-tests/<name>/` in the current folder, and write the brief you assume in `_src/brief.md`.

## Phase 1: brief

Follow `references/brief.md`. Read the brain before asking; ask only what it does not answer, each question with a proposed answer. Fast mode when the user says so, in any words ("go", "vas-y", "je te laisse faire").

## Phase 2: the look

- **The brand has a `DESIGN.md`:** use it. Skip to phase 3.
- **The brand has a kit but no `DESIGN.md`** (brand book, `Brand_Kit.md`, logos, an existing site): extract colours, fonts, logo, rules, then pick the direction that suits the page type. The brand wins on everything it states: colours, fonts, how the accent is used, gradients, case, photos. Drop the direction's moves that need what the brand forbids or lacks (a glow, small caps, a third font); never add a font the brand does not define. The logo's own colours do not count as the page's accent.
- **Sites the user likes** (links or screenshots): open each, write down the moves (type pairing, ground and accent, image treatment, structure, signature moment), never the layout or the text.
- **A work or an image the user gives as the starting point** (a painting, a photo, an illustration): it leads the page. Follow `images.md` §4 (the work as hero): the page takes its palette and its mood from it; it is shown whole and large; it is never treated, cropped or animated unless the user or the brain allows it. Put "may we crop or animate it?" on the list to confirm.
- **Nothing at all:**
  - Normal mode: pick three directions from `references/directions.md` that contrast and suit the page type. Build the hero only for each, screenshot them side by side, let the user pick.
  - Fast mode: pick the one direction that fits the page type and the audience best, name it in the assumptions with two alternatives, build the page, and offer the alternatives at the end.
- Whenever you chose the direction yourself (fast mode, with or without a brand kit), name two alternatives and offer them at the end.

Then write `DESIGN.md` in the brand folder of the Brain map (one subfolder per brand when there are several), in the language of the brain's notes. It is the user's file, reused by every later page. Add tokens the page needs (a second line colour, a ghost colour) as rows. If `AGENTS.md` describes the brand folder ("empty", "no brand yet"), update that line in the same words, or, in fast mode, put it on the list to confirm. Until the user has seen and approved the page, the file starts with a front matter `status: proposal` (keep this English keyword whatever the language, so any later session can find it); set it to `status: approved` when they approve.

```markdown
---
status: proposal
---

# Design · <brand>

## Tokens
| Token | Value |
|---|---|
| --ground | |
| --ink | |
| --ink-soft | |
| --accent | |
| --line | |
| --font-display | |
| --font-body | |
| --font-label | |

## Direction
<direction letter and name, and what was adapted>

## Section grammar
<how section heads, labels and recurring blocks look>

## Image treatment
<one treatment for all images>

## Signature moment
<the one interaction and the promise it acts out, or "none">

## Do / don't
- <one rule per line, from the brand book, the sites they like, and their answers>
```

If the Impeccable plugin is installed, it can read this file and critique the page; suggest it, never require it.

## Phase 3: concept, signature and plan

1. Write the concept image in one sentence (`directions.md` §1, rule 1). It comes from the name, the promise or the audience's world.
2. Write the signature sentence: "The visitor <does what>, which shows <the promise>" (`signatures.md`). If it could sit on another company's page, find another. A signature is expected; write "none" only when the user asks for a static page or the brain forbids interaction.
3. Pick the page type from the goal (`directions.md` §3) and the section grammar from the direction (`directions.md` §6).
   - The user asks for a **very visual** page ("très visuel", "visual", "l'image d'abord"): the image leads every screen. The main visual takes at least two thirds of the first screen; every section has a visual at least as large as its text; one short sentence per section at most; facts go into captions and labels rather than paragraphs.
4. Write the plan, one line per section: `section → idea → visual`. Show it and wait for a yes, except in fast mode, where the reply opens with the assumptions, then the plan.
5. **Build the core visual alone first** (the treated hero image, the signature's canvas or SVG) in a bare file in `_src/`, and shoot it: `node <skill>/scripts/check.mjs shoot _src/core.html --width 1440`, then `--width 390` (the height follows the screen), then with `--js "<code>"` to put it in its other states (a slider at its minimum and maximum, a step rewound). The picture must read and the accent must land where the meaning is. Expect two to four rounds; fix it here, not inside the page. If a later fix changes the core visual, come back to this step.

## Phase 4: build

- Static HTML, CSS and a little vanilla JavaScript in one folder. Nothing to install or build to open or publish the page.
- Structure: `<header>`, then `<main>` whose direct children are the `<section>`s, then `<footer>`. The check screenshots section by section from this structure. Generating assets beforehand with a script (a dot screen, a pixel wordmark) is fine: keep the generator in `_src/`.
- A library from a CDN only when the direction needs it (GSAP for a scroll story), with a pinned version.
- Tokens from `DESIGN.md` as CSS custom properties on `:root`. Fonts from Google Fonts or the brand's files; check a Google font exists before using it, and load the axes and weights the brand asks for (for example `Fraunces:opsz,wght@72,400`).
- Content shows without JavaScript. Motion is added on top and turns off under `prefers-reduced-motion`.
- Images: `references/images.md`, with `scripts/find_images.py` for open libraries and `scripts/halftone.py` for dot screens. Every image gets the direction's treatment (except a work shown as hero, `images.md` §4), alt text, and a line in `credits.md` (needed only when the page uses images you did not draw).
- Copy: the user's words and voice first, short sentences, headlines that state something. No hype words. A missing fact stays `[to fill]` (or `[à compléter]` in French). No proof yet: show the product working, never invent logos or testimonials. To show the product working you may use example data (a chart, a sample run), labelled as an example on the page, with no currency amounts and no client names.
- No photo of the person yet (offer or service pages): put the concept image in the hero, keep a marked empty frame `[to fill: portrait]` where the face goes, and never use a stock or generated face.
- Layout traps that cost a round in tests: give grid and flex children `min-width: 0` (one long line of code or a URL otherwise widens the whole phone layout); never `white-space: nowrap` on text that can be long; numbers formatted in the page's language; French typography (non-breaking space before `: ; ? ! % €`).
- Head: `lang`, title, description, Open Graph title, description and image, favicon, `noindex` until the user says the page is public. For the Open Graph image, point `og:image` to `assets/og.jpg` and run the check with `--write-og`: it saves the first screen there (1200 × 630). Run it with `--write-og` again on the last run so the image matches the final page. If the first screen would crop a work that must stay whole, make `_src/og.html` (the whole work centred on the page's ground, 1200 × 630) and shoot it instead: `check.mjs shoot _src/og.html --width 1200 --height 630 --out assets/og.png`. It becomes an absolute URL when the domain is known (phase 7).
- Links whose target is unknown: `href="#todo-<name>"` with `data-todo="<what is missing>"` (`brief.md`, Facts).

## Phase 5: check before showing

1. Run `node <skill>/scripts/check.mjs <site>/index.html <site>/_check --write-og`. It waits 2 seconds after load: intro animations must be finished by then. Fix what it lists and run it again until it reports no problem.
2. Exercise the signature in its default, minimum and maximum states with `check.mjs shoot <site>/index.html --selector <its section> --js "<code>"`, on desktop and phone.
3. Open every screenshot (first screens on desktop and phone, every section, the full page with JavaScript off and with reduced motion) and judge it against `directions.md` §1, §2 and §6 and the signature sentence: does the first screen say the promise, does the signature act it out, does the page use the direction's grammar rather than a generic skeleton, is anything crossing text, does any line break badly?
4. Fix what you saw in one batch and run the check again with `--write-og`. Fixes can reveal new issues (a new line break, a moved label): repeat the review, but stop after three review rounds and list what is left for the user.

No Node or no Chrome-family browser: open the page in any browser at full width and at phone width (developer tools), say plainly that the automatic check did not run, and tell the user what to look at.

## Phase 6: show

Screenshots (desktop and phone), the folder path, the concept and signature sentences, the plan, and the list of assumptions and `[to fill]` to confirm (the check prints it). In fast mode, offer the two alternative directions. Offer to adjust before publishing.

## Phase 7: publish (only after an explicit yes)

On the user's own Cloudflare account, as static assets on Workers:

1. Once per machine: Node.js installed, then `npx wrangler login` (the user signs in in their browser).
2. In the site folder, a `wrangler.jsonc` with `"name"`, `"compatibility_date"` and `"assets": { "directory": "." }`, and an `.assetsignore` listing `_src`, `_check`, `wrangler.jsonc` and any working file.
3. `npx wrangler deploy` gives a `workers.dev` link. Share it as the preview.
4. Their own domain only after a second yes: the domain's DNS must be on Cloudflare. If the domain already carries email, check the mail records survive the move before switching anything.
5. Offer Cloudflare Web Analytics (free, no cookies, no consent banner).

## Rules

- Never copy a reference site's layout, text, images or code.
- Never invent a price, number, client name, quote, logo or date.
- Never publish, connect a domain or change DNS without an explicit yes for that step.
- `DESIGN.md` and the site belong to the user: never mix two brands on one page.
