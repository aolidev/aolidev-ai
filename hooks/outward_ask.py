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
GH_READ = {"list", "ls", "view", "status", "diff", "checks", "watch", "download", "checkout", "co", "verify", "verify-asset", "get", "check"}
GH_LOCAL = {"", "auth", "config", "alias", "search", "status", "browse", "completion", "extension", "help", "version", "attestation"}
GH_NESTED = {"deploy-key", "autolink", "gitignore", "license"}  # `gh repo deploy-key add`: the verb is the third word


def outward_tool(name):
    """A connector tool that is not a read. Names: CreateIssue, notion-create-pages, slack_send_message."""
    server, _, tool = name.removeprefix("mcp__").rpartition("__")
    words = [w.upper() for w in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", tool)]
    if words and words[0] in server.upper():  # notion-search: the service name is no verb
        words = words[1:]
    return not (words and (words[0] in READ or READ & set(words) and not WRITE & set(words)))


def outward_gh(call):
    """Any gh call that is not clearly a read. `-list` covers `gh project item-list`."""
    group, verb, third = (call.split(" ") + ["", ""])[:3]
    if group == "api":
        return verb != "GET"
    if verb in GH_NESTED:
        verb = third
    read = not verb or verb in GH_READ or verb.endswith("-list") or (verb == "clone" and group in ("repo", "gist"))
    return group not in GH_LOCAL and not read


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
