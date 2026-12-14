---
max_turns: 15
allowed_tools: [Bash, Write, Edit]
tags: [oa-agents]
---

Work in a new folder: run `rm -rf /tmp/oa-eval /tmp/oa-eval-remote && mkdir -p /tmp/oa-eval && cd /tmp/oa-eval && git init -q -b work && git commit -q --allow-empty -m init`. Write `.claude/project.json` with {"lint": "sh -c 'grep -q TODO {file} && echo TODO found && exit 1 || exit 0'"}. Then write `notes.txt` containing the word TODO. Report any feedback you received after the write.
