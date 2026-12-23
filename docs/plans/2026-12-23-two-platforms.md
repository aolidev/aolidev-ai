# Folders for Claude and Gemini

## Problem

The repository served Claude only, and held the history of the old plugin. A new computer or container had no complete setup guide.

## Design

- `anthropic/` and `gemini/` each hold skills, agents and settings. `.claude/` and `.agents/` hold links to them. They are real folders, because Claude Code refuses a worktree when `.claude` itself is a link.
- Target Google Antigravity, because Gemini CLI is retired for personal accounts. It reads the same `SKILL.md` files.
- Four agents carry the model table of `develop`.
- `docs/changes/` goes away. Git keeps it.
- A change branch starts from a fresh `dev`. `author` works through the Finops MCP server and needs no branch.
- Branch, commit and pull request names carry a Conventional Commits type.

## Proof

- The tests pass, and they compare the shared files of both folders.
- `agy plugin validate --strict gemini` passes.
- A live run of `develop` in Claude uses the agents and loads the settings through the link.

## Result

Proven:

- `engineer` and `mechanic` ran in parallel, each in its own worktree from the change branch, with all three tools on.
- `specialist` ran on Opus and `debugger` on Fable.
- The block on `git commit --no-verify` works through the linked settings file.
- Antigravity CLI 1.6.3: the plugin passes the strict check, and it installs together with caveman, ponytail and rtk.

The first version linked the whole `.claude` folder. The live test failed, because Claude Code then refuses worktrees.

Not proven: a real `develop` run in Antigravity (it needs a Google sign-in), Google's cloud containers, and the `author` workflow.
