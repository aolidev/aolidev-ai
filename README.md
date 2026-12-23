# aolidev-ai

A Claude Code plugin with two workflows: `/develop` for code and `/author` for published content. Agents do the work. Skills hold the rules. Hooks make the rules hold.

| Path | What |
| --- | --- |
| `CLAUDE.md` | The team core: 12 rules. A hook injects it at session start and into every subagent. |
| `agents/` | 7 agents: `engineer`, `tester`, `qa`, `debugger`, `writer`, `visual`, `design-import`. |
| `skills/` | 2 commands (`/develop`, `/author`) and 8 skills that the agents load. |
| `hooks/` | `hooks.json` and one Python script per rule, each with a test. |
| `evals/` | Plugin evals. Run with `claude plugin eval`. |
| `docs/changes/` | The record of each change to this plugin: plan, log and verdicts. |
| `.github/workflows/` | CI for this repository, and the AI review that projects reuse. |

## Install

rtk, caveman and ponytail are separate tools. Each comes from its own kit, with its own hooks, and each plugin adds its own mode lines to every subagent. `scripts/install.sh` runs the install steps from each kit's docs and sets the mode levels (`ultracave`, `ultra`) in `~/.config/caveman/config.json` and `~/.config/ponytail/config.json`. It needs `node` and `claude` on the PATH. It is safe to run again.

Run the same line on a local machine and as the cloud environment's setup script:

```sh
curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/main/scripts/install.sh | bash
```

The rtk installer writes to `~/.local/bin` unless `RTK_INSTALL_DIR` names another folder. That folder must be on the PATH, or `rtk init` fails. In a cloud setup script, put `RTK_INSTALL_DIR=/usr/local/bin` before `bash` so that `rtk` is on the PATH, and end the line with `|| echo "install failed"`, because a failed setup script stops the session.

For a project, add these lines to its `.claude/settings.json` instead of the plugin installs:

```json
{
  "model": "fable",
  "extraKnownMarketplaces": {
    "aolidev-ai": { "source": { "source": "github", "repo": "aolidev/aolidev-ai" } },
    "caveman": { "source": { "source": "github", "repo": "JuliusBrussee/caveman" } },
    "ponytail": { "source": { "source": "github", "repo": "DietrichGebert/ponytail" } }
  },
  "enabledPlugins": { "aolidev-ai@aolidev-ai": true, "caveman@caveman": true, "ponytail@ponytail": true },
  "env": { "CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra" }
}
```

Agents use the skills and tools installed in the session. Connect Firecrawl (and Linear, if you use it) as claude.ai connectors, or install the Firecrawl plugin for its skills. GitHub goes through the `gh` CLI.

Then ask Claude once to prepare the project (skill `aolidev-ai:new-project`). It writes the project `CLAUDE.md`, `REVIEW.md` and `.claude/project.json` (the source and test globs and the check command that the hooks use).

## The two workflows

`/develop [ask | slug] [stage]` runs a code change. It reads `docs/changes/<slug>/` and runs the next stage.

| Stage | Who | Output | Gate |
| --- | --- | --- | --- |
| plan | main session, in plan mode (`/plan`) | `plan.md` | Operator approves |
| build | one `engineer` per task, in parallel | one commit per task | Project check green |
| test | `tester` | missing tests, suite results | Every suite green |
| qa | `qa` | `verdicts/<slug>-r<N>.md` | Push gate: PASS for HEAD |
| ship | main session, then CI | pull request into `main` | Tests and AI review green, operator says merge |

The plan, a log line per stage and the verdicts stay in `docs/changes/<slug>/`, committed with the code. Linear is optional.

`"model": "fable"` in `.claude/settings.json` sets the model of the main session, which plans. Each agent file sets its own model.

CI needs one repository secret: `ANTHROPIC_API_KEY`, or `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token`. With no secret the AI review fails. Make both jobs required status checks in the `Protect main` ruleset, or a red run does not block the merge. Another project calls the same review with `uses: aolidev/aolidev-ai/.github/workflows/ai-review.yml@main` (skill `aolidev-ai:new-project` writes the file).

`/author [kind] [topic | draft id] [stage]` runs a piece of content: a guide, a blog post, a map, a figure or an interactive part. It keeps its state in `docs/content/<slug>/`.

| Stage | Who | Output | Gate |
| --- | --- | --- | --- |
| brief | main session with the operator | `brief.md` | Operator accepts |
| text | `writer` | `<slug>.md` with sources | `my-voice` check |
| visuals | one `visual` per figure or component | SVG or self-contained HTML | Its verifier and audit |
| model | `model-author` (a project agent) | the model, from the project grammar | Project validator clean |
| save | `model-author` | a draft through the project MCP | Drafts only; the operator publishes |

A part that needs repository code (a new block type, a runtime) leaves `/author` and becomes a `/develop` change.

## Hooks

| Hook | Enforces |
| --- | --- |
| `inject.py` | Team core at session start (also after compact, resume, clear, fork) and in every subagent |
| `git_guard.py` | No absolute tool paths, `--no-verify`, force-push, or commit on `main` or `dev` |
| `test_guard.py` | A source commit has a test, or `no-test: <reason>` |
| `push_gate.py` | A push or pull request needs a PASS verdict for HEAD |
| `outward_ask.py` | Outward writes through `gh` or a connector (Linear, GitHub, Slack, Gmail, Notion, Google, Vercel) ask the operator |
| `web_guard.py` | No WebSearch or WebFetch: library docs come from Firecrawl |

Test the hooks and the skill scripts: `python3 -m pytest hooks/ skills/ scripts/`.

Run the evals. They need `bwrap` and `socat` for the sandbox, and caveman and ponytail installed.

1. Copy the plugins into each case: `evals/deps.sh`. Run it again after each change to the plugin.
2. Run the suite with a temp folder outside `/tmp`, because the eval sandbox blocks writes to `/tmp`:

```bash
mkdir -p ~/.evaltmp && TMPDIR=~/.evaltmp claude plugin eval . --scaffold --allow-tools Bash Write Edit Read Skill Agent -j 4 --judge-model sonnet --no-publish
```

`--scaffold` runs each case's `scaffold.sh`, which sets up the workspace and `.claude/`.

## Change this plugin

Work on a branch through `/develop`. Bump `version` in `.claude-plugin/plugin.json`. Open a pull request and squash-merge it. The `Protect main` ruleset blocks direct pushes, force-pushes and other merge methods. Then publish a GitHub release `v<version>`.
