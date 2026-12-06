# Images

Where images come from, in this order, and how they are made to look like one page.

## 1. Sources, in order

Tools: `scripts/find_images.py search "<words>"` (add `--source wikimedia` for museum scans), then `get <id> --to <site>/assets --credits <site>/credits.md` (contact sheet, real JPEG, retries, credits filled; use `--to <site>/_src/sources` for images that only feed a treatment). `scripts/halftone.py` for dot screens. Museums title works in their own language: search in it too (Dutch for the Rijksmuseum).

1. **The user's own.** The brain's assets folder, photos of them, their team, product, places, screenshots of their product. Real beats stock every time.
2. **Made in code.** SVG diagrams, line drawings, orbits, pixel grids, patterns, charts. They fit any direction and carry no licence question.
3. **Open libraries, no account needed.**
   - **Openverse** (openly licensed images, including public-domain engravings and scans): `https://api.openverse.org/v1/images/?q=<words>&license_type=commercial,modification&page_size=20`. Anonymous use allowed: 100 requests a minute, 1,000 a day (checked on 2026-12-06). Prefer `license` `cc0` or `pdm` (public domain). Excellent for direction A (engraved heritage).
   - **Wikimedia Commons**: `https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch=<words>&format=json`, with a User-Agent header. Historic engravings, maps, scans. Check each file's licence on its page.
4. **Unsplash, only with the user's key.** Its API refuses requests without an access key (answers 401, checked on 2026-12-06). Getting a key means a free Unsplash developer account. If `UNSPLASH_ACCESS_KEY` is set in the environment: search through the API, hotlink the `images.unsplash.com` URL (do not copy the file), credit the photographer and Unsplash, and call the photo's `download_location` when it is used. Never scrape unsplash.com.
5. **AI generation** only if the user has a tool for it and says yes.

## 2. One treatment for all

Every image goes through the treatment the direction names, so mixed sources look made by one hand:

- Black and white with high contrast: CSS `filter: grayscale(1) contrast(1.2)`.
- Duotone in the brand colours: SVG `feColorMatrix`, then the accent on top with `mix-blend-mode`.
- Grain: SVG `feTurbulence` overlay at low opacity.
- Halftone or stipple: `scripts/halftone.py` (inline SVG, one class per dot so CSS can colour it).
- Line art or engraving: use a real engraving, or draw the object in SVG.

## 3. Rules

- Check the real format of every downloaded file (`file <name>`): open libraries often serve WebP under a `.jpg` name. Convert before use (on a Mac: `sips -s format jpeg -s formatOptions 75 --resampleWidth 1200 in --out out.jpg`).
- A treatment that carries meaning (a dot screen where some dots are coloured, a map filled in) must keep the image readable: render it alone and look at it before building the page. Colouring scattered dots destroys a halftone; filling a region keeps it.
- Download open-library images into the site folder (except Unsplash, which must be hotlinked) and keep a `credits.md` beside the page: file, author, source page, licence.
- Show credits on the page when the licence asks for it (footer line or a credits page).
- A stand-in (a public-domain impression of the same print, a photo of a similar place) is said as such in the caption or the credits line.
- Images drawn in code need no credits line; fonts do not either (Google Fonts are open licences).
- The user's own work in `credits.md`: title or description, author (or `[to fill]`), "shown with the author's consent: [to confirm]" until the brain says so.

## 4. The work as hero (a painting, a photo or an illustration the user gives)

- **Whole and large.** Show the whole work, at its own ratio, as the largest thing on the first screen (up to the full height of the screen). Generous margins of the page's ground around it; no frame effects, no shadow.
- **The page comes from it.** Sample its colours (the deepest tone, the paper, one accent tone) for the tokens; take the mood (calm, vertigo, solitude) for the copy and the motion.
- **Untouched by default.** No crop, filter, overlay or animation on the work unless the user or the brain allows it. Ask in normal mode; in fast mode list "may we crop or animate the work?" to confirm. Without that yes, detail views, slow zooms and animated versions are out.
- **Visual without touching it.** Full-bleed bands in the work's own deepest colour, shapes or washes drawn in code that echo it (a horizon line, an ink wash, a shadow), a reveal of the whole work as the page loads or scrolls (the work itself unchanged), a caption like a museum label.
- **The signature can live around it.** If the work cannot move, the signature acts out the promise next to it (drawn in code), and says it is a demonstration.
- Size every image for its display width; no file above 300 KB unless it is the hero.
- Every image has alt text that says what it shows.
