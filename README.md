# aolidev-ai

Skills and agents for two coding tools. `anthropic/` is for Claude Code. `gemini/` is for Google Antigravity, the tool that replaced Gemini CLI for personal accounts on June 18, 2026. Both folders give the same workflow.

| Path | What |
| --- | --- |
| `anthropic/skills/`, `gemini/skills/` | `develop` (a code change, from request to pull request), `author` (published content, from brief to draft), `my-voice` (writing style) |
| `anthropic/agents/`, `gemini/agents/` | `mechanic`, `engineer`, `specialist`, `debugger`. Each file sets the model. |
| `anthropic/settings.json`, `gemini/settings.json` | Permission rules. The Claude file also sets the model `fable`, turns on the plugins and sets their levels. |
| `gemini/rules/`, `gemini/plugin.json` | The always-on rule and the plugin file for Antigravity |
| `docs/history.md`, `docs/plans/` | Decisions and plans. Agents read `history.md` first. |

`.claude/` and `.agents/` hold links to the two folders, so both tools load the skills in this repository without an install.

Three tools are always on: caveman `ultracave` (short replies), ponytail `ultra` (small code) and rtk (short command output). `develop` and `author` stop when one is missing.

## Claude: computer

1. Install Claude Code and sign in.
2. Install rtk. On a Mac:

   ```bash
   brew install rtk && rtk init -g --agent claude && rtk --version
   ```

3. Install caveman and ponytail:

   ```bash
   claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman
   claude plugin marketplace add DietrichGebert/ponytail && claude plugin install ponytail@ponytail
   ```

4. Install the skills and agents. Run it again to update them:

   ```bash
   rm -rf /tmp/aolidev-ai && git clone --depth 1 https://github.com/aolidev/aolidev-ai /tmp/aolidev-ai && mkdir -p ~/.claude && cp -r /tmp/aolidev-ai/anthropic/skills /tmp/aolidev-ai/anthropic/agents ~/.claude/
   ```

5. Set the levels in `~/.claude/settings.json`:

   ```json
   { "env": { "CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra" } }
   ```

6. Connect Firecrawl, and the Finops MCP server for `author`, at https://claude.ai/customize/connectors.

## Claude: cloud containers

A container starts empty, so its setup script installs everything. Do this once for each environment.

1. Open the environment settings on claude.ai/code.
2. Paste this as the setup script. A line that fails prints its name and does not stop the session.

   ```bash
   curl -fsSL https://github.com/rtk-ai/rtk/releases/latest/download/rtk-x86_64-unknown-linux-musl.tar.gz | tar xz -C /usr/local/bin rtk && rtk init -g --agent claude --auto-patch || echo "rtk failed"
   claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman || echo "caveman failed"
   claude plugin marketplace add DietrichGebert/ponytail && claude plugin install ponytail@ponytail || echo "ponytail failed"
   rm -rf /tmp/aolidev-ai && git clone --depth 1 https://github.com/aolidev/aolidev-ai /tmp/aolidev-ai && mkdir -p ~/.claude && cp -r /tmp/aolidev-ai/anthropic/skills /tmp/aolidev-ai/anthropic/agents ~/.claude/ || echo "aolidev-ai failed"
   ```

3. Add the variables `CAVEMAN_DEFAULT_MODE=ultracave` and `PONYTAIL_DEFAULT_MODE=ultra`.
4. Allow network access to `github.com`, `raw.githubusercontent.com` and `release-assets.githubusercontent.com`, or use full access.
5. Start a new session and type `/develop`. The skill checks the three tools first.

For chats on claude.ai, upload each folder of `anthropic/skills/` as a zip at https://claude.ai/customize/skills/yours. Upload it again after a change.

## Gemini: computer

1. Install Antigravity CLI, then run `agy` once and sign in:

   ```bash
   curl -fsSL https://antigravity.google/cli/install.sh | bash
   ```

2. Install rtk (`brew install rtk` on a Mac), then connect it:

   ```bash
   rtk init -g --agent antigravity
   ```

3. Install caveman and ponytail:

   ```bash
   npx -y github:JuliusBrussee/caveman -- --only antigravity-cli
   agy plugin install https://github.com/DietrichGebert/ponytail
   ```

4. Install this repository as a plugin:

   ```bash
   rm -rf /tmp/aolidev-ai && git clone --depth 1 https://github.com/aolidev/aolidev-ai /tmp/aolidev-ai && agy plugin install /tmp/aolidev-ai/gemini
   ```

5. Copy the `permissions` block of `gemini/settings.json` into `~/.gemini/antigravity-cli/settings.json`.
6. Connect Firecrawl and the Finops MCP server with `agy mcp add`.
7. Check with `agy plugin list`: it shows aolidev-ai, caveman, ponytail and rtk.

## Gemini: cloud containers

Google's cloud containers (Remote Agents) do not load the plugins of your computer. They load `AGENTS.md` and `.agents/skills/` from the project, and skills that you upload.

1. In the Antigravity App, open **Plugins** > **Skills** and add the folders `develop`, `author` and `my-voice` from `gemini/skills/`. Add `ultracave` and `ponytail` from `~/.gemini/config/plugins/`.
2. Copy the text of `gemini/rules/tools.md`, without its first block, into the `AGENTS.md` of the project.
3. In **Project Settings** > **Environment** > **Setup script**, install rtk:

   ```bash
   mkdir -p ~/.local/bin && curl -fsSL https://github.com/rtk-ai/rtk/releases/latest/download/rtk-x86_64-unknown-linux-musl.tar.gz | tar xz -C ~/.local/bin rtk
   ```

This part follows Google's documentation and is not tested.

## What is the same, and what is not

| | Claude Code | Antigravity |
| --- | --- | --- |
| Skills, and `/develop`, `/author` | same | same |
| Plan and approval | plan mode | `/plan` |
| Parallel agents, own worktree | `isolation: worktree` | workspace option `branch` |
| Models: small, normal, hard, last try | `sonnet` low, `sonnet`, `opus`, `fable` | `flash_lite`, `flash`, `pro`, `pro` |
| Code review | `/code-review` | a `specialist` agent with `ponytail-review` |
| Security review | `/security-review` | a `specialist` agent |
| Start of caveman and ponytail | hooks, in each session and agent | the always-on rule, which the model follows |
| rtk | hook | hook on the computer, not documented in the cloud |
| Block on `--force` and `--no-verify` | after `git push` or `git commit`, at any later place | only directly after `git push` or `git commit` |

The permission rules stop mistakes, not every form of a command. `git push origin main -f`, `git push origin +main`, `git -C . push --force` and `git commit -n` pass the block. The ruleset on `dev` and `main` in GitHub is the real protection.

## Set up a project

1. Claude: merge `anthropic/settings.json` into `.claude/settings.json`. Leave out `model` to keep the model of the project.
2. Write an `AGENTS.md` with the install, check and run commands. Claude also needs a `CLAUDE.md` with the line `@AGENTS.md`.
3. In GitHub, create `dev`, make it the default branch, and protect `dev` and `main`: pull request only, with the test check required. Conversations then start on `dev`, and cannot push to it.

## Change a skill

Change it in both folders. `my-voice`, the reference files, the agent texts, and the sections "Rules", "Names" and "Start from dev" of `develop` must stay identical. A test checks this:

```bash
pip install pytest pyyaml
python3 -m pytest .claude/skills scripts -q
```

The header of a skill has only the six fields that claude.ai accepts. One other field, such as `when_to_use` or `model`, stops the upload:

| Field | Rule here |
| --- | --- |
| `name` | The same as the folder. It is also the command. |
| `description` | What it does, when to use it, when not. The tool picks the skill on this text alone. 1,024 characters at most. |
| `compatibility` | What the skill needs to run. 500 characters at most. |
| `allowed-tools` | Tools that run without a permission prompt. Reads only, never a write or a push. Claude only. |
| `metadata` | `author`, `version` and `repository`, all text. Raise `version` in both folders with each change. |
| `license` | Not set, because this repository has no license yet. |

Then run the install line again on each computer. A cloud container gets the new version when it is built again.

## Move a project off the old plugin

Prepare steps 1 to 3 on a branch or in a note, then do them on the same day as the merge of this version into `main`. Before the merge, the install line finds no skills. After it, the plugin is gone.

1. Replace the `install.sh` line in each cloud setup script with the setup script above.
2. In the project's `.claude/settings.json`, remove `aolidev-ai` from `enabledPlugins` and `extraKnownMarketplaces`.
3. In the project's rules, remove the prefix `aolidev-ai:` from skill names, and each reference to an agent or hook of the plugin.
4. On a computer: `claude plugin uninstall aolidev-ai@aolidev-ai`, then `claude plugin marketplace remove aolidev-ai`.
