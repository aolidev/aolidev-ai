---
name: plan
description: "architect writes plan.md with tickets, files, order, risks and proof; on acceptance create the Linear tickets and worktrees."
when_to_use: "intent.md (and spec.md for a milestone) is accepted and plan.md is missing or not accepted."
argument-hint: "[slug]"
allowed-tools: "Read, Agent, Write, Bash(git *), Skill, mcp__Composio__COMPOSIO_SEARCH_TOOLS, mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL"
effort: medium
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Plan

1. Dispatch `architect` in plan mode. It reads the intent, the spec and the code, and writes `docs/changes/<slug>/plan.md`.
2. Check the plan has every section below. Each ticket has an owner agent, a kind and a docs line.
3. Show the operator the plan in ten lines or fewer. Stop for acceptance.
4. On acceptance, in one turn:
   - Create the Linear milestone and tickets in one Composio batch (Skill `linear-ticket`).
   - Replace T1..Tn with the real ids in `plan.md`.
   - Commit the plan and the briefs on the change branch.
   - Create one worktree per ticket: `git worktree add .worktrees/<ticket> -b <branch> <base>`.

Template:
```
# Plan: <title>

## Tickets
| id | title | owner agent | kind | docs | wave |
| --- | --- | --- | --- | --- | --- |
| T1 | <title> | engineer-api | feature | brief | 1 |

kind: feature | fix | chore. docs: brief | none (<reason>).

## Files that change
<path: what changes, per ticket>

## Order of work
<Wave 1: contract tickets. Wave 2: the rest, in parallel. A third wave needs a reason.>

## Risks
<What can go wrong. How we notice. How we undo.>

## Proof
<Exact commands and the expected output, per ticket. These are the test script for `/verify`.>
```

Rules:
- A `fix` ticket marks the hook `fix_guard.py`: existing tests stay as they are.
- A ticket with kind `feature` and docs `none` needs a reason.
- Update `plan.md` in the same commit when the work drifts.

Checklist:
- [ ] Every ticket has owner, kind, docs, wave.
- [ ] Proof has commands and expected output.
- [ ] Operator accepted.
- [ ] Ids replaced after Linear.
