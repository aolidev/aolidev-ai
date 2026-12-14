"""PreToolUse Edit/Write: a fix ticket keeps its existing tests. Only new test files may be written.

The ticket id comes from the branch (REC-123); its plan.md line must say `kind: fix`.
"""
import re

from common import active_change, base_ref, branch, decide, git, matches, project_config, project_root, read, relative, run


def is_fix(root):
    ticket = re.search(r"[A-Z]+-\d+", branch(root), re.I)
    change = active_change(root)
    if not ticket or not change:
        return False
    # shortcut: one plan line holds the ticket id and its kind; upgrade if plans move kind to a table column.
    lines = read(change / "plan.md").splitlines()
    return any(ticket.group(0).upper() in l.upper() and re.search(r"kind:\s*fix\b", l) for l in lines)


def main(data):
    file = (data.get("tool_input") or {}).get("file_path")
    root = project_root(data)
    tests = project_config(root).get("tests")
    rel = file and relative(root, file)
    if not tests or not rel or not matches(rel, tests) or not is_fix(root):
        return
    base = base_ref(root)
    if base and git(root, "rev-parse", "--verify", "-q", f"{base}:{rel}"):
        decide(f"fix_guard: {rel} is an existing test on {base} and this ticket is a fix. Do not change it to get green; "
               "write the reproducing test in a new test file.")


if __name__ == "__main__":
    run(main)
