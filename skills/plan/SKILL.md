---
name: plan
description: "Write one plan.md from an accepted intent: design, contracts, tickets, waves, risks and proof; ADRs and library briefs when needed; then the Linear milestone and tickets after the operator accepts. When to use: intent.md is accepted and plan.md is missing or not accepted."
when_to_use: "intent.md is accepted and plan.md is missing or not accepted."
argument-hint: "[slug]"
allowed-tools: "Read, Agent, Write, Bash(git *), Skill, mcp__Composio__COMPOSIO_SEARCH_TOOLS, mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL"
user-invocable: false
disable-slash-command: true
---
# Plan

The main session dispatches `architect`. It reads the intent and the code, and writes `docs/changes/<slug>/plan.md`. Show the operator the plan in ten lines or fewer. Stop for acceptance.

## Template

```
# Plan: <title>

## Design
<The choice, the options left out and why. Contracts: types, APIs, data shapes.>

## Concerns
<Doubts the plan cannot settle. A new dependency is one.>

## Tickets
| id | title | owner | kind | docs | wave |
| --- | --- | --- | --- | --- | --- |
| T1 | <title> | engineer | feature | briefs/<lib>.md | 1 |

## T1. <title>
Files: <paths>
Failing test first: <the test, the command, why it fails today>
Definition of Done:
- [ ] <line a command can check>

## Risks
<What can go wrong, how we notice, how we undo.>

## Proof
<Exact commands and expected output. The test script for verify.>
```

- kind: feature | fix | chore. docs: `briefs/<library>.md` | `none (<reason>)`.
- Wave 1 holds the contracts. No two tickets in one wave touch one file. A third wave needs a reason.
- Small change: one or two tickets, no waves, Design in three lines.
- Update `plan.md` in the same commit when the work drifts.

## Briefs

A library the plan adds, or a new API of one in use: `briefs/<library>.md` with the pinned version, signatures, working snippets and the source URL (Skill `firecrawl-docs`). The engineer adds what the brief lacks.

## ADR

Only for a decision that is hard to reverse (a dependency, a data model, a protocol, hosting). `docs/adr/NNNN-<title>.md`: Status, Date, Context, Decision (one sentence), Options (two at least, "do nothing" counts), Consequences. Never edit an accepted ADR: supersede it.

## Linear, after acceptance

All calls through Composio, in one batch. Team and project come from `## Tracker` in the project `CLAUDE.md`; the project is named like the repository. A milestone holds the tickets of a milestone. Ticket body: one line of intent, `Plan: docs/changes/<slug>/plan.md, section <id>`, owner, kind, the Definition of Done. Replace T1..Tn with the real ids in `plan.md`. Status: Backlog at create, In Review at the pull request, Done after merge with the SHA.

## Checklist
- [ ] Every ticket has files, a failing test, a Definition of Done, owner, kind, docs, wave.
- [ ] `## Proof` has commands and expected output.
- [ ] Operator accepted before any Linear write.
