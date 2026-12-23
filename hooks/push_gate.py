"""PreToolUse Bash and GitHub tools: `git push` and a pull request create need a passing verdict for HEAD. Fails closed.

A verdict is docs/changes/<slug>/verdicts/*.md with the lines `SHA: <HEAD sha>` and `GATE: PASS`.
"""
import os
import re

from common import decide, gh_calls, git, git_at, git_calls, project_root, read, run, verdict_sha, verdicts


def gated(data):
    """A branch push, a pull request create with `gh`, or one with a GitHub tool. Quoted text is data."""
    if re.fullmatch(r"mcp__.*__create_pull_request(_with_copilot)?", data.get("tool_name") or ""):
        return True
    command = (data.get("tool_input") or {}).get("command") or ""
    # Deleting a branch or pushing only tags ships no new code. Any other refspec, or none without --tags, is a branch.
    # shortcut: the value of `-o x` reads as the remote, which only adds blocks; a `-d` after such a flag is read as delete.
    def ships_code(args):
        if any(a in ("--delete", "-d") for a in args):
            return False
        refspecs = [a for a in args if not a.startswith("-")][1:]
        return any(not r.split(":")[-1].lstrip("+").startswith("refs/tags/") for r in refspecs) if refspecs else "--tags" not in args
    branch_push = any(ships_code(args) for sub, args, _ in git_calls(command) if sub == "push")
    pr = any(re.match(r"pr (create|new)\b", what) or re.fullmatch(r"api POST \S*/pulls/?", what) for what in gh_calls(command))
    return branch_push or pr


def only_verdicts_since(root, sha):
    """Committing the verdict or the plan's log moves HEAD: a verdict still holds when nothing else changed."""
    files = git(root, "diff", "--name-only", "--no-renames", sha, "HEAD").splitlines()
    return bool(files) and all(re.match(r"docs/changes/[^/]+/(verdicts/|plan\.md$)", f) for f in files)


def passed(root, head):
    for path in verdicts(root):
        text = read(path)
        sha = verdict_sha(text)
        if sha and re.search(r"^GATE:\s*PASS\b", text, re.M) and (head.startswith(sha) or only_verdicts_since(root, sha)):
            return True
    return False


def main(data):
    if not gated(data):
        return
    tool_input = data.get("tool_input") or {}
    # A tool call has no shell: it acts on the project, not on the shell cwd.
    at = git_at(tool_input["command"]) if tool_input.get("command") else os.environ.get("CLAUDE_PROJECT_DIR")
    root = project_root(data, at)
    head = git(root, "rev-parse", "HEAD")
    if not head:
        raise RuntimeError("no HEAD commit")
    if not passed(root, head):
        decide(f"push_gate: no verdict for HEAD {head[:7]}: need docs/changes/<slug>/verdicts/*.md with "
               f"`SHA: {head[:7]}` and `GATE: PASS`. Run the qa stage of /develop.")


if __name__ == "__main__":
    run(main, closed=True)
