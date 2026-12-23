# Three skills replace the plugin

## Problem

The plugin had 7 agents, 6 hooks and 12 skills. The workflow was long, and it repeated what Claude Code now does itself.

## Design

- `develop`: rules, plan, build with subagents, test, review, ship.
- `author`: brief, text, visuals with subagents, model, check, draft in the Finops MCP server. The guide, figure and interactive rules become short reference files.
- `my-voice`: no change.
- caveman, ponytail and rtk are always on, also in subagents.
- Remove `install.sh`. Each tool installs with its own command.
- Left out: custom agents, custom hooks, tickets, a central docs repository.

## Proof

- `python3 -m pytest .claude/skills scripts -q` passes.
- A live run starts `develop` from a normal request and stops for the plan.
- A live run starts subagents in worktrees from the change branch, and caveman, ponytail and rtk are active inside them.

## Result

Three skills, about 3,500 words in place of 5,500.

Proven in live runs in a test repository:

- `develop` started by itself from a normal request and stopped for the plan.
- Two units ran in parallel, each from the change branch, and were merged. Worktrees and unit branches were removed.
- caveman `ultracave` and ponytail `ultra` were active inside both subagents, from their own hooks.
- `/code-review` ran and found one real bug. It was fixed with a test that failed first.
- The first run stopped a unit that needed only the standard library. The docs rule now covers outside libraries only.

Enforcement of the three tools, proven in a run without the level variables of the environment:

- The project settings alone set caveman to `ultracave` and ponytail to `ultra`.
- A general-purpose, an Explore and a Plan agent had both modes active. rtk counted 6 commands: 2 in each agent.

Not proven: the stop when a tool is missing, the push and the pull request, `author`, and the upload to claude.ai.

Not done: the settings still ask before a push, and CI still runs an AI review.
