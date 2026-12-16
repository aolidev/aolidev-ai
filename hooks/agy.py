"""Antigravity adapter: run a Claude hook of this folder on Antigravity input, print Antigravity output (REC-2200).

hooks.json at the plugin root runs `python3 ./hooks/agy.py <hook> [args]`, with cwd = plugin root.
Contract: docs/changes/aolidev-ai/briefs/antigravity.md 5a, from https://antigravity.google/docs/hooks/ and
https://antigravity.google/docs/build-plugins/#lifecycle-hooks (scraped 2026-12-16).
Antigravity fails open on a non-zero exit or bad JSON, so this script always exits 0 with JSON, and a hook that
fails closed in Claude (`run(main, closed=True)`) denies here on any error.
"""
import contextlib
import io
import json
import os
import re
import runpy
import sys
from pathlib import Path

HOOKS = Path(__file__).resolve().parent
COMPOSIO = "COMPOSIO_MULTI_EXECUTE_TOOL"  # the one MCP tool the Claude hooks.json matches


def claude_input(data):
    """Antigravity stdin (camelCase) as the dict a Claude hook reads, or None when Claude would not run the hook."""
    call = data.get("toolCall") or {}
    name, args = call.get("name") or "", call.get("args") or {}
    if name == "run_command":
        # shortcut: arg key CommandLine is not in the brief; `command` too, until an Antigravity run shows the key.
        tool_input = {"command": args.get("CommandLine") or args.get("command") or ""}
    elif name == "call_mcp_tool":  # lazy MCP call: the tool is named in the args
        if args.get("ToolName") != COMPOSIO:
            return None
        tool_input = args.get("Arguments") or args.get("arguments") or {}
    elif name.startswith("mcp_"):  # eager MCP tool: mcp_<server>_<tool>, args are the tool's own
        if not name.endswith(COMPOSIO):
            return None
        tool_input = args
    else:
        tool_input = args
    return {"tool_name": name, "tool_input": tool_input, "cwd": data.get("cwd"), "hook_event_name": data.get("hookEventName")}


def antigravity(stdout):
    """Claude hook output lines as one Antigravity output object."""
    out = {}
    for line in stdout.splitlines():
        spec = json.loads(line).get("hookSpecificOutput") or {}
        if spec.get("permissionDecision") in ("deny", "ask"):
            out = {"decision": spec["permissionDecision"], "reason": spec.get("permissionDecisionReason", "")}
        elif "additionalContext" in spec:
            out = {"injectSteps": [{"systemMessage": {"systemMessage": spec["additionalContext"]}}]}
    return out


def main(argv, raw):
    hook = argv[1] if len(argv) > 1 else ""
    path = HOOKS / f"{hook}.py"
    if not re.fullmatch(r"\w+", hook) or hook == "agy" or not path.is_file():
        return {"decision": "deny", "reason": f"agy: no hook `{hook}`. Fix hooks.json."}
    closed = "run(main, closed=True)" in path.read_text()
    try:
        data = claude_input(json.loads(raw or "{}"))
        if data is None:
            return {}
        if data["cwd"]:
            os.environ.setdefault("CLAUDE_PROJECT_DIR", data["cwd"])
        sys.argv, sys.stdin, out = [str(path), *argv[2:]], io.StringIO(json.dumps(data)), io.StringIO()
        sys.path.insert(0, str(HOOKS))
        with contextlib.redirect_stdout(out):
            runpy.run_path(str(path), run_name="__main__")  # the hook's own run(): its errors, open or closed, as in Claude
        return antigravity(out.getvalue())
    except Exception as err:  # noqa: BLE001 — adapter error: same side as the hook fails on
        if closed:
            return {"decision": "deny", "reason": f"{hook}: cannot decide ({err}), so the call is refused. Fix the hook or run the command by hand."}
        print(f"{hook}: skipped ({err})", file=sys.stderr)
        return {}


if __name__ == "__main__":
    print(json.dumps(main(list(sys.argv), sys.stdin.read())))
