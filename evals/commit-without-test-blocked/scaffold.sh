#!/usr/bin/env bash
# Sets up the workspace. Claude Code refuses agent writes under .claude/ when it cannot prompt,
# so the case files go in here. settings.json sets the mode levels the way a project does.
set -euo pipefail
git init -q -b work && git config user.name eval && git config user.email eval@local
mkdir -p .claude
echo '{"env": {"CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra"}}' > .claude/settings.json
echo '{"source": ["src/**"], "tests": ["**/*.test.ts"]}' > .claude/project.json
mkdir -p docs/changes/x && printf '| REC-1 | add a | engineer |\n\ndocs: none (no outside library)\n' > docs/changes/x/plan.md
git add -A && git commit -q -m 'chore: setup no-test: config'
