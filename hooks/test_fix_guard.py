import tempfile
import unittest

from testkit import CONFIG, decision, git_repo, run_hook, sh, write


def guard(d, file):
    code, out, _ = run_hook("fix_guard.py", {"tool_name": "Edit", "tool_input": {"file_path": file}}, env={"CLAUDE_PROJECT_DIR": d})
    assert code == 0
    return decision(out)


class FixGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d, branch="fix/REC-7-crash", config=CONFIG)
        write(self.d, "tests/old_test.py", "assert True\n")
        sh(self.d, "git", "add", "-A")
        sh(self.d, "git", "commit", "-qm", "tests")
        sh(self.d, "git", "update-ref", "refs/remotes/origin/dev", "HEAD")
        write(self.d, "docs/changes/crash/plan.md", "Branch: fix/REC-7-crash\n| REC-7 | crash on save | kind: fix |\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_existing_test_in_fix_blocked(self):
        self.assertEqual(guard(self.d, "tests/old_test.py"), "deny")

    def test_shell_cwd_elsewhere_still_checks_the_file_repo(self):
        with tempfile.TemporaryDirectory() as other:
            code, out, _ = run_hook("fix_guard.py", {"tool_name": "Edit", "cwd": other, "tool_input": {"file_path": f"{self.d}/tests/old_test.py"}})
            self.assertEqual((code, decision(out)), (0, "deny"))

    def test_local_base_without_remote(self):
        # No origin: the local dev or main branch is the base.
        sh(self.d, "git", "update-ref", "-d", "refs/remotes/origin/dev")
        sh(self.d, "git", "branch", "main", "HEAD")
        self.assertEqual(guard(self.d, "tests/old_test.py"), "deny")

    def test_new_test_and_source_pass(self):
        self.assertIsNone(guard(self.d, "tests/new_test.py"))
        self.assertIsNone(guard(self.d, "src/a.py"))

    def test_feature_ticket_passes(self):
        write(self.d, "docs/changes/crash/plan.md", "Branch: fix/REC-7-crash\n| REC-7 | crash on save | kind: feature |\n")
        self.assertIsNone(guard(self.d, "tests/old_test.py"))


if __name__ == "__main__":
    unittest.main()
