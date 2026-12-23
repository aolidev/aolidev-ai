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
        for command in ["rtk git push", "timeout 60 git push origin feat", "env X=1 git push origin feat", 'OUT="$(git push origin feat 2>&1)"']:
            self.assertEqual(decision(gate(self.d, command)), "deny", command)
        self.assertEqual(decision(gate(self.d, "git add -A\ngit push origin feat")), "deny")
        self.assertEqual(decision(gate(self.d, "gh -R o/r pr create --fill")), "deny")

    def test_verdict_commit_keeps_gate(self):
        write(self.d, "docs/changes/x/verdicts/v.md", f"SHA: {self.head}\nGATE: PASS\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "docs: verdict")
        self.assertIsNone(gate(self.d, "git push origin feat"))
        write(self.d, "docs/changes/x/plan.md", "## Log\n- qa PASS\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "docs: log")
        self.assertIsNone(gate(self.d, "git push origin feat"))
        write(self.d, "src/a.py", "x = 1\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "feat: more code")
        self.assertEqual(decision(gate(self.d, "git push origin feat")), "deny")

    def test_tool_and_api_pr_create_gated(self):
        self.assertEqual(decision(gate(self.d, "gh api repos/o/r/pulls -f head=feat -f base=dev")), "deny")
        for command in ['URL="$(gh pr create --fill)"', "timeout 60 gh pr create --fill", "if gh pr create --fill; then :; fi",
                        "gh api --hostname github.com repos/o/r/pulls -f title=x", "gh api graphql -f query='mutation { createPullRequest(input: {}) { x } }'"]:
            self.assertEqual(decision(gate(self.d, command)), "deny", command)
        self.assertIsNone(gate(self.d, "gh api repos/o/r/pulls"))
        _, out, _ = run_hook("push_gate.py", {"tool_name": "mcp__github__create_pull_request_review"}, env={"CLAUDE_PROJECT_DIR": self.d})
        self.assertIsNone(out)
        payload = {"tool_name": "mcp__github__create_pull_request", "tool_input": {"head": "feat"}}
        _, out, _ = run_hook("push_gate.py", payload, env={"CLAUDE_PROJECT_DIR": self.d})
        self.assertEqual(decision(out), "deny")

    def test_checks_the_repo_the_push_acts_on(self):
        # The shell cwd is another repo with no verdict: `git -C` and a GitHub tool call still check the project.
        write(self.d, "docs/changes/x/verdicts/v.md", f"# Verdict\nSHA: {self.head}\nGATE: PASS\n")
        with tempfile.TemporaryDirectory() as other:
            git_repo(other)
            for name, tool_input in (("Bash", {"command": f"git -C {self.d} push origin feat"}), ("mcp__github__create_pull_request", {})):
                _, out, _ = run_hook("push_gate.py", {"tool_name": name, "cwd": other, "tool_input": tool_input}, env={"CLAUDE_PROJECT_DIR": self.d})
                self.assertIsNone(out, tool_input)

    def test_other_git_call_does_not_move_the_check(self):
        sh(self.d, "git", "commit", "-q", "--allow-empty", "-m", "own")
        with tempfile.TemporaryDirectory() as other:
            git_repo(other)
            head = sh(other, "git", "rev-parse", "HEAD")
            write(other, "docs/changes/x/verdicts/v.md", f"SHA: {head}\nGATE: PASS\n")
            for command in [f'git push origin "$(git -C {other} branch --show-current)"', f"git -C {other} log && git push origin feat"]:
                _, out, _ = run_hook("push_gate.py", {"tool_name": "Bash", "cwd": self.d, "tool_input": {"command": command}})
                self.assertEqual(decision(out), "deny", command)

    def test_fails_closed_without_head(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(decision(gate(d, "git push")), "deny")


if __name__ == "__main__":
    unittest.main()
