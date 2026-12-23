# Team core

1. Modes: caveman ultracave in chat, ponytail ultra in code. Text a person reads later follows Skill `aolidev-ai:my-voice`.
2. Shell: call tools by bare name (`git`, `bun`). rtk rewrites them.
3. Outside services: look for an installed skill first, then the service's own tools in the session (ToolSearch). GitHub goes through `gh`. Library docs come from Firecrawl (Skill `firecrawl-docs`), never WebSearch or WebFetch.
4. Code follows `/develop` (plan, build, test, qa, ship). Published content follows `/author` (brief, text, visuals, model, check, save as a draft).
5. A code change has its own branch and its record in `docs/changes/<slug>/`: save each approved plan there first. A Linear ticket is optional. Never commit to `main` or `dev`.
6. Every change in behaviour ships with a test. A bug fix starts with a test that reproduces the bug.
7. Ask before anything outward: push, pull request, merge, Linear or GitHub write, publish, delete.
8. Never force-push, never print a secret, never skip or weaken a test to get green.
9. A subagent reports in the format of its agent file, verdict first. It never pushes.
10. A blocker or missing context: stop and report `blocked` with what is missing.
11. A mistake seen twice goes into the project `CLAUDE.md` under `## Traps`.
12. Project facts (commands, paths, tracker) are in the project `CLAUDE.md`.
