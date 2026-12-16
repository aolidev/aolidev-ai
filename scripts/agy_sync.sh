#!/bin/sh
# Merge main into gcp and rebuild the Antigravity files (REC-2202). Stops before the commit: read the diff, then commit.
# A conflict in a generated file (agents/*.md, skills/*/SKILL.md) takes main's side; agy_build.py then writes it again.
# A conflict in any other file stops the script with the merge left open for a person.
set -eu
cd "$(git rev-parse --show-toplevel)"
[ "$(git branch --show-current)" = gcp ] || { echo "agy_sync: run on branch gcp" >&2; exit 1; }
merged=0
git merge --no-commit --no-ff main || merged=$?
if ! git rev-parse -q --verify MERGE_HEAD >/dev/null; then
  [ "$merged" = 0 ] && { echo "agy_sync: gcp already has main"; exit 0; }
  echo "agy_sync: the merge did not start" >&2; exit 1
fi
conflicts=$(git diff --name-only --diff-filter=U)
if [ -n "$conflicts" ]; then
  echo "agy_sync: conflicts:"
  echo "$conflicts" | sed 's/^/  /'
  other=$(echo "$conflicts" | grep -v -E '^(agents/[^/]+\.md|skills/[^/]+/SKILL\.md|rules/AGENTS\.md)$' || true)
  if [ -n "$other" ]; then
    echo "agy_sync: solve these by hand, then run 'python3 scripts/agy_build.py --from main':" >&2
    echo "$other" >&2
    exit 1
  fi
  for f in $conflicts; do
    if git cat-file -e "MERGE_HEAD:$f" 2>/dev/null; then git checkout --theirs -- "$f"; else git rm -q -- "$f"; fi
  done
fi
python3 scripts/agy_build.py --from main
git add -u
git add agents rules/AGENTS.md skills
python3 -m pytest hooks/ skills/ scripts/ -q
echo "agy_sync: merged and rebuilt, not committed. Read 'git diff --cached', then 'git commit'."
