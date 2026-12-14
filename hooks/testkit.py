"""Test helpers for the hook tests: run a hook as Claude Code does, build a throwaway git repo."""
import json
import os
import subprocess
import sys
from pathlib import Path

HOOKS = Path(__file__).resolve().parent


def run_hook(name, payload, *args, env=None):
    """Return (exit code, parsed stdout JSON or None, stderr)."""
    full = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/tmp"), **(env or {})}
    done = subprocess.run([sys.executable, str(HOOKS / name), *args], input=json.dumps(payload),
                          capture_output=True, text=True, env=full, timeout=30)
    return done.returncode, json.loads(done.stdout) if done.stdout.strip() else None, done.stderr


def decision(out):
    return out and out["hookSpecificOutput"].get("permissionDecision")


def sh(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def git_repo(d, branch="feat/REC-1-x", config=None):
    sh(d, "git", "init", "-q", "-b", branch)
    sh(d, "git", "config", "user.email", "t@t")
    sh(d, "git", "config", "user.name", "t")
    sh(d, "git", "config", "commit.gpgsign", "false")
    if config is not None:
        write(d, ".claude/project.json", json.dumps(config))
    write(d, "README.md", "x\n")
    sh(d, "git", "add", "-A")
    sh(d, "git", "commit", "-qm", "init")


def write(root, rel, text):
    path = Path(root, rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


CONFIG = {"source": ["src/**"], "tests": ["**/*.test.py", "tests/**"]}
