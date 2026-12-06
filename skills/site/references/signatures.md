# Signature moments

The one interaction a page is remembered for. Read this before building it.

## The rule that matters most

**The signature moment acts out the promise.** The visitor does, in two seconds, what the product or offer does for them. It is not decoration.

The examples below show the shape of the idea. They are not answers: never reuse one as it is. Start from the user's own promise and the name of their project.

| Promise | Signature that acts it out |
|---|---|
| "We clear your inbox before you wake up" | A scroll story of timestamped tasks ticked off one after the other, ending on an empty inbox |
| "One plan for the whole family's meals" | Drag the number of people; the week's shopping list and its price rewrite themselves |
| "Your bakery's bread, delivered before 8" | A delivery van crosses a small map of the neighbourhood as the visitor scrolls, the clock in the corner stops at 7:52 |
| "A coach who answers within the hour" | The visitor types a question; a typing indicator, then a real sample answer with its timestamp |
| "Every client, one place" | Scattered dots pulled into one orbit as the page scrolls |

Write the sentence "The visitor <does what>, which shows <the promise>" before coding. If the signature could sit on any other company's page, it is decoration: find another. The name of the project is often the best source (a name about a trail, a screen, a bridge, a harvest gives the picture).

## Build the core visual alone first

Render the signature's visual on its own (a bare HTML file) and look at it: `node <skill>/scripts/check.mjs shoot core.html --width 1440` and `--width 390`, and with `--js "<code>"` to put it in an interesting state (a slider moved, a step rewound). Check that the picture still reads, the motion is legible at a glance, and the accent lands where the meaning is. Expect two to four rounds here; they are cheaper than rounds on the whole page.

## Recipes

### Dot screen with progress (image + data)
- `scripts/halftone.py <image> out.svg --try 0.8,1.4,2.2` first: it writes `out.try.html` with one version per gamma. Pick by eye: a dark-ground print (mezzotint) usually wants 0.8 to 1.2, a light line engraving 1.0 to 1.4, a dark etching 2.4 to 3.0. Crop tight on the subject (`--crop`): a face reads at 60 columns, not at 25.
- Then `--fill 0.6` fills exactly that share of dots from the top, with a ragged edge; the script prints the edge in percent to place a line and a label on it.
- Never colour scattered dots: the picture disappears. Light the visitor's dots as one compact patch: take the off dots, sort them by distance from a seed point just under the edge, light the first N. Enlarge lit dots a little (`r = max(r, 2.4)`), not more, or a large share becomes a solid disc.
- Two copies on one page: give each its own `--id`, or clone the `<g>` with JavaScript and keep `<use href="#dots">` as the no-JS fallback.
- The static HTML shows the default state (the default share already lit), so the page is right without JS.

### Living grid (canvas)
- A CSS grid of squares as background (works without JS), a `<canvas>` on top for the motion.
- **Quiet zones:** measure the boxes of the headline, labels and paragraphs, and dim the motion under them to about 20 %. Measure again after `document.fonts.ready`.
- **Never reset state on `resize`.** Phones fire it on scroll when the address bar moves. Rebuild only if the number of columns or rows changes, copy the old state over, and debounce.
- Pause when the section is off screen (`IntersectionObserver`), cap the frame rate (one step every 60 ms is plenty).
- `prefers-reduced-motion`: simulate a few hundred steps, draw one still frame, stop.
- A legend that explains the grid is hidden when JavaScript is off (`<html class="no-js">`, swapped to `js` by the script).

### Slider or drag that drives a visual
- `<input type="range">` (or a draggable element with a range fallback) with a big `<output>` and two or three derived numbers.
- The static HTML holds the values of the default position.
- Format numbers in the page's language (`toLocaleString('fr-FR')`, non-breaking spaces before `€` and `%` in French).
- Test the extremes (minimum and maximum) with `check.mjs shoot --js`: the end states are where it breaks.

### Drawing or dragging (a pointer gesture)
- Extremes to test: a tiny gesture, a long one, a fast scribble on phone, and the cleared state.
- Drive it in `--js` with synthetic events: `el.dispatchEvent(new PointerEvent('pointerdown', { clientX: x, clientY: y, pointerId: 1, bubbles: true }))`, then `pointermove` steps and `pointerup`. Wrap `setPointerCapture` in `try` (synthetic pointers have no capture). Read positions after `scrollIntoView()`, not before.
- Without JavaScript, show a still image of a finished gesture inside `<noscript>`.

### Scroll story
- Content stacked in the HTML in reading order; the animation only pins and reveals it.
- Reveal on scroll position, not only with `IntersectionObserver` (some screenshot tools never fire it), and show everything if the script fails.
- GSAP is free for commercial use; load a pinned version from a CDN only if the story needs pinning or scrubbing.

### Curved carousel, counter loader, pinned diagram
- Same rules: real content in the HTML first, motion on top, one per page.
- A loader never hides the page for more than a second, and never on a second visit.
- An intro animation finishes within 2 seconds, or the check's screenshots catch it halfway.

## Must-haves for any signature

- Everything readable with JavaScript off and with reduced motion: classes that carry meaning (the failure mark, the visitor's share) are in the HTML, not added by the script.
- Works with touch (no hover-only meaning).
- One accent, used where the meaning is, not everywhere.
- Exercised with `check.mjs shoot --js` in its default, minimum and maximum states.
