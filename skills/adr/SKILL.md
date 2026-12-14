---
name: adr
description: "Format for an architecture decision record: one hard-to-reverse decision per file."
when_to_use: "A decision that is hard to reverse: a dependency, a data model, a protocol, a hosting choice."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# ADR

Write one when a decision is hard to reverse. One decision per file.

Path: `docs/adr/NNNN-<title>.md`. NNNN is the next free number, four digits. The title is lower case with hyphens.

```
# NNNN. <Title>

Status: proposed | accepted | superseded by NNNN
Date: <YYYY-MM-DD>

## Context
<The forces. Facts only. Why a decision is needed now.>

## Decision
<One sentence: we will ...>

## Options
- <Option A>: <for and against>
- <Option B>: <for and against>

## Consequences
<What gets easier. What gets harder. What we must do next.>
```

Rules:
- The Decision is one sentence. The Context holds the reasons.
- Give at least two options. "Do nothing" counts.
- Never edit an accepted ADR. Write a new one and mark the old one `superseded`.
- Link the ADR from `spec.md` or `plan.md`.
- Text follows Skill `my-voice`.

Checklist:
- [ ] One decision.
- [ ] Two or more options with reasons.
- [ ] Consequences name a cost.
