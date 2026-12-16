"""hooks/agy.py: each hook gets the same decision from Antigravity input as from Claude input (REC-2200)."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

from testkit import CONFIG, HOOKS, decision, git_repo, run_hook, sh, write

COMPOSIO = "COMPOSIO_MULTI_EXECUTE_TOOL"


def agy(hook, payload, *args, env=None):
    """Run a hook through agy.py as Antigravity does: cwd = plugin root. Return (exit code, parsed stdout, stderr)."""
    full = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/tmp"), **(env or {})}
    done = subprocess.run([sys.executable, "./hooks/agy.py", hook, *args], cwd=HOOKS.parent, capture_output=True,
                          text=True, env=full, timeout=30,
                          input=payload if isinstance(payload, str) else json.dumps(payload))
    return done.returncode, json.loads(done.stdout), done.stderr


def call(name, args, cwd):
    return {"toolCall": {"id": "t1", "name": name, "args": args}, "cwd": cwd, "workspacePaths": [cwd],
            "conversationId": "c1", "rootConversationId": "c1", "hookEventName": "PreToolUse"}


def shell(command, cwd):
    return call("run_command", {"CommandLine": command}, cwd)


def composio(slug, cwd, tool=COMPOSIO):
    return call("call_mcp_tool", {"ServerName": "composio", "ToolName": tool,
                                  "Arguments": {"tools": [{"tool_slug": slug, "arguments": {}}]}}, cwd)


class Agy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d, config=CONFIG)

    def tearDown(self):
        self.tmp.cleanup()

    def same(self, hook, claude, antigravity, want, *args):
        """Claude decision == Antigravity decision == want (None: allow)."""
        code, out, _ = run_hook(f"{hook}.py", claude, *args, env={"CLAUDE_PROJECT_DIR": self.d})
        got_code, got, _ = agy(hook, antigravity, *args)
        self.assertEqual((code, got_code), (0, 0))
        self.assertEqual((decision(out), got.get("decision")), (want, want), f"{hook}: {claude}")
        if want:
            self.assertEqual(got["reason"], out["hookSpecificOutput"]["permissionDecisionReason"])
        else:
            self.assertEqual(got, {})

    def bash(self, hook, command, want):
        self.same(hook, {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": self.d}, shell(command, self.d), want)

    def test_git_guard(self):
        for command, want in [("/usr/bin/git status", "deny"), ("git commit --no-verify -m x", "deny"),
                              ("git push --force", "deny"), ("git push origin main", "deny"),
                              ("git status", None), ("git commit -m 'never push to main'", None),
                              ('git commit -m "x', "deny")]:  # unparsable git line: fails closed
            self.bash("git_guard", command, want)
        sh(self.d, "git", "checkout", "-qb", "dev")
        self.bash("git_guard", "git commit -m x", "deny")

    def test_git_guard_fails_closed_outside_git(self):
        with tempfile.TemporaryDirectory() as bare:
            _, out, _ = agy("git_guard", shell("git commit -m x", bare))
            self.assertEqual(out["decision"], "deny")
            self.assertIn("cannot decide", out["reason"])

    def test_test_guard(self):
        write(self.d, "src/a.py", "x = 1\n")
        sh(self.d, "git", "add", "src")
        self.bash("test_guard", "git commit -m 'feat: a'", "deny")
        self.bash("test_guard", "git commit -m 'feat: a no-test: docs only'", None)
        write(self.d, "tests/a.test.py", "x\n")
        sh(self.d, "git", "add", "tests")
        self.bash("test_guard", "git commit -m 'feat: a'", None)

    def test_push_gate(self):
        self.bash("push_gate", "git push -u origin feat/REC-1-x", "deny")
        self.bash("push_gate", "gh pr create --fill", "deny")
        self.bash("push_gate", "git status", None)
        claude = {"tool_name": f"mcp__Composio__{COMPOSIO}",
                  "tool_input": {"tools": [{"tool_slug": "GITHUB_CREATE_A_PULL_REQUEST", "arguments": {}}]}, "cwd": self.d}
        self.same("push_gate", claude, composio("GITHUB_CREATE_A_PULL_REQUEST", self.d), "deny")
        head = sh(self.d, "git", "rev-parse", "HEAD")
        write(self.d, "docs/changes/x/verdicts/v.md", f"SHA: {head[:7]}\nGATE: PASS\n")
        self.bash("push_gate", "git push", None)
        self.same("push_gate", claude, composio("GITHUB_CREATE_A_PULL_REQUEST", self.d), None)

    def test_push_gate_fails_closed_without_head(self):
        with tempfile.TemporaryDirectory() as empty:
            sh(empty, "git", "init", "-q")
            _, out, _ = agy("push_gate", shell("git push", empty))
            self.assertEqual(out["decision"], "deny")

    def test_web_guard(self):
        _, out, _ = agy("web_guard", call("search_web", {"query": "svelte docs"}, self.d))
        self.assertEqual(out["decision"], "deny")
        self.assertIn("search_web is off", out["reason"])

    def test_outward_ask(self):
        for slug, want in [("LINEAR_CREATE_LINEAR_ISSUE", "ask"), ("GITHUB_LIST_PULL_REQUESTS", None)]:
            claude = {"tool_name": f"mcp__Composio__{COMPOSIO}", "tool_input": {"tools": [{"tool_slug": slug, "arguments": {}}]}}
            self.same("outward_ask", claude, composio(slug, self.d), want)

    def test_other_mcp_tools_are_not_checked(self):
        # Claude runs these hooks only on COMPOSIO_MULTI_EXECUTE_TOOL; the Antigravity matcher takes every MCP call.
        for hook in ("outward_ask", "push_gate"):
            _, out, _ = agy(hook, composio("GITHUB_CREATE_A_PULL_REQUEST", self.d, tool="COMPOSIO_SEARCH_TOOLS"))
            self.assertEqual(out, {})

    def test_eager_mcp_tool_name(self):
        payload = call(f"mcp_composio_{COMPOSIO}", {"tools": [{"tool_slug": "SLACK_SEND_MESSAGE", "arguments": {}}]}, self.d)
        self.assertEqual(agy("outward_ask", payload)[1]["decision"], "ask")

    def test_bad_input(self):
        # As in Claude: a fail-closed hook denies, a fail-open hook allows and says why on stderr.
        self.assertEqual(agy("git_guard", "not json")[1]["decision"], "deny")
        code, out, err = agy("outward_ask", "not json")
        self.assertEqual((code, out), (0, {}))
        self.assertIn("outward_ask", err)

    def test_unknown_hook_denies(self):
        self.assertEqual(agy("nope", shell("ls", self.d))[1]["decision"], "deny")

    def test_session_context_becomes_inject_steps(self):
        _, out, _ = agy("inject", {"cwd": self.d, "hookEventName": "SessionStart"}, "core")
        self.assertIn("# Team core", out["injectSteps"][0]["systemMessage"]["systemMessage"])

    def test_ensure_tools_with_rtk_on_path(self):
        with tempfile.TemporaryDirectory() as bin_dir:
            write(bin_dir, "rtk", "#!/bin/sh\n")
            os.chmod(os.path.join(bin_dir, "rtk"), 0o755)
            code, out, _ = agy("ensure_tools", {"cwd": self.d}, env={"PATH": f"{bin_dir}:{os.environ['PATH']}"})
            self.assertEqual((code, out), (0, {}))


class Wiring(unittest.TestCase):
    def test_root_hooks_json_runs_existing_hooks_through_agy(self):
        text = (HOOKS.parent / "hooks.json").read_text()
        groups = json.loads(text)
        self.assertEqual(list(groups), ["aolidev-ai"])
        commands = re.findall(r'"command": "([^"]*)"', text)
        self.assertTrue(commands)
        for command in commands:
            hook = re.fullmatch(r"python3 \./hooks/agy\.py (\w+)", command).group(1)
            self.assertTrue((HOOKS / f"{hook}.py").is_file(), hook)
        pre = {m["matcher"]: [h["command"].split()[-1] for h in m["hooks"]] for m in groups["aolidev-ai"]["PreToolUse"]}
        self.assertEqual(pre, {"run_command": ["git_guard", "test_guard", "push_gate"], "search_web": ["web_guard"],
                               "call_mcp_tool|mcp_.*": ["push_gate", "outward_ask"]})


if __name__ == "__main__":
    unittest.main()
