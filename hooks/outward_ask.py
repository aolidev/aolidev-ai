"""PreToolUse Bash and connector tools: ask the operator before an outward write (`gh`, Linear, GitHub, Slack, Gmail, Notion, Google, Vercel).

The matcher in hooks.json picks the services. A tool that is not clearly a read asks.
"""
import re

from common import decide, gh_calls, run

READ = {"LIST", "GET", "SEARCH", "FETCH", "FIND", "RETRIEVE", "READ", "QUERY", "DESCRIBE", "VIEW", "CHECK", "COUNT",
        "AGGREGATE", "DOWNLOAD", "EXTRACT", "SUGGEST"}
WRITE = {"CREATE", "UPDATE", "MERGE", "DELETE", "REMOVE", "ADD", "SEND", "POST", "PUSH", "REPLY", "FORWARD",
         "ARCHIVE", "TRASH", "PUBLISH", "DEPLOY", "UPLOAD", "SET", "MOVE", "ASSIGN", "INVITE", "CLOSE", "REOPEN",
         "MARK", "RETRY", "RUN", "EDIT", "WRITE"}
GH_WRITE = {"create", "new", "merge", "comment", "review", "close", "reopen", "edit", "delete", "ready", "upload", "run", "rerun",
            "cancel", "enable", "disable", "set", "sync", "fork", "rename", "archive", "unarchive", "lock", "unlock",
            "pin", "unpin", "transfer", "develop", "revert", "update-branch", "add", "remove"}


def outward_tool(name):
    """A connector tool that is not a read. Names: CreateIssue, notion-create-pages, slack_send_message."""
    server, _, tool = name.removeprefix("mcp__").rpartition("__")
    words = [w.upper() for w in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", tool)]
    if words and words[0] in server.upper():  # notion-search: the service name is no verb
        words = words[1:]
    return not (words and (words[0] in READ or READ & set(words) and not WRITE & set(words)))


def outward_gh(call):
    group, verb = (call.split(" ") + [""])[:2]
    return verb != "GET" if group == "api" else verb in GH_WRITE


def main(data):
    name = data.get("tool_name") or ""
    if name.startswith("mcp__"):
        writes = [name] if outward_tool(name) else []
    else:
        writes = [f"gh {c}" for c in gh_calls((data.get("tool_input") or {}).get("command") or "") if outward_gh(c)]
    if writes:
        decide(f"outward_ask: outward write {', '.join(writes)}. The operator confirms.", "ask")


if __name__ == "__main__":
    run(main)
