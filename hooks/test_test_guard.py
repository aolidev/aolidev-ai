import tempfile
import unittest

from testkit import CONFIG, decision, git_repo, run_hook, sh, write


def guard(d, command):
    code, out, _ = run_hook("test_guard.py", {"tool_name": "Bash", "tool_input": {"command": command}}, env={"CLAUDE_PROJECT_DIR": d})
    assert code == 0
    return decision(out)


class TestGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d, config=CONFIG)
        write(self.d, "src/app/a.py", "x = 1\n")
        sh(self.d, "git", "add", "src")

    def tearDown(self):
        self.tmp.cleanup()

    def test_source_without_test_blocked(self):
        self.assertEqual(guard(self.d, "git commit -m 'feat: a'"), "deny")

    def test_source_with_test_passes(self):
        write(self.d, "src/app/a.test.py", "assert True\n")
        sh(self.d, "git", "add", "src")
        self.assertIsNone(guard(self.d, "git commit -m 'feat: a'"))

    def test_bypass_and_other_commands_pass(self):
        self.assertIsNone(guard(self.d, "git commit -m 'chore: a\n\nno-test: config only'"))
        self.assertIsNone(guard(self.d, "git status"))

    def test_no_config_passes(self):
        sh(self.d, "git", "rm", "-q", "--cached", ".claude/project.json")
        sh(self.d, "rm", ".claude/project.json")
        self.assertIsNone(guard(self.d, "git commit -m x"))


if __name__ == "__main__":
    unittest.main()
