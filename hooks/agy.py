"""Antigravity adapter: run a Claude hook of this folder on Antigravity input, print Antigravity output (REC-2200).

hooks.json at the plugin root runs `python3 ./hooks/agy.py <hook> [args]`, with cwd = plugin root.
Contract and tool arguments: docs/changes/aolidev-ai/briefs/antigravity.md 5a and 9, from
https://antigravity.google/docs/hooks/ (scraped 2026-12-16).
Antigravity fails open on a non-zero exit or bad JSON, so this script always exits 0 with JSON. A call it cannot read
is refused by a hook that fails closed in Claude, and asked about by the others. That ask is a planned difference:
Claude would allow there, but a call no hook could check should not pass unseen.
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
CLOSED = {"git_guard", "push_gate"}  # closed even when the hook file cannot be read


class Unreadable(ValueError):
    """The tool call lacks what the hook must check."""


def is_closed(hook, path):
    try:
        return hook in CLOSED or "run(main, closed=True)" in path.read_text()
    except OSError:
        return hook in CLOSED


def shell_input(name, args):
    """{"command": ...} for a shell call, None for a manage_task action that carries no shell text."""
    if name == "manage_task" and args.get("Action") != "send_input":
        return None  # list, kill, status
    command = args.get("CommandLine" if name == "run_command" else "Input")
    if not isinstance(command, str) or not command.strip():
        raise Unreadable(f"{name} has no command text")
    return {"command": command}


def composio_input(name, args):
    """The Composio tool input, None for any other MCP tool."""
    tool = args.get("ToolName") if name == "call_mcp_tool" else name
    if not isinstance(tool, str):
        raise Unreadable("MCP call has no ToolName")
    if not tool.endswith(COMPOSIO):
        return None
    tool_input = args.get("Arguments") if name == "call_mcp_tool" else args
    if isinstance(tool_input, str):
        try:
            tool_input = json.loads(tool_input)
        except ValueError:
            raise Unreadable("Arguments is not JSON") from None
    tools = tool_input.get("tools") if isinstance(tool_input, dict) else None
    if not isinstance(tools, list) or not all(isinstance(t, dict) and isinstance(t.get("tool_slug"), str) for t in tools):
        raise Unreadable(f"{COMPOSIO} call has no tools list of tool_slug items")
    return tool_input


def claude_input(data):
    """Antigravity stdin (camelCase) as the dict a Claude hook reads, or None when Claude would not run the hook."""
    call = data.get("toolCall") or {}
    name, args = call.get("name") or "", call.get("args") or {}
    if name in ("run_command", "manage_task"):
        tool_input = shell_input(name, args)
    elif name == "call_mcp_tool" or name.startswith("mcp_"):
        tool_input = composio_input(name, args)
    else:
        tool_input = args
    if tool_input is None:
        return None
    return {"tool_name": name, "tool_input": tool_input, "cwd": data.get("cwd"), "hook_event_name": data.get("hookEventName")}


def antigravity(stdout):
    """Claude hook output lines as one Antigravity PreToolUse output ({} is allow)."""
    out = {}
    for line in stdout.splitlines():
        spec = json.loads(line).get("hookSpecificOutput") or {}
        if spec.get("permissionDecision") in ("deny", "ask"):
            out = {"decision": spec["permissionDecision"], "reason": spec.get("permissionDecisionReason", "")}
    return out


def main(argv, stdin):
    hook = argv[1] if len(argv) > 1 else ""
    path = HOOKS / f"{hook}.py"
    closed = hook in CLOSED
    try:
        raw = stdin.read().decode("utf-8", "replace")  # bytes: a strict text decoder would crash outside the try
        if not re.fullmatch(r"\w+", hook) or hook == "agy" or not path.is_file():
            return {"decision": "deny", "reason": f"agy: no hook `{hook}`. Fix hooks.json."}
        closed = is_closed(hook, path)
        try:
            data = claude_input(json.loads(raw or "{}"))
        except (ValueError, AttributeError) as err:  # bad JSON or a call the hook cannot check
            reason = f"{hook}: cannot read the tool call ({err})"
            return {"decision": "deny" if closed else "ask", "reason": reason + (", so the call is refused." if closed else ".")}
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
    print(json.dumps(main(list(sys.argv), sys.stdin.buffer)))
