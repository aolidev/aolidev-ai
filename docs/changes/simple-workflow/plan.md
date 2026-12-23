# A simpler workflow, without Composio

## Problem and outcome
The operator removed the Composio connector, and the plugin still sent every agent to it. The workflow also had too many steps before the first line of code: an intent file, an architect agent, a plan file and Linear tickets.

Outcome: agents use installed skills and the session's own tools. The plan stage is Claude Code's plan mode with a stronger model. Linear is optional. The repository holds the full record. Engineers, a tester and qa do the work, CI adds an AI review, then the change goes to `main`.

## Design
- Plan mode replaces the `architect` agent and the `intent` and `plan` skills. After approval the plan is saved to `docs/changes/<slug>/plan.md`.
- Model: `"model": "fable"` in the project settings. Agents keep the model in their own file. Left out: `opusplan`, because it plans with Opus and then runs the main session on Sonnet. Left out: `plansDirectory`, because the approved plan is already saved under its slug.
- `reviewer` becomes `qa` and also runs the Proof lines. `tester` adds missing tests and runs the suites.
- CI: the project check, then a reusable AI review that fails on an Important finding or on no result.
- The write guards now read `gh` and the direct connector tools. Their old matcher named only the Composio tool.

Sources, read 2026-12-23: https://code.claude.com/docs/en/permission-modes, https://code.claude.com/docs/en/model-config, https://code.claude.com/docs/en/settings-reference#plansdirectory, https://code.claude.com/docs/en/github-actions, https://github.com/anthropics/claude-code-action/blob/v1/docs/usage.md

## Tasks
### T1. Replace Composio and move the guards
### T2. New `/develop`, agents and settings
### T3. CI with an AI review

## Proof
`python3 -m pytest hooks/ skills/ scripts/ -q` is green. `git grep -i composio -- . ':!docs/changes'` names only the guard test.

## Log
- 2026-12-23 T1 built, a2b9f40
- 2026-12-23 review of a2b9f40: FAIL, three `gh` forms passed unasked (`docs/changes/drop-composio/verdicts/`)
- 2026-12-23 T1 fixed, 6e1d9ea
- 2026-12-23 the operator asked for the simpler workflow: T2 and T3 added
- 2026-12-23 T2 and T3 built, 8039d4c
- 2026-12-23 qa round 1 of 8039d4c: FAIL, the push gate refused the log commit
- 2026-12-23 qa round 1 findings fixed, d355d9c
- 2026-12-23 qa round 2 of d355d9c: FAIL, `-h` hid a repository write, and `-C` of another git call moved the check
- 2026-12-23 qa round 2 findings fixed, 60269f8
- 2026-12-23 qa round 3 of 60269f8: PASS. Open: push_gate reads HEAD before the line runs, so a commit and a push in one line skip the verdict
