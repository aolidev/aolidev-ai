"""PreToolUse Bash `git commit`: staged source needs a staged test. Bypass: `no-test: <reason>` in the message."""
import re

from common import decide, git, matches, project_config, project_root, run


def main(data):
    command = (data.get("tool_input") or {}).get("command") or ""
    if not re.search(r"\bgit\s+(?:-C\s+\S+\s+)?commit\b", command) or "no-test:" in command:
        return
    root = project_root(data)
    config = project_config(root)
    if "source" not in config or "tests" not in config:
        return
    staged = git(root, "diff", "--cached", "--name-only").splitlines()
    source = [f for f in staged if matches(f, config["source"])]
    if source and not any(matches(f, config["tests"]) for f in staged):
        decide(f"test_guard: source staged with no test ({', '.join(source[:3])}). Stage the test that covers it, "
               "or put `no-test: <reason>` in the commit message; the reviewer sees the reason.")


if __name__ == "__main__":
    run(main)
