---
name: intent
description: "Interview the operator and write intent.md: problem, outcome, users and systems, constraints, open questions. When to use: The start of a change, when no intent.md exists for it."
when_to_use: "The start of a change, when no intent.md exists for it."
argument-hint: "[idea in your words]"
allowed-tools: "Read, Write, Skill"
effort: medium
user-invocable: false
disable-slash-command: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Intent

Write `docs/changes/<slug>/intent.md` with the operator. Text follows Skill `my-voice`.

1. Pick a slug: lower case, hyphens, short.
2. Read what exists: `CLAUDE.md`, nearby code, earlier changes. Do not ask what the repo answers.
3. Interview. Ask few questions, one topic at a time: what hurts, for whom, what better looks like, what is out of scope, what limits exist.
4. Write the file with this template. Facts only. No design.

```
# Intent: <title>

## Problem
<What fails or is missing today. Who feels it.>

## Proposed outcome
<What is true when this is done. How we can see it.>

## Affected users and systems
<Who and what changes or is touched.>

## Constraints
<Deadlines, compatibility, cost, rules, things that must not change.>

## Open questions
- <Question, and who can answer>
```

5. Show it to the operator. Stop for acceptance. The operator corrects it. The accepted file is the record.
6. Do not start the plan before the operator accepts.

Checklist:
- [ ] Problem names a user or a system.
- [ ] Outcome can be checked.
- [ ] Out of scope is stated.
- [ ] Open questions have an owner.
