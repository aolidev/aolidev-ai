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


def shell_cwd(data):
    return data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def project_root(data, at=None):
    """Root of the repo a call acts on: `at` (a file path or a `git -C` dir), else the shell cwd, else the project dir.

    The shell cwd before the project dir: after `cd` into another repo or worktree, that repo is the one a command acts on.
    """
    base = Path(shell_cwd(data), at or "")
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
PREFIXES = {"rtk", "then", "do", "else", "elif", "time", "!", "{", "exec", "command", "nohup", "if", "while", "until"}
KEYWORDS = PREFIXES - {"rtk", "time", "exec", "command", "nohup"}  # a segment after one of these may not run as written
SYSTEM_BIN = ("/usr/bin", "/bin", "/usr/local/bin", "/opt/homebrew/bin", "/usr/sbin", "/sbin")


def without_comments(text):
    """Drop shell comments: an unquoted `#` at the start of a word, up to the newline (kept)."""
    out, quote, prev, i = [], None, " ", 0
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\" and quote == '"':
                out.append(text[i:i + 2])
                i, prev = i + 2, "x"
                continue
            quote = None if c == quote else quote
        elif c == "\\":
            out.append(text[i:i + 2])
            i, prev = i + 2, "x"
            continue
        elif c in "'\"":
            quote = c
        elif c == "#" and (prev.isspace() or prev in SEPARATORS):
            end = text.find("\n", i)
            if end < 0:
                break
            i = end
            continue
        out.append(c)
        prev, i = c, i + 1
    return "".join(out)


def segments(line):
    """Shell segments as (sep, depth, env, words): quoted text and heredoc bodies stay data, never commands.

    `sep` is the separator before the segment with parentheses removed ("&&", ";", "||", "|", "" at the start),
    plus any shell keyword the segment starts with (`!`, `if`, `then`, `{`): such a segment may not run, or not as written;
    `depth` is its parenthesis (subshell) depth. `env` holds leading VAR=value assignments. Prefixes such as `rtk`,
    `time` and shell keywords are dropped. Text shlex cannot parse: no segments when it names no git or gh,
    else ValueError (a fail-closed hook then denies).
    shortcut: shlex parse, no `$(...)` expansion; good enough for agent commands.
    """
    text = without_comments(HEREDOC.sub("<<HEREDOC", line).replace("\\\n", " "))
    lexer = shlex.shlex(text, posix=True, punctuation_chars=SEPARATORS)
    lexer.commenters = ""  # shlex would let a comment swallow the newline and hide the next line's command
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        if re.search(r"\b(git|gh)\b", text):
            raise
        return []
    raw, words, sep, depth, at_depth = [], [], "", 0, 0
    for token in tokens:
        if token and set(token) <= set(SEPARATORS):
            if words:
                raw.append((sep.replace("\n", "") or (";" if "\n" in sep else ""), at_depth, words))
                words, sep = [], ""
            sep += token.replace("(", "").replace(")", "")  # a newline next to another separator adds nothing; alone it is `;`
            depth += token.count("(") - token.count(")")
        else:
            if not words:
                at_depth = depth
            words.append(token)
    if words:
        raw.append((sep.replace("\n", "") or (";" if "\n" in sep else ""), at_depth, words))
    out = []
    for sep, at_depth, words in raw:
        env = words[:next((i for i, w in enumerate(words) if not re.match(r"^\w+=", w)), len(words))]
        words = words[len(env):]
        while words and words[0] in PREFIXES:
            sep += words[0] if words[0] in KEYWORDS else ""
            words = words[1:]
        if words:
            out.append((sep, at_depth, env, words))
    return out


def commands(line):
    """(env, words) per shell segment; see segments."""
    return [(env, words) for _, _, env, words in segments(line)]


def git_call(env, words):
    """(subcommand, args, env) of a git call, after global options such as -C dir and -c k=v, else None."""
    if os.path.basename(words[0]) != "git":
        return None
    rest = words[1:]
    while rest and rest[0].startswith("-"):
        if rest[0] == "-c" and rest[1:2] and rest[1].startswith("core.hooksPath="):
            env = env + ["core.hooksPath"]
        rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
    return (rest[0], rest[1:], env) if rest else None


CD_LIKE = {"cd", "pushd", "popd", "builtin", "chdir"}
PLAIN = ("", ";", "&&")


def git_at(line, subs, base="."):
    """The dir the git calls named in `subs` act in (also `gh` when "gh" is in subs), else None for the shell cwd.

    Follows only a plain top-level `cd <dir>`: reached by nothing, `;` or `&&`, followed by `;` or `&&`, to a dir
    that exists. Raises ValueError (a fail-closed hook denies) when such a call comes after any other cd form
    (subshell, `||`, pipe, `&`, `!`, `if`, `cd -`, `pushd`, `builtin cd`) or when the calls act in two dirs.
    """
    segs = segments(line)
    at, dirs, unsure = None, set(), None
    for i, (sep, depth, env, words) in enumerate(segs):
        if words[0] in CD_LIKE:
            after = segs[i + 1][0] if i + 1 < len(segs) else ""
            plain = words[0] == "cd" and len(words) == 2 and words[1] != "-" and not depth and sep in PLAIN and after in PLAIN
            if not plain:
                unsure = unsure or f"cannot follow `{' '.join(words)}`"
                continue
            at = os.path.join(at or "", os.path.expanduser(words[1]))
            if not os.path.isdir(os.path.join(base, at)):
                unsure = unsure or f"no dir {at}"
            continue
        call = git_call(env, words)
        if not (call and call[0] in subs or "gh" in subs and os.path.basename(words[0]) == "gh"):
            continue
        if unsure:
            raise ValueError(unsure)
        rest, here = words[1:], at
        while call and rest and rest[0].startswith("-"):
            if rest[0] == "-C" and rest[1:]:
                here = os.path.join(at or "", rest[1])
            rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
        dirs.add(here)
    if len(dirs) > 1:
        raise ValueError("git calls in two dirs")
    return dirs.pop() if dirs else None


def git_calls(line):
    """(subcommand, args, env) for each git call, after global options such as -C dir and -c k=v."""
    return [c for env, words in commands(line) if (c := git_call(env, words))]
