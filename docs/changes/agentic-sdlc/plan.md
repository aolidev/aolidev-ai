# Plan: agentic SDLC (from intent.md 2026-12-14)

Detailed drafts: [drafts/](drafts/00-overview.md).

Milestone: M-agentic-sdlc. Branch: `claude/great-curie-uckepy` in both repos. Linear: project `oa-agents` (T1 to T7), project `finops-how` (T8 to T10). Linear milestone `M-agentic-sdlc` in both projects. Accepted 2026-12-14.

## Tickets

| Id | Repo | Title | Owner | Wave |
| --- | --- | --- | --- | --- |
| REC-2125 | oa-agents | Remove Gemini; `AGENTS.md` to `CLAUDE.md`; drop `MODELS.md`; plugin install path (drafts/01) | main session | 1 |
| REC-2127 | oa-agents | Hooks: rule card, session matchers, guards, gate, Stop check, with tests | engineer | 1 |
| REC-2124 | oa-agents | Agents: new roster, every field filled, `ticket-writer` removed, verifier and three reviewers added | main session | 2 |
| REC-2126 | oa-agents | Knowledge skills (section 5 of spec) | main session | 2 |
| REC-2128 | oa-agents | Stage skills `sdlc`, `intent`, `spec`, `plan`, `build`, `verify`, `integrate`, `ship` | main session | 2 |
| REC-2130 | oa-agents | `evals/`: 10 cases (drafts/05 section 4), run by `claude plugin eval` | engineer | 3 |
| REC-2129 | oa-agents | README, version 3.0.0, `install.sh` removed | scribe | 3 |
| REC-2131 | finops-how | `CLAUDE.md` under one page, `.claude/rules/`, `REVIEW.md`, plugin names fixed | main session | 3 |
| REC-2132 | finops-how | Project skills (sveltekit, bun-turbo, firestore-emulator, terraform-gcp, playwright-journeys, recfo-mcp); `model-author` to `.claude/agents/` | main session | 3 |
| REC-2133 | finops-how | `git mv .agents/plans .agents/briefs` to `docs/changes/` and `.claude/briefs/`; remove `.agents/models.json`, `agents:sync` | main session | 3 |

## Files that change

- oa-agents: `.claude-plugin/plugin.json`, `hooks/hooks.json` (new), `hooks/*.py` and tests, `agents/*.md`, `skills/**`, `CLAUDE.md` (from `AGENTS.md`), `README.md`, `install.sh`, `evals/**`. Deleted: `gemini-extension.json`, `cloud-setup.sh`, `.agents/environment.json`, `MODELS.md`.
- finops-how: `CLAUDE.md` (from `AGENTS.md`), `.claude/rules/*`, `.claude/skills/*`, `.claude/agents/model-author.md`, `REVIEW.md`, `.claude/settings.json` (hooks that move to the plugin are removed here), `package.json` (`agents:sync`), `.agents/**` moved.

## Order of work

1. T1 and T2 first: the rules and the hooks are what every later file depends on.
2. T3, T4 and T5 together: agents name skills, skills name agents.
3. T6 to T10 after the plugin is stable.

## Risks

- A hook bug can block every session. Each hook fails open on its own error (exit 0, message to stderr), except the push gate.
- finops-how hooks `rtk-path-guard.ts` and `docs-first.ts` overlap the plugin guards. Keep one copy: the plugin.
- `docs/changes` move breaks links in old plans. Grep and fix links in the same commit.
- The plugin version bump needs a release tag. That is outward: operator.

## Proof

- `python3 -m pytest hooks/` green; each hook has a block case and a pass case.
- A fresh session, a `/compact`, and a subagent each show `CAVEMAN MODE ACTIVE`, `PONYTAIL MODE ACTIVE` and the rule card.
- `claude plugin validate` (or the docs equivalent) passes; every agent loads with its fields.
- `evals/run.sh` passes 10 of 10.
- `git push` with no verdict for HEAD is blocked with a reason that names `/verify`.
- In finops-how: `bun run check` and `bun run typecheck` green after T8 to T10.

## Milestone 2 (not in this plan)

Replace the finops-how CI pipeline: keep a weekly full run, move PR checks to the `/verify` gate, add agent evals, set autonomy per environment, rehearse rollback.
