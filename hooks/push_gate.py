"""PreToolUse Bash: `git push` and `gh pr create` need a passing verdict for HEAD. Fails closed.

A verdict is docs/changes/<slug>/verdicts/*.md with the lines `SHA: <HEAD sha>` and `GATE: PASS`.
"""
import re

from common import decide, git, project_root, read, run, verdict_sha, verdicts

PUSH = re.compile(r"\bgit\s+push\b([^;&|\n]*)")
PR = re.compile(r"\bgh\s+pr\s+create\b")


def gated(command):
    pushes = PUSH.findall(command)
    # Deleting a branch or pushing tags ships no new code.
    branch_push = any(not re.search(r"--delete\b|--tags\b|\brefs/tags/", args) for args in pushes)
    return branch_push or bool(PR.search(command))


def passed(root, head):
    for path in verdicts(root):
        text = read(path)
        sha = verdict_sha(text)
        if sha and head.startswith(sha) and re.search(r"^GATE:\s*PASS\b", text, re.M):
            return True
    return False


def main(data):
    if not gated((data.get("tool_input") or {}).get("command") or ""):
        return
    root = project_root(data)
    head = git(root, "rev-parse", "HEAD")
    if not head:
        raise RuntimeError("no HEAD commit")
    if not passed(root, head):
        decide(f"push_gate: no verdict for HEAD {head[:7]}: need docs/changes/<slug>/verdicts/*.md with "
               f"`SHA: {head[:7]}` and `GATE: PASS`. Run /verify.")


if __name__ == "__main__":
    run(main, closed=True)
