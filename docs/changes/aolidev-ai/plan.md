# Plan: aolidev-ai, and a Google Antigravity variant

Status: accepted by the operator, D1 to D4 as written. Tickets: T1 REC-2198, T2 REC-2196, T3 REC-2195, T4 REC-2197, T5 REC-2202, T6 REC-2200, T7 REC-2201, T8 REC-2199, T9 REC-2209. Intent: [intent.md](intent.md). Antigravity facts: [briefs/antigravity.md](briefs/antigravity.md) (official docs, 2026-12-16).

## Decisions for the operator

- **D1. Version.** The rename breaks every install and every `oa-agents:` reference, so `main` becomes 5.0.0. `gcp` carries the same version with a `-gcp` tag (`v5.0.0-gcp`).
- **D2. Models on `gcp`.** Antigravity agent files take a tier, not a model id. Map:

  | Agent | Claude on `main` | Antigravity `model:` | Why |
  | --- | --- | --- | --- |
  | architect, debugger | fable | `pro` | deep planning, root cause |
  | reviewer | opus | `pro` | judgement |
  | engineer, tester, visual, writer | sonnet | `inherit` | building: the session model the operator picks (Gemini 4 Hydrogen or Neon) |
  | design-import | haiku | `flash` | mechanical |

  `flash_lite` is left out: one docs page lists it, the other does not.
- **D3. Install of `gcp`.** `agy plugin install <github url>` takes no branch, so it would install `main` (the Claude plugin). `gcp` ships a setup script that clones branch `gcp` into `~/.gemini/config/plugins/aolidev-ai` (all projects) or `.agents/plugins/aolidev-ai` (one project). Antigravity cloud VMs load no local plugin: they load only the repository `AGENTS.md` and `.agents/skills`. So a cloud VM gets the rules and skills, not the agents and hooks. This is a gap until the plugin is in an Antigravity marketplace.
- **D4. Keeping `gcp` one to one.** Every release merges `main` into `gcp`. Only the files that differ by runtime are edited on `gcp` (list in T6). The hook logic stays one shared file per hook; a small adapter turns Antigravity input and output into the shared form, so a hook fix on `main` reaches `gcp` with the merge. A branch ruleset for `gcp` (no force-push, no delete) is the operator's to set.

## What is the same and what changes on `gcp`

| Claude Code (`main`) | Antigravity (`gcp`) |
| --- | --- |
| `.claude-plugin/plugin.json`, `marketplace.json` | `.antigravity-plugin/plugin.json` (`name`, `version`, `description`) |
| `dependencies`: caveman, ponytail | no such field: the setup script installs them, or the mode rules are in `rules/AGENTS.md` |
| `inject.py` SessionStart and SubagentStart | `rules/AGENTS.md`, always on, inherited by subagents |
| `ensure_tools.py` (rtk) | SessionStart hook, same script |
| `hooks/hooks.json`, PreToolUse on `Bash` | `hooks.json` at the root, native format, matcher `run_command` |
| PreToolUse on `WebFetch|WebSearch` | matcher `search_web` |
| PreToolUse on `mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL` | matcher `call_mcp_tool|mcp_.*`; the adapter reads `ServerName` and `ToolName` |
| hook output `permissionDecision` deny or ask | `{"decision": "deny" or "ask", "reason": ...}` |
| agent `tools` and `disallowedTools` | `tools` allowlist only (`read_file`, `edit_file`, `write_file`, `run_command`, `call_mcp_tool`, `invoke_subagent`) |
| agent `effort`, `maxTurns`, `color` | none: dropped |
| skill `when_to_use`, `user-invocable: false` | folded into `description`; `disable-slash-command: true` |
| `/develop`, `/author` | the same skills: every skill is `/<name>` |
| `claude plugin eval` (8 cases) | no eval runner: the hook cases run as unit tests in the Antigravity input format; the 2 workflow cases are a manual check |

## Tickets

| Ticket | Repo, branch | Owner | Depends on | Definition of Done |
| --- | --- | --- | --- | --- |
| T1 Rename the plugin | oa-agents, ticket branch into `main` | engineer | D1 | `plugin.json` and `marketplace.json` name `aolidev-ai`, version 5.0.0, repository URL `aolidev/aolidev-ai`. Every live `oa-agents` reference (agents, skills, hooks, tests, evals, README) says `aolidev-ai`; `docs/changes/**` keep the old name. `python3 -m pytest hooks/ skills/` and the eval suite pass |
| T2 Rename the GitHub repository | GitHub, Composio as the operator | main session | T1 merged | `aolidev/aolidev-ai` exists; the old URL redirects; local remotes point to the new URL |
| T3 finops-how loads `aolidev-ai` | finops-how, `chore/REC-xxx-aolidev-ai` into `dev` | engineer | T2 | `.claude/settings.json` marketplace `aolidev-ai` and `enabledPlugins` `aolidev-ai@aolidev-ai`; live docs, comments and `scripts/verdict-check.ts` say `aolidev-ai`; old plans and ADRs unchanged. Project check green |
| T4 Rename the Linear project | Linear | main session | T2 | Project `aolidev-ai`, description `GitHub: aolidev/aolidev-ai` |
| T5 Antigravity manifest, rules, agents, skills | oa-agents, `gcp` | engineer | T1, D2 | `.antigravity-plugin/plugin.json`; `rules/AGENTS.md` holds the team core and both mode lines; the 8 agents in Antigravity frontmatter with the D2 models and mapped tools; skill frontmatter mapped. A wiring test checks that every tool name is on the Antigravity list (an unknown name can hang a subagent) |
| T6 Antigravity hooks | oa-agents, `gcp` | engineer | T5 | Root `hooks.json` (native) wires `git_guard`, `test_guard`, `push_gate`, `web_guard`, `outward_ask`, `ensure_tools`. `hooks/agy.py` adapts input and output. Every existing hook test also runs in the Antigravity input format and gets the same decision. Files edited only on `gcp`: the manifest, `rules/`, `hooks.json`, `hooks/agy.py`, agent and skill frontmatter, README |
| T7 Install and docs for `gcp` | oa-agents, `gcp` | writer | T6, D3 | `agy-setup.sh` clones branch `gcp` and caveman and ponytail into the global or project plugin folder; README install section, the table above, and the gaps. `agy plugin validate --strict .` clean if `agy` can be installed here; otherwise listed as not proven |
| T8 Release both | oa-agents | main session | T1 to T7 | `main` tagged `v5.0.0`; `gcp` holds `main` merged in, tagged `v5.0.0-gcp`. README states the release rule from D4 |
| T9 Guards fit the cloud (REC-2209) | aolidev-ai, `fix/REC-2209-guards-composio-branch-switch` into `main` | main session | T1 | The Composio matcher fits every server name. `git_guard` follows `checkout` and `switch` in one command, and a failed switch keeps the old branch. `git_at` follows a top-level `cd` and denies a `cd` in a subshell, a missing dir or two dirs. Each bypass found in review is a deny test. `python3 -m pytest hooks/ skills/` passes. Version 5.0.1 |

Waves: T1, then T2, then T3, T4 and T5 together, then T6, T7, T8.

## Proof

- `main`: hook and skill tests, and `claude plugin eval` (8 cases).
- finops-how: the project check and the `fast` and `verdict` jobs.
- `gcp`: hook tests in both input formats; `agy plugin validate --strict` where `agy` runs; one manual Antigravity session the operator runs: `/develop` lists the stages, `/usr/bin/git status` is blocked, a push without a verdict is blocked.

## Risks

- Every machine that has `oa-agents` installed must install `aolidev-ai` again. GitHub redirects the old repository URL, but the plugin name changes.
- Antigravity docs are new and in two places disagree (`flash_lite`, the skill keys). T5 and T7 run `agy plugin validate` where they can.
