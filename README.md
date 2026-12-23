# aolidev-ai

Three skills for coding agents. No plugin, no custom agents, no custom hooks.

| Path | What |
| --- | --- |
| `.claude/skills/develop/` | A code change, from request to pull request, and the rules for code. |
| `.claude/skills/author/` | Published content, from brief to saved draft. |
| `.claude/skills/my-voice/` | The writing style of both. |
| `docs/history.md`, `docs/plans/` | The memory of the project. Agents read `history.md` first. |
| `.claude/settings.json` | Planning model, plans folder and permission rules. |
| `docs/changes/` | Older history. |

## How it runs

Describe the change. Claude starts `develop` by itself: plan, build, test, review, ship. You approve the plan, and you merge. For content, Claude starts `author`: you accept the brief and the visuals, and you publish. If a skill does not start, type `/develop` or `/author`.

caveman `ultracave`, ponytail 5 `ultra` and rtk are always on, also in subagents. The hooks of the tools start them in every session and agent, `.claude/settings.json` sets the levels, and both workflow skills stop when one is off.

## Set up

**1. Skills.** Upload each folder of `.claude/skills/` as a zip at https://claude.ai/customize/skills/yours. The skills then load in cloud and local sessions. Upload a skill again after it changes.

**2. Tools.** Put these three lines in the setup script of each cloud environment. Each takes the newest release. In a setup script, end each line with `|| true`, because a line that fails can stop the session.

```sh
curl -fsSL https://github.com/rtk-ai/rtk/releases/latest/download/rtk-x86_64-unknown-linux-musl.tar.gz | tar xz -C /usr/local/bin rtk && rtk init -g --agent claude --auto-patch && rtk --version
claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman
claude plugin marketplace add DietrichGebert/ponytail && claude plugin install ponytail@ponytail
```

On a computer, run the last two lines once. Install rtk on a Mac with `brew install rtk && rtk init -g --agent claude`.

**3. Levels.** Set `CAVEMAN_DEFAULT_MODE=ultracave` and `PONYTAIL_DEFAULT_MODE=ultra` as variables of the cloud environment, or under `env` in `~/.claude/settings.json` on a computer.

## Set up a project

1. Copy `.claude/settings.json`.
2. Write an `AGENTS.md` with the install, check and run commands. If the repository has a `CLAUDE.md`, add the line `@AGENTS.md` to it.
3. In GitHub, protect `main` and make the test check required.

## Move a project off the old plugin

Do this before the plugin leaves `main`, because a new machine cannot install it after that.

1. Upload the skills.
2. In each cloud setup script, replace the `install.sh` line with the lines above. After the merge that file is gone, and the old line does nothing and shows no error.
3. In the project's `.claude/settings.json`, remove `aolidev-ai` from `enabledPlugins` and `extraKnownMarketplaces`.
4. In the project's rules, remove the prefix `aolidev-ai:` from skill names, and each reference to an agent or hook of the plugin.
5. On a computer: `claude plugin uninstall aolidev-ai@aolidev-ai`, then `claude plugin marketplace remove aolidev-ai`.
