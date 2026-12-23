---
name: develop
description: "The development workflow: plan in plan mode, engineers build, tester tests, qa accepts, AI review in CI, then merge to main. Keeps the full record in docs/changes/<slug>/. Resumes from there."
when_to_use: "Any change to code, tests, infrastructure or repository docs. Start here, and whenever the next step of a change is not clear."
argument-hint: "[ask | slug] [plan | build | test | qa | ship]"
allowed-tools: "Read, Grep, Glob, Write, Edit, Bash, Skill, Agent, ToolSearch, EnterPlanMode, ExitPlanMode"
effort: medium
user-invocable: true
disable-model-invocation: false
---
# Develop

The main session plans, dispatches, checks reports and asks the operator. Agents do the work.

| Stage | Who | Output | Gate |
| --- | --- | --- | --- |
| plan | main session, in plan mode (`/plan`) | `plan.md` | Operator approves |
| build | one `engineer` per task, in parallel | one commit per task | Project check green |
| test | `tester` | missing tests, suite results | Every suite green |
| qa | `qa` | `verdicts/<slug>-r<N>.md` | `push_gate`: PASS for HEAD |
| ship | main session, then CI | pull request into `main` | Tests and AI review green, operator says merge |

A slug: open `docs/changes/<slug>/plan.md` and read `## Log`. Start the next stage. A question needs no change: answer it. A failure with no clear cause: `debugger` first.

## 1. Plan

1. Enter plan mode (`EnterPlanMode`, or the operator types `/plan`). The model comes from `model` in the settings.
2. Read the code. Ask only what the repository does not answer. A new library or API: read its docs (Skill `firecrawl-docs`).
3. Present the plan with the template below. The operator approves it or corrects it.
4. After approval, first save the plan word for word to `docs/changes/<slug>/plan.md` and commit it on the change branch. Save each library snippet you read to `briefs/<library>.md` there (Skill `firecrawl-docs`).

```
# <title>

## Problem and outcome
<What fails today. What is true when this is done.>

## Design
<The choice, and the options left out with the reason. A decision that is hard to reverse says so.>

## Tasks
### T1. <title>
Files: <paths>
Failing test first: <the test and why it fails today>
Done when:
- [ ] <line a command can check>

## Proof
<Commands and expected output, or steps in the running app.>

## Log
- <date> plan approved
```

Two tasks never touch the same file, unless one starts after the other. A small change has one task.

## 2. Build

1. One task: work on the change branch. Two or more: one worktree each, from the change branch: `git worktree add .worktrees/<task> -b <slug>-<task> <change-branch>`. Never `isolation: worktree`: it starts from the default branch.
2. Dispatch all tasks that can run together in one message, one `engineer` each. Give the task section, the worktree, the branch, the brief paths or `none`, and the project commands. Never pass `model` or `effort`.
3. Merge each finished task into the change branch and run the project check. A generated file in conflict: run its generator.

## 3. Test, then qa

1. Merge the base branch first, so you test what ships.
2. Dispatch `tester` on the change branch.
3. Tester done: dispatch `qa` on the new HEAD. It did not write the code or the tests.
4. Commit the verdict of every round, PASS or FAIL, with its log line.
5. A product defect from either goes to an `engineer`, then `tester` and `qa` run again. Red after two rounds: `debugger`, then the operator.

## 4. Ship

1. `qa` passed. After it, commit only verdicts and `plan.md`: any other file makes the verdict stale. Ask the operator. One yes covers the push and the pull request into the base branch (`main`, unless the project `CLAUDE.md` names another).
2. Pull request body: problem, outcome, link to `plan.md`, Proof results, what is not proven. Text follows Skill `my-voice`.
3. CI runs the project check, then the AI review. Red: an `engineer` fixes it, then stage 3 again. Never re-run a red job to get green without a cause.
4. CI green: ask the operator to merge. Then remove the worktrees.

## 5. Record

`docs/changes/<slug>/` is the history of the change: `plan.md`, `briefs/`, `verdicts/`. It is committed with the code.

- Add one line to `## Log` when a stage ends: date, stage, result, commit SHA. A failed round is a line too. Never delete a line.
- The work drifts from the plan: correct `plan.md` in the same commit, and log why.
- Linear is optional. Use it only when the operator asks, or the project `CLAUDE.md` has a `## Tracker` section. Then create one ticket per task with the session's Linear tools, after the operator's yes, and put the ids in `plan.md`. The repository stays the record.

## 6. Rules

- Ask before every outward write: push, pull request, merge, comment, Linear.
- Never wave a red through. Never skip a hook.
- At the end, move each trap seen twice into `## Traps` of the project `CLAUDE.md`.
