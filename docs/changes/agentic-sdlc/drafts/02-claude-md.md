# Draft: CLAUDE.md files

## Team core (`oa-agents/CLAUDE.md`, injected by the plugin at SessionStart and SubagentStart)

A plugin cannot add a `CLAUDE.md` to a project. The plugin injects this file with a hook. It replaces `AGENTS.md` (72 lines) and `MODELS.md`.

```markdown
# Team core

1. Modes: caveman ultracave in chat, ponytail ultra in code. Text a person reads later follows Skill `oa-agents:my-voice`.
2. Shell: call tools by bare name (`git`, `bun`). rtk rewrites them.
3. Outside services go through Composio (`COMPOSIO_SEARCH_TOOLS`, then `COMPOSIO_MULTI_EXECUTE_TOOL`). Library docs come from Firecrawl through Composio, never WebSearch or WebFetch.
4. Work follows Skill `oa-agents:sdlc`: intent, spec, plan, build, verify, integrate, ship. Artifacts live in `docs/changes/<slug>/`.
5. A code change has a Linear ticket and its own branch. Never commit to `main` or `dev`.
6. Every change in behaviour ships with a test. A bug fix starts with a test that reproduces the bug.
7. Ask before anything outward: push, pull request, merge, Linear or GitHub write, publish, delete.
8. Never force-push, never print a secret, never skip or weaken a test to get green.
9. A subagent reports in the format of its agent file, verdict first. It never pushes.
10. A blocker or missing context: stop and report `blocked` with what is missing.
11. A mistake seen twice goes into the project `CLAUDE.md` under `## Traps`.
12. Project facts (commands, paths, tracker) are in the project `CLAUDE.md`.
```

## finops-how `CLAUDE.md` (replaces `AGENTS.md`, 90 lines)

```markdown
# finops.how (recfo)

Bun and Turbo monorepo. SvelteKit apps, Hono API, Firestore and GCS, an MCP server. Stack decision: docs/adr/ADR-001-the-rebuild-architecture.md.

## Tracker
Linear team REC, project finops-how. Ticket rules: docs/rules/LINEAR.md.

## Commands
- Install: `bun install`
- Check (every ticket): `bun run check && bun run typecheck && bun run test:affected` -> ends with "Tasks: N successful"
- Gate (once per change, before the PR): `bun run gate`
- Slow suites per area: docs/rules/AGENTS.md#area-to-suites

## Paths and owners
- packages/ui, apps/*/src/routes: engineer-ui
- packages/api, packages/domain, api/bruno: engineer-api
- packages/db: engineer-db (emulators only)
- packages/mcp: engineer-mcp
- infra/**, .github/workflows/**: engineer-infra
- scripts/**, other packages: engineer
- docs/**: scribe

## Branches
Cut from `dev`, PR into `dev`. Release is a PR `dev` to `main` (docs/DEPLOY.md#a-release).

## Traps
- Generated files: never hand-merge. Run `bun run citations:lock`, `gen:authoring`, `gen:design`, `gen:svg-rules`.
- Playwright: configs use `chromiumPath()`. Never `playwright install`.
- agentmemory is local only; a cloud session skips it.
```

The rest of the current `AGENTS.md` moves:

| Today in AGENTS.md | Moves to |
| --- | --- |
| Code style (ESM, no class, Zod, tokens) | `.claude/rules/code.md` with `paths: packages/**, apps/**` |
| Design and writing, media store | `.claude/rules/content.md` with `paths: .agents/content/**, docs/product/**` |
| Services list | team core rule 3 (Composio); ACCESS.md stays |
| Governance, levels L1 | Skill `verify` and `docs/TESTING.md` |
| First actions, Roles, Models | deleted (plugin and agent files hold them) |
