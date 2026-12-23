# History

## Decisions in force

- Native Claude Code features replace the plugin, its agents, its hooks and its verdict gate. The old workflow was long and its hook parser kept gaps. Cost: a permission rule matches the command as written, so the GitHub ruleset on `main` is the real protection. (2026-12-23)
- Three skills: `develop`, `author`, `my-voice`. The rules are inside `develop`, so they reach every session with the skill and need no installer. (2026-12-23)
- caveman `ultracave`, ponytail 5 `ultra` and rtk are always on, in the main session and in subagents. They install with their own commands, newest release. No script here. The project settings turn on both plugins and set the levels, and the skills stop when a tool is off. Cost: no work in a session where an install failed. (2026-12-23)
- The skills load from the claude.ai account, in cloud and local sessions. Cost: upload a skill again after it changes. (2026-12-23)
- The approved plan covers the push and the pull request. The user merges. (2026-12-23)
- Tests may come after the code. Only a bug fix needs a test that failed first. Risk: a test can repeat the code, so the review asks if it fails when the code is wrong. (2026-12-23)
- History is in each repository: this file and `docs/plans/`. No tickets: one person works here. (2026-12-23)
- `author` keeps only house style. The Finops MCP server serves the figure and design rules. (2026-12-23)

## Next

- Move each project off the old plugin before this reaches `main` (README).
- Settings and CI do not match the approvals yet: a push still asks for permission, and CI still runs an AI review.

## Changes

- 2026-12-23 Three skills replace the plugin. [Plan](plans/2026-12-23-three-skills.md)
- Before 2026-12-23: see `docs/changes/`.
