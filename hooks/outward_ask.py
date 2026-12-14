"""PreToolUse Composio execute: ask the operator before any outward write (GitHub, Linear, Slack, Gmail, deploy)."""
import json

from common import decide, run

READ = {"LIST", "GET", "SEARCH", "FETCH", "FIND", "RETRIEVE", "SCRAPE", "CRAWL", "CHECK", "COUNT"}
WRITE = {"CREATE", "UPDATE", "MERGE", "DELETE", "REMOVE", "ADD", "SEND", "POST", "PUSH", "REPLY", "FORWARD",
         "ARCHIVE", "TRASH", "PUBLISH", "DEPLOY", "UPLOAD", "SET", "MOVE", "ASSIGN", "INVITE", "CLOSE", "REOPEN"}


def outward(tool):
    """A write verb in the slug, unless the action (word after the toolkit) is a read. Example: GITHUB_CREATE_A_PULL_REQUEST."""
    slug = (tool.get("tool_slug") or "").upper()
    if slug.endswith("RUN_QUERY_OR_MUTATION"):
        return "mutation" in json.dumps(tool.get("arguments", "")).lower()
    words = slug.split("_")[1:]
    return bool(words) and words[0] not in READ and bool(WRITE & set(words))


def main(data):
    slugs = [t.get("tool_slug") for t in (data.get("tool_input") or {}).get("tools") or [] if outward(t)]
    if slugs:
        decide(f"outward_ask: outward write {', '.join(slugs)}. The operator confirms.", "ask")


if __name__ == "__main__":
    run(main)
