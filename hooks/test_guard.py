"""PreToolUse Bash `git commit`: staged source needs a staged test. Bypass: `no-test: <reason>` in the message."""
import os
import re

from common import decide, git, git_at, git_calls, matches, project_config, project_root, run, shell_cwd


def main(data):
    command = (data.get("tool_input") or {}).get("command") or ""
    if not re.search(r"\bgit\s+(?:-C\s+\S+\s+)?commit\b", command) or "no-test:" in command:
        return
    try:
        at = git_at(command, ("commit",), shell_cwd(data))
    except ValueError:  # an unclear cd: check the shell cwd, as before; this hook fails open, so it must not raise
        at = None
    root = project_root(data, at)
    config = project_config(root)
    if "source" not in config or "tests" not in config:
        return
    staged = git(root, "diff", "--cached", "--name-only").splitlines()
    if re.search(r"\bgit\s+add\b", command) or re.search(r"\bcommit\b.*\s(?:-[A-Za-z]*a[A-Za-z]*|--all)\b", command):
        # The hook runs before `git add` in the same command, so count the changed and new files too.
        # shortcut: counts every changed and new file, not only the ones added (`commit -a` adds no new file), reads
        # `-a` in a commit message as the flag, and reads a `git add` path from the repository root (a `cd` or `-C` into a subfolder is missed); the no-test bypass covers a wrong block.
        staged += git(root, "ls-files", "-m", "-o", "--exclude-standard").splitlines()
    # A file the same command creates does not exist yet: count the paths that `git add` and `commit -- <paths>` name.
    named = []
    for sub, args, _ in git_calls(command):
        if sub == "add":
            named += [a for a in args if not a.startswith("-")]
        elif sub == "commit" and "--" in args:
            named += args[args.index("--") + 1:]
    staged += [os.path.relpath(os.path.join(root, p), root) for p in named]
    source = [f for f in staged if matches(f, config["source"])]
    if source and not any(matches(f, config["tests"]) for f in staged):
        decide(f"test_guard: source staged with no test ({', '.join(source[:3])}). Stage the test that covers it, "
               "or put `no-test: <reason>` in the commit message; the reviewer sees the reason.")


if __name__ == "__main__":
    run(main)
