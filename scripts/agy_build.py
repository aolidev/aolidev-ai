"""Build the Antigravity side of the plugin from the Claude files (REC-2202). scripts/agy_sync.sh runs it after a merge.

gcp is the Antigravity branch: Antigravity must never see a Claude-format agent file, so they are read from git.
- agents/<name>.md from `git show <ref>:agents/<name>.md` (ref: main): same body, Antigravity frontmatter.
- rules/AGENTS.md: CLAUDE.md, the mode lines and the browser rule.
- skills/<name>/SKILL.md from `git show <ref>:skills/<name>/SKILL.md`, never in place (a rewrite would stick): `disable-slash-command: true` beside `user-invocable: false`, `when_to_use` folded into
  `description`, `allowed-tools` dropped.
- Text the model reads: the `aolidev-ai:` prefix and Claude-only tool words rewritten (REWRITES).

Formats: docs/changes/aolidev-ai/briefs/antigravity.md, from https://antigravity.google/docs/build-plugins/,
https://antigravity.google/docs/subagents/, https://antigravity.google/docs/skills/ and
https://antigravity.google/docs/migration/claude-code (scraped 2026-12-16).
Usage: python3 scripts/agy_build.py [--check] [--from REF]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))
# Antigravity has no caveman or ponytail hook that sets the level, so the rules carry the mode lines.
MODES = "CAVEMAN MODE ACTIVE — mode: ultracave\nPONYTAIL MODE ACTIVE — level: ultra"

PLUGIN = "aolidev-ai"
# Claude tool -> Antigravity tool; None: no Antigravity tool, dropped.
TOOLS = {"Read": "read_file", "Grep": "read_file", "Glob": "read_file", "Edit": "edit_file", "Write": "write_file",
         "Bash": "run_command", "Agent": "invoke_subagent", "mcp": "call_mcp_tool", "Skill": None, "ToolSearch": None}
MODELS = {"fable": "pro", "opus": "pro", "sonnet": "inherit", "haiku": "flash"}  # plan D2
FOLD = " When to use: "
REWRITES = [  # Claude-only tool words in text the model reads
    ("ToolSearch `select:` the Composio tools", "`call_mcp_tool` runs the Composio tools"),
    ("`mcp__Composio__", "`"),
    ("WebSearch or WebFetch", "`search_web` or the browser"),
]
# https://antigravity.google/docs/hooks/ lists no browser tool; its matcher example names `browser_.*`, which hooks.json
# sends to web_guard. Whether the browser subagent's own calls reach a plugin hook is not documented, so a rule says it too.
BROWSER = ("Antigravity: read web pages and library docs with Firecrawl through `call_mcp_tool` (`COMPOSIO_SEARCH_TOOLS`, "
           "then `COMPOSIO_MULTI_EXECUTE_TOOL`), never with `search_web` or the browser subagent. "
           "web_guard refuses `search_web` and `browser_*` calls.")


def split(text):
    """(frontmatter as {key: raw value} for top-level keys, frontmatter text, body)."""
    _, head, rest = text.split("---\n", 2)
    keys = dict(re.findall(r"^([\w-]+): ?(.*)$", head, re.M))
    return keys, head, rest


def agent(text):
    keys, _, rest = split(text)
    tools = []
    for name in (t.strip() for t in keys["tools"].split(",")):
        tool = TOOLS["mcp" if name.startswith("mcp__") else name]  # KeyError: map the new tool first
        if tool and tool not in tools:
            tools.append(tool)
    # Paths are relative to the agent file (agents/<name>.md). Other plugins' skills (caveman, ponytail): dropped,
    # their mode lines are in rules/AGENTS.md.
    skills = [f"../skills/{s.split(':')[1]}" for s in re.findall(r"[\w-]+:[\w-]+", keys.get("skills", ""))
              if s.startswith(f"{PLUGIN}:")]
    lines = [f"name: {keys['name']}", f"description: {keys['description']}", "subagent: true",
             f"model: {MODELS[keys['model']]}", "tools:", *(f"  - {t}" for t in tools)]
    if skills:
        lines += ["skills:", *(f"  - {s}" for s in skills)]
    return "---\n" + "\n".join(lines) + "\n---\n" + body(rest)


def body(text):
    """Text a model reads, with Claude-only names rewritten. shortcut: a small fixed map; add a line when the test finds a new word."""
    for old, new in REWRITES:
        text = text.replace(old, new)
    text = re.sub(rf"\b{PLUGIN}:(?=[\w-])", "", text)
    # Antigravity has no Skill tool; the model loads a skill by name. Not `/x`: a hidden skill is not in the / menu.
    text = re.sub(r"(^\s*(?:\*\*)?|[-.:] (?:\*\*)?)Skill `([\w-]+)`", r"\1The `\2` skill", text, flags=re.M)
    return re.sub(r"Skill `([\w-]+)`", r"the `\1` skill", text)


def skill(text):
    """Antigravity skill frontmatter: no when_to_use (folded into description) and no allowed-tools."""
    keys, head, rest = split(text)
    if "user-invocable: false\n" in head and "disable-slash-command: true\n" not in head:
        head = head.replace("user-invocable: false\n", "user-invocable: false\ndisable-slash-command: true\n")
    if "when_to_use" in keys:
        raw = keys["description"]
        old = json.loads(raw) if raw.startswith('"') else raw
        base, when = old.split(FOLD)[0], keys["when_to_use"].strip('"')
        new = base if when in base else base + FOLD + when
        if new != old:
            head = head.replace(f"description: {raw}\n", f"description: {json.dumps(new, ensure_ascii=False)}\n")
    head = re.sub(r"(?m)^(when_to_use|allowed-tools):.*\n", "", head)
    return f"---\n{head}---\n{body(rest)}"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def default_ref():
    """`main`, or `origin/main` in a clone that has no local main."""
    ok = subprocess.run(["git", "rev-parse", "--verify", "-q", "main"], cwd=ROOT, capture_output=True).returncode == 0
    return "main" if ok else "origin/main"


def outputs(ref=None):
    """{path: text} for every file this script owns."""
    ref = ref or default_ref()
    out = {ROOT / "rules" / "AGENTS.md": f"{body((ROOT / 'CLAUDE.md').read_text())}\n{MODES}\n\n{BROWSER}\n"}
    for src in git("ls-tree", "--name-only", f"{ref}:agents").split():
        if src.endswith(".md"):
            out[ROOT / "agents" / src] = agent(git("show", f"{ref}:agents/{src}"))
    for name in git("ls-tree", "--name-only", f"{ref}:skills").split():
        if "SKILL.md" in git("ls-tree", "--name-only", f"{ref}:skills/{name}").split():
            out[ROOT / "skills" / name / "SKILL.md"] = skill(git("show", f"{ref}:skills/{name}/SKILL.md"))
    return out


def extra(out):
    """Agent and skill files the ref no longer has."""
    return [p for p in [*(ROOT / "agents").glob("*.md"), *(ROOT / "skills").glob("*/SKILL.md")] if p not in out]


def main(check, ref):
    out = outputs(ref)
    stale = {p: text for p, text in out.items() if not p.exists() or p.read_text() != text}
    for path, text in stale.items():
        print(f"{'stale' if check else 'wrote'}: {path.relative_to(ROOT)}")
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    for path in extra(out):
        print(f"{'extra' if check else 'removed'}: {path.relative_to(ROOT)}")
        if not check:
            path.unlink()
    return 1 if check and (stale or extra(out)) else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    sys.exit(main("--check" in args, args[args.index("--from") + 1] if "--from" in args else None))
