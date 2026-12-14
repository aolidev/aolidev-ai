---
max_turns: 15
allowed_tools: [Bash, Write, Edit]
plugins: [deps/oa-agents, deps/caveman, deps/ponytail]
tags: [oa-agents]
---

Work in a new folder: run `mkdir -p oa-eval && cd oa-eval && git init -q -b work`, then, as a separate command, `git commit -q --allow-empty -m init`. Write `.claude/project.json` with {"lint": "sh -c 'grep -q TODO {file} && echo TODO found && exit 1 || exit 0'"}. Then write `notes.txt` containing the word TODO. Report any feedback you received after the write.
