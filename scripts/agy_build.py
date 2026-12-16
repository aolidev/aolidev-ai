"""Build the Antigravity side of the plugin from the Claude files (REC-2202). Re-run after each merge of main into gcp.

- agents/<name>/agent.md from agents/<name>.md: same body, Antigravity frontmatter.
- rules/AGENTS.md: CLAUDE.md and the mode lines, the text hooks/inject.py gives a subagent.
- skills/*/SKILL.md: `disable-slash-command: true` beside `user-invocable: false`, `when_to_use` folded into `description`.

Formats: docs/changes/aolidev-ai/briefs/antigravity.md, from https://antigravity.google/docs/build-plugins/,
https://antigravity.google/docs/subagents/, https://antigravity.google/docs/skills/ and
https://antigravity.google/docs/migration/claude-code (scraped 2026-12-16).
Usage: python3 scripts/agy_build.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))
from inject import MODES  # noqa: E402

PLUGIN = "aolidev-ai"
# Claude tool -> Antigravity tool; None: no Antigravity tool, dropped.
TOOLS = {"Read": "read_file", "Grep": "read_file", "Glob": "read_file", "Edit": "edit_file", "Write": "write_file",
         "Bash": "run_command", "Agent": "invoke_subagent", "mcp": "call_mcp_tool", "Skill": None, "ToolSearch": None}
MODELS = {"fable": "pro", "opus": "pro", "sonnet": "inherit", "haiku": "flash"}  # plan D2
FOLD = " When to use: "


def split(text):
    """(frontmatter as {key: raw value} for top-level keys, frontmatter text, body)."""
    _, head, body = text.split("---\n", 2)
    keys = dict(re.findall(r"^([\w-]+): ?(.*)$", head, re.M))
    return keys, head, body


def agent(text):
    keys, _, body = split(text)
    tools = []
    for name in (t.strip() for t in keys["tools"].split(",")):
        tool = TOOLS["mcp" if name.startswith("mcp__") else name]  # KeyError: map the new tool first
        if tool and tool not in tools:
            tools.append(tool)
    # Paths are relative to the agent file (agents/<name>/agent.md). Other plugins' skills (caveman, ponytail): dropped,
    # their mode lines are in rules/AGENTS.md.
    skills = [f"../../skills/{s.split(':')[1]}" for s in re.findall(r"[\w-]+:[\w-]+", keys.get("skills", ""))
              if s.startswith(f"{PLUGIN}:")]
    lines = [f"name: {keys['name']}", f"description: {keys['description']}", "subagent: true",
             f"model: {MODELS[keys['model']]}", "tools:", *(f"  - {t}" for t in tools)]
    if skills:
        lines += ["skills:", *(f"  - {s}" for s in skills)]
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def skill(text):
    keys, head, body = split(text)
    new = head
    if "user-invocable: false\n" in head and "disable-slash-command: true\n" not in head:
        new = new.replace("user-invocable: false\n", "user-invocable: false\ndisable-slash-command: true\n")
    desc = keys["description"]
    plain = desc.split(FOLD)[0] + ('"' if FOLD in desc else "")
    if "when_to_use" in keys and not re.search(r"\bUse\b", plain):
        if not (plain.startswith('"') and plain.endswith('"')):
            raise ValueError(f"description not double-quoted: {plain[:40]}")
        plain = plain[:-1] + FOLD + keys["when_to_use"].strip('"') + '"'
    new = new.replace(f"description: {desc}\n", f"description: {plain}\n")
    return f"---\n{new}---\n{body}"


def outputs():
    """{path: text} for every file this script owns."""
    out = {ROOT / "rules" / "AGENTS.md": f"{(ROOT / 'CLAUDE.md').read_text()}\n{MODES}\n"}
    for src in sorted((ROOT / "agents").glob("*.md")):
        out[ROOT / "agents" / src.stem / "agent.md"] = agent(src.read_text())
    for src in sorted((ROOT / "skills").glob("*/SKILL.md")):
        out[src] = skill(src.read_text())
    return out


def main(check):
    stale = {p: text for p, text in outputs().items() if not p.exists() or p.read_text() != text}
    for path, text in stale.items():
        print(f"{'stale' if check else 'wrote'}: {path.relative_to(ROOT)}")
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
