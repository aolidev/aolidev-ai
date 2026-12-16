---
name: article-structure
description: "The shape of every guide or article - the questions up front, the draft pipeline, the RACI default, Why (one slide), What (2 to 6 concepts), How (one slide per step), a runbook built 1:1 from the steps - plus the preview round and the store cleanup. Use before planning, writing or reviewing a guide. When to use: Before planning, writing or reviewing a guide or article."
user-invocable: false
disable-slash-command: true
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---

# Article structure

These rules set the shape of a guide and the way to make its drafts. The project writing guide and its template article win on conflict: read the template before the first draft and copy its shape, unless the operator asks for another. Text follows the `my-voice` skill, figures the `svg-figures` skill (SF), interactive figures the `interactive-figures` skill (IF).

## 1. Questions and pipeline

- AS-1. Ask every question below in one message, before the research. Give each a recommended answer, so the operator can reply "go".
- AS-2. While you wait for the yes, start the research that does not need the answers.
- AS-3. Content needs no ticket, unless the project asks for a ticket.
- AS-4. The questions:
  1. Why angle: gap (what most people miss), problem and fix, or before and after.
  2. Concepts: the terms (AS-19), and the format: one interactive figure or one slide a concept.
  3. Steps: the list, in order, one action each.
  4. RACI: a table `| Step | R | A | C | I |`, one row a step, filled with the default (AS-6). Ask only for the exceptions.
  5. Code: AWS, Azure and GCP by default. Ask for any other platform, or "no code" for a step.
  6. Reference: a sibling guide to follow, for tone only or for structure too. One guide or a series? Which sections are out?
  7. Destination: drafts in the portal (through its tools) or files in the repo?
  8. Names: the name of each draft and each figure.
  9. Tools: the upload and remove tools exist. A missing one blocks the cleanup (AS-42).
  10. Interactive figures: the questions IF-1 to IF-5 of the `interactive-figures` skill. Write the answers in the brief.
- AS-5. The three drafts are `<topic>.md`, the runbook and the guide. Make them in this order:
  1. The questions (AS-1). When the ask names the figures, start their briefs now.
  2. `writer` (mode write) on `<topic>.md`.
  3. In parallel: `writer` (mode edit) on the text, one `visual` per `Figure:` or `Interactive:` line.
  4. `writer` (mode edit) on each built figure and page (its `<text>` items and visible strings).
  5. The preview round (AS-37 to AS-41).
  6. The project's model author makes the runbook first, then the guide, from `<topic>.md`. Verify both, save as drafts.
  7. The cleanup (AS-42 to AS-45). The operator publishes.

## 2. RACI

- AS-6. Default: Engineering is Responsible, Workload owner is Accountable, FinOps is Consulted, nobody is Informed.
- AS-7. A step that FinOps does alone (such as finding the spend) has FinOps as R and A.
- AS-8. Every other cell is an exception. Record each exception with the operator's answers.
- AS-9. Use only the project's persona list. A role that is not on it is a code change, not a word in the text.

## 3. Content file

- AS-10. `<topic>.md` holds every sentence, number, name and code line. The guide and the runbook say the same, with no drift.
- AS-11. The lead paragraph is the description of the guide and of the runbook, word for word.
- AS-12. One `###` section holds one idea and becomes one slide.
- AS-13. A sentence with "?" is only a heading, a decision label or a self-check question. Never a rhetorical question.
- AS-14. A heading that needs a figure gets `Figure: <file>.svg - <the one message>`, an interactive part `Interactive: <file>.html - <what the reader does>`, never a description of the looks. Each line becomes a part before the drafts are made.

## 4. Why (one slide)

- AS-15. The problem: the pain the reader already feels, in 6 sentences at most.
- AS-16. The goal: one sentence, shown as the guide subtitle, not in the Why text.
- AS-17. One official or primary source backs the number or fact behind the claim.
- AS-18. One figure at most, first, with the text beside it. Callout style (SF-58 to SF-62) when the problem sits in several places.

## 5. What (concepts)

- AS-19. 2 to 6 concepts. Each explains one part of the Why problem. A term that solves nothing in Why is out.
- AS-20. A concept has 4 parts: the term, a plain definition, what it costs or changes, and one self-check question the reader answers from their own bill or console ("Do you pay for volumes no instance uses?").
- AS-21. Each concept links ("Read more") to the How step that solves it. What is the map: How has no "The steps" overview slide.
- AS-22. Format: one interactive figure (sizes IF-21 and IF-23) or one slide a concept. Never both.
- AS-23. Interactive format: `<topic>.md` lists each part, its views, and the step each view links to.

## 6. How (steps) and runbook

- AS-24. One slide a step. The slide id is the runbook step id.
- AS-25. Usual order: find, decide, trim, design, commit. The commit step comes last.
- AS-26. Layout: the RACI row on top, then text and code side by side at 50:50.
- AS-27. The text starts with a command and says what to look for in the result. Detail goes here, not in What.
- AS-28. The text ends with one check or caution sentence, then the link to the runbook step.
- AS-29. A decision step has a question heading ("Step 2: Is the data still needed?") and is a decision in the runbook.
- AS-30. More than 5 steps: step 1 names the groups in one sentence ("Steps 1 and 2 find the spend, steps 3 to 8 trim it.").
- AS-31. Tables: 2 a step at most, 4 columns at most, 6 rows at most.
- AS-32. Code: AWS, Azure and GCP, in that order, each checked against the official docs of that cloud (Firecrawl).
- AS-33. No checked command: no code panel for that cloud. Never a command from memory.
- AS-34. Code that runs the same on every cloud (such as a FOCUS query) is one panel, not three copies.
- AS-35. The runbook is built 1:1 from How: same order, ids, titles and RACI. Start links to the first step, end to the last, each step to its slide. After every change to How, the step count matches and every anchor resolves.
- AS-36. A topic with no fixed workflow gets a numbered list, not a runbook. The project writing guide says when.

## 7. Preview and cleanup

- AS-37. Asked for ideas: 3 options on one sheet (one PNG), unfiltered, the most literal one included, the recommendation last.
- AS-38. Fix every issue the verifier, the harness or the render finds before you show it. Never ask about a problem you can fix.
- AS-39. Show every figure and interactive page to the operator before upload: a rendered image, or the page in a viewer.
- AS-40. One round of feedback a figure. Propose each correction as a rule for the project writing guide. A change to a plugin skill is a `/develop` change with its own ticket.
- AS-41. Upload only after the operator's yes. "Go" means: fix the reported points, then upload.
- AS-42. Before publishing, list the media the drafts name, then the store files with the guide's own prefix (a wider prefix also lists other guides).
- AS-43. Show each store file that no draft names. Remove it only on the operator's yes, while nobody edits.
- AS-44. Keep the working files (options, revisions, briefs) in the repo drafts folder as history. Clean only the published store.
- AS-45. Remove the slides, chapters and links that point to removed content. Then check AS-35 again.
