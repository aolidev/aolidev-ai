# Intent: agentic SDLC for oa-agents and finops-how

Author: Oliver Assad (operator). Drafted by Claude. Status: draft. Date: 2026-12-14.

## Problem

- The team works in Claude Code only. The plugin still carries Gemini files and limits. Agent files can hold only `name` and `description`.
- A change has no written intent. Plans exist, but the chain intent, spec, plan, diff, review is not complete or enforced.
- The orchestrator is a fixed line: architect, then engineer, then test. It does not choose agents by judgement at each stage.
- Tests run late, in CI on the pull request. Agents do not test and review while they build.
- Agent and skill roles overlap. Many skills are missing. The rules live in `AGENTS.md`, which Claude Code does not load by itself.
- caveman, ponytail and rtk are often not active. Rules are text only. No hook enforces them.

## Proposed outcome

- One Claude-native plugin (`oa-agents`) with clear agents, many skills, and hooks that enforce the rules.
- Every change follows the AI-native SDLC playbook: `intent.md`, `spec.md` (when needed), `plan.md`, the diff with its tests, the review findings. Each artifact is committed. Each stage reads the artifact of the stage before it.
- A main-session orchestrator decides at each stage which agents to start.
- Each ticket passes an agent gate before a person sees it: tests, a verifier that runs the app, and three review passes.
- The rules are active in every session, after every compaction, and in every subagent.

## Affected users and systems

- Operator (approves the gates).
- Repositories `aolidev/oa-agents` and `aolidev/finops-how`.
- Linear projects `oa-agents` and `finops-how` (they link to the artifacts).
- Out of this change: the finops-how CI/CD pipeline. It is milestone 2.

## Constraints

- Claude Code only. No Gemini.
- The repository is the source of truth. Linear holds a link to the artifact and the commit.
- A person approves: intent, plan, merge to `dev`, release to `main`.
- Agents never push to `main` and never approve their own work.
- Plugin subagents ignore the `hooks`, `mcpServers` and `permissionMode` fields (Claude Code docs, sub-agents). Rules that must hold go in plugin-level hooks.

## Open questions

- Do we keep the old plans in `.agents/plans/`, or move them to `docs/changes/`? Default: move with `git mv`.
- Should agents get a GitHub identity of their own (a bot account) for pushes from CI? Milestone 2.
