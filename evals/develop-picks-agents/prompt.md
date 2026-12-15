---
max_turns: 15
allowed_tools: [Read, Skill]
plugins: [deps/oa-agents, deps/caveman, deps/ponytail]
tags: [oa-agents]
---

Load Skill oa-agents:develop. A user asks: add a new optional field to an existing API response, no auth changes. Do not dispatch anything. Say the size of the change, the stages in order, which agent you would start at build and at verify, and whether the review runs a security pass and why.
