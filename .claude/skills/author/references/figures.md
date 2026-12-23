# House style for SVG figures

Read `finops-how://svg-rules` first and follow every rule. Then run the verifier in the `scripts` folder of this skill and fix every error:

```bash
python3 -I <skill folder>/scripts/verify_svg.py <figure.svg>
```

This file adds only the house style.

1. Draw the real thing: a database with its 2 copies, the archive in another region. Name real products, not "storage" boxes.
2. Real shapes (bucket, memory chip, disk), not cubes. No box or card border around content.
3. A figure has one message. Merge figures that repeat an idea. An analogy holds exactly.
4. The accent colour goes on the one thing to look at. Everything else is muted.
5. A title is a short plain phrase in sentence case that states the point. A figure with one panel has no title. No uppercase except acronyms.
6. **Where a cost hides:** a compact chart on the left, about 70 percent. The callouts are in a column on the right, never inside the chart. Only the hidden part has the accent.
7. A callout has a dot on the exact segment (radius 9), a muted elbow line that never crosses a bar and stops 16 units before the text, and two lines: what it is, then the amount.
8. **What the bill shows and what is true:** two stacked panels with the same x positions. Top: muted bars. Bottom: the same bars, split in muted and accent, with an accent total. Category labels once, at the bottom.
9. Amounts read "$20k of $100k" for a part and "20% of bill" for a total. A muted note names the example ("Example monthly bill, $100k"). The numbers add up in all panels.
10. **Annotation:** line 1 states the point in bold mono, line 2 is a plain note. Foreground colour, left-aligned.
11. **Quote:** a thin vertical bar on the left, 24 to 32 units from the text.
12. Show a trend as "usually", never as a strict order that is not true.
