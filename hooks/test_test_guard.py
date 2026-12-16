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

    def test_unclear_cd_checks_the_shell_cwd(self):
        # When git_at cannot tell the dir, test_guard falls back to the shell cwd; it never skips.
        for command in ["(cd src && ls); git commit -m 'feat: a'", f"cd {self.d}/nope; git commit -m 'feat: a'"]:
            self.assertEqual(guard(self.d, command), "deny", command)

    def test_add_and_commit_in_one_command_blocked(self):
        # The hook runs before the command, so `git add` in the same line has not staged anything yet.
        sh(self.d, "git", "reset", "-q")
        self.assertEqual(guard(self.d, "git add src/app/a.py && git commit -m 'feat: a'"), "deny")
        self.assertEqual(guard(self.d, "git add -A; git commit -m 'feat: a'"), "deny")

    def test_commit_all_short_flags_blocked(self):
        sh(self.d, "git", "reset", "-q")
        sh(self.d, "git", "add", "src")
        sh(self.d, "git", "commit", "-qm", "base")
        write(self.d, "src/app/a.py", "x = 2\n")
        for flags in ("-a -m x", "-am x", "-qam x", "--all -m x"):
            self.assertEqual(guard(self.d, f"git commit {flags}"), "deny", flags)

    def test_file_made_and_committed_in_one_command_blocked(self):
        # The hook runs before the command: a file the same line creates does not exist yet, so its `git add` path counts.
        sh(self.d, "git", "reset", "-q")
        self.assertEqual(guard(self.d, "mkdir -p src/new && printf 'x = 1' > src/new/b.py && git add src/new/b.py && git commit -m 'feat: b'"), "deny")
        self.assertEqual(guard(self.d, "printf 'x' > src/c.py; git commit -m 'feat: c' -- src/c.py"), "deny")
        self.assertIsNone(guard(self.d, "printf 'x' > tests/c.test.py && git add tests/c.test.py src/app/a.py && git commit -m 'feat: c'"))

    def test_add_path_counts_in_any_spelling(self):
        # Nothing else is untracked, so only the `git add` path can trip the guard.
        sh(self.d, "git", "commit", "-qm", "base")
        for add in ("git add src/n.py", "git add ./src/n.py", f"git -C {self.d} add src/n.py"):
            self.assertEqual(guard(self.d, f"printf 'x' > src/n.py && {add} && git commit -m 'feat: n'"), "deny", add)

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
