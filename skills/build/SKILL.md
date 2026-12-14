---
name: build
description: "Run one engineer per ticket in its own worktree, wave by wave, and check each report against its Done list."
when_to_use: "plan.md is accepted and tickets are not built yet."
argument-hint: "[slug] [ticket ids]"
allowed-tools: "Read, Agent, Bash(git worktree *), Bash(git status *), Bash(git log *)"
effort: medium
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Build

1. Read `docs/changes/<slug>/plan.md`. List the tickets of the next wave (or the ids you were given). Check `git worktree list` for existing lanes.
2. A missing worktree: `git worktree add .worktrees/<ticket> -b <branch> <base>`. Never `isolation: worktree`: it breaks `rtk git`.
3. Pick each engineer from the ticket's owner agent. None: from `## Paths` in the project `CLAUDE.md`, else the specialist of the area the ticket names. `engineer` only when no specialist fits.
4. Dispatch every ticket of the wave in one message, one engineer each. Do not pass `model` or `effort`.

Prompt for each:
```
TICKET: <id> - <title>
DEFINITION OF DONE:
- [ ] <line>
WORKTREE: .worktrees/<ticket>  BRANCH: <branch>
PLAN: docs/changes/<slug>/plan.md, section <ticket id>
BRIEFS: docs/changes/<slug>/briefs/<library>.md | none
COMMANDS: <install, typecheck, lint, test>
```

5. Wave 1 is the contract tickets. Wave 2 starts when wave 1 is merged into the change branch. A third wave needs a reason in the plan.
6. Check each report against its Done list. Each box needs command output. A missing box goes back to the same engineer once.
7. Check the lane: `git -C .worktrees/<ticket> status` is clean and `git log` shows one commit with the ticket id.
8. Move each built ticket to In Progress then In Review only through `/ship`. Do not push.

Checklist:
- [ ] All wave tickets dispatched in one message.
- [ ] Each report matched to its Done list.
- [ ] Each lane clean, one commit.
