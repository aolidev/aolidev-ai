#!/bin/sh
# Merge main into gcp and rebuild the Antigravity files (REC-2202). Stops before the commit: read the diff, then commit.
# A conflict in a generated file (agents/*.md, skills/*/SKILL.md) takes main's side; agy_build.py then writes it again.
# A conflict in any other file stops the script with the merge left open for a person.
set -eu
cd "$(git rev-parse --show-toplevel)"
[ "$(git branch --show-current)" = gcp ] || { echo "agy_sync: run on branch gcp" >&2; exit 1; }
if [ -n "$(git status --porcelain)" ]; then
  echo "agy_sync: the tree has changes. Commit or remove them first:" >&2
  git status --porcelain >&2
  exit 1
fi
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
# Stage only the merge (already staged), the solved conflicts and the files the build wrote or removed.
built=$(python3 scripts/agy_build.py --from main)
[ -z "$built" ] || echo "$built"
for f in $conflicts $(echo "$built" | sed -n -e 's/^wrote: //p' -e 's/^removed: //p'); do
  if [ -e "$f" ]; then git add -- "$f"; else git rm -q --cached --ignore-unmatch -- "$f"; fi
done
python3 -m pytest -p no:cacheprovider hooks/ skills/ scripts/ -q
echo "agy_sync: merged and rebuilt, not committed. Read 'git diff --cached', then 'git commit'."
