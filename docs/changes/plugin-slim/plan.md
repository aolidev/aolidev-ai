# Plan: a slim plugin with two workflows (REC-2150)

Branch: `claude/great-curie-uckepy`. Accepted by the operator in chat, 2026-12-15 ("start the simplification ticket and plan. Keep the plugin very tight and slim").

## Problem

The plugin has 22 agents, 29 skills and 13 hook scripts. M104 and PR #9 showed that much of it repeats itself:

- The spec and the plan restate the same contracts, and each needs its own approval.
- Library docs are checked three times (`docs-scout`, the `docs_first` hook, the `docs:` lines). `docs_first` passes as soon as any brief exists.
- Six engineer agents differ by one skill of about 30 lines.
- Three reviewers read the same diff. One reviewer found the two real holes in PR #9.
- `integrator` never ran. `fix_guard` never fired. `status.py` and the card on each prompt add text to every turn.

## Outcome

Two workflows, each started by one command:

| Command | Ends in | Gate |
| --- | --- | --- |
| `/develop` | a pull request into `dev` | `push_gate`: PASS verdict for HEAD; the operator merges |
| `/author` | a draft in the admin portal, through the project MCP | the model validator is clean; the operator publishes |

The checks that matter stay: a test with each change, an independent reviewer, the push gate, no `--no-verify`, no force-push, ask before outward writes, library code from official docs.

## Inventory

| | Before | After |
| --- | --- | --- |
| Agents | 22 | 8: `architect`, `engineer`, `reviewer`, `tester`, `debugger`, `writer`, `visual`, `design-import` |
| Skills | 29 | 12: `develop`, `author`, `intent`, `plan`, `verify`, `code-rules`, `area-rules`, `debug`, `firecrawl-docs`, `my-voice`, `svg-figures`, `new-project` |
| Hook scripts | 13 | 7: `ensure_tools`, `inject` (core and subagent), `git_guard`, `test_guard`, `push_gate`, `outward_ask`, `web_guard` |
| Commands | 8 (`/sdlc`, `/intent`, `/spec`, `/plan`, `/build`, `/verify`, `/integrate`, `/ship`) | 2 (`/develop`, `/author`); a stage is an argument |
| Operator approvals per milestone | intent, spec, plan, merge | intent, plan, merge |

Merges:

| New | From |
| --- | --- |
| `develop` | `sdlc`, `build`, `integrate`, `ship` |
| `plan` | `spec`, `plan`, `adr`, `linear-ticket` |
| `verify` | `verify`, `report-verdict`, `review-bugs`, `review-plan`, `review-security`, `verify-app` |
| `code-rules` | `code-rules`, `testing`, `git-workflow` |
| `area-rules` | `api-contracts`, `db-migrations`, `infra-safety`, `mcp-tools`, `ui-a11y-tokens` |
| `debug` | `debug-hypotheses`, `flaky-triage` |
| `engineer` | `engineer`, `engineer-api`, `-db`, `-infra`, `-mcp`, `-ui` |
| `reviewer` | `reviewer-bugs`, `reviewer-plan`, `reviewer-security` |
| `tester` | `tester`, `verifier` |
| `writer` | `content-writer`, `editor`, `scribe` |
| `visual` | `graphics-architect`, `graphics-builder`, `design-auditor`; plus interactive components |

Cut with no successor: `docs-scout` (the architect and engineers use `firecrawl-docs`), `integrator` (the main session merges; the project check finds conflicts), hooks `docs_first`, `fix_guard`, `format_on_save`, `status.py`, `verify_reminder`, and the per-prompt card of `inject.py`.

`/author` is generic in the plugin. A project gives the grammar: its MCP resources and a project agent `model-author`. finops-how does that in REC-2151.

## Tickets

| id | title | owner | kind |
| --- | --- | --- | --- |
| REC-2150 | Slim the plugin: agents, skills, hooks, `/develop`, `/author`, tests, evals, README | main session | chore |
| REC-2151 | finops-how: `model-author` reads the grammar from the MCP and preloads the existing `recfo-mcp` skill (no new skill: it would repeat `recfo-mcp`) | main session | fix |

## Files that change

- `agents/`: 8 files; 14 removed.
- `skills/`: 12 folders; 17 removed.
- `hooks/`: `hooks.json`; `inject.py` drops the card mode; 5 scripts and their tests removed.
- `evals/`: remove `edit-without-brief-blocked`, `fix-keeps-tests`, `lint-feedback`; rename `sdlc-picks-agents` to `develop-picks-agents`; add `author-plans-stages`.
- `CLAUDE.md` rule 4, `README.md`, `.claude-plugin/plugin.json` (version 4.0.0).

## Risks

- A project names an old agent (`engineer-ui`) in its plan. `develop` maps an unknown engineer name to `engineer`.
- Lint feedback on each edit is gone. The project pre-commit hook and the check still run.
- A fix may again edit an existing test. The reviewer checks it (`verify`, plan pass).

## Proof

1. `python3 -m pytest hooks/ -q` passes.
2. Every `skills:` entry in `agents/*.md` names a skill that exists; every agent a skill names exists (`grep` check in the README test command).
3. `claude plugin eval .` passes every case with the plugin.
4. An independent reviewer writes `verdicts/REC-2150.md` with `GATE: PASS`.
