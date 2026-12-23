# Decisions

One entry per choice, newest first: what, and why. Older history is in `docs/changes/`.

## 2026-12-23: native features replace the plugin

- **Decision:** remove the plugin, its 7 agents, its 6 hooks and its verdict gate. Use plan mode, subagents, `/code-review`, permission rules and GitHub rulesets.
- **Why:** the workflow was long, and the hook parser needed several review rounds and still had gaps. The built-in features cover the same steps.
- **Order:** a project that enables the plugin in its settings cannot install it from `main` after this change. Move the project first (README, "Move a project off the old plugin").
- **Cost:** a permission rule matches the command as written, so `git -C <dir> push` passes with no question. The GitHub ruleset on `main` is the real protection. No hook asks before a write through a connector.

## 2026-12-23: skills load from the claude.ai account

- **Decision:** `.claude/skills/` is the source. The same skills are uploaded to the claude.ai account.
- **Why:** account skills load in cloud and local sessions with no install step.
- **Cost:** the account holds a copy. Upload a skill again after it changes.

## 2026-12-23: history lives in the repository

- **Decision:** plans are in `docs/plans/`, decisions in this file. Linear is optional.
- **Why:** every person and every tool that opens the repository can read them.
