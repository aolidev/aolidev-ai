"""PreToolUse Bash: refuse git calls that skip checks or hit protected branches. Fails closed.

Ports finops-how scripts/hooks/rtk-path-guard.ts (absolute tool paths bypass the rtk rewrite).
Only real commands count: text in quotes, commit messages and heredocs is data (common.commands).
"""
import os
import re

from common import SYSTEM_BIN, branch, commands, decide, git, git_at, git_call, git_calls, project_root, run, segments, shell_cwd

# shortcut: checked-in subset of `rtk --help` tools; add a name when `rtk discover` shows an absolute-path miss.
TOOLS = {"git", "gh", "ls", "tree", "cat", "find", "grep", "rg", "wc", "diff", "curl", "wget", "psql", "bun",
         "bunx", "npm", "npx", "tsc", "prettier", "docker", "kubectl"}
PROTECTED = ("main", "dev")


def targets(args):
    names = [a.split(":")[-1].removeprefix("refs/heads/") for a in args if not a.startswith("-")][1:]
    return ["HEAD" if n == "@" else n for n in names]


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
    root = project_root(data, git_at(command, ("checkout", "switch", "commit", "push"), shell_cwd(data))) if needs_branch else None
    # The branches HEAD can be on when each call runs: a checkout or switch moves it, a failed one keeps it, and
    # only `&&` stops the next command after a failure. `failed` holds the branches of a failed switch until then.
    possible, failed, before = {branch(root) if root else None}, set(), []
    for sep, _, env, words in segments(command):
        if sep != "&&":
            possible, failed = possible | failed, set()
        call = git_call(env, words)
        if not call:
            continue
        sub, args, _ = call
        moved = switched(sub, args, root)
        if moved is not None:
            target = before or {git(root, "rev-parse", "--abbrev-ref", "@{-1}")} if moved == "-" else {moved}
            if sep in ("", ";", "&&"):  # it runs, and a failure stops the next `&&`
                failed |= possible
                before, possible = possible, target
            else:  # after `||`, under `!` or a keyword: it may not run, or a failure may not stop the next call
                before, possible = possible, possible | target
        if sub not in ("commit", "push"):
            continue
        names = ({t for t in targets(args) if t != "HEAD"} | (possible if "HEAD" in targets(args) else set())) or possible \
            if sub == "push" else possible
        if None in names or "" in names:
            raise RuntimeError("no current branch")
        if sub == "push" and "main" in names:
            return "never push to main. Push the ticket branch and open a pull request."
        if sub == "commit" and names & set(PROTECTED):
            return f"never commit on {' or '.join(sorted(names & set(PROTECTED)))}. Create the ticket branch first."
    return None


def switched(sub, args, root):
    """The branch a `git checkout` or `git switch` moves to: "-" for the previous one, "" for a detached HEAD,
    None when it moves no branch (a file checkout, a commit, an unknown name)."""
    if sub not in ("checkout", "switch") or "--" in args or not root:
        return None
    for i, a in enumerate(args):
        if a == "--orphan" or re.fullmatch(r"-[a-zA-Z]*[bBcC]", a):
            return args[i + 1] if i + 1 < len(args) else None
        if a in ("-d", "--detach"):
            return ""
    names = [a for a in args if a == "-" or not a.startswith("-")]
    if sub == "checkout" and (len(names) > 1 or any(a in ("-p", "--patch") or a.startswith("--pathspec-from-file") for a in args)):
        return None  # `checkout <branch> <path>` or a patch checks out files only; HEAD stays
    if not names or names[0] == "-":
        return names[0] if names else None
    name = names[0]
    if "-t" in args or "--track" in args:
        return name.split("/", 1)[-1]
    if git(root, "show-ref", "--verify", f"refs/heads/{name}"):  # an exact branch, not an expression such as main~0
        return name
    # A name only on a remote: git creates the local branch and moves to it.
    return name if git(root, "for-each-ref", "--format=%(refname)", f"refs/remotes/*/{name}") else None


def main(data):
    why = reason((data.get("tool_input") or {}).get("command") or "", data)
    if why:
        decide(f"git_guard: {why}")


if __name__ == "__main__":
    run(main, closed=True)
