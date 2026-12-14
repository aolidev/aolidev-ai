import tempfile
import unittest

from testkit import CONFIG, git_repo, run_hook, sh, write


class VerifyReminder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d, config=CONFIG)
        sh(self.d, "git", "update-ref", "refs/remotes/origin/dev", "HEAD")
        write(self.d, "src/a.py", "x = 1\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "a")

    def tearDown(self):
        self.tmp.cleanup()
        self.data.cleanup()

    def stop(self, **extra):
        code, out, _ = run_hook("verify_reminder.py", {"hook_event_name": "Stop", **extra},
                                env={"CLAUDE_PROJECT_DIR": self.d, "CLAUDE_PLUGIN_DATA": self.data.name})
        assert code == 0
        return out

    def test_blocks_once_per_head(self):
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("/verify", out["reason"])
        self.assertIsNone(self.stop())

    def test_stop_hook_active_and_subagent_pass(self):
        self.assertIsNone(self.stop(stop_hook_active=True))
        self.assertIsNone(self.stop(agent_type="engineer"))

    def test_verdict_at_head_passes(self):
        head = sh(self.d, "git", "rev-parse", "HEAD")
        write(self.d, "docs/changes/x/verdicts/v.md", f"SHA: {head}\nGATE: PASS\n")
        self.assertIsNone(self.stop())


if __name__ == "__main__":
    unittest.main()
