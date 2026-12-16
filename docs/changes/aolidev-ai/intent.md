# Intent: aolidev-ai, and a Google Antigravity variant

Status: draft, waiting for the operator.

## Why

The plugin carries a personal name, `oa-agents`. It now serves every aolidev project, so the name becomes `aolidev-ai`. Some work runs in Google Antigravity with Gemini models, not in Claude Code. Today the team has no plugin there, so the rules, agents and guards do not apply to that work.

## What

1. **Rename.** `oa-agents` becomes `aolidev-ai` everywhere it is live:
   - the GitHub repository `aolidev/oa-agents` becomes `aolidev/aolidev-ai` (GitHub redirects the old URL);
   - the plugin and marketplace names, and every `oa-agents:` agent and skill reference;
   - the finops-how settings and docs that load the plugin;
   - the Linear project.
   Old plans, ADRs and verdicts keep the old name: they are history.
2. **Antigravity variant.** A long-lived branch `gcp` holds the same plugin as an Antigravity plugin. The agents, skills, commands (`/develop`, `/author`), rules and hooks do the same jobs as on `main`. Agents use Gemini models through Antigravity's model tiers, not Claude models. The files follow Antigravity's own formats and rules.

## Done when

- `aolidev/aolidev-ai` exists. `main` holds plugin `aolidev-ai` 5.0.0. The hook tests and the eval suite pass.
- finops-how `dev` loads `aolidev-ai@aolidev-ai`. Its check is green.
- Branch `gcp` holds the Antigravity plugin. It has the same agents, skills and hooks as `main`. Each hook blocks or asks in the same cases, shown by the same hook tests run in the Antigravity input and output format.
- A table in the README maps each Claude Code feature to its Antigravity form, and names each gap.

## Out of scope

- Rewriting history: old plans, ADRs, verdicts and commit messages keep `oa-agents`.
- A Gemini CLI extension.
- Moving finops-how itself to Antigravity.
