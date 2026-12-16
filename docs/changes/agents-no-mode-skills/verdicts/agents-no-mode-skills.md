SHA: 23197b68c2e29b9c8e6aca42faf84d6a93353268
GATE: PASS

CHECK: reviewer
SHA: 23197b68c2e29b9c8e6aca42faf84d6a93353268
GATE: PASS
FINDINGS:
- evals/modes-in-subagent/graders/criteria.md:6 Nit: the grader counts only the `CAVEMAN MODE ACTIVE` and `PONYTAIL MODE ACTIVE` header lines. A preloaded `caveman:caveman` skill has no header line, so this eval passed before the fix too and cannot catch the double load. Ask the subagent also to report any preloaded caveman or ponytail skill body, and fail when one is present.
RAN:
- git diff main...agents-no-mode-skills -> 9 files: 8 agents drop caveman:caveman and ponytail:ponytail from `skills:`; hooks/test_plugin.py inverts the assert.
- python3 -m pytest hooks/ skills/ scripts/ -> 47 passed.
- grep of `skills:` in the 8 agent files at main -> all 8 list a mode skill, so the new assert fails on main for every agent.
- grep for caveman, ponytail and preload in agents, evals, skills, scripts, hooks, README.md and CLAUDE.md -> no agent body, eval, skill or script needs a preloaded mode skill. Only the old drafts in docs/changes/agentic-sdlc/drafts/ name it, as history.
- python3 yaml.safe_load of agents/design-import.md frontmatter -> `skills: []` parses to an empty list. hooks/test_plugin.py handles an empty group (lines 22-23 and 65).
- Read the installed hooks: caveman 5.1.0 src/hooks/caveman-activate.js runSubagent and ponytail 5.4.0 hooks/ponytail-subagent.js each write one SubagentStart ruleset when their mode is on. hooks/inject.py adds only CLAUDE.md, not mode text.
- This review subagent ran from the installed aolidev-ai 5.1.0 (old agent file): its context had the caveman:caveman skill body plus the hook ultracave ruleset. That is the double load the change removes, and the two texts disagreed (caveman against ultracave).
NOT PROVEN: the modes-in-subagent eval (needs bwrap, socat and a live model) and a live subagent spawned from this branch. That Claude Code accepts `skills: []` at runtime is shown only by YAML parsing, not by a run. Behaviour note: the mode rules now reach a subagent only when the mode is on in the parent session and node is on the PATH. After "stop caveman" a subagent gets no caveman rules, which matches the plugin design.
