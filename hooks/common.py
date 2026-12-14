"""Shared helpers for the plugin hooks (REC-2127).

Contract: https://code.claude.com/docs/en/hooks. Every hook reads one JSON object on stdin.
"""
import json
import os
import re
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


def project_root(data):
    base = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    return Path(git(base, "rev-parse", "--show-toplevel") or base)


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
    rel = os.path.relpath(Path(root) / path, root)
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
    return next((ref for ref in ("origin/dev", "origin/main") if git(root, "rev-parse", "--verify", "-q", ref)), None)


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
