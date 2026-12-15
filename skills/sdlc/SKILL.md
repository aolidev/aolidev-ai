---
name: sdlc
description: "Router for every task: size the work, find the change folder, pick the next stage and the agents, fan out, check reports, escalate."
when_to_use: "At the start of every task, and whenever the next step is not clear. Replaces the orchestrator."
argument-hint: "[ask or change slug]"
allowed-tools: "Read, Grep, Glob, Bash(git *), Skill, Agent"
effort: medium
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# SDLC

The main session runs this skill. It decides, dispatches, checks reports and talks to the operator. Agents do the work.

## 1. Size the work

| Size | Test | Path |
| --- | --- | --- |
| Question | No change | Answer. A library fact: `docs-scout`. No ticket. |
| Content | Article, guide, figure, slides | Section 6. No ticket. |
| Small | One area, no new shared contract | `intent` (short), `plan`, `build`, `verify`, `ship`. No `spec.md`. |
| Milestone | Anything else | `intent`, `spec`, `plan`, `build`, `verify`, `integrate`, `ship`. |

Default to small. A ticket draft with more than one unit of work is a milestone. A failure with no clear cause: `debugger` first, then size the fix.

## 2. Artifact folder

```
docs/changes/<slug>/
  intent.md   spec.md (milestone only)   plan.md
  briefs/<library>.md
  verdicts/<ticket>.md
docs/adr/NNNN-<title>.md
```

Find the folder for the slug. None: make it. Read the last artifact. The next stage follows from what exists.

## 3. Stage table

| Stage | Command | Who works | Output | Gate |
| --- | --- | --- | --- | --- |
| Intent | `/intent` | main session with the operator | `intent.md` | Operator accepts |
| Spec | `/spec` | `architect`, one `docs-scout` per library | `spec.md`, ADRs | Operator accepts (milestone) |
| Plan | `/plan` | `architect` | `plan.md`, Linear tickets | Operator accepts |
| Build | `/build` | one engineer per ticket, in a worktree | diff and tests | Engineer fast checks green |
| Verify | `/verify` | reviewers, `verifier`, `tester` | `verdicts/<ticket>.md` | `push_gate.py`: PASS for HEAD |
| Integrate | `/integrate` | main session, `integrator` on conflict | merged change branch | `/verify` PASS on the branch |
| Ship | `/ship` | main session | pull request into `dev` | Operator merges |

The operator approves: the intent, the spec (milestone), the plan, the merge to `dev`, and the release from `dev` to `main`. Stop and ask at each. While you wait, start work that does not need the answer.

## 4. Pick the agents

- Engineer: from `## Paths` in the project `CLAUDE.md` (`engineer-ui`, `-api`, `-db`, `-mcp`, `-infra`). No `## Paths`: the specialist of the area the change names (an API response is `engineer-api`). `engineer` only when no specialist fits.
- Always: `reviewer-bugs` and `reviewer-plan`.
- `reviewer-security`: only when the diff touches a trust boundary (auth, input, secrets, personal data, infrastructure).
- `verifier`: only when the change has behaviour a person can see or call.
- `tester`: milestone or integration branch, slow suites of touched areas only.
- `integrator`: only on a generated-file or real conflict.
- `docs-scout`: one per library the spec or plan adds. `scribe`: repo docs.

## 5. Dispatch

Fan out: every agent that does not wait on another starts in the same message. Name: the project agent `<role>` if it exists, else `oa-agents:<role>`. Never pass `model` or `effort`: the agent file sets them. Never put a number from a skill in a prompt. The agent loads its skills.

Create worktrees yourself: `git worktree add .worktrees/<ticket> -b <branch> <base>`. Never `isolation: worktree`: it breaks `rtk git`.

Engineer prompt:
```
TICKET: <id> - <title>
DEFINITION OF DONE:
- [ ] <line>
WORKTREE: .worktrees/<ticket>  BRANCH: <branch>
PLAN: docs/changes/<slug>/plan.md, section <ticket id> | none
BRIEFS: docs/changes/<slug>/briefs/<library>.md, ... | none
COMMANDS: <install, typecheck, lint, test>
```

Check each report against its Done list. A missing box goes back. To resume: read the plan, the ticket states and `git worktree list`.

## 6. Content path

1. `content-writer` writes `<topic>.md` and lists its figure requests.
2. In one message: `editor` on the text, one `graphics-architect` per request.
3. In one message: one `graphics-builder` per brief.
4. In one message: `editor` on each built figure.
5. The operator reviews and publishes. `design-auditor` only on request.

## 7. Escalation

A red check goes to its owner once, with the finding. One fix round. Red again: `debugger`. Still red or not found: the operator, with the report. Never wave a red through. At the end, move each trap seen twice into `## Traps` in the project `CLAUDE.md`.
