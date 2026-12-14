"""SessionStart hook: the boot status block (REC-1954).

Prints one JSON object. Claude Code shows `systemMessage` to the operator and
adds `additionalContext` for Claude. Fields: https://code.claude.com/docs/en/hooks
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
CLAUDE = HOME / ".claude"


def read(path):
    try:
        return Path(path).read_text()
    except OSError:
        return ""


def run(*cmd, cwd=None):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=3).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def found(path):
    return "ok" if Path(path).is_file() else "missing"


def count(root, pattern):
    return len(list(Path(root).glob(pattern))) if Path(root).is_dir() else 0


def servers(path):
    try:
        return list(json.loads(read(path) or "{}").get("mcpServers", {}))
    except (ValueError, AttributeError):
        return [f"unreadable {Path(path).name}"]


def mcp_servers(project):
    names = servers(HOME / ".claude.json") + servers(Path(project) / ".mcp.json")
    return ", ".join(sorted(set(names))) or "none"


def settings():
    return read(CLAUDE / "settings.json")


def repo(project):
    m = re.search(r"github\.com[:/](.+?)(\.git)?$", run("git", "remote", "get-url", "origin", cwd=project))
    return m.group(1) if m else None


def tracker(project):
    for name in ("CLAUDE.md", "AGENTS.md"):
        m = re.search(r"^## Tracker\s*\n+(.+)", read(Path(project) / name), re.M)
        if m:
            return m.group(1).strip()
    # Team rule: the Linear project has the same name as the repository.
    name = repo(project)
    return f"project {name.split('/')[-1]} (repository name)" if name else "missing (no ## Tracker, no GitHub origin)"


def github(project):
    name = repo(project)
    branch = run("git", "branch", "--show-current", cwd=project)
    return f"{name} on {branch or 'detached'}" if name else "missing (no GitHub origin)"


def version(plugin):
    try:
        return json.loads(read(Path(plugin) / ".claude-plugin" / "plugin.json")).get("version", "unknown")
    except ValueError:
        return "unknown"


def rtk_path():
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    local = Path(data, "bin", "rtk") if data else None
    return shutil.which("rtk") or (str(local) if local and local.is_file() else None)


def modes(plugin):
    caveman = read(CLAUDE / ".caveman-active").strip() or "off"
    ponytail = os.environ.get("PONYTAIL_DEFAULT_MODE", "unset")
    on = lambda key: "on" if f'"{key}": true' in settings() else "off"
    path = rtk_path()
    rtk = f"{run(path, '--version').removeprefix('rtk ')} at {path}" if path else "missing"
    hooked = "rtk hook claude" in settings() + read(Path(plugin) / "hooks" / "hooks.json")
    return f"caveman {caveman} (plugin {on('caveman@caveman')}), ponytail {ponytail} (plugin {on('ponytail@ponytail')}), rtk {rtk} (hook {'on' if hooked else 'off'})"


def block(plugin, project):
    lines = [
        f"Rules: oa-agents {version(plugin)}, team CLAUDE.md {found(Path(plugin) / 'CLAUDE.md')}, project CLAUDE.md {found(Path(project) / 'CLAUDE.md')}, AGENTS.md {found(Path(project) / 'AGENTS.md')}",
        f"Agents and skills: team {count(plugin, 'agents/*.md')} agents, {count(plugin, 'skills/*/SKILL.md')} skills; project {count(Path(project) / '.claude', 'agents/*.md')} agents, {count(Path(project) / '.claude', 'skills/*/SKILL.md')} skills",
        f"MCP: config {mcp_servers(project)}; Composio check (ToolSearch COMPOSIO_SEARCH_TOOLS)",
        f"Modes: {modes(plugin)}",
        f"Linear: {tracker(project)}",
        f"GitHub: {github(project)}",
    ]
    return "Boot status\n" + "\n".join(f"{i}. {l}" for i, l in enumerate(lines, 1))


def output(plugin, project):
    text = block(plugin, project)
    rule = (
        "Team rule: this block was taken while the other plugins still start, so a line can read off or missing. "
        "Before the first reply: fix each missing or off line, run ToolSearch COMPOSIO_SEARCH_TOOLS, "
        f"then run `python3 {Path(__file__).resolve()} --text` and open the first reply with that block, "
        "with `Composio check` replaced by `Composio connected` or `Composio missing`. Every line must be green.\n\n"
    )
    return {
        "systemMessage": text,
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": rule + text},
    }


if __name__ == "__main__":
    plugin = os.environ.get("CLAUDE_PLUGIN_ROOT", str(Path(__file__).resolve().parent.parent))
    project = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    print(block(plugin, project) if "--text" in sys.argv else json.dumps(output(plugin, project)))
