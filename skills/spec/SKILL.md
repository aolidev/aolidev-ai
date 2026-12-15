---
name: spec
description: "Milestone only: architect and docs-scout write spec.md with design, contracts and flagged concerns, then the operator accepts."
when_to_use: "A milestone has an accepted intent.md and no spec.md. Skip for a small change."
argument-hint: "[slug]"
allowed-tools: "Read, Agent, Write"
effort: medium
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Spec

1. Read `docs/changes/<slug>/intent.md`. It must be accepted.
2. In one message: `architect` (the intent in, `spec.md` out) and one `docs-scout` per library the intent names. Scouts write `briefs/<library>.md`.
3. The spec holds: design, contracts (types, APIs, data shapes), the options and the choice, and a `## Concerns` list. Concerns come first. Never hide a doubt.
4. A hard-to-reverse choice gets an ADR (`docs/adr/`, Skill `adr`).
5. Check the report: each open question from the intent is answered or carried on. Each library has a brief.
6. Show the operator the spec in ten lines or fewer: choice, contracts, concerns. Stop for acceptance.
7. While you wait: one `docs-scout` per library the design adds.

A small change skips this stage. Its plan holds the design.

Checklist:
- [ ] Concerns listed.
- [ ] Contracts written.
- [ ] Briefs exist with URL and version.
- [ ] Operator accepted.
