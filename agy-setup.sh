#!/bin/sh
# Install aolidev-ai for Google Antigravity from branch gcp (REC-2201).
# Usage: sh agy-setup.sh              all projects (~/.gemini/config/plugins)
#        sh agy-setup.sh --project D  one project (D/.agents/plugins)
# Run it again to update. `agy plugin install <url>` takes no branch, so it would install main (the Claude plugin).
# It runs no third-party code: it prints the dependency installs for a person to run.
set -eu

main() {
  repo=${AOLIDEV_AI_REPO:-https://github.com/aolidev/aolidev-ai}
  case "${1:-}" in
    --project) dest="${2:?agy-setup: --project needs a folder}/.agents/plugins/aolidev-ai" ;;
    "") dest="$HOME/.gemini/config/plugins/aolidev-ai" ;;
    *) echo "agy-setup: unknown option $1" >&2; exit 2 ;;
  esac
  if [ -d "$dest/.git" ]; then
    git -C "$dest" fetch -q origin gcp
    git -C "$dest" merge -q --ff-only FETCH_HEAD || {
      echo "agy-setup: $dest has local changes or commits that block the update. Remove the folder and run again." >&2; exit 1; }
    [ -z "$(git -C "$dest" status --porcelain)" ] || echo "agy-setup: $dest keeps local edits." >&2
  elif [ -e "$dest" ]; then
    echo "agy-setup: $dest exists and is not a git clone. Remove it and run again." >&2; exit 1
  else
    mkdir -p "$(dirname "$dest")"
    git clone -q --depth 1 --branch gcp "$repo" "$dest"
  fi
  echo "agy-setup: aolidev-ai is in $dest"
  echo "agy-setup: install the dependencies, each by its own Antigravity install (INSTALL.md of each repository):"
  echo "  agy plugin install https://github.com/DietrichGebert/ponytail"
  echo "  npx -y github:JuliusBrussee/caveman -- --only antigravity-cli"
  echo "  curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | RTK_VERSION=v1.4.0 sh && rtk init -g --agent antigravity --auto-patch"
}

main "$@"
