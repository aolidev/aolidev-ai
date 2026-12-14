# Draft: one install path

Source: https://code.claude.com/docs/en/plugins-reference (`dependencies`, `hooks`, `${CLAUDE_PLUGIN_DATA}`, `experimental.evals`), read 2026-12-14.

## How a session gets everything

1. Claude Code opens a repo. The repo's `.claude/settings.json` names the `oa-agents` marketplace and enables `oa-agents@oa-agents`. Local: Claude Code asks once to trust and install. Cloud: the same file installs it in the container.
2. `oa-agents` declares `caveman` and `ponytail` as dependencies. They are enabled with it.
3. The `oa-agents` SessionStart hook `ensure_tools.py` checks for rtk. If rtk is missing, it installs it into `${CLAUDE_PLUGIN_DATA}/bin` and adds that folder to `PATH` through `CLAUDE_ENV_FILE`.
4. The hooks in `oa-agents` run from then on: rtk rewrite, guards, rule cards.

Composio stays a claude.ai connector. A plugin cannot hold its key. The boot status reports `Composio missing` when it is not connected.

## `oa-agents/.claude-plugin/plugin.json`

```json
{
  "name": "oa-agents",
  "version": "3.0.0",
  "description": "Agentic SDLC for Claude Code: stage skills, agents with their rules, and hooks that enforce them.",
  "author": { "name": "Oliver Assad" },
  "repository": "https://github.com/aolidev/oa-agents",
  "license": "UNLICENSED",
  "keywords": ["sdlc", "agents", "hooks", "review", "testing"],
  "engines": { "claude-code": ">=2.1.323" },
  "dependencies": ["caveman@caveman", "ponytail@ponytail"],
  "hooks": "./hooks/hooks.json",
  "network": { "hosts": ["github.com", "raw.githubusercontent.com"] },
  "experimental": { "evals": "./evals" }
}
```

## `oa-agents/.claude-plugin/marketplace.json`

```json
{
  "name": "oa-agents",
  "owner": { "name": "Oliver Assad" },
  "plugins": [{ "name": "oa-agents", "source": "./", "description": "Agentic SDLC for Claude Code." }]
}
```

The `caveman` and `ponytail` marketplaces must be known for the dependency to resolve. The project settings name all three.

## `finops-how/.claude/settings.json` (the part that installs)

```json
{
  "extraKnownMarketplaces": {
    "oa-agents": { "source": { "source": "github", "repo": "aolidev/oa-agents" } },
    "caveman": { "source": { "source": "github", "repo": "JuliusBrussee/caveman" } },
    "ponytail": { "source": { "source": "github", "repo": "DietrichGebert/ponytail" } }
  },
  "enabledPlugins": { "oa-agents@oa-agents": true },
  "env": {
    "CAVEMAN_DEFAULT_MODE": "ultracave",
    "PONYTAIL_DEFAULT_MODE": "ultra"
  }
}
```

The hooks now in this file (`rtk hook claude`, `rtk-path-guard.ts`, `docs-first.ts`, the SubagentStart cards) move to the plugin. Only project hooks stay here.

## `finops-how/.claude/project.json` (new, read by the plugin hooks)

```json
{
  "source": ["packages/*/src/**", "apps/*/src/**", "scripts/**"],
  "tests": ["**/*.test.ts", "**/*.spec.ts", "e2e/**"],
  "format": "bunx prettier --write {file}",
  "lint": "bunx eslint {file}",
  "check": "bun run check && bun run typecheck && bun run test:affected"
}
```

One file of project facts for the hooks. A key that is missing turns its hook off for that project.

## `hooks/ensure_tools.py` (outline)

```
if shutil.which("rtk"): exit 0
download rtk install script from raw.githubusercontent.com/rtk-ai/rtk/master/install.sh
run it with RTK_INSTALL_DIR=${CLAUDE_PLUGIN_DATA}/bin
append  PATH=${CLAUDE_PLUGIN_DATA}/bin:$PATH  to $CLAUDE_ENV_FILE
print one stderr line on failure, exit 0 (the boot status then shows rtk missing)
```

## Removed

`install.sh`, `cloud-setup.sh`, `.agents/environment.json`, `gemini-extension.json`, `MODELS.md`. The README install section becomes: add the three lines above to the project settings.

## Open points to prove in T1

- The cloud network allows `raw.githubusercontent.com` (the rtk installer). If not: ship the rtk binary download URL in `network.hosts` and ask to allow it.
- The `RTK_INSTALL_DIR` name. Read it from the rtk install script with Firecrawl before writing `ensure_tools.py`.
