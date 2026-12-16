# Brief: port a Claude Code plugin to a Google Antigravity plugin

Source: official docs at `antigravity.google/docs`, scraped 2026-12-16 with Firecrawl. Versions named in the docs: Antigravity App `v2.39.0+` (Agent Plugins 1.1.0 hooks), CLI `agy` `v1.5.22+`. Every snippet below is copied from the page named above it. Where two pages disagree, both are given.

Short cut: `agy plugin import /path/to/my-claude-plugin` converts a Claude Code plugin: it "Converts `.claude-plugin/plugin.json` into a native `plugin.json` manifest", copies `skills/`, migrates `.mcp.json`, and "Translates supported hook events and tool matchers into `hooks.json`" ([migration/claude-code](https://antigravity.google/docs/migration/claude-code)). Use it for a first draft, then check each item below.

## 1. Plugin manifest

URL: https://antigravity.google/docs/build-plugins/

- Path: `<plugin-root>/plugin.json`, or `<plugin-root>/.antigravity-plugin/plugin.json` "for multi-provider repositories that also ship `.claude-plugin/plugin.json`" (it takes precedence). Component folders stay at `<plugin-root>`.
- Schema requires only `name` (kebab-case). `version` is required for Marketplace, optional locally. `additionalProperties: false`.

```
{
     "$schema": "https://antigravity.google/schemas/v1/plugin.json",
     "name": "my-first-plugin",
     "displayName": "My First Plugin",
     "version": "1.0.0",
     "description": "Starter plugin that greets the user in Antigravity."
}
```

Allowed keys: `$schema, name, displayName, description, version, disabled, logo, suggestedPrompts, skills, author, homepage, repository, license, keywords, extensions`.

- Namespacing: skill is `/<skill-name>` ("Exposed as `/<name>` in chat"). An imported Claude plugin shows `/release-tools:deploy-check` ([migration/claude-code](https://antigravity.google/docs/migration/claude-code)). MCP servers: "`<plugin-name>_<server-key>`".
- Dependencies on other plugins (caveman, ponytail): **no equivalent**. No `dependencies` key; schema rejects extra keys. Closest: an agent's frontmatter `plugins: [...]` path list (section 2), or install each plugin separately.
- Hooks are not declared in the manifest. Antigravity reads `<plugin-root>/hooks.json` (not `hooks/hooks.json`; that one gets a validator warning).

## 2. Agents / subagents

URLs: https://antigravity.google/docs/build-plugins/#subagents, https://antigravity.google/docs/subagents/

Path: `agents/<agent-name>.md` or `agents/<agent-name>/agent.md`.

```
---
name: code-auditor
description: Specialized subagent for security audits, static analysis, and code quality reviews.
tools:
  - read_file
  - run_command
  - send_message
subagent: true
mainAgent: false
model: pro
commandExecutionPolicy: sandbox
skills:
  - skills/security-checklist
---
# System Prompt
You are an expert security auditor and code reviewer. ...
```

Frontmatter keys: `name`, `description`, `tools`, `excludeDefaultComponents`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy` (`off|auto|eager|sandbox`), `mcpServers`, `skills`, `plugins`, `rules`, `agents`, `hooks`, `inheritMcp`, `inheritCustomizations`.

| Claude Code key | Antigravity |
| --- | --- |
| `name`, `description` | same |
| `tools` | `tools` allowlist. `send_message` always added unless `excludeDefaultComponents: true` |
| `disallowedTools` | **none**. Only an allowlist. Per MCP server: `disabledTools` in `mcp_config.json` |
| `model` | `model`: `"inherit"`, `"flash_lite"`, `"flash"`, `"pro"` (build-plugins). Subagents page lists only `inherit`, `flash`, `pro`. Tier names only, no model id |
| `effort` | **none** in frontmatter |
| `maxTurns` | **none** |
| `skills` (preload) | `skills: [skills/<name>]`, paths relative to the agent `.md`; `//` = repo root |
| `color` | **none** (importer "drops `model` and `color`") |

Tool names, from https://antigravity.google/docs/hooks/ and the import map in https://antigravity.google/docs/migration/claude-code:

| Claude Code | Antigravity |
| --- | --- |
| `Read`, `Glob`, `Grep` | `read_file` |
| `Edit`, `MultiEdit` | `edit_file` |
| `Write` | `write_file` |
| `Bash` | `run_command`, `manage_task` |
| `WebSearch`, `WebFetch` | `search_web` (no separate fetch tool listed; page reading is the built-in `browser` subagent) |
| MCP tool | `call_mcp_tool` (lazy, default) or `mcp_<server>_<tool>` (when `"eager": true`) |
| `Agent`/`Task` | `invoke_subagent` |

Known issue (subagents page): "Specifying an unmapped or misspelled tool name in the `tools` list may cause the subagent process to hang".

## 3. Skills

URLs: https://antigravity.google/docs/skills/, https://antigravity.google/docs/build-plugins/#agent-skills

Path: `skills/<skill-name>/SKILL.md`; `name` "must match the parent directory name".

```
---
name: deploy-service
description: >-
  Deploy and verify a service on Acme Cloud. Use when the user asks to
  deploy, roll out, or promote a service to staging or production.
---
```

- Slash command: every skill is `/<skill-name>` automatically. So `skills/develop/` gives `/develop`, `skills/author/` gives `/author`.
- `when_to_use`: **no field**. Put it in `description` (max 1,024 chars).
- `user-invocable: false` (model only): skills page: `disable-slash-command: true` "hides the skill from the `/` slash command menu ... while keeping the skill discoverable and usable by the agent". The reverse (only on `/`): build-plugins: `disable-model-invocation: true` "prevents automatic model invocation so the skill runs only when invoked explicitly via `/<name>`".
- Limits: SKILL.md body over 24,000 bytes is truncated when preloaded; all skill descriptions share a 20,000-token budget with subagents and MCP tools.

## 4. Rules (team rules at session start)

URL: https://antigravity.google/docs/build-plugins/#rules

- `rules/AGENTS.md` (or `rules/GEMINI.md`): "Loaded automatically as an **always-on** rule whenever the plugin is enabled (no YAML frontmatter required)." This replaces injecting team rules from a SessionStart hook.
- Named rules: `rules/<name>.md` with `trigger: always_on | model_decision | glob | manual`.
- Limits ([rules](https://antigravity.google/docs/rules/)): 24,000 bytes per file (truncated); 20,000-token budget for all always-on rules, then the largest are demoted to pointers.
- Subagents inherit rules unless `inheritCustomizations: false`.

## 5. Hooks

URLs: https://antigravity.google/docs/hooks/, https://antigravity.google/docs/build-plugins/#lifecycle-hooks, https://antigravity.google/docs/build-plugins/#portable-hooks-hooksjson-110

Two formats. Choose one per plugin.

### 5a. Native `hooks.json` (has matchers and `ask`)

Top level: named hook groups. `PreToolUse`/`PostToolUse` take `{matcher, hooks}`; `SessionStart`, `PreInvocation`, `PostInvocation`, `Stop` take a flat array.

```
{
  "policy-guard": {
    "enabled": true,
    "PreToolUse": [
      {
        "matcher": "run_command|edit_file",
        "hooks": [
          {
            "type": "command",
            "command": "node ./scripts/policy.mjs",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

- Events: `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`.
- Matcher: regex on tool name. `"run_command"` (shell), `"search_web"` (web), `"call_mcp_tool|mcp_.*"` (MCP), `""`/`"*"` all.
- A specific MCP tool: lazy calls all arrive as `call_mcp_tool`; the script must read `toolCall.args.ServerName` and `toolCall.args.ToolName`. Or mark the tool `"eager": true` and match `mcp_<server>_<tool>`.
- Script contract: cwd is `<plugin-root>`; JSON on stdin (camelCase); exit `0` and print JSON. Non-zero exit, timeout or bad JSON fails open. Checklist: use "relative script paths (`./scripts/...`) rather than `${PLUGIN_ROOT}`". Python: `"command": "python3 ./scripts/guard.py"`.
- stdin fields: `toolCall.{id,name,args}`, `conversationId`, `rootConversationId`, `workspacePaths`, `cwd` (project dir), `hookEventName`, `modelName`, `lastUserInput`, `transcriptPath`.
- Deny with reason (PreToolUse): `{"decision": "deny", "reason": "..."}`.
- Ask: `{"decision": "ask", "reason": "Requires confirmation for test execution."}` or `"force_ask"` (ignores cached grants).
- Add context (SessionStart / PreInvocation):

```
{
  "injectSteps": [
    {
      "systemMessage": {
        "systemMessage": "Environment initialized for workspace /workspace/project"
      }
    }
  ]
}
```

- SessionStart matcher (`startup|resume|clear|compact|fork`): **no equivalent**. "N/A (matcher ignored)"; fires once per new conversation. No source field in stdin.
- SubagentStart: **no event**. Closest: `PreInvocation` with `invocationNum == 0` and `conversationId != rootConversationId` (subagent), return `injectSteps`. Simpler: put the context in `rules/AGENTS.md`; subagents inherit rules.

### 5b. Portable Agent Plugins 1.1.0 `hooks.json` (App `v2.39.0+`)

Needs `plugin.json` `$schema` = `https://agent-plugins.org/schemas/1.1.0/plugin.schema.json`.

Shape: `{"$schema": ".../1.1.0/hooks.schema.json", "hooks": {"PreToolUse": [{"command": "./scripts/guard-tool.sh"}]}}`.

- Events: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`. snake_case stdin (`tool_name`, `tool_input`, `cwd`, `session_id`).
- **No `matcher`**: tool hooks run for all tools; filter on `tool_name` in the script.
- Output: `{"decision": "deny", "reason": "..."}` or `{"decision": "allow"}`; `{"additional_context": "..."}` on SessionStart, UserPromptSubmit, PostToolUse. **No `ask`.**
- SessionStart "Does not run for subagents or workflow workers."
- Env: `PLUGIN_ROOT`, `PLUGIN_DATA` exported; `${PLUGIN_ROOT}` expanded in `args`; 30 s timeout.

Pick 5a: it keeps `ask` and the per-tool matchers.

## 6. MCP servers in a plugin

URL: https://antigravity.google/docs/build-plugins/#mcp-servers

File `<plugin-root>/mcp_config.json` (native) or `mcp.json` (Agent Plugins schema). `.mcp.json` is ignored.

```
{
  "mcpServers": {
    "my-local-mcp-server": {
      "command": "python3",
      "args": ["${PLUGIN_ROOT}/scripts/mcp_server.py"],
      "env": {
        "CACHE_DIR": "${PLUGIN_DATA}/cache"
      }
    }
  }
}
```

Remote: `"url"` (or `"serverUrl"`) plus `headers`; credentials via `variables: [{name, title, description, link}]` referenced as `${NAME}`. Server runs as `<plugin-name>_<server-key>`. Per-server `enabledTools`, `disabledTools`, `tools.<name>.eager` ([mcp](https://antigravity.google/docs/mcp/)).

## 7. Install, pin, enable, cloud VM

URLs: https://antigravity.google/docs/plugins/, https://antigravity.google/docs/marketplace/, https://antigravity.google/docs/remote-agents/

```
agy plugin validate --strict ./my-plugin
agy plugin install https://github.com/<owner>/<repo>
agy plugin enable <plugin-name>
```

- Pin a tag or branch: **not documented**. Only the bare repo URL form is shown.
- Per workspace: drop the plugin folder in `.agents/plugins/` at the workspace root ("activates only when working in that project"). Global: `~/.gemini/config/plugins/`. Enable/disable is per install, not per workspace.
- Plugin marketplace of your own (Claude `marketplace.json`): **not documented**. Marketplaces are `antigravity-plugins-official` and `antigravity-plugins-partners` (partner intake form).
- Cloud VM (Remote Agents): repo setup in `<repo>/.agents/environment.json`: `{"install": "<command>"}` plus optional `"terminals": [{"name": "<tab>", "command": "<command>"}]`. Project setup script runs after it at `/home/antigravity/env-setup.sh`. `/env-setup` drafts it.
- Remote Agents do **not** load locally installed plugins: "MCP servers, plugins, and agent skills installed only on your local machine" are unsupported. They load repo `AGENTS.md`/`GEMINI.md`, repo `.agents/skills`, uploaded personal skills and Marketplace plugins only.

## 8. Models

URL: https://antigravity.google/docs/models/ (and [business/models](https://antigravity.google/docs/business/models/) for ids, from a Firecrawl search result)

Models: Gemini 4 Neon (`gemini-4-neon`, 512K context, levels Low/Medium/High/Extra), Gemini 4 Carbon (`gemini-4-carbon`), Gemini 4 Hydrogen (`gemini-4-hydrogen`, all plans), Orchestrator (`gemini-pro-orchestrator`: planner Neon/Carbon/Claude Opus 5.5, executor Hydrogen/Neon/Claude Sonnet 5.5); Enterprise only: Gemini 4 Argon, 3.8 Flash, 3.7 Flash, 3.6 Flash, 3.1 Pro (`gemini-3.1-pro-preview`). Claude Sonnet 5.5 and Opus 5.5 on Pro/Ultra. CLI: `--model gemini-4-neon-xhigh`, `--effort xhigh`, `agy models`.

Subagent frontmatter takes tiers, not ids. Suggested map (which model a tier resolves to is not documented):

| Role | `model:` | Session-level pick |
| --- | --- | --- |
| deep planning | `pro` | Orchestrator, or Gemini 4 Neon Extra |
| judgement / writing | `pro` | Gemini 4 Neon or Carbon |
| building | `flash` or `inherit` | Gemini 4 Hydrogen |
| mechanical | `flash_lite` (build-plugins only) | Gemini 4 Hydrogen Low |

## Gaps

1. Plugin `dependencies` (caveman, ponytail): no field; install each plugin, or list them in agent `plugins:`.
2. Agent `disallowedTools`: no denylist; allowlist `tools` only (MCP: `disabledTools`).
3. Agent `effort`: no frontmatter key; thinking level is per session/CLI flag.
4. Agent `maxTurns`: none.
5. Agent `color`: none.
6. Agent `model` exact ids: tiers only (`inherit|flash_lite|flash|pro`); pages disagree on `flash_lite`.
7. Skill `when_to_use`: none; merge into `description`.
8. Hook SessionStart matcher `startup|resume|clear|compact|fork`: none; fires once per new conversation only.
9. Hook `SubagentStart`: none; closest is `PreInvocation` + `rootConversationId` check, or `rules/AGENTS.md`.
10. WebFetch as its own tool: none; `search_web` only, page reading via `browser` subagent.
11. MCP tool-name matcher: lazy MCP calls all match `call_mcp_tool`; script must check `ServerName`/`ToolName`, or make the tool eager.
12. Portable 1.1.0 hooks: no matcher, no `ask`; native format needed for both.
13. `${CLAUDE_PLUGIN_ROOT}` in hook commands: native hooks run with cwd = plugin root; use `./scripts/...`.
14. Install pinned to a git tag or branch: not documented.
15. Own marketplace / per-workspace enable flag: not documented; use `.agents/plugins/` for workspace scope.
16. Local plugins on cloud VM (Remote Agents): not loaded; only repo `AGENTS.md`, `.agents/skills`, uploads and Marketplace plugins.

## 9. Tool arguments and hook output (re-read 2026-12-16)

URL: https://antigravity.google/docs/hooks/ ("Supported tools", "PreToolUse", "Timeouts and failure behavior"). Firecrawl scrape of that page and of https://antigravity.google/docs/build-plugins/.

```
- **`run_command`**: Execute a shell command.
  - **Arguments**: `CommandLine`, `WaitMsBeforeAsync`, `IsDaemon` (optional), `BypassSandbox` (optional), `NotificationTimeoutSeconds` (optional), `toolSummary`
- **`manage_task`**: Interact with background tasks.
  - **Arguments**: `Action` (`'list'`, `'kill'`, `'status'`, `'send_input'`), `TaskId` (optional), `Input` (optional)
- **`call_mcp_tool`**: Call a default lazy-loaded MCP tool (MCP tools configured with `"eager": true` invoke `mcp_<server>_<tool>` directly instead).
  - **Arguments**: `ServerName`, `ToolName`, `Arguments`
```

- `manage_task` starts no command. It lists, kills or reads a background task, or with `send_input` writes `Input` to a running one (for example a shell started by `run_command` with `IsDaemon`). So `Input` is the only shell text it carries.
- Full tool list on that page: `read_file`, `write_file`, `edit_file`, `search_web`, `run_command`, `manage_task`, `schedule`, `call_mcp_tool`, `list_resources`, `read_resource`, `invoke_subagent`, `define_subagent`, `send_message`, `manage_subagents`, `ask_question`, `generate_image`. No browser tool is listed; the matcher examples include `"browser_.*"`.
- PreToolUse example stdin: `{"toolCall": {"id": "toolu_01", "name": "run_command", "args": {"CommandLine": "npm test", "WaitMsBeforeAsync": 5000}}, "stepIdx": 19, "hookEventName": "PreToolUse", "cwd": "/workspace/project", ...}`.
- PreToolUse `decision`: "Defaults to `"allow"` when omitted (for example, `{}` ...)". Values: `allow`, `auto_approve`, `deny`, `ask`, `force_ask`, `deny_unless_prior_grant`.
- Failure: "execution failures are logged and ignored so the agent continues as if the hook produced no output. Execution failures include a missing or non-executable binary, a non-zero exit code, a timeout, invalid JSON output, or an unrecognized `decision` string in `PreToolUse`." Default `timeout` is `30` seconds.
- SessionStart entries are a flat array of handlers: `"SessionStart": [{"type": "command", "command": "./scripts/init-env.sh"}]`.
