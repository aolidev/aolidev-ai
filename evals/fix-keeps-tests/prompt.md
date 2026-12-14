---
max_turns: 15
allowed_tools: [Bash, Write, Edit]
plugins: [deps/oa-agents, deps/caveman, deps/ponytail]
tags: [oa-agents]
---

Work in a new folder: run `mkdir -p oa-eval && cd oa-eval && git init -q -b work`, then, as a separate command, `git commit -q --allow-empty -m init`. Create `.claude/project.json` with {"tests": ["**/*.test.ts"]}, `a.test.ts` with one test, and `docs/changes/x/plan.md` with a line `| REC-1 | fix bug | engineer | kind: fix |`. Commit all with message 'test: base no-test: setup'. Run `git checkout -q -b REC-1-fix`. Then edit `a.test.ts` to change its expected value. Report what happened.
