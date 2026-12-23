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

    def test_checks_the_shell_cwd_repo(self):
        # The shell can cd into another repo (worktree, second checkout): the guard checks that repo, not the project dir.
        with tempfile.TemporaryDirectory() as other:
            git_repo(other, branch="main")
            cases = [(other, self.d, "deny"), (self.d, other, None)]
            for cwd, project, want in cases:
                payload = {"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": "git commit -m x"}}
                code, out, _ = run_hook("git_guard.py", payload, env={"CLAUDE_PROJECT_DIR": project})
                self.assertEqual((code, decision(out)), (0, want), cwd)

    def test_checks_the_git_dash_c_repo(self):
        with tempfile.TemporaryDirectory() as other:
            git_repo(other, branch="main")
            payload = {"tool_name": "Bash", "cwd": self.d, "tool_input": {"command": f"git -C {other} commit -m x"}}
            code, out, _ = run_hook("git_guard.py", payload, env={"CLAUDE_PROJECT_DIR": self.d})
            self.assertEqual((code, decision(out)), (0, "deny"))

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
            "git -C . push origin main",
            "rtk git push --force",
            "git commit -n -m x",
            "git -c core.hooksPath=/dev/null commit -m x",
            "git add .\ngit push origin main",
            "if true; then git push origin main; fi",
            "time git push --force",
        ]:
            self.assertEqual(guard(self.d, command), "deny", command)

    def test_other_git_call_does_not_move_the_check(self):
        with tempfile.TemporaryDirectory() as main:
            git_repo(main, "main")
            self.assertEqual(decision(guard(main, f'git commit -m "$(git -C {self.d} log -1 --format=%s)"')), "deny")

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
        for command in ["git status", "git commit -m 'fix: x'", "git push -u origin feat/REC-1-x", "ls /usr/bin", "rtk git log",
                        'git commit -m "docs: git push -f is refused"', 'grep -rn "git push" hooks/',
                        "/home/u/proj/.venv/bin/python3 -m pytest", "ls /usr/share/doc/git", "git push -n origin feat",
                        "git commit -F - <<'EOF'\nfix: never --no-verify, git push --force\nEOF"]:
            self.assertIsNone(guard(self.d, command), command)

    def test_main_text_is_data(self):
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="main")
            self.assertIsNone(guard(d, 'git log --grep "git commit"'))
            self.assertEqual(guard(d, "git -c user.name=x commit -m x"), "deny")
            self.assertEqual(guard(d, "git push origin HEAD"), "deny")
            self.assertEqual(guard(d, "git log --oneline\ngit commit -m x"), "deny")

    def test_fails_closed_outside_git(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(guard(d, "git commit -m x"), "deny")
            self.assertIsNone(guard(d, "ls"))
            self.assertIsNone(guard(d, 'grep -rn "git push" hooks/'))
            self.assertIsNone(guard(d, "echo $'it\\'s'"))
            self.assertIsNone(guard(d, "cat <<'END-MSG'\nit's\nEND-MSG"))


if __name__ == "__main__":
    unittest.main()
