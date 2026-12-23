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
