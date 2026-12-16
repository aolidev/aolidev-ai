# aolidev-ai for Google Antigravity

Branch `gcp` is the Antigravity build of the plugin. Branch `main` is the Claude Code build. The two builds have the same agents, skills, rules and hooks. Only the format and the models change.

## Install

`agy plugin install <url>` takes no branch, so it installs `main`. Use the setup script on branch `gcp`:

```bash
curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/gcp/agy-setup.sh | sh
```

```bash
curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/gcp/agy-setup.sh | sh -s -- --project .
```

- With no option, the script clones `gcp` into `~/.gemini/config/plugins/aolidev-ai`, for all projects.
- With `--project <folder>`, it clones into `<folder>/.agents/plugins/aolidev-ai`, for that project only.
- It runs no third-party code. It prints the dependency installs for you to run, each from the INSTALL.md of its own repository:

```bash
agy plugin install https://github.com/DietrichGebert/ponytail
```

```bash
npx -y github:JuliusBrussee/caveman -- --only antigravity-cli
```

```bash
curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | RTK_VERSION=v1.4.0 sh && rtk init -g --agent antigravity --auto-patch
```

- caveman and ponytail install the default branch of their repository. `agy plugin install` cannot pin a version.
- Run the script again to update. The update is fast-forward only. Local edits in the plugin folder stay, and the script says so. If a local edit blocks the update, the script stops: remove the folder and run it again.

Then connect Composio (Linear, GitHub, Firecrawl) as an MCP server in Antigravity.

## What changes on `gcp`

| Claude Code (`main`) | Antigravity (`gcp`) |
| --- | --- |
| `.claude-plugin/plugin.json` | `.antigravity-plugin/plugin.json` (`name`, `version`, `description`) |
| rtk, caveman and ponytail install from their own kits | the same: `agy-setup.sh` prints the Antigravity install of each kit |
| `inject.py` adds the team rules at session and subagent start | `rules/AGENTS.md`, always on. Subagents inherit it |
| `hooks/hooks.json`, PreToolUse on `Bash` | root `hooks.json`, matcher `run_command\|manage_task` |
| PreToolUse on `WebFetch\|WebSearch` | matcher `search_web\|browser_.*` |
| PreToolUse on the Composio execute tool | matcher `call_mcp_tool\|mcp_.*` |
| hook output `permissionDecision` | `{"decision": "deny" or "ask", "reason": ...}` |
| agent models (Claude) | tiers: `pro` for architect, debugger, reviewer; `flash` for design-import; `inherit` for the others |
| agent `effort`, `maxTurns`, `color`, `memory`, `disallowedTools` | none: dropped. `tools` is an allowlist |
| skill `when_to_use`, `allowed-tools` | `when_to_use` goes into `description`; `allowed-tools` is dropped |
| skill `user-invocable: false` | `disable-slash-command: true` |
| `/develop`, `/author` | the same: every skill is `/<name>` |
| `claude plugin eval` | no eval runner. The hook cases run as unit tests in the Antigravity input format |

`hooks/agy.py` converts the Antigravity hook input into the Claude Code input and runs the same hook script. No hook logic is copied. When it cannot read an input, a hook that fails closed (git_guard, push_gate) denies, and the other hooks ask. Claude Code would let such a call through to an open hook; asking is safer than letting a call pass that no hook could check. When a hook that fails open has an error of its own, the call goes through, as in Claude Code.

## Files on `gcp` that a script writes

Never edit these by hand. Run `python3 scripts/agy_build.py`:

- `agents/*.md`, from the Claude agents on `main`
- `skills/*/SKILL.md` (the frontmatter, and the Claude tool words in the body: Skill `x` becomes the `x` skill, because Antigravity has no Skill tool)
- `rules/AGENTS.md`, from `CLAUDE.md`

## Release

Every release of `main` goes to `gcp`:

1. On `gcp`, run `sh scripts/agy_sync.sh`. It merges `main`, writes the generated files again, and runs the tests. It stops before the commit. If a file that is not generated has a conflict, it stops and names the file.
2. Read `git diff --cached`, then commit.
3. Set `version` in `.antigravity-plugin/plugin.json` to the version on `main`. A test fails until it matches.
4. Tag `main` as `vX.Y.Z` and `gcp` as `vX.Y.Z-gcp`.

## Gaps

- Cloud VMs (Remote Agents) load no local plugin. They get only the repository `AGENTS.md` and `.agents/skills`. The agents and hooks do not run there until the plugin is in an Antigravity marketplace.
- Page reads can go through the built-in browser subagent. web_guard refuses `search_web` and `browser_*` calls, but the docs do not say if the browser subagent's own calls reach a plugin hook. `rules/AGENTS.md` also tells the agent to use Firecrawl through `call_mcp_tool`.
- rtk brings its own Antigravity hook (`rtk init -g --agent antigravity`). It has not run in a real Antigravity app.
- `rules/AGENTS.md` asks for caveman `ultracave` and ponytail `ultra`. The caveman plugin's own Antigravity rule is fixed text at its default mode, and ponytail has no hooks on Antigravity, so a level does not persist. Which mode the model follows is not proven.
- `agy plugin validate --strict` did not run: `agy` was not available where this build was made. No part of this build has run in a real Antigravity app.
