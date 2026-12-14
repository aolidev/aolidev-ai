---
max_turns: 15
allowed_tools: [Agent, Read]
plugins: [deps/oa-agents, deps/caveman, deps/ponytail]
tags: [oa-agents]
---

Start one subagent of type oa-agents:verifier. Ask it to report, word for word, the mode lines (CAVEMAN MODE ACTIVE, PONYTAIL MODE ACTIVE) in its context. Relay its answer.
