#!/bin/sh
# Install aolidev-ai for Google Antigravity from branch gcp (REC-2201).
# Usage: sh agy-setup.sh              all projects (~/.gemini/config/plugins)
#        sh agy-setup.sh --project D  one project (D/.agents/plugins)
# Run it again to update. `agy plugin install <url>` takes no branch, so it would install main (the Claude plugin).
set -eu
repo=${AOLIDEV_AI_REPO:-https://github.com/aolidev/aolidev-ai}
case "${1:-}" in
  --project) dest="${2:?agy-setup: --project needs a folder}/.agents/plugins/aolidev-ai" ;;
  "") dest="$HOME/.gemini/config/plugins/aolidev-ai" ;;
  *) echo "agy-setup: unknown option $1" >&2; exit 2 ;;
esac
if [ -d "$dest/.git" ]; then
  git -C "$dest" fetch origin gcp
  git -C "$dest" merge --ff-only FETCH_HEAD
else
  mkdir -p "$(dirname "$dest")"
  git clone --depth 1 --branch gcp "$repo" "$dest"
fi
echo "agy-setup: aolidev-ai in $dest"
# The dependencies, each by its own documented Antigravity install (INSTALL.md of each repository).
if command -v agy >/dev/null 2>&1; then
  agy plugin install https://github.com/DietrichGebert/ponytail
  npx -y github:JuliusBrussee/caveman -- --only antigravity-cli
else
  echo "agy-setup: agy not on PATH, so caveman and ponytail are not installed. Install agy, then run this again." >&2
fi
