# Draft: hooks

Source: https://code.claude.com/docs/en/hooks, read 2026-12-14. All hooks ship in `oa-agents/hooks/hooks.json`, so they run in every project that enables the plugin, in the main session and in every subagent. Each script is Python 3 (stdlib only) with a `test_<name>.py`. A hook that fails on its own error exits 0 and prints one stderr line (fail open). The exceptions are `push_gate.py` and `git_guard.py`, which fail closed.

Project facts come from `.claude/project.json` (see 01-install.md). A missing key turns that hook off.

## `hooks/hooks.json`

```json
{
  "hooks": {
    "SessionStart": [
      { "matcher": "startup|resume|clear|compact|fork", "hooks": [
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/ensure_tools.py\"", "timeout": 60 },
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/inject.py\" core" },
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/status.py\"", "timeout": 10 }
      ]}
    ],
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/inject.py\" card" } ] }
    ],
    "SubagentStart": [
      { "hooks": [ { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/inject.py\" subagent" } ] }
    ],
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [
        { "type": "command", "command": "rtk hook claude" },
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/git_guard.py\"" },
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/test_guard.py\"" },
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/push_gate.py\"" }
      ]},
      { "matcher": "Edit|Write|MultiEdit", "hooks": [
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/docs_first.py\"" },
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/fix_guard.py\"" }
      ]},
      { "matcher": "WebFetch|WebSearch", "hooks": [
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/web_guard.py\"" }
      ]},
      { "matcher": "mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL", "hooks": [
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/outward_ask.py\"" }
      ]}
    ],
    "PostToolUse": [
      { "matcher": "Edit|Write|MultiEdit", "hooks": [
        { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/format_on_save.py\"", "timeout": 30 }
      ]}
    ],
    "Stop": [
      { "hooks": [ { "type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/hooks/verify_reminder.py\"" } ] }
    ]
  }
}
```

## What each script does

| Script | Event | Decision | Rule |
| --- | --- | --- | --- |
| `ensure_tools.py` | SessionStart | none | Installs rtk when missing (01-install.md). |
| `inject.py core` | SessionStart | context | Injects the team core (`CLAUDE.md` of the plugin). Runs again after compact, resume, clear and fork. |
| `inject.py card` | UserPromptSubmit | context | Injects at most 8 lines: modes and levels, rtk, Composio and Firecrawl, the active change and its stage (read from `docs/changes/*/plan.md` of the branch). |
| `inject.py subagent` | SubagentStart | context | Injects the team core plus `CAVEMAN MODE ACTIVE — mode: ultracave` and `PONYTAIL MODE ACTIVE — level: ultra` lines, so agents with no preload still get them. |
| `status.py` | SessionStart | context | Boot status, as today. Adds rtk path and plugin version. Drops the Gemini lines. |
| `rtk hook claude` | PreToolUse Bash | rewrite | rtk token filter. |
| `git_guard.py` | PreToolUse Bash | deny | Absolute tool path (`/usr/bin/git`). `--no-verify`, `LEFTHOOK=0`, `git push --force`, `git commit` on `main` or `dev`, `git push` to `main`. Ports `rtk-path-guard.ts`. |
| `test_guard.py` | PreToolUse Bash `git commit` | deny | Staged files match `source` and no staged file matches `tests`. Bypass: the commit message has `no-test: <reason>`. The reviewer sees the reason. |
| `push_gate.py` | PreToolUse Bash `git push`, `gh pr create`, Composio PR create | deny | Needs `docs/changes/<slug>/verdicts/*.md` with `SHA: <HEAD>` and `GATE: PASS` for HEAD. The reason names the missing check and says: run `/verify`. |
| `docs_first.py` | PreToolUse Edit/Write | deny | A file that matches `source` needs a brief in `docs/changes/<slug>/briefs/` (Firecrawl URLs) or a plan line `docs: none (<reason>)`. Ports `docs-first.ts`. |
| `fix_guard.py` | PreToolUse Edit/Write | deny | The ticket in `plan.md` has `kind: fix`, and the file matches `tests` and exists on the base branch. Only new test files may be written. |
| `web_guard.py` | PreToolUse WebFetch/WebSearch | deny | Reason: use Firecrawl through Composio. |
| `outward_ask.py` | PreToolUse Composio execute | ask | The tool slug is a write to GitHub (merge, push, PR, comment), Linear (create, update) or a deploy tool. |
| `format_on_save.py` | PostToolUse Edit/Write | block (feedback) | Runs `format` then `lint` on the file. Lint errors go back to Claude with exit 2. |
| `verify_reminder.py` | Stop | block once | Main session only. Source changed since the last verdict SHA and no `/verify` ran: block once with "run /verify or say why not". A marker file stops a loop. |

## Removed from finops-how `.claude/settings.json`

`rtk hook claude`, `rtk-path-guard.ts`, `docs-first.ts`, the SubagentStart echo, the ACCESS.md cat. `subagent-memory.ts` stays (local only). The Bun scripts and their tests are deleted after the plugin versions pass the same cases.
