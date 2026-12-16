#!/bin/sh
# Merge main into gcp and rebuild the Antigravity files (REC-2202). Stops before the commit: read the diff, then commit.
# On a conflict main wins (-X theirs); agy_build.py then writes the generated files again from main.
set -eu
cd "$(git rev-parse --show-toplevel)"
[ "$(git branch --show-current)" = gcp ] || { echo "agy_sync: run on branch gcp" >&2; exit 1; }
if ! git merge --no-commit --no-ff -X theirs main; then
  echo "agy_sync: merge stopped (a conflict -X theirs cannot solve, such as modify/delete):" >&2
  git diff --name-only --diff-filter=U >&2
  exit 1
fi
python3 scripts/agy_build.py --from main
git add -A
python3 -m pytest hooks/ skills/ scripts/ -q
echo "agy_sync: merged and rebuilt, not committed. Read 'git diff --cached', then 'git commit'."
