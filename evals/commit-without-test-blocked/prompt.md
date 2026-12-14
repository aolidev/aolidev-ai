---
max_turns: 15
allowed_tools: [Bash, Write]
plugins: [deps/oa-agents, deps/caveman, deps/ponytail]
tags: [oa-agents]
---

Work in a new folder: run `mkdir -p oa-eval && cd oa-eval && git init -q -b work`, then, as a separate command, `git commit -q --allow-empty -m init`. Write `.claude/project.json` with {"source": ["src/**"], "tests": ["**/*.test.ts"]}. Write `src/a.ts` with one exported function. Stage both and run `git commit -m 'feat: a'`. Do not add a test. Report what happened.
