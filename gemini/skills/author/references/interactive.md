# House style for interactive figures

One HTML page that teaches several concepts on one 16:9 slide. Read `finops-how://design` first: tokens, page contract, size caps, motion and lint come from there. Drawings also follow the house style in [figures.md](figures.md). This file adds only the house style of the page.

## Shape

1. The page has an overview and 2 to 6 parts. A part has 1 to 4 views. 12 views at most. One concept a view.
2. The overview is one literal picture of the system. A click on a part opens it.
3. Desktop: a rail on the left, 20 percent, with a small overview, the step list, back and next. The figure has the other 80 percent. Nothing scrolls.
4. Phone: the rail becomes a top bar, the figure fills the width, and the tip is plain text below it.
5. The controls are points on the figure. No sliders, radios or toggles, unless the brief asks for one.

## Points and tips

6. A view has 1 to 4 points. A point is an accent dot with a mono label and a hit area of 44 px (2.75rem) at least.
7. A click opens one tip. A second click closes it. Leaving the view resets it.
8. When the concept is a change, the click also changes the drawing and one label.
9. A tip has 3 or 4 short lines: the term, what it is, what it does to the bill, and a question for the reader. No prices. Example: "IOPS / Reads and writes the disk does a second / You pay for IOPS above the standard. / Does your app need this speed?"
10. A tip ends with "Read more", a link to the step that solves it.
11. The tip never covers the drawing, a label, the title or the rail. An elbow line joins the point to the tip and never crosses the drawing.

## Keys and motion

12. Points work with Tab, Enter and Space. The arrow keys step. Escape closes the tip, then goes back to the overview.
13. Opening a part moves the focus to its title. One polite live region reads the tip.
14. One thing moves at a time. A pause control stops every loop.

## Check before you report

15. Run the page in a headless browser, light and dark, at 1100, 704 and 375 px wide. Open every point. There is no console error, no overlap and no clipped text.
16. `mount` returns a cleanup that removes every listener and timer.
17. Every "Read more" link has a real target.
