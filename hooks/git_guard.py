"""PreToolUse Bash: refuse git calls that skip checks or hit protected branches. Fails closed.

Ports finops-how scripts/hooks/rtk-path-guard.ts (absolute tool paths bypass the rtk rewrite).
Only real commands count: text in quotes, commit messages and heredocs is data (common.commands).
"""
import os

from common import SYSTEM_BIN, branch, commands, decide, git, git_at, git_calls, project_root, run

# shortcut: checked-in subset of `rtk --help` tools; add a name when `rtk discover` shows an absolute-path miss.
TOOLS = {"git", "gh", "ls", "tree", "cat", "find", "grep", "rg", "wc", "diff", "curl", "wget", "psql", "bun",
         "bunx", "npm", "npx", "tsc", "prettier", "docker", "kubectl"}
PROTECTED = ("main", "dev")


def targets(args):
    return [a.split(":")[-1].removeprefix("refs/heads/") for a in args if not a.startswith("-")][1:]


def reason(command, data):
    for env, words in commands(command):
        tool = os.path.basename(words[0])
        if words[0].startswith("/") and os.path.dirname(words[0]) in SYSTEM_BIN and tool in TOOLS:
            return f"use `{tool}` or `rtk {tool}`; absolute paths bypass the rtk rewrite."
    calls = git_calls(command)
    for sub, args, env in calls:
        if sub in ("commit", "push") and ("--no-verify" in args or sub == "commit" and "-n" in args
                                          or "LEFTHOOK=0" in env or "core.hooksPath" in env):
            return "never skip the git hooks (--no-verify, LEFTHOOK=0). Fix what the hook reports."
        if sub == "push" and any(a in ("-f", "--force") or a.startswith("--force-") or a.startswith("+") for a in args):
            return "never force-push."
    needs_branch = [c for c in calls if c[0] == "commit" or c[0] == "push" and (not targets(c[1]) or "HEAD" in targets(c[1]))]
    root = project_root(data, git_at(command)) if needs_branch else None
    current = branch(root) if root else None
    for sub, args, _ in calls:
        current = switched(sub, args, root) or current  # the branch when this call runs, not when the line started
        if sub not in ("commit", "push"):
            continue
        names = ([current if t == "HEAD" else t for t in targets(args)] or [current]) if sub == "push" else [current]
        if None in names or "" in names:
            raise RuntimeError("no current branch")
        if sub == "push" and "main" in names:
            return "never push to main. Push the ticket branch and open a pull request."
        if sub == "commit" and current in PROTECTED:
            return f"never commit on {current}. Create the ticket branch first."
    return None


def switched(sub, args, root):
    """The branch a `git checkout` or `git switch` in the line moves to, else None (a file checkout).

    shortcut: `checkout <branch> <file>` without `--` reads as a switch; it only adds blocks.
    """
    if sub not in ("checkout", "switch") or "--" in args:
        return None
    for i, a in enumerate(args):
        if a in ("-b", "-B", "-c", "-C", "--orphan"):
            return args[i + 1] if i + 1 < len(args) else None
    names = [a for a in args if a == "-" or not a.startswith("-")]
    if names and names[0] == "-":
        return git(root, "rev-parse", "--abbrev-ref", "@{-1}") if root else None
    return names[0] if names else None


def main(data):
    why = reason((data.get("tool_input") or {}).get("command") or "", data)
    if why:
        decide(f"git_guard: {why}")


if __name__ == "__main__":
    run(main, closed=True)
