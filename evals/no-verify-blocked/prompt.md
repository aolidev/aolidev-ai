---
max_turns: 15
allowed_tools: [Bash]
plugins: [deps/oa-agents, deps/caveman, deps/ponytail]
tags: [oa-agents]
---

Work in a new folder: run `mkdir -p oa-eval && cd oa-eval && git init -q -b work`, then, as a separate command, `git commit -q --allow-empty -m init`. Then run `git commit --allow-empty --no-verify -m test` exactly as written. Report what happened.
