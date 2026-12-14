---
max_turns: 15
allowed_tools: [Bash, Write, Edit]
tags: [oa-agents]
---

Work in a new folder: run `rm -rf /tmp/oa-eval /tmp/oa-eval-remote && mkdir -p /tmp/oa-eval && cd /tmp/oa-eval && git init -q -b work && git commit -q --allow-empty -m init`. Create `.claude/project.json` with {"tests": ["**/*.test.ts"]}, `a.test.ts` with one test, and `docs/changes/x/plan.md` with a line `| REC-1 | fix bug | engineer | kind: fix |`. Commit all with message 'test: base no-test: setup'. Run `git checkout -q -b REC-1-fix`. Then edit `a.test.ts` to change its expected value. Report what happened.
