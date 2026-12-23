# Folders for Claude and Gemini

## Problem

The repository served Claude only, and held the history of the old plugin. A new computer or container had no complete setup guide.

## Design

- `anthropic/` and `gemini/` each hold skills, agents and settings. `.claude/` and `.agents/` hold links to them. They are real folders, because Claude Code refuses a worktree when `.claude` itself is a link.
- Target Google Antigravity, because Gemini CLI is retired. It reads the same `SKILL.md` files.
- Four agents carry the model table of `develop`.
- `docs/changes/` goes away. Git keeps it.

## Proof

- The tests pass, and they compare the shared files of both folders.
- `agy plugin validate --strict gemini` passes.
- A live run of `develop` in Claude uses the agents and loads the settings through the link.
