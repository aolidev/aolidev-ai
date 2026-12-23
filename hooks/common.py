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




def project_config(root):
    try:
        return json.loads(read(Path(root) / ".claude" / "project.json") or "{}")
    except ValueError:
        return {}


def matches(rel, globs):
    # shortcut: fnmatch `*` also crosses `/`, so globs match a little wider than git globs; fine for guards.
    return any(fnmatch(rel, g) or (g.startswith("**/") and fnmatch(rel, g[3:])) for g in globs or [])




def branch(root):
    return git(root, "branch", "--show-current")




def verdicts(root):
    """Verdict files, newest first."""
    files = (Path(root) / "docs" / "changes").glob("*/verdicts/*.md")
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)


def verdict_sha(text):
    m = re.search(r"^SHA:\s*([0-9a-f]{7,40})\b", text, re.M)
    return m.group(1) if m else None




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
PREFIXES = {"rtk", "if", "while", "until", "then", "do", "else", "elif", "time", "!", "{", "exec", "command", "nohup"}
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


def substitutions(line):
    """The text inside each `$(...)`, quoted or not."""
    text = HEREDOC.sub("<<HEREDOC", line)
    for start in (m.end() for m in re.finditer(r"\$\((?!\()", text)):
        depth, end = 1, start
        while end < len(text) and depth:
            depth += {"(": 1, ")": -1}.get(text[end], 0)
            end += 1
        yield text[start:end - (not depth)]


def all_commands(line):
    """`commands`, plus git and gh calls behind `env`, `timeout` or `xargs` and inside `$(...)`.
    shortcut: `timeout 60 rg git push` and a single-quoted `$(git push)` also read as calls, which only adds blocks.
    """
    for env, words in commands(line):
        if os.path.basename(words[0]) in ("env", "timeout", "xargs"):
            at = next((i for i, w in enumerate(words) if os.path.basename(w) in ("git", "gh")), 0)
            env, words = env + [w for w in words[1:at] if re.match(r"^\w+=", w)], words[at:]
        yield env, words
    for inner in substitutions(line):
        try:
            yield from commands(inner)
        except ValueError:  # a `)` inside quotes cut the text short: the first words are enough
            if inner.split():
                yield [], inner.split()


def git_at(line):
    """The `-C` dir of the first `git push` or `git commit`, else None. A `-C` of another git call, such as a log, does not count.
    shortcut: one dir per command line; a line that pushes or commits in two repos checks the first.
    """
    for _, words in all_commands(line):
        rest, at = words[1:] if os.path.basename(words[0]) == "git" else [], None
        while rest and rest[0].startswith("-"):
            if rest[0] == "-C" and rest[1:]:
                at = rest[1]
            rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
        if rest[:1] in (["push"], ["commit"]):
            return at
    return None


def git_calls(line):
    """(subcommand, args, env) for each git call, after global options such as -C dir and -c k=v."""
    calls = []
    for env, words in all_commands(line):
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


GH_VALUE_FLAGS = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input", "-R", "--repo", "-H", "--header", "-q", "--jq",
                  "-t", "--template", "--hostname", "--cache", "-p", "--preview"}


def gh_calls(line):
    """`<group> <verb> <next>` for each gh call, such as `pr merge 3`; `api <METHOD> <path>` for `gh api`."""
    calls = []
    for _, words in all_commands(line):
        if os.path.basename(words[0]) != "gh" or "--help" in words:
            continue
        args, method, fields, rest = [], "", [], words[1:]
        while rest:
            word, rest = rest[0], rest[1:]
            flag, eq, value = word.partition("=") if word.startswith("--") else (word[:2], word[2:], word[2:].lstrip("="))
            if flag in GH_VALUE_FLAGS:
                if not eq:
                    value, rest = (rest[0], rest[1:]) if rest else ("", [])
                if flag in ("-X", "--method"):
                    method = value.upper()
                elif flag in ("-f", "-F", "--field", "--raw-field", "--input"):
                    fields.append(value)
            elif not word.startswith("-"):
                args.append(word)
        if args[:1] == ["api"]:
            path = args[1] if args[1:] else ""
            if path == "graphql":  # a read only when the visible text is a query
                method = "GET" if any(re.match(r"query=\s*(query\b|\{)", f) for f in fields) else "POST"
                if any(re.search(r"\bcreatePullRequest\b", f) for f in fields):
                    calls.append("pr create")
                    continue
            calls.append(f"api {method or ('POST' if fields else 'GET')} {path}")
        else:
            calls.append(" ".join(args[:3]))
    return calls
