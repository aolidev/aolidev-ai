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
    possible, failed = {branch(root) if root else None}, set()
    for sep, _, env, words in segments(command):
        if sep != "&&":
            possible, failed = possible | failed, set()
        call = git_call(env, words)
        if not call:
            continue
        sub, args, _ = call
        moved = switched(sub, args, root, words)
        if moved is not None:
            if sep in ("", ";", "&&"):  # it runs, and a failure stops the next `&&`
                failed |= possible
                possible = {moved}
            else:  # after `||`, under `!` or a keyword: it may not run, or a failure may not stop the next call
                possible = possible | {moved}
        if sub not in ("commit", "push"):
            continue
        names = ({t for t in targets(args) if t != "HEAD"} | (possible if "HEAD" in targets(args) else set())) or possible \
            if sub == "push" else possible
        if UNKNOWN in names:
            return "cannot tell the branch after a checkout, switch, rebase or alias in the same command. Run it alone first."
        if None in names or "" in names:
            raise RuntimeError("no current branch")
        lower = {n.lower() for n in names}  # a case-insensitive file system maps DEV to dev
        if sub == "push" and "main" in lower:
            return "never push to main. Push the ticket branch and open a pull request."
        if sub == "commit" and lower & set(PROTECTED):
            return f"never commit on {' or '.join(sorted(lower & set(PROTECTED)))}. Create the ticket branch first."
    return None


UNKNOWN = "?"  # a call moved HEAD to a branch the guard cannot name


def switched(sub, args, root, words):
    """The branch a git call moves HEAD to: a name, UNKNOWN, or None when it leaves HEAD where it is.

    Followed: `checkout -b|-B <new> [start]`, `switch -c|-C <new> [start]`, `checkout|switch <local branch>`,
    and a file checkout (`checkout <path>`, `checkout <tree> -- <path>`). Any other form of checkout or switch,
    a rebase that names a branch, and an alias are UNKNOWN: the guard does not model git's argument parsing.
    shortcut: a git call behind a wrapper (`timeout`, `env`, `bash -c`) is not seen at all, as on main; add wrappers when they show up.
    """
    opts = words[1:words.index(sub, 1)] if sub in words[1:] else words[1:]  # global options before the subcommand
    if any("alias." in w.lower() or w.startswith("--config-env") for w in opts) or root and git(root, "config", "--get", f"alias.{sub}"):
        return UNKNOWN  # config section names ignore case
    if sub == "rebase":
        positional = [a for a in args if not a.startswith("-")]
        return UNKNOWN if len(positional) > 1 or "--root" in args and positional else None
    if sub not in ("checkout", "switch"):
        return None
    rest = [a for a in args if a not in ("-q", "--quiet")]
    if sub == "checkout" and "--" in rest[:-1]:
        return None  # a path after `--`: files only, HEAD stays (a branch switch with a path fails)
    plain = [a for a in rest if not a.startswith("-")]
    if rest and re.fullmatch(r"-q?[bBcC]", rest[0]) and len(plain) in (1, 2) and rest[1:] == plain:
        return plain[0]
    if len(rest) == 1 and plain and root:
        name = plain[0]
        if name == "HEAD":
            return None  # stays where it is; origin/HEAD must not make it a branch name
        if git(root, "show-ref", "--verify", f"refs/heads/{name}"):  # an exact branch, not main~0 or @{-1}
            return name
        if name in git(root, "for-each-ref", "--format=%(refname:lstrip=3)", "refs/remotes").splitlines():
            return name  # only on a remote: git creates the local branch and moves to it (exact match, no glob)
        if sub == "checkout" and os.path.exists(os.path.join(root, name)):
            return None  # a file checkout
    return UNKNOWN


def main(data):
    why = reason((data.get("tool_input") or {}).get("command") or "", data)
    if why:
        decide(f"git_guard: {why}")


if __name__ == "__main__":
    run(main, closed=True)
