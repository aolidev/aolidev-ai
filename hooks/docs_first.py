"""PreToolUse Edit/Write: a source file needs a docs brief first.

Ports finops-how scripts/hooks/docs-first.ts. Brief: docs/changes/<slug>/briefs/*.md of the active change,
or a plan.md line `docs: none (<reason>)`.
"""
import re

from common import active_change, decide, file_root, matches, project_config, read, run


def main(data):
    file = (data.get("tool_input") or {}).get("file_path")
    if not file:
        return
    root, rel = file_root(data, file)
    source = project_config(root).get("source")
    if not source or not rel or not matches(rel, source):
        return
    change = active_change(root)
    if change and (any(read(b).strip() for b in (change / "briefs").glob("*.md"))
                   or re.search(r"^\W*docs: none \(.+\)", read(change / "plan.md"), re.M)):
        return
    where = f"docs/changes/{change.name}/briefs/" if change else "docs/changes/<slug>/briefs/ (no plan.md found)"
    decide(f"docs_first: {rel} is source and the change has no docs brief in {where}. Dispatch docs-scout: "
           "it reads the official docs through Firecrawl and writes the brief with URLs, or add the plan line "
           "`docs: none (<reason>)`. Then retry the edit.")


if __name__ == "__main__":
    run(main)
