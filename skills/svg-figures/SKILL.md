---
name: svg-figures
description: "Rules and a verifier for themed SVG figures used in slides, guides and docs - site tokens only, standard viewBoxes, spacing, text caps and floors, no forbidden elements, reduced-motion animation, and the house styles (annotation, quote, callout, perception and reality, literal). Use before drawing or reviewing any SVG figure. When to use: Before drawing or reviewing any SVG figure."
user-invocable: false
disable-slash-command: true
metadata:
  owner: Oliver Assad
  enforced-by: verify_svg.py
  version: 1.0.0
---

# SVG figures

Read before you draw. The project design reference wins on conflict: its tokens, viewBoxes and sizes. Options and the preview round: The `article-structure` skill section 7. IDs are stable: a new rule takes the next free number. Verify every file:

```bash
python3 -I <skill-dir>/verify_svg.py <figure.svg>
```

`<skill-dir>` is the base directory shown when this skill loads. Exit 0 is a pass; fix every error.

## 1. Colour

- SF-1. Site tokens only, never hex, rgb, hsl or a named colour: `var(--foreground)` text and strokes, `var(--muted-foreground)` notes, `var(--primary)` accent, `var(--border)` lines, `var(--muted)` box fills, `var(--background)` ground, `var(--card)` panels, `var(--destructive)` errors.
- SF-2. Every `var(--x)` has a fallback from the project's fallback table: `var(--x, <value>)`. It shows only when the SVG loads as an image.
- SF-3. Declare no tokens: no `:root`, `html`, `body` or `*` rule (sanitisers drop it), no `--x:` declaration.
- SF-4. `currentColor` for icons that take the text colour.
- SF-5. Never rely on a fixed light or dark look.
- SF-40. Opacity only on marks (bars, arrows), never on text.

## 2. Structure and output

- SF-6. One root `<svg>` with a `viewBox` and a `<title>`.
- SF-41. `<desc>` carries the long description: what each part of the figure shows.
- SF-7. One `<style>` block with plain class selectors, or presentation attributes.
- SF-8. `font-family` only `var(--font-sans)` or `var(--font-mono)`, with a fallback. No `@font-face`.
- SF-9. Under 200 KB, 5,000 elements and 20 levels.
- SF-17. The `<title>` is the alt text: one sentence of 25 words at most that states the point. The host's alt text is the same string.
- SF-18. Transparent ground: no opaque rect that covers 95 percent of the viewBox or more.
- SF-19. Text contrast 4.5:1 at least in both themes. Nothing clipped at 2480 px or 375 px wide.

## 3. Animation

- SF-10. `@keyframes` change only `fill`, `stroke`, `opacity`, `stroke-dashoffset` and `transform`.
- SF-11. Never animate `href`, `class`, `id`, `style` or a position property.
- SF-42. The base CSS draws the final frame.
- SF-43. Every `animation` sits inside `@media (prefers-reduced-motion: no-preference)`.
- SF-44. No SMIL (`<animate>`, `<animateTransform>`, `<animateMotion>`, `<set>`): reduced motion cannot stop it.

## 4. Forbidden

- SF-12. No `<script>`, `<foreignObject>`, `on*` handler, `javascript:` or `data:` link.
- SF-13. No external resource: no `http(s)` in `href`, `url()`, `@import`, `<image>`, `<use>` or a font.
- SF-14. `url()` only for a fragment in the same file (`url(#id)`).
- SF-15. No `class`, `id`, `tabindex`, `role`, `data-*` or `aria-*` aimed at the host page.
- SF-16. No `position: fixed`, no `z-index`, no selector that starts with `+` or `~`.

## 5. ViewBox and space

- SF-20. Default `viewBox="0 0 1600 900"` (16:9).
- SF-21. Other shapes, all 900 high, only where the host allows them: pipeline 2100 x 900, single focus 1200 x 900, icon 900 x 900.
- SF-22. Never crop the viewBox to the content. Scale and re-space the content to fill it.
- SF-45. `preserveAspectRatio="xMidYMid meet"`.
- SF-23. No `width` or `height` attribute on the root.
- SF-24. Outer padding: 16 units.
- SF-46. Gaps between groups: 24 units at least, in multiples of 8.
- SF-25. Inside a box: padding 12 units.
- SF-26. Key content stays in the central 90 percent.

## 6. Text

- SF-27. Concept figure: 8 text items at most, 4 words a label, no sentence.
- SF-47. Annotated chart (callout style, SF-58 to SF-62): category labels, up to 5 two-line callouts and one total a panel, plus panel titles (SF-66). A callout counts as one item; a chart label has 4 words at most; a callout line may be a short phrase.
- SF-28. Three sizes: title 44, label 30, note 24 units. Never below 24.
- SF-29. Foreground for labels, muted-foreground for notes, primary only for the one thing to look at.
- SF-30. Text width = characters x font-size x 0.55 (sans) or 0.62 (mono). A box around text is that plus 24 units at least.
- SF-31. `text-anchor="middle"` for labels, `start` for lists. One line a label: no `tspan` with `dy`. A `tspan` with its own `x` and `y` counts as one text item.
- SF-32. 16 units free between text groups. A two-line callout or annotation is one group.
- SF-48. Where text must cross a line, add a halo: `paint-order="stroke" stroke="var(--background)" stroke-width="8"`.
- SF-33. One focal point, one animated flow at most.
- SF-49. A figure or panel title is a short plain phrase in sentence case that states the point.
- SF-50. No uppercase in figures: no all-caps word except an acronym, no `text-transform: uppercase`.
- SF-51. A text line has 80 characters at most.
- SF-52. A label sits outside its shape only when the shape is under 96 units.
- SF-53. Amounts: "$Xk of $Yk" for a part, "N% of bill" for a total.

## 7. Graphics

- SF-34. Stroke 4 units for lines, 6 for the focal element, 3 at least. Icons 64 units at least.
- SF-54. Stroke widths are viewBox units. In an interactive component, a non-scaling stroke of 2 px is allowed.
- SF-35. Six colour roles at most. No gradient, shadow or filter.
- SF-36. Prefer shapes and icons to text.
- SF-55. No boxes by default: free text and simple shapes, not card borders. Highlight with a dark accent fill, never with a frame or a card.

## 8. Verify before delivery

- SF-37. Render in a browser at 1600 x 900 and 540 x 304, light and dark, when a browser is available.
- SF-38. No two `<text>` elements intersect. Each sits inside its container minus 12 units.
- SF-39. Report the `viewBox`, the text item count, the smallest font size, the verifier status and the render paths.

## 9. House styles

- SF-56. Annotation: line 1 states the point, bold mono, 24 units at least; line 2 is the plain note, mono weight 400. Foreground, never accent, left-aligned, baseline gap 26 to 28 units.
- SF-57. Quote: a thin vertical bar on the left (stroke 3, round cap), 24 to 32 units from the text. Lines left-aligned, about 20 percent larger than body text. Highlight arrows: accent, opacity 0.45, stroke 3.
- SF-58. Callout (where a cost hides): the accent goes only on the hidden part. Everything else is muted.
- SF-59. Callout layout: a compact chart takes about 70 percent on the left. The callouts sit in a text column on the right, never inside the chart.
- SF-60. Callout dot: accent, radius 9, `var(--background)` stroke 3, on the exact segment.
- SF-61. Callout leader: a muted elbow (stroke 3) leaves the chart vertically, then runs horizontally and stops 16 units before the text. It never crosses a bar.
- SF-62. Callout text: line 1 sans 600 foreground (what it is), line 2 muted (the amount, SF-53). Baseline gap 28, callout pitch 72.
- SF-63. Perception and reality: two stacked panels with the same x positions. Category labels once, at the bottom.
- SF-64. Top panel: what the bill shows (muted bars, one label). Bottom panel: the same bars split muted and accent, plus an accent total.
- SF-65. A muted note names the example ("Example monthly bill, $100k"). The numbers add up across the panels.
- SF-66. Panel titles only with 2 panels or more. A single-panel figure has no title text.
- SF-67. Literal over abstract: draw the real system (a database with its 2 copies, logs elsewhere, the archive in another region) and name real products, not "storage" boxes.
- SF-68. Real 3D shapes (bucket, memory chip, disk), not cubes.
- SF-69. An analogy holds exactly. Show a trend as "usually", never as a false strict order. Merge figures that repeat one idea.
