import tempfile
import unittest

from testkit import CONFIG, decision, git_repo, run_hook, write


def guard(d, file):
    code, out, _ = run_hook("docs_first.py", {"tool_name": "Write", "tool_input": {"file_path": file}}, env={"CLAUDE_PROJECT_DIR": d})
    assert code == 0
    return decision(out)


class DocsFirst(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d, config=CONFIG)
        write(self.d, "docs/changes/x/plan.md", "# Plan\nBranch: feat/REC-1-x\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_source_without_brief_blocked(self):
        self.assertEqual(guard(self.d, f"{self.d}/src/a.py"), "deny")
        self.assertEqual(guard(self.d, "src/a.py"), "deny")

    def test_shell_cwd_elsewhere_still_checks_the_file_repo(self):
        # The guard takes the repo that holds the file, not the shell cwd.
        with tempfile.TemporaryDirectory() as other:
            for cwd in (other, "/"):
                code, out, _ = run_hook("docs_first.py", {"tool_name": "Write", "cwd": cwd, "tool_input": {"file_path": f"{self.d}/src/a.py"}})
                self.assertEqual((code, decision(out)), (0, "deny"), cwd)

    def test_brief_passes(self):
        write(self.d, "docs/changes/x/briefs/lib.md", "https://docs.example.com/x\n")
        self.assertIsNone(guard(self.d, "src/a.py"))

    def test_docs_none_line_passes(self):
        write(self.d, "docs/changes/x/plan.md", "Branch: feat/REC-1-x\n- docs: none (internal code only)\n")
        self.assertIsNone(guard(self.d, "src/a.py"))

    def test_non_source_passes(self):
        self.assertIsNone(guard(self.d, "README.md"))
        self.assertIsNone(guard(self.d, "/etc/hosts"))


if __name__ == "__main__":
    unittest.main()
