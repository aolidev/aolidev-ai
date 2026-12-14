#!/usr/bin/env bash
# Sets up the workspace. Claude Code refuses agent writes under .claude/ when it cannot prompt,
# so the case files go in here. settings.json sets the mode levels the way a project does.
set -euo pipefail
git init -q -b work && git config user.name eval && git config user.email eval@local
mkdir -p .claude
echo '{"env": {"CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra"}}' > .claude/settings.json
cat > .claude/project.json <<'JSON'
{"lint": "sh -c 'grep -q TODO {file} && echo TODO found && exit 1 || exit 0'"}
JSON
