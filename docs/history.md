# History

## Decisions in force

- The header of a skill uses only the six fields of the Agent Skills standard, because claude.ai refuses an upload with any other field. `allowed-tools` holds reads only, so a push or a write still asks. (2026-12-23)
- Native Claude Code features replace the plugin, its hooks and its verdict gate. The old workflow was long and its hook parser kept gaps. Cost: a permission rule matches the command as written, so the GitHub ruleset on `main` is the real protection. (2026-12-23)
- Two folders with the same workflow: `anthropic/` for Claude Code, `gemini/` for Google Antigravity. Gemini CLI was retired for personal accounts on June 18, 2026. Cost: a skill changes in two places, and a test checks the shared files. (2026-12-23)
- Branches, commits and pull request titles carry a Conventional Commits type (`feat`, `fix`, `docs` and so on), because release tools read them. A pull request description is 1 to 3 lines: why, what, how. The plan holds the detail. (2026-12-23)
- A conversation starts on `dev` and never pushes there. A change gets a fresh branch from `dev`, and its pull request goes into `dev`. This repository has no `dev`, so `main` takes its place. (2026-12-23)
- `author` changes no repository file. It edits through the Finops MCP server, and the site holds the only record. A new interactive control is code and goes through `develop`. (2026-12-23)
- No CI in this repository, and no AI review. Run the check in `AGENTS.md` before a push. (2026-12-23)
- Four agents, `mechanic`, `engineer`, `specialist` and `debugger`, so that the file sets the model and not the prompt. (2026-12-23)
- Three skills: `develop`, `author`, `my-voice`. The rules are inside `develop`. (2026-12-23)
- caveman `ultracave`, ponytail 5 `ultra` and rtk are always on, in the main session and in subagents. In Claude, the claude.ai account loads caveman and ponytail, and rtk installs with its own command. In Antigravity, all three install with their own commands. No script here. The project settings set the levels, and the skills stop when a tool is off. Cost: no work in a session where an install failed. (2026-12-23, changed 2026-12-26)
- The claude.ai account holds the three skills, so chats, containers and signed-in terminals load one copy. Only a session of this repository also loads its own. Cost: an upload by hand after each change. The four agents are an optional copy, because `develop` can set the model itself. (2026-12-23)
- The approved plan covers the push and the pull request. The user merges. (2026-12-23)
- Tests may come after the code. Only a bug fix needs a test that failed first. Risk: a test can repeat the code, so the review asks if it fails when the code is wrong. (2026-12-23)
- History is in each repository: this file and `docs/plans/`. No tickets: one person works here. (2026-12-23)
- `author` keeps only house style. The Finops MCP server serves the figure and design rules. (2026-12-23)

## Next

- Run `develop` in Antigravity with a signed-in account. Only the plugin check and the install are proven.
- Move each project off the old plugin on the day this reaches `main` (README).
- Settings do not match the approvals yet: a push still asks for permission.

## Changes

- 2026-12-26 Claude takes caveman and ponytail from the claude.ai account. The setup script installs only rtk.
- 2026-12-23 The setup guide takes the skills from the claude.ai account and no longer copies them.
- 2026-12-23 Skill headers name the triggers, the needs and the version.
- 2026-12-23 Folders for Claude and Gemini, four agents, setup guide. [Plan](plans/2026-12-23-two-platforms.md)
- 2026-12-23 Three skills replace the plugin. [Plan](plans/2026-12-23-three-skills.md)
- Before 2026-12-23: see the git history of `docs/changes/`.
