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
        self.assertIn("/verify", out["hookSpecificOutput"]["permissionDecisionReason"])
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

    def test_fails_closed_without_head(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(decision(gate(d, "git push")), "deny")


if __name__ == "__main__":
    unittest.main()
