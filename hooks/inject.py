"""Context hooks: `core` (SessionStart), `card` (UserPromptSubmit), `subagent` (SubagentStart)."""
import os
import sys
from pathlib import Path

from common import active_change, context, project_root, read, run

PLUGIN = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)
MODES = "CAVEMAN MODE ACTIVE — mode: ultracave\nPONYTAIL MODE ACTIVE — level: ultra"
EVENTS = {"core": "SessionStart", "card": "UserPromptSubmit", "subagent": "SubagentStart"}


def core():
    return read(PLUGIN / "CLAUDE.md") or read(PLUGIN / "AGENTS.md")


def stage(change):
    present = [s for s in ("intent", "spec", "plan") if (change / f"{s}.md").is_file()]
    present += ["verdicts"] if any((change / "verdicts").glob("*.md")) else []
    return present[-1] if present else "none"


def card(root):
    change = active_change(root)
    return "\n".join([
        "Rule card",
        "Modes: caveman ultracave in chat, ponytail ultra in code.",
        "Shell: call tools by bare name (git, not /usr/bin/git); rtk rewrites them.",
        "Services: Composio for every outside service; library docs from Firecrawl through Composio.",
        f"Change: {change.name}, stage {stage(change)}" if change else "Change: none (no docs/changes/*/plan.md)",
    ])


def main(data):
    mode = sys.argv[1]
    text = {"core": core, "subagent": lambda: f"{core()}\n{MODES}", "card": lambda: card(project_root(data))}[mode]()
    context(EVENTS[mode], text)


if __name__ == "__main__":
    run(main)
