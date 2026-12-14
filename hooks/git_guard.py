"""PreToolUse Bash: refuse git calls that skip checks or hit protected branches. Fails closed.

Ports finops-how scripts/hooks/rtk-path-guard.ts (absolute tool paths bypass the rtk rewrite).
"""
import re

from common import branch, decide, project_root, run

# shortcut: checked-in subset of `rtk --help` tools; add a name when `rtk discover` shows an absolute-path miss.
TOOLS = "git|gh|ls|tree|cat|find|grep|rg|wc|diff|curl|wget|psql|bun|bunx|npm|npx|tsc|prettier|docker|kubectl|python3|pytest"
ABSOLUTE = re.compile(rf"(?:^|[\s;&|(])/\S*/({TOOLS})(?=\s|$)")
PUSH = re.compile(r"\bgit\s+push\b([^;&|\n]*)")
COMMIT = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?commit\b")
PROTECTED = ("main", "dev")


def reason(command, data):
    tool = ABSOLUTE.search(command)
    if tool:
        return f"use `{tool.group(1)}` or `rtk {tool.group(1)}`; absolute paths bypass the rtk rewrite."
    if re.search(r"--no-verify\b|\bLEFTHOOK=0\b", command):
        return "never skip the git hooks (--no-verify, LEFTHOOK=0). Fix what the hook reports."
    pushes = [args.split() for args in PUSH.findall(command)]
    if any(a in ("-f", "--force") or a.startswith("--force-") or a.startswith("+") for args in pushes for a in args):
        return "never force-push."
    current = None
    if pushes or COMMIT.search(command):
        current = branch(project_root(data))
        if not current:
            raise RuntimeError("no current branch")
    for args in pushes:
        targets = [a.split(":")[-1].removeprefix("refs/heads/") for a in args if not a.startswith("-")][1:]
        if "main" in targets or (not targets and current == "main"):
            return "never push to main. Push the ticket branch and open a pull request."
    if COMMIT.search(command) and current in PROTECTED:
        return f"never commit on {current}. Create the ticket branch first."
    return None


def main(data):
    why = reason((data.get("tool_input") or {}).get("command") or "", data)
    if why:
        decide(f"git_guard: {why}")


if __name__ == "__main__":
    run(main, closed=True)
