# Example: a fictional team's roadmap

From this skill's folder, render both views from the [same source](roadmap.json). Each command creates a new HTML file, with no notes folder, connector or network. The example brand, [logo](logo.svg) and content are fictional; for a real page, take the brand values from the team's current brand source.

```bash
OUT=$(mktemp -d) || exit 1
python3 scripts/build.py examples/roadmap.json --mode one-page -o "$OUT/one-page.html"
python3 scripts/build.py examples/roadmap.json --mode tabs     -o "$OUT/tabs.html"
printf '%s\n' "$OUT"
```

On Windows, use `py -3` instead of `python3` and an absolute path of a new file for `-o`.

| Field | Contract |
| --- | --- |
| Page | `lang` (`en` or `fr`), `brand`, `title`, `lead`, `sections`; optional `eyebrow`. Optional `markdown`: at most 100 characters, starts with an ASCII letter or digit, then ASCII letters, digits, `.`, `_` or `-`, and ends with `.md` (e.g. `guide_v2.md`). Adds a download and a copy of the Markdown derived from the same source. |
| Brand | `name` (title suffix, footer and logo text alternative) and `colors` with the seven color tokens of the `slides` chassis: `bg`, `surface`, `ink`, `ink-soft`, `accent`, `accent-ink`, `line`. Each is a hex color, a color name or a `rgb()`, `hsl()`, `hwb()`, `lab()`, `lch()`, `oklab()` or `oklch()` value. |
| Brand, optional | `fonts`: `display` and `body`, each a font-family list ending with a generic family (`serif`, `sans-serif`, `system-ui`…), system fonts by default; `faces`, up to 16 web-font files, each with `family` (the name used in `display` or `body`), `url` (absolute HTTPS URL of a `.woff2` or `.woff` file, from the brand kit or the font service's CSS), optional `weight` (`normal`, `bold`, `400` or a range such as `100 900`) and `style` (`normal` or `italic`). These files are the only requests the page makes. `radius`: `0` or a length in `px`, `rem` or `em` (`12px` by default). `logo`: relative path of a `.svg`, `.png`, `.jpg`, `.jpeg` or `.webp` file of at most 512 KiB in the JSON folder, embedded in the page. |
| Section | Stable lowercase ASCII `id` (`a-z`, `0-9`, hyphens between words), `title`, `paragraphs` (at least one text). |
| Section, optional | Short `label` for the navigation; ordered `blocks` after the paragraphs; `items` (list of texts); `links` (pairs of `label` and absolute HTTPS `url`). |
| Block | Object with one key: `heading` or `text` (text), `list` or `steps` (non-empty list of texts), `code` (preformatted text), `table` (`columns`: non-empty list of texts; `rows`: non-empty list of rows as long as `columns`), or `figure` (`svg`: relative path of a `.svg` file in the JSON folder; `alt`: complete description of the diagram, read by screen readers and used in the Markdown). |
| Figure | UTF-8 SVG with a `viewBox` (about 960 to 1,120 wide), embedded at the full width of the container (`82rem`). Only these classes: areas `zone` (`zone hi` for the accent), boxes `box` and `box hi`, pills `pill` with `pill-t` and `pill-s`, callout `note`; texts `t`, `s`, `zt` with `zs`, `lbl`; strokes `ln` (`soft`, `faint`, `dash`), `area`, `fill`, arrowhead `head` in a `marker`; `halo` (`halo hi` on an accent area) outlines a text placed on a stroke. Colors come from these classes and the brand: `fill` and `stroke` accept only `none` or `currentColor`. Example: [flow.svg](flow.svg). |
| Figure refused | Any element or attribute outside shapes, texts and geometry (`style`, `script`, `foreignObject`, `image`, `use`, `a`, links, `on*`), another class, a `title` or `desc` with anything but text, a DOCTYPE, more than 512 KiB, 5,000 elements or 64 nesting levels. Each `id` gets a per-figure prefix and `marker-*` only targets an `id` of the same SVG. The root `width` and `height` are ignored: below 600 px wide, the diagram scrolls in its frame. |
| Team template | `--template <file>`: an HTML frame approved by the team and kept in its brand source, derived from [`assets/template.html`](../assets/template.html). It holds `${lang}`, `${head}` inside `<head>` and `${body}` inside `<body>`, each once and outside any tag, style, script or comment; the build fills them with the page's title, styles, content, navigation and scripts. Add your styles after `${head}` (the page's classes are in [`head.html`](../assets/head.html)), and your header, footer and notices around `${body}`, with your own classes. Reference assets and links by absolute HTTPS URL, `data:` URI, `#` anchor, `mailto:` or `tel:`, so the page renders from any folder: the build refuses other URLs in HTML attributes; URLs in the frame's CSS are checked in the browser, where none of its requests may fail. Ids starting with `onepage-`, `section-`, `heading-`, `tab-` or `figure-` and the `<base>` element are reserved. Write a literal `$` as `$$`. The build refuses a frame that breaks these rules. |
| Formatting | In `lead`, paragraphs, items, `text`, `list` and `steps` blocks and table cells: `**bold**` and `` `code` ``. Titles, labels, links and `code` blocks stay plain text. |

The JSON is the source to keep. In `tabs` mode without JavaScript, the file shows the same stacked sections as `one-page`.

Known limits of the Markdown export. In a GFM reader, extended autolinks (`www.…`, bare URL) can become clickable without any change to their text. Two marks stuck together without a space (two inline codes, or two bolds) show separately in the page, but Markdown reads them as one delimiter run: separate the marks with a space.
