"""PreToolUse Composio execute: ask the operator before a write to GitHub, Linear or a deploy tool."""
import json
import re

from common import decide, run

WRITE = re.compile(r"^GITHUB_.*(MERGE|CREATE_A_PULL|PUSH|CREATE_OR_UPDATE_FILE|COMMENT|CREATE_AN_ISSUE)"
                   r"|^LINEAR_.*(CREATE|UPDATE|DELETE)|DEPLOY")


def outward(tool):
    slug = (tool.get("tool_slug") or "").upper()
    if slug == "LINEAR_RUN_QUERY_OR_MUTATION":
        return "mutation" in json.dumps(tool.get("arguments", "")).lower()
    return bool(WRITE.search(slug))


def main(data):
    slugs = [t.get("tool_slug") for t in (data.get("tool_input") or {}).get("tools") or [] if outward(t)]
    if slugs:
        decide(f"outward_ask: outward write {', '.join(slugs)}. The operator confirms.", "ask")


if __name__ == "__main__":
    run(main)
