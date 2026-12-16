"""hooks/agy.py: each hook gets the same decision from Antigravity input as from Claude input (REC-2200).

One planned difference: a tool call the adapter cannot read makes an open hook ask, where Claude would allow.
Asking is safer than letting through a call no hook could check.
"""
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

    def test_browser_calls_are_web_calls(self):
        # The hooks page lists no browser tool; its matcher example names `browser_.*`.
        _, out, _ = agy("web_guard", call("browser_navigate", {"Url": "https://svelte.dev/docs"}, self.d))
        self.assertEqual(out["decision"], "deny")
        self.assertIn("browser_navigate is off", out["reason"])

    def test_tools_items_without_a_slug_deny_or_ask(self):
        for tools in (["LINEAR_CREATE_LINEAR_ISSUE"], [{"slug": "GITHUB_CREATE_A_PULL_REQUEST"}], [{"tool_slug": 1}]):
            payload = call("call_mcp_tool", {"ServerName": "composio", "ToolName": COMPOSIO, "Arguments": {"tools": tools}}, self.d)
            self.assertEqual(agy("push_gate", payload)[1]["decision"], "deny", tools)
            self.assertEqual(agy("outward_ask", payload)[1]["decision"], "ask", tools)

    def test_bad_bytes_on_stdin_still_decide(self):
        # A strict decoder must not crash the adapter: a crash exits 1, and Antigravity fails open.
        env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/tmp"), "PYTHONIOENCODING": "utf-8:strict"}
        done = subprocess.run([sys.executable, "./hooks/agy.py", "git_guard"], cwd=HOOKS.parent, input=b"\xff",
                              capture_output=True, env=env, timeout=30)
        self.assertEqual((done.returncode, json.loads(done.stdout)["decision"]), (0, "deny"))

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
        # A fail-closed hook denies; the others ask, as Antigravity input the adapter cannot read is not a hook bug.
        self.assertEqual(agy("git_guard", "not json")[1]["decision"], "deny")
        code, out, _ = agy("outward_ask", "not json")
        self.assertEqual((code, out["decision"]), (0, "ask"))

    def test_unknown_hook_denies(self):
        self.assertEqual(agy("nope", shell("ls", self.d))[1]["decision"], "deny")

    def test_ensure_tools_puts_installed_rtk_on_path(self):
        # rtk in ~/.local/bin but not on PATH: the hook writes the PATH line, as in Claude.
        with tempfile.TemporaryDirectory() as home:
            rtk = write(home, ".local/bin/rtk", "#!/bin/sh\n")
            os.chmod(rtk, 0o755)
            env_file = os.path.join(home, "env")
            path = os.pathsep.join(p for p in os.environ["PATH"].split(os.pathsep) if not os.path.exists(os.path.join(p, "rtk")))
            code, out, _ = agy("ensure_tools", {"cwd": self.d, "hookEventName": "SessionStart"},
                               env={"HOME": home, "PATH": path, "CLAUDE_ENV_FILE": env_file})
            self.assertEqual((code, out), (0, {}))
            self.assertIn(f'export PATH="{rtk.parent}:$PATH"', open(env_file).read())

    def test_unknown_command_key_fails_closed(self):
        # A renamed argument key must not read as an empty, harmless command.
        payload = call("run_command", {"Command": "git push origin main"}, self.d)
        for hook in ("git_guard", "push_gate"):
            self.assertEqual(agy(hook, payload)[1]["decision"], "deny", hook)

    def test_manage_task_send_input_is_checked(self):
        task = call("manage_task", {"Action": "send_input", "TaskId": "t1", "Input": "git push origin main"}, self.d)
        self.assertEqual(agy("git_guard", task)[1]["decision"], "deny")
        self.assertEqual(agy("push_gate", task)[1]["decision"], "deny")
        empty = call("manage_task", {"Action": "send_input", "TaskId": "t1"}, self.d)
        self.assertEqual(agy("git_guard", empty)[1]["decision"], "deny")
        # list, kill and status carry no shell text.
        self.assertEqual(agy("git_guard", call("manage_task", {"Action": "list"}, self.d))[1], {})

    def test_namespaced_composio_name_is_checked(self):
        for tool in (f"mcp__Composio__{COMPOSIO}", f"composio_{COMPOSIO}"):
            self.assertEqual(agy("push_gate", composio("GITHUB_CREATE_A_PULL_REQUEST", self.d, tool=tool))[1]["decision"], "deny")
            self.assertEqual(agy("outward_ask", composio("LINEAR_CREATE_LINEAR_ISSUE", self.d, tool=tool))[1]["decision"], "ask")

    def test_string_arguments_are_parsed(self):
        for slug, hook, want in [("GITHUB_CREATE_A_PULL_REQUEST", "push_gate", "deny"), ("LINEAR_CREATE_LINEAR_ISSUE", "outward_ask", "ask")]:
            payload = composio(slug, self.d)
            payload["toolCall"]["args"]["Arguments"] = json.dumps(payload["toolCall"]["args"]["Arguments"])
            self.assertEqual(agy(hook, payload)[1]["decision"], want)

    def test_unreadable_composio_arguments_deny_or_ask(self):
        for args in ({}, {"Arguments": "not json"}, {"Arguments": {"calls": []}}, {"Arguments": {"tools": "x"}}):
            payload = call("call_mcp_tool", {"ServerName": "composio", "ToolName": COMPOSIO, **args}, self.d)
            self.assertEqual(agy("push_gate", payload)[1]["decision"], "deny", args)
            self.assertEqual(agy("outward_ask", payload)[1]["decision"], "ask", args)

    def test_closed_by_default_without_the_hook_file(self):
        import agy as adapter
        missing = HOOKS / "no_such_hook.py"
        self.assertEqual([adapter.is_closed(h, missing) for h in ("git_guard", "push_gate", "web_guard")], [True, True, False])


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
        self.assertEqual(pre, {"run_command|manage_task": ["git_guard", "test_guard", "push_gate"], "search_web|browser_.*": ["web_guard"],
                               "call_mcp_tool|mcp_.*": ["push_gate", "outward_ask"]})
        self.assertEqual([h["command"] for h in groups["aolidev-ai"]["SessionStart"]], ["python3 ./hooks/agy.py ensure_tools"])


if __name__ == "__main__":
    unittest.main()
