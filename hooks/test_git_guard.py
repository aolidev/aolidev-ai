import tempfile
import unittest

from testkit import decision, git_repo, run_hook


def guard(d, command):
    code, out, _ = run_hook("git_guard.py", {"tool_name": "Bash", "tool_input": {"command": command}}, env={"CLAUDE_PROJECT_DIR": d})
    assert code == 0
    return decision(out)


class GitGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d)

    def tearDown(self):
        self.tmp.cleanup()

    def test_blocks(self):
        for command in [
            "/usr/bin/git status",
            "cd x && /usr/local/bin/gh pr list",
            "git commit --no-verify -m x",
            "LEFTHOOK=0 git commit -m x",
            "git push --force origin feat",
            "git push --force-with-lease",
            "git push origin +feat",
            "git push origin main",
            "git push origin HEAD:refs/heads/main",
        ]:
            self.assertEqual(guard(self.d, command), "deny", command)

    def test_commit_on_dev_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="dev")
            self.assertEqual(guard(d, 'git commit -m "x; y"'), "deny")
            self.assertIsNone(guard(d, "git status"))

    def test_bare_push_on_main_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="main")
            self.assertEqual(guard(d, "git push"), "deny")

    def test_passes(self):
        for command in ["git status", "git commit -m 'fix: x'", "git push -u origin feat/REC-1-x", "ls /usr/bin", "rtk git log"]:
            self.assertIsNone(guard(self.d, command), command)

    def test_fails_closed_outside_git(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(guard(d, "git commit -m x"), "deny")
            self.assertIsNone(guard(d, "ls"))


if __name__ == "__main__":
    unittest.main()
