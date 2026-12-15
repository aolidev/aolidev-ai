"""Context hooks: `core` (SessionStart) and `subagent` (SubagentStart)."""
import os
import sys
from pathlib import Path

from common import context, read, run

PLUGIN = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)
MODES = "CAVEMAN MODE ACTIVE — mode: ultracave\nPONYTAIL MODE ACTIVE — level: ultra"
EVENTS = {"core": "SessionStart", "subagent": "SubagentStart"}


def core():
    return read(PLUGIN / "CLAUDE.md") or read(PLUGIN / "AGENTS.md")


def main(data):
    mode = sys.argv[1]
    text = {"core": core, "subagent": lambda: f"{core()}\n{MODES}"}[mode]()
    context(EVENTS[mode], text)


if __name__ == "__main__":
    run(main)
