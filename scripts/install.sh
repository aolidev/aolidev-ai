#!/usr/bin/env bash
# Installs rtk, caveman and ponytail for Claude Code, and the rules of this repository.
# Each tool comes from its own kit, with the install steps its docs give.
# The same script runs as a cloud setup script and on a local machine. Safe to re-run.
#   curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/main/scripts/install.sh | bash
set -uo pipefail
RTK_VERSION="${RTK_VERSION:-v1.4.0}"
failed=()

command -v node >/dev/null || echo "install: node not on PATH; the caveman and ponytail hooks need it" >&2

# rtk: install script, then the Claude Code hook (github.com/rtk-ai/rtk, "Install & forget").
if [ "$(rtk --version 2>/dev/null)" != "rtk ${RTK_VERSION#v}" ]; then
  curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | RTK_VERSION="$RTK_VERSION" sh || failed+=(rtk)
fi
rtk init -g --agent claude --auto-patch </dev/null || failed+=("rtk init")

# Plugins: the Claude Code install of each README (marketplace add, then install).
# A re-run also updates the marketplaces and plugins, so a machine gets the latest kit.
for m in JuliusBrussee/caveman DietrichGebert/ponytail; do
  claude plugin marketplace add "$m" || failed+=("$m")
done
for m in caveman ponytail; do
  claude plugin marketplace update "$m" || failed+=("update $m")
done
for p in caveman@caveman ponytail@ponytail; do
  { claude plugin install "$p" && claude plugin update "$p"; } || failed+=("$p")
done

# The rules apply to every project through the user rules folder.
mkdir -p "$HOME/.claude/rules"
if curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/main/AGENTS.md -o "$HOME/.claude/rules/aolidev-ai.md"; then
  # The rules and the claude.ai account skills replace the old plugin. It is absent on a new machine.
  claude plugin uninstall aolidev-ai@aolidev-ai >/dev/null 2>&1 || true
  claude plugin marketplace remove aolidev-ai >/dev/null 2>&1 || true
else
  failed+=(rules)
fi

# Mode levels: the defaultMode field of each plugin's config file. Keeps the other keys.
mode() {
  local f="${XDG_CONFIG_HOME:-$HOME/.config}/$1/config.json"
  mkdir -p "$(dirname "$f")"
  node -e 'const fs=require("fs"),[f,m]=process.argv.slice(1);let c={};try{c=JSON.parse(fs.readFileSync(f,"utf8"))}catch{}c.defaultMode=m;fs.writeFileSync(f,JSON.stringify(c,null,2)+"\n")' "$f" "$2" \
    || failed+=("$1 mode")
}
mode caveman ultracave
mode ponytail ultra

if [ ${#failed[@]} -gt 0 ]; then
  echo "install: failed: ${failed[*]}" >&2
  exit 1
fi
echo "install: rtk, caveman, ponytail and the rules ready"
