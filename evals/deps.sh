#!/usr/bin/env bash
# Copies this plugin and the installed caveman and ponytail plugins into
# evals/<case>/deps/. Why: an eval run has an isolated home, so the plugin's
# dependencies are not installed there. A case loads them with `plugins:`,
# which must name real folders inside the case (no symlink, nothing outside),
# and which replaces the plugin under test, so this plugin is copied too.
# Run the eval with TMPDIR outside /tmp: its sandbox denies writes to /tmp,
# which would make the run workspace read-only.
set -euo pipefail
cd "$(dirname "$0")"
cache="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/cache"
skip=(--exclude /engine --exclude /proxy --exclude /packages --exclude /docs --exclude /tests
      --exclude /benchmarks --exclude /extension --exclude /mcp --exclude /assets --exclude .git
      --exclude __pycache__ --exclude .pytest_cache)
for dep in caveman ponytail; do
  src=$(ls -d "$cache/$dep/$dep"/*/ 2>/dev/null | sort -V | tail -1 || true)
  [ -n "$src" ] || { echo "missing: $dep (claude plugin install $dep@$dep)" >&2; exit 1; }
  for case in */graders; do
    dst="$(dirname "$case")/deps/$dep"
    mkdir -p "$dst" && rsync -a --delete "${skip[@]}" "$src" "$dst/"
  done
done
for case in */graders; do
  rsync -a --delete --exclude /evals --exclude /docs --exclude .git --exclude __pycache__ --exclude .pytest_cache ../ "$(dirname "$case")/deps/aolidev-ai/"
done
echo "deps copied: $(ls -d */deps | wc -l) cases"
