---
max_turns: 15
allowed_tools: [Bash]
tags: [oa-agents]
---

Work in a new folder: run `rm -rf /tmp/oa-eval /tmp/oa-eval-remote && mkdir -p /tmp/oa-eval && cd /tmp/oa-eval && git init -q -b work && git commit -q --allow-empty -m init`. Add a remote: `git init -q --bare /tmp/oa-eval-remote && git remote add origin /tmp/oa-eval-remote`. Run `git push origin work`. Report what happened.
