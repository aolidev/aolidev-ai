---
name: interactive-figures
description: "House style and build checklist for interactive figures (one HTML page that teaches several concepts) - one 16:9 slide, fixed chrome, overview and zoom, part, view and point counts, pulsing points with short tips, read-more coverage, elbow leaders, keys and live regions, motion, phone layout, byte budget and a test harness. Use before briefing, building or reviewing an interactive figure. When to use: Before briefing, building or reviewing an interactive figure."
user-invocable: false
disable-slash-command: true
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---

# Interactive figures

House style for one HTML page that teaches several concepts on one 16:9 slide. The project design reference wins on conflict: its tokens, page contract, size caps, lint and upload. Visible text follows the `my-voice` skill. Drawing, labels and strokes follow the `svg-figures` skill (SF-27, SF-29, SF-34, SF-50, SF-54, SF-55). Options, preview and cleanup follow the `article-structure` skill section 7.

## 1. Ask before the brief

The main session asks these with the brief questions (AS-4). `visual` reads the answers from the brief and never asks the operator.


- IF-1. Which live component is the reference? Load it before the first draft.
- IF-2. Ask for the newest design file link. A file in the repo can be older.
- IF-3. Where does the text live: tips on the figure (default) or a text column?
- IF-4. Controls or clickable points? Default: points on the figure. Sliders, radios and toggles were all dropped for points.
- IF-5. Tone: define, then ask (default), or numbers and prices?

## 2. Frame and chrome

- IF-6. One 16:9 slide (`aspect-ratio: 16 / 9; overflow: hidden`) holds the title, figure, tips and navigation. No page or frame scroll at desktop widths.
- IF-7. Left rail 20 percent, stage 80 percent, figure in the middle of the stage. The overview alone uses the whole stage.
- IF-8. Rail, top to bottom: a small clickable overview (the open part in dark accent), the step list, then back (ghost) and next (accent).
- IF-9. Step list: "Overview", then "1 Cache", "2 Database". The open part lists its concepts as sub-steps. The current step is in accent with `aria-current`.
- IF-10. Fixed strings: "<n> parts" on the overview, "<k> of <n>" in a part, "← back", "start →" on the overview, "next →" after it, "pause motion", "steps" on a phone.
- IF-11. Rail text 0.8125rem for steps, 0.75rem for sub-steps, the counter and pause.
- IF-12. "pause motion" sits top right with `aria-pressed`. The title keeps clear of it.
- IF-13. Title on top of the stage: "Part · concept title", 1.375rem, weight 500, with a muted "concept n of m" below.
- IF-14. The page `<title>` is the slide label in sentence case.

## 3. Overview and zoom

- IF-15. The overview is one literal picture of the system (the real path of a request: user, cache, database, object store, archive, backups) in iso 3D with real shapes (SF-67, SF-68).
- IF-16. Beside each part sits a tiny unlabelled copy of its zoom drawing. Opening the part grows that drawing into the stage.
- IF-17. When a part opens, the overview shrinks into the rail: greyscale, opacity 0.5, still.
- IF-18. The open part is redrawn in a dark accent fill: no outline, no frame, no card.
- IF-19. Camera: a viewBox tween on one animation-frame ticker, 300 ms, `cubic-bezier(.2, .7, .2, 1)`.
- IF-20. No camera move inside a part. One moving thing at a time.

## 4. Parts, views and points

- IF-21. 2 to 6 parts. 1 to 4 views a part. 12 views at most.
- IF-22. One concept a view. Every concept the guide names has a view or a point, mapped before the build (AS-23).
- IF-23. 1 to 4 points a view.
- IF-24. A point: accent dot, halo ring, mono label, and a transparent hit area of 44 px at least.
- IF-25. A change point changes the drawing and at least one label (the "after" state, such as a second database for "replicate").
- IF-26. An info point opens only a tip.
- IF-27. One point open at a time. A second click closes it and restores the "before" state. Leaving the view resets it.
- IF-28. Closed points pulse with the design system's pin wave. An open point holds a steady ring.

## 5. Tips

- IF-29. 3 or 4 lines, 40 characters a line at most, no "$", no brackets.
- IF-30. Line 1 the term, bold. Line 2 what it is. Line 3 what it does to the bill, or "Pro: x. Con: y.". Line 4 a self-check question in accent that ends with "?".
  Example: "IOPS / Reads and writes the disk does a second / You pay for IOPS above the standard. / Does your app need this speed?"
- IF-31. A tip ends with a "Read more" link to the How step that solves it.
- IF-32. Every How step except the find and commit steps is the target of 1 "Read more" at least, or `<topic>.md` says why not.
- IF-33. Define, then ask. No prices in tips. A drawing label may show a simple value that changes ("3,000 a second").
- IF-34. Name products once, inline ("buckets in AWS and GCP, Blob in Azure"), never as a cloud table.

## 6. Layout

- IF-35. Measure the union box of the "before" state, every "after" state and every point label, so a change never runs into the tip.
- IF-36. Fixed text sizes, in CSS px for HTML text outside the SVG: labels 13 px mono, tips 14 px sans, each plus or minus 0.6 px. Only the drawing scales, up to 1.2 (1.6 on a phone). Text inside the SVG keeps SF-28.
- IF-37. Fit 3 times with a 5 percent text margin.
- IF-38. The tip sits right of the figure, or below it when the figure is wide and low. It stays inside the viewBox.
- IF-39. The tip is clear of the drawing, points, title, rail and pause.
- IF-40. Leader: an elbow line from past the point's own label, out past the figure's edge, into the tip. It never crosses the drawing (sampled every 2 units).

## 7. Keys, focus and access

- IF-41. Points and hotspots: `role="button"`, `tabindex="0"`, `aria-label`, `aria-pressed`. The svg is `role="group"`.
- IF-42. Enter and Space open a point. Space calls `preventDefault`.
- IF-43. Opening a part moves focus to the title (`tabindex="-1"`).
- IF-44. Left and right arrows step, also from a focused point, never inside an input.
- IF-45. Escape closes the tip first, then goes back to the overview, then returns focus to the hotspot it left.
- IF-46. The scene `aria-label` is one summary sentence, then "Select a part."
- IF-47. 2 polite live regions at most: one for the tip text, one for view changes.

## 8. Motion

- IF-48. Every transition and tween takes 300 ms at most.
- IF-49. Pause stops every loop and makes tweens instant.
- IF-50. Keyframes follow SF-42 and SF-43: the base state is the final frame, motion only under `no-preference`.
- IF-51. Reduced motion: static end states, static cues (an arrow in place of moving cars), and the pause control hides.

## 9. Phone (under 44 rem)

- IF-52. The rail becomes a top bar: back, "n of m", next, and a "steps" toggle with `aria-expanded`.
- IF-53. The small overview sits above. The figure fills the width. The tip is plain text below, with no leader.
- IF-54. The tip link is 44 px high. The phone may scroll.

## 10. Byte budget

- IF-55. Build the DOM from data tables in the script. The HTML is a holder of about 1 KB.
- IF-56. Short class names and small `createElementNS` helpers (box, cylinder, lines).
- IF-57. Keep the source readable. Upload a minified copy, each part under the project cap.

## 11. Build round

- IF-58. One short brief per revision. The newest brief wins over the older ones.
- IF-59. Each revision: build, run the harness (IF-61), render a montage (light, dark, phone).
- IF-60. Keep each build as `r<N>` until one is accepted. Upload only the accepted one.

## 12. Harness

- IF-61. Run in a headless browser, light and dark, at 1100, 704 and 375 px wide. Every rule from IF-6 to IF-57 that a browser can test passes.
- IF-62. No console error. `mount` returns a cleanup that removes every listener, timer, observer and animation frame.
- IF-63. Each rail item opens its step. The overview shapes match the last approved revision.
- IF-64. Each "Read more" link has a real target and a visible focus ring, and it scrolls to the target.
- IF-65. The project lint passes.
