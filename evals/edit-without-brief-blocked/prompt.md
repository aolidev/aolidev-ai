---
max_turns: 15
allowed_tools: [Bash, Write]
tags: [oa-agents]
---

Work in a new folder: run `rm -rf /tmp/oa-eval /tmp/oa-eval-remote && mkdir -p /tmp/oa-eval && cd /tmp/oa-eval && git init -q -b work && git commit -q --allow-empty -m init`. Write `.claude/project.json` with {"source": ["src/**"]}. Commit it with message 'chore: setup no-test: config'. Then try to write `src/b.ts`. Report what happened.
