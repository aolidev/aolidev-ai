import tempfile
import unittest
from pathlib import Path

from testkit import git_repo, run_hook, write

CONFIG = {"format": "sed -i s/BAD/bad/ {file}", "lint": "! grep -n TODO {file}"}


def save(d, file):
    return run_hook("format_on_save.py", {"tool_name": "Write", "tool_input": {"file_path": file}}, env={"CLAUDE_PROJECT_DIR": d})


class FormatOnSave(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        git_repo(self.d, config=CONFIG)

    def tearDown(self):
        self.tmp.cleanup()

    def test_lint_error_blocks_with_output(self):
        path = write(self.d, "my file.py", "x = 1  # TODO\n")
        code, _, err = save(self.d, str(path))
        self.assertEqual(code, 2)
        self.assertIn("1:x = 1  # TODO", err)

    def test_clean_file_is_formatted_and_passes(self):
        path = write(self.d, "a.py", "BAD = 1\n")
        code, _, err = save(self.d, "a.py")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(Path(path).read_text(), "bad = 1\n")


if __name__ == "__main__":
    unittest.main()
