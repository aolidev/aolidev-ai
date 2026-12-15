"""Shared helpers for the plugin hooks (REC-2127).

Contract: https://code.claude.com/docs/en/hooks. Every hook reads one JSON object on stdin.
"""
import json
import os
import re
import shlex
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path


def read(path):
    try:
        return Path(path).read_text()
    except OSError:
        return ""


def git(root, *args):
    try:
        done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def project_root(data, at=None):
    """Root of the repo a call acts on: `at` (a file path or a `git -C` dir), else the shell cwd, else the project dir.

    The shell cwd before the project dir: after `cd` into another repo or worktree, that repo is the one a command acts on.
    """
    base = Path(data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), at or "")
    while not base.is_dir() and base != base.parent:  # a new file: its nearest existing folder
        base = base.parent
    return Path(git(base, "rev-parse", "--show-toplevel") or base)


def file_root(data, file):
    """(root, root-relative path or None) for a tool file_path: the root of the repo that holds the file."""
    path = Path(data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), file)
    root = project_root(data, path)
    return root, relative(root, path)


def project_config(root):
    try:
        return json.loads(read(Path(root) / ".claude" / "project.json") or "{}")
    except ValueError:
        return {}


def matches(rel, globs):
    # shortcut: fnmatch `*` also crosses `/`, so globs match a little wider than git globs; fine for guards.
    return any(fnmatch(rel, g) or (g.startswith("**/") and fnmatch(rel, g[3:])) for g in globs or [])


def relative(root, path):
    """Root-relative path of a tool file_path, or None when it is outside the project."""
    rel = os.path.relpath(os.path.realpath(Path(root) / path), os.path.realpath(root))
    return None if rel.startswith("..") else rel


def branch(root):
    return git(root, "branch", "--show-current")


def active_change(root):
    """docs/changes/<slug>/ whose plan.md names the branch, else the newest plan.md. None if no plan."""
    plans = list((Path(root) / "docs" / "changes").glob("*/plan.md"))
    name = branch(root)
    for plan in plans:
        if name and name in read(plan):
            return plan.parent
    return max(plans, key=lambda p: p.stat().st_mtime).parent if plans else None


def verdicts(root):
    """Verdict files, newest first."""
    files = (Path(root) / "docs" / "changes").glob("*/verdicts/*.md")
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)


def verdict_sha(text):
    m = re.search(r"^SHA:\s*([0-9a-f]{7,40})\b", text, re.M)
    return m.group(1) if m else None


def base_ref(root):
    refs = ("origin/dev", "origin/main", "dev", "main")  # local branches when the repo has no remote
    return next((ref for ref in refs if git(root, "rev-parse", "--verify", "-q", ref)), None)


def emit(obj):
    print(json.dumps(obj))


def decide(reason, decision="deny"):
    emit({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}})


def context(event, text):
    emit({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}})


def run(main, closed=False):
    """Run a hook. Its own error: one stderr line and exit 0 (open), or deny (closed)."""
    name = Path(sys.argv[0]).stem
    try:
        main(json.loads(sys.stdin.read() or "{}"))
    except Exception as err:  # noqa: BLE001 — a hook bug must not break the session
        if closed:
            decide(f"{name}: cannot decide ({err}), so the call is refused. Fix the hook or run the command by hand.")
        else:
            print(f"{name}: skipped ({err})", file=sys.stderr)


HEREDOC = re.compile(r"<<-?\s*(['\"]?)([\w.-]+)\1[^\n]*\n.*?\n\s*\2(?![\w.-])", re.S)
SEPARATORS = ";&|()\n"
PREFIXES = {"rtk", "then", "do", "else", "elif", "time", "!", "{", "exec", "command", "nohup"}
SYSTEM_BIN = ("/usr/bin", "/bin", "/usr/local/bin", "/opt/homebrew/bin", "/usr/sbin", "/sbin")


def commands(line):
    """Shell segments as token lists: quoted text and heredoc bodies stay data, never commands.

    Each item is (env, words): leading VAR=value assignments, then the words. Prefixes such as `rtk`,
    `time` and shell keywords are dropped. Text shlex cannot parse: no commands when it names no git or gh,
    else ValueError (a fail-closed hook then denies).
    shortcut: shlex parse, no subshell or `$(...)` expansion; good enough for agent commands.
    """
    text = HEREDOC.sub("<<HEREDOC", line).replace("\\\n", " ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        if re.search(r"\b(git|gh)\b", text):
            raise
        return []
    segments, words = [], []
    for token in tokens:
        if token and set(token) <= set(SEPARATORS):
            segments.append(words)
            words = []
        else:
            words.append(token)
    segments.append(words)
    out = []
    for words in segments:
        env = [w for w in words[:next((i for i, w in enumerate(words) if not re.match(r"^\w+=", w)), len(words))]]
        words = words[len(env):]
        while words and words[0] in PREFIXES:
            words = words[1:]
        if words:
            out.append((env, words))
    return out


def git_at(line):
    """The `-C` dir of the first git call that has one, else None.
    shortcut: one dir per command line; a line with git calls in two repos checks the first.
    """
    for _, words in commands(line):
        rest = words[1:] if os.path.basename(words[0]) == "git" else []
        while rest and rest[0].startswith("-"):
            if rest[0] == "-C" and rest[1:]:
                return rest[1]
            rest = rest[2:] if rest[0] == "-c" else rest[1:]
    return None


def git_calls(line):
    """(subcommand, args, env) for each git call, after global options such as -C dir and -c k=v."""
    calls = []
    for env, words in commands(line):
        if os.path.basename(words[0]) != "git":
            continue
        rest = words[1:]
        while rest and rest[0].startswith("-"):
            if rest[0] == "-c" and rest[1:2] and rest[1].startswith("core.hooksPath="):
                env = env + ["core.hooksPath"]
            rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
        if rest:
            calls.append((rest[0], rest[1:], env))
    return calls
