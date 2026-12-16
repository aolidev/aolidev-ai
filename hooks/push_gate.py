"""PreToolUse Bash: `git push` and `gh pr create` need a passing verdict for HEAD. Fails closed.

A verdict is docs/changes/<slug>/verdicts/*.md with the lines `SHA: <HEAD sha>` and `GATE: PASS`.
"""
import os
import re

from common import commands, decide, git, git_at, git_calls, project_root, read, run, shell_cwd, verdict_sha, verdicts

PR_SLUGS = ("GITHUB_CREATE_A_PULL_REQUEST",)


def gated(tool_input):
    """A branch push, `gh pr create`, or a Composio pull request create. Quoted text is data."""
    if any((t.get("tool_slug") or "").upper() in PR_SLUGS for t in tool_input.get("tools") or []):
        return True
    command = tool_input.get("command") or ""
    # Deleting a branch or pushing only tags ships no new code. Any other refspec, or none without --tags, is a branch.
    # shortcut: the value of `-o x` reads as the remote, which only adds blocks; a `-d` after such a flag is read as delete.
    def ships_code(args):
        if any(a in ("--delete", "-d") for a in args):
            return False
        refspecs = [a for a in args if not a.startswith("-")][1:]
        return any(not r.split(":")[-1].lstrip("+").startswith("refs/tags/") for r in refspecs) if refspecs else "--tags" not in args
    branch_push = any(ships_code(args) for sub, args, _ in git_calls(command) if sub == "push")
    pr = any(words[0].endswith("gh") and [w for i, w in enumerate(words[1:]) if not (w.startswith("-") or i and words[i] in ("-R", "--repo"))][:2] == ["pr", "create"]
             for _, words in commands(command))
    return branch_push or pr


def only_verdicts_since(root, sha):
    """Committing the verdict moves HEAD: a verdict still holds when the code tree equals the verified one."""
    files = git(root, "diff", "--name-only", "--no-renames", sha, "HEAD").splitlines()
    return bool(files) and all(re.match(r"docs/changes/[^/]+/verdicts/", f) for f in files)


def passed(root, head):
    for path in verdicts(root):
        text = read(path)
        sha = verdict_sha(text)
        if sha and re.search(r"^GATE:\s*PASS\b", text, re.M) and (head.startswith(sha) or only_verdicts_since(root, sha)):
            return True
    return False


def main(data):
    if not gated(data.get("tool_input") or {}):
        return
    tool_input = data.get("tool_input") or {}
    # A Composio call has no shell: it acts on the project, not on the shell cwd.
    at = git_at(tool_input["command"], ("push", "gh"), shell_cwd(data)) if tool_input.get("command") else os.environ.get("CLAUDE_PROJECT_DIR")
    root = project_root(data, at)
    head = git(root, "rev-parse", "HEAD")
    if not head:
        raise RuntimeError("no HEAD commit")
    if not passed(root, head):
        decide(f"push_gate: no verdict for HEAD {head[:7]}: need docs/changes/<slug>/verdicts/*.md with "
               f"`SHA: {head[:7]}` and `GATE: PASS`. Run the verify stage of /develop.")


if __name__ == "__main__":
    run(main, closed=True)
