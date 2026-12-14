# oa-agents

A Claude Code plugin for the agentic SDLC. It gives every project the same stages, agents, skills and hooks. The hooks make the rules hold. The skills and agent files explain them.

| Path | What |
| --- | --- |
| `CLAUDE.md` | The team core: 12 rules. A hook injects it at every session start, compaction and subagent start. |
| `agents/` | 22 agents, one job each. Model, effort, tools and preloaded skills are in each file. |
| `skills/` | Stage skills (`/sdlc`, `/intent`, `/spec`, `/plan`, `/build`, `/verify`, `/integrate`, `/ship`) and knowledge skills that agents preload. |
| `hooks/` | `hooks.json` and one Python script per rule, each with a test. |
| `evals/` | Plugin evals. Run with `claude plugin eval`. |
| `docs/changes/` | The intent, spec and plan of each change to this plugin. |

## Install

Add these lines to the project `.claude/settings.json`. Claude Code installs the plugin and its dependencies (caveman, ponytail) on a local machine and in a cloud container the same way.

```json
{
  "extraKnownMarketplaces": {
    "oa-agents": { "source": { "source": "github", "repo": "aolidev/oa-agents" } },
    "caveman": { "source": { "source": "github", "repo": "JuliusBrussee/caveman" } },
    "ponytail": { "source": { "source": "github", "repo": "DietrichGebert/ponytail" } }
  },
  "enabledPlugins": { "oa-agents@oa-agents": true },
  "env": { "CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra" }
}
```

At session start the plugin installs rtk if it is missing. Composio is a claude.ai connector: connect Linear, GitHub and Firecrawl there.

Then run `/oa-agents:new-project` once. It writes the project `CLAUDE.md`, `REVIEW.md` and `.claude/project.json` (the source and test globs and the format, lint and check commands that the hooks use).

## How work runs

The main session runs `/sdlc`. It reads `docs/changes/<slug>/` and picks the next stage.

| Stage | Output | Gate |
| --- | --- | --- |
| Intent | `intent.md` | Operator accepts |
| Spec (milestone only) | `spec.md`, ADRs | Operator accepts |
| Plan | `plan.md`, Linear tickets | Operator accepts |
| Build | code and tests, one engineer per ticket | Fast checks green |
| Verify | `verdicts/<ticket>.md` from verifier, reviewers, tester | Push gate: PASS for HEAD |
| Integrate | merged change branch | Verify again |
| Ship | pull request into `dev` | Operator merges |

## Hooks

| Hook | Enforces |
| --- | --- |
| `inject.py` | Team core and mode lines at session start (also after compact, resume, clear, fork), at every prompt, in every subagent |
| `ensure_tools.py` | rtk is installed |
| `rtk hook claude`, `git_guard.py` | rtk rewrite; no absolute tool paths, `--no-verify`, force-push, commit on `main` or `dev` |
| `test_guard.py`, `fix_guard.py` | A source commit has a test; a fix does not edit existing tests |
| `docs_first.py`, `web_guard.py` | Library code comes from a Firecrawl brief; no WebSearch or WebFetch |
| `format_on_save.py` | Format and lint after each edit |
| `push_gate.py`, `outward_ask.py` | Push needs a PASS verdict; outward writes ask the operator |
| `verify_reminder.py` | The session does not end with unverified code |
| `status.py` | Boot status |

Test the hooks: `python3 -m pytest hooks/`.

Run the evals. They need `bwrap` and `socat` for the sandbox, and caveman and ponytail installed.

1. Copy the plugins into each case: `evals/deps.sh`. Run it again after each change to the plugin.
2. Run the suite with a temp folder outside `/tmp`, because the eval sandbox blocks writes to `/tmp`:

```bash
mkdir -p ~/.evaltmp && TMPDIR=~/.evaltmp claude plugin eval . --scaffold --allow-tools Bash Write Edit Read Skill Agent -j 4 --judge-model sonnet --no-publish
```

`--scaffold` runs each case's `scaffold.sh`, which sets up the workspace and `.claude/`.

## Change this plugin

Work on a branch through `/sdlc`. Bump `version` in `.claude-plugin/plugin.json`. Open a pull request and squash-merge it. The `Protect main` ruleset blocks direct pushes, force-pushes and other merge methods. Then publish a GitHub release `v<version>`.
