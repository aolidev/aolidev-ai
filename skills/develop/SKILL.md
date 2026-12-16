---
name: develop
description: "The development workflow: size a code change, then run intent, plan, build, verify and ship with the agents, ending in a pull request into dev. Resumes from docs/changes/<slug>/. When to use: Any change to code, tests, infrastructure or repository docs. Start here, and whenever the next step of a change is not clear."
when_to_use: "Any change to code, tests, infrastructure or repository docs. Start here, and whenever the next step of a change is not clear."
argument-hint: "[ask | ticket | slug] [intent | plan | build | verify | ship]"
allowed-tools: "Read, Grep, Glob, Write, Bash, Skill, Agent, mcp__Composio__COMPOSIO_SEARCH_TOOLS, mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL"
effort: medium
user-invocable: true
disable-model-invocation: false
---
# Develop

The main session runs this skill. It decides, dispatches, checks reports and asks the operator. Agents do the work.

## 1. Find the change

- A slug or ticket: open `docs/changes/<slug>/`. The next stage is the first one whose output is missing. A stage argument runs that stage.
- A new ask: size it. A question needs no change: answer it. A failure with no clear cause: `debugger` first.
- Small: one area, no new shared contract. A short intent, a plan with one or two tickets, no waves.
- Milestone: anything else.

```
docs/changes/<slug>/
  intent.md  plan.md  briefs/<library>.md  verdicts/<ticket>.md
docs/adr/NNNN-<title>.md   (only for a decision that is hard to reverse)
```

## 2. Stages

| Stage | Who | Output | Gate |
| --- | --- | --- | --- |
| intent | main session with the operator (Skill `intent`) | `intent.md` | Operator accepts |
| plan | `architect` (Skill `plan`) | `plan.md`, briefs, Linear tickets | Operator accepts |
| build | one `engineer` per ticket, in a worktree | one commit per ticket | Project check green |
| verify | `reviewer`; `tester` for a milestone or a visible change (Skill `verify`) | `verdicts/<ticket>.md` | `push_gate`: PASS for HEAD |
| ship | main session | pull request into `dev` | Operator merges |

Stop and ask at each gate. While you wait, start work that does not need the answer.

## 3. Build

1. Worktrees: create them yourself, from the change branch: `git worktree add .worktrees/<ticket> -b <ticket-branch> <change-branch>`. Never `isolation: worktree`: it starts from the default branch and breaks `rtk git`.
2. Dispatch every ticket of a wave in one message, one `engineer` each. A plan that names an old specialist (`engineer-ui`) means `engineer`. Never pass `model` or `effort`.

```
TICKET: <id> - <title>
DEFINITION OF DONE:
- [ ] <line>
WORKTREE: .worktrees/<ticket>  BRANCH: <ticket-branch>
PLAN: docs/changes/<slug>/plan.md, section <id>
BRIEFS: <paths> | none
COMMANDS: <from the project CLAUDE.md>
```

3. Check each report against its Done list. A missing box goes back to the same engineer once.
4. Merge each lane into the change branch in wave order (`git merge --ff-only` or `--no-ff`). Run the project check after each merge. A generated file in conflict: run its generator, never hand-merge.
5. The next wave starts from the merged change branch.

## 4. Verify and ship

1. Merge the base branch last, so you test what ships.
2. Dispatch `reviewer` (and `tester` when needed) in one message, on the change branch HEAD. The writer of the code never reviews it.
3. FAIL: one fix round by the owning engineer, then verify again. Red twice: `debugger`, then the operator.
4. PASS: ask the operator. One yes covers the push, one pull request into `dev`, and the tickets to In Review (Composio, one batch).
5. Pull request body: problem and outcome from `intent.md`, link to `plan.md`, Proof results, what is not proven. Text follows Skill `my-voice`.
6. The operator merges, unless they said to merge when green. Never push to `main`.
7. After the merge: remove the lane worktrees, tickets to Done with the merge SHA.

## 5. Rules

- Ask before every outward write: push, pull request, merge, Linear, GitHub comment.
- Never wave a red through. Never skip a hook.
- At the end, move each trap seen twice into `## Traps` of the project `CLAUDE.md`.
