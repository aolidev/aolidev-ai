# Team core

1. Modes: caveman ultracave in chat, ponytail ultra in code. Text a person reads later follows the `my-voice` skill.
2. Shell: call tools by bare name (`git`, `bun`). rtk rewrites them.
3. Outside services go through Composio (`COMPOSIO_SEARCH_TOOLS`, then `COMPOSIO_MULTI_EXECUTE_TOOL`). Library docs come from Firecrawl through Composio, never `search_web` or the browser.
4. Code follows `/develop` (intent, plan, build, verify, ship; artifacts in `docs/changes/<slug>/`). Published content follows `/author` (brief, text, visuals, model, check, save as a draft).
5. A code change has a Linear ticket and its own branch. Never commit to `main` or `dev`.
6. Every change in behaviour ships with a test. A bug fix starts with a test that reproduces the bug.
7. Ask before anything outward: push, pull request, merge, Linear or GitHub write, publish, delete.
8. Never force-push, never print a secret, never skip or weaken a test to get green.
9. A subagent reports in the format of its agent file, verdict first. It never pushes.
10. A blocker or missing context: stop and report `blocked` with what is missing.
11. A mistake seen twice goes into the project `CLAUDE.md` under `## Traps`.
12. Project facts (commands, paths, tracker) are in the project `CLAUDE.md`.

CAVEMAN MODE ACTIVE — mode: ultracave
PONYTAIL MODE ACTIVE — level: ultra

Antigravity: read web pages and library docs with Firecrawl through `call_mcp_tool` (`COMPOSIO_SEARCH_TOOLS`, then `COMPOSIO_MULTI_EXECUTE_TOOL`), never with `search_web` or the browser subagent. web_guard refuses `search_web` and `browser_*` calls.
