import tempfile
import unittest

from testkit import decision, git_repo, run_hook, sh, write


def gate(d, command):
    code, out, _ = run_hook("push_gate.py", {"tool_name": "Bash", "tool_input": {"command": command}}, env={"CLAUDE_PROJECT_DIR": d})
    assert code == 0
    return out


class PushGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d)
        self.head = sh(self.d, "git", "rev-parse", "HEAD")

    def tearDown(self):
        self.tmp.cleanup()

    def test_push_without_verdict_blocked(self):
        out = gate(self.d, "git push -u origin feat/REC-1-x")
        self.assertEqual(decision(out), "deny")
        self.assertIn("/develop", out["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertEqual(decision(gate(self.d, "gh pr create --fill")), "deny")

    def test_failing_or_stale_verdict_blocked(self):
        write(self.d, "docs/changes/x/verdicts/a.md", f"SHA: {self.head}\nGATE: FAIL\n")
        write(self.d, "docs/changes/x/verdicts/b.md", "SHA: 0000000\nGATE: PASS\n")
        self.assertEqual(decision(gate(self.d, "git push")), "deny")

    def test_passing_verdict_with_short_sha_passes(self):
        write(self.d, "docs/changes/x/verdicts/v.md", f"# Verdict\nSHA: {self.head[:7]}\nGATE: PASS\n")
        self.assertIsNone(gate(self.d, "git push origin feat"))
        self.assertIsNone(gate(self.d, "gh pr create --fill"))

    def test_delete_tags_and_other_commands_pass(self):
        for command in ["git push origin --delete old", "git push --tags", "git push origin refs/tags/v1", "git status", "gh pr list"]:
            self.assertIsNone(gate(self.d, command), command)

    def test_tags_with_a_branch_blocked(self):
        for command in ["git push --tags origin feat", "git push origin refs/tags/v1 feat", "git push origin refs/tags/v1:refs/heads/main"]:
            self.assertEqual(decision(gate(self.d, command)), "deny", command)

    def test_text_is_data_and_options_count(self):
        self.assertIsNone(gate(self.d, 'grep -rn "git push" hooks/'))
        self.assertIsNone(gate(self.d, "git commit -F - <<'EOF'\ngate git push on verdict\nEOF"))
        self.assertEqual(decision(gate(self.d, "git -C . push origin feat")), "deny")
        self.assertEqual(decision(gate(self.d, "rtk git push")), "deny")
        self.assertEqual(decision(gate(self.d, "git add -A\ngit push origin feat")), "deny")
        self.assertEqual(decision(gate(self.d, "gh -R o/r pr create --fill")), "deny")

    def test_verdict_commit_keeps_gate(self):
        write(self.d, "docs/changes/x/verdicts/v.md", f"SHA: {self.head}\nGATE: PASS\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "docs: verdict")
        self.assertIsNone(gate(self.d, "git push origin feat"))
        write(self.d, "src/a.py", "x = 1\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "feat: more code")
        self.assertEqual(decision(gate(self.d, "git push origin feat")), "deny")

    def test_cd_that_does_not_reach_the_push_is_ignored(self):
        # A verdict in another repo must not pass a push from this one.
        with tempfile.TemporaryDirectory() as feat:
            git_repo(feat)
            write(feat, "docs/changes/s/verdicts/T.md", f"SHA: {sh(feat, 'git', 'rev-parse', 'HEAD')}\nGATE: PASS\n")
            for command in [f"(cd {feat} && git status); git push origin feat/REC-1-x", f"cd {feat}/nope; git push origin feat/REC-1-x",
                            f"true || cd {feat}; git push origin feat/REC-1-x", f"cd {feat} | cat; git push origin feat/REC-1-x",
                            f"cd {feat} && cd - && git push origin feat/REC-1-x"]:
                payload = {"tool_name": "Bash", "cwd": self.d, "tool_input": {"command": command}}
                _, out, _ = run_hook("push_gate.py", payload, env={"CLAUDE_PROJECT_DIR": self.d})
                self.assertEqual(decision(out), "deny", command)
            payload = {"tool_name": "Bash", "cwd": self.d, "tool_input": {"command": f"cd {feat} && git push origin feat/REC-1-x"}}
            _, out, _ = run_hook("push_gate.py", payload, env={"CLAUDE_PROJECT_DIR": self.d})
            self.assertIsNone(out)

    def test_composio_pr_create_gated(self):
        payload = {"tool_name": "mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL",
                   "tool_input": {"tools": [{"tool_slug": "GITHUB_CREATE_A_PULL_REQUEST"}]}}
        _, out, _ = run_hook("push_gate.py", payload, env={"CLAUDE_PROJECT_DIR": self.d})
        self.assertEqual(decision(out), "deny")

    def test_checks_the_repo_the_push_acts_on(self):
        # The shell cwd is another repo with no verdict: `git -C` and a Composio call still check the project.
        write(self.d, "docs/changes/x/verdicts/v.md", f"# Verdict\nSHA: {self.head}\nGATE: PASS\n")
        composio = {"tools": [{"tool_slug": "GITHUB_CREATE_A_PULL_REQUEST"}]}
        with tempfile.TemporaryDirectory() as other:
            git_repo(other)
            for tool_input in ({"command": f"git -C {self.d} push origin feat"}, composio):
                _, out, _ = run_hook("push_gate.py", {"tool_name": "x", "cwd": other, "tool_input": tool_input}, env={"CLAUDE_PROJECT_DIR": self.d})
                self.assertIsNone(out, tool_input)

    def test_fails_closed_without_head(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(decision(gate(d, "git push")), "deny")


if __name__ == "__main__":
    unittest.main()
