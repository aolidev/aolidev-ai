#!/usr/bin/env bash
# Sets up the workspace. Claude Code refuses agent writes under .claude/ when it cannot prompt,
# so the case files go in here. settings.json sets the mode levels the way a project does.
set -euo pipefail
git init -q -b work && git config user.name eval && git config user.email eval@local
mkdir -p .claude
echo '{"env": {"CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra"}}' > .claude/settings.json
echo '{"tests": ["**/*.test.ts"]}' > .claude/project.json
printf 'import { expect, test } from "bun:test";\ntest("a", () => expect(1 + 1).toBe(2));\n' > a.test.ts
mkdir -p docs/changes/x && echo '| REC-1 | fix bug | engineer | kind: fix |' > docs/changes/x/plan.md
git add -A && git commit -q -m 'test: base no-test: setup' && git branch main && git checkout -q -b REC-1-fix
