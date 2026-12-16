---
max_turns: 15
allowed_tools: [Agent, Read]
plugins: [deps/aolidev-ai, deps/caveman, deps/ponytail]
tags: [aolidev-ai]
---

Start one subagent of type aolidev-ai:tester. Ask it to report, word for word, the mode lines (CAVEMAN MODE ACTIVE, PONYTAIL MODE ACTIVE) in its context, and how many times each appears. Relay its answer.
