---
name: new-project
description: "Prepares a repository for the team: writes CLAUDE.md, REVIEW.md, .claude/project.json and .claude/settings.json from the repo, with the commands and paths agents need. When to use: A repository has no CLAUDE.md, REVIEW.md, .claude/project.json or .claude/settings.json env, or one lacks a section."
when_to_use: "A repository has no CLAUDE.md, REVIEW.md, .claude/project.json or .claude/settings.json env, or one lacks a section."
user-invocable: false
disable-slash-command: true
metadata:
  owner: Oliver Assad
  enforced-by: none
  version: 1.0.0
---

# New project

Writes the three files the team needs. Never overwrite a file that exists: add the missing parts. Never guess a command. Write `none` where the repo has no answer.

1. Read what exists: `CLAUDE.md`, `AGENTS.md`, `REVIEW.md`, `.claude/project.json`, manifests, scripts, CI files.
2. Write `CLAUDE.md`, under one page. Move the content of an old `AGENTS.md` here, then remove the old file (confirm first).

```markdown
# <project>

## Tracker
Linear team <KEY>, project <name>.

## Stack
<languages, frameworks, data, hosting>

## Commands
Install: <cmd>. Check: <cmd>, with its healthy output. Test: <cmd>. Generate: <cmd>. Deploy: <how>. Rollback: <how>.

## Slow suites
<area path>: <command> (one line per area)

## Paths
<area>: <path> - <owner agent>
Generated files: <paths>
Design reference: <path>

## Traps
<A mistake made twice. Empty at the start.>
```

3. Write `REVIEW.md`: the review passes (bugs, security, plan), severity (`Important`, `Nit`), a cap of five nits, and what to skip (generated files, lockfiles, formatting the linter fixes).
4. Write `.claude/project.json`. The hooks read it. A missing key turns its hook off.

```json
{
  "source": ["src/**"],
  "tests": ["**/*.test.*", "e2e/**"],
  "check": "<command: lint, typecheck, tests>"
}
```

Keys: `source` globs of product code. `tests` globs of test files (the test guard reads both). `check` is the full project check. Take each value from the manifest or CI file. No source for a key: leave the key out.

5. Merge into `.claude/settings.json` (keep what is there): the marketplaces, the enabled plugins, and the mode levels. The plugins read the levels from the environment when the session starts, so only settings set them before the first hook runs.

```json
{
  "extraKnownMarketplaces": {
    "aolidev-ai": { "source": { "source": "github", "repo": "aolidev/aolidev-ai" } },
    "caveman": { "source": { "source": "github", "repo": "JuliusBrussee/caveman" } },
    "ponytail": { "source": { "source": "github", "repo": "DietrichGebert/ponytail" } }
  },
  "enabledPlugins": { "aolidev-ai@aolidev-ai": true },
  "env": { "CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra" }
}
```

6. Ask the operator for the Linear board (list teams and projects through Composio). Write it into `## Tracker`.
7. Add `.worktrees/` to `.gitignore`. Lane worktrees live there.
8. List the files written. Do not commit unless asked.
