# aolidev-ai

Rules, skills and settings for coding agents. No plugin, no custom agents, no custom hooks.

| Path | What |
| --- | --- |
| `AGENTS.md` | The rules. Claude Code, Codex, Cursor and other agents read this file. |
| `.claude/skills/` | `develop` (code), `author` (content), `my-voice`, `article-structure`, `svg-figures`, `interactive-figures`. |
| `.claude/settings.json` | Model, plans folder and permission rules. |
| `docs/decisions.md`, `docs/plans/` | The memory of the project: choices and approved plans. |
| `docs/changes/` | Older history. |
| `scripts/install.sh` | Installs rtk, caveman and ponytail, and copies the rules. |

## How a change runs

Describe the change. Claude starts the skill `develop`: plan, build, test, review, ship. You approve the plan, the push and the merge.

## Set up a machine

Run the same line on a local machine and in the setup script of a cloud environment. It needs `node` and `claude`. It is safe to run again. It also removes the old `aolidev-ai` plugin.

```sh
curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/main/scripts/install.sh | bash
```

In a cloud setup script, put `RTK_INSTALL_DIR=/usr/local/bin` before `bash`, and end the line with `|| echo "install failed"`, because a failed setup script stops the session.

Upload each folder of `.claude/skills/` once at https://claude.ai/customize/skills/yours. The skills then load in cloud and local sessions. Upload a skill again after it changes.

## Move a project off the old plugin

Do this before the plugin leaves `main`, because a new machine cannot install it after that.

1. Upload the skills to the claude.ai account.
2. In the project's `.claude/settings.json`, remove `aolidev-ai` from `enabledPlugins` and `extraKnownMarketplaces`.
3. In its rules, remove the prefix `aolidev-ai:` from skill names, and remove each reference to an agent or hook of the plugin.
4. Do the steps in "Set up a project".

## Set up a project

1. Copy `.claude/settings.json`.
2. Write an `AGENTS.md` with the project's install, check and run commands. If the repository has a `CLAUDE.md`, add the line `@AGENTS.md` to it.
3. Copy `.github/workflows/ci.yml` and change the `test` job. Add the secret `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`.
4. In GitHub, protect `main` and make the `test` check required.
