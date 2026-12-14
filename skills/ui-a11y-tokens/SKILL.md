---
name: ui-a11y-tokens
description: "Rules for components and screens: design tokens only, 1:1 with the print, keyboard, labels, contrast."
when_to_use: "Building or auditing components and screens."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# UI: tokens and accessibility

The project design reference wins on conflict.

Tokens:
1. Use design tokens for colour, space, type, radius and shadow. Never a raw hex, rgb or pixel value that a token covers.
2. Use the house components first. Build a new one only when none fits.
3. Match the print or mock 1:1: spacing, type size, states. List each difference you accept.

Accessibility (WCAG 2.1 AA):
4. Every control works with the keyboard alone. Tab order follows reading order. The focus ring is visible.
5. Every input has a label. An icon button has an accessible name.
6. Text contrast is 4.5 to 1 at least. Large text and UI parts: 3 to 1.
7. Touch targets are 44 by 44 px at least.
8. Never use colour alone to show a state. Add text or an icon.
9. Use the right element: `button` for an action, `a` for a link, headings in order.
10. Respect reduced motion.
11. Show empty, loading and error states.

Checklist:
- [ ] No raw colour values.
- [ ] Keyboard pass done.
- [ ] Labels and names present.
- [ ] Contrast checked.
- [ ] Screenshot compared with the print.
