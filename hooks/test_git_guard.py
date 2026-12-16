import tempfile
import unittest

from testkit import decision, git_repo, run_hook, sh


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

    def test_checks_the_repo_a_cd_in_the_line_moves_to(self):
        with tempfile.TemporaryDirectory() as other:
            git_repo(other, branch="dev")
            cases = [(self.d, f"cd {other} && git commit -m x", "deny"), (other, f"cd {self.d} && git commit -m x", None),
                     # A cd in a subshell, a failed cd, or a second cd must not move the check to another repo.
                     (other, f"(cd {self.d} && git status); git commit -m x", "deny"),
                     (other, f"cd {self.d} && git status; cd {other} && git commit -m x", "deny"),
                     (other, f"cd {self.d}/nope; git commit -m x", "deny"),
                     # A cd that may not run, or runs in another shell, or a cd form the guard does not follow: deny.
                     (other, f"true || cd {self.d}; git commit -m x", "deny"),
                     (other, f"cd {self.d} | cat; git commit -m x", "deny"),
                     (other, f"cd {self.d} & git commit -m x", "deny"),
                     (other, f"if false; then cd {self.d}; fi; git commit -m x", "deny"),
                     (other, f"f() {{ cd {self.d}; }}; git commit -m x", "deny"),
                     (other, f"! cd {self.d}; git commit -m x", "deny"),
                     (self.d, f"cd {other} && cd - && git commit -m x", "deny"),
                     (self.d, f"cd {self.d} && builtin cd {other} && git commit -m x", "deny"),
                     (self.d, f"cd {self.d} && pushd {other} && git commit -m x", "deny"),
                     (other, f"cd {self.d}; git commit -m x", None),
                     (other, f"cd {self.d} &&\ngit commit -m x", None), (other, f"cd {self.d};\n\ngit commit -m x", None)]
            for cwd, command, want in cases:
                payload = {"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": command}}
                code, out, _ = run_hook("git_guard.py", payload, env={"CLAUDE_PROJECT_DIR": cwd})
                self.assertEqual((code, decision(out)), (0, want), command)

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

    def test_commit_on_dev_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="dev")
            self.assertEqual(guard(d, 'git commit -m "x; y"'), "deny")
            self.assertIsNone(guard(d, "git status"))

    def test_branch_switch_in_the_same_line(self):
        # The guard reads the branch before the command runs: follow checkout and switch inside the line.
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="feat/REC-1-x")
            sh(d, "git", "branch", "dev")
            sh(d, "git", "branch", "main")
            for command in ["git checkout -q dev && git commit --allow-empty -m x", "git switch main; git commit -m x",
                            "git checkout -b feat/y && git checkout dev && git commit -m x",
                            "git checkout main && git push origin HEAD", "git switch -c dev2 && git switch dev && git commit -m x",
                            # Forms the guard does not follow: it cannot tell the branch, so it denies.
                            "git checkout dev -- && git commit -m x", "git switch @{-1} && git commit -m x",
                            "git checkout --track=direct origin/dev && git commit -m x", "git rebase main dev && git commit -m x",
                            "git -c alias.co=checkout co dev && git commit -m x", "git checkout DEV && git commit -m x",
                            "git -c ALIAS.co=checkout co dev && git commit -m x",
                            "CO=checkout git --config-env=alias.co=CO co dev && git commit -m x",
                            "git rebase --root dev && git commit -m x"]:
                self.assertEqual(guard(d, command), "deny", command)
            for command in ["git checkout dev -- README.md && git commit -m x", "git switch -c feat/y && git commit -m x",
                            "git checkout README.md && git commit -m x"]:
                self.assertIsNone(guard(d, command), command)
            # A file checkout, a failed checkout or `checkout -` must not hide a commit on dev.
            sh(d, "git", "checkout", "-q", "dev")
            for command in ["git checkout README.md && git commit -am x", "git checkout HEAD README.md && git commit -am x",
                            "git checkout . && git commit -m x", "git checkout feat/REC-1-x; git commit -m x",
                            "git checkout feat/REC-1-x || git commit -m x", "git checkout feat/REC-1-x && echo; git commit -m x",
                            "git checkout --track origin/dev && git commit -m x",
                            "git checkout feat/REC-1-x && git checkout - && git commit -m x",
                            # `||` may skip the switch, `!` turns a failed switch into success.
                            "git checkout dev || git checkout feat/REC-1-x && git commit -m x",
                            "! git checkout -b feat/REC-1-y && git commit -m x",
                            "if git commit -m x; then :; fi",
                            # `checkout <branch> <path>` checks out files only; HEAD stays on dev.
                            "git checkout feat/REC-1-x README.md && git commit -m x",
                            "git checkout feat/REC-1-x . && git commit -m x",
                            "git checkout -p feat/REC-1-x && git commit -m x",
                            "git checkout --pathspec-from-file=f feat/REC-1-x && git commit -m x",
                            "git checkout -b feat/b;\n\ngit commit -m x", "git checkout dev~0 && git commit -m x",
                            "git checkout '*' && git commit -am x", "git checkout * && git commit -am x",
                            # A comment ends at the newline; the next line is a command (shlex would swallow it).
                            "git add -A # stage all\ngit commit --allow-empty -m x", "git status # it's fine\ngit commit -m x"]:
                self.assertEqual(guard(d, command), "deny", command)
            for command in ["git checkout feat/REC-1-x && git commit -m x", "git checkout -b feat/z && echo && git commit -m x",
                            "git checkout -qb feat/w && git commit -m x", "git checkout -b feat/a &&\ngit commit -m x"]:
                self.assertIsNone(guard(d, command), command)
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="dev")
            sh(d, "git", "checkout", "-q", "--detach")
            # A cloud session starts on a detached HEAD: cutting the ticket branch first must pass.
            self.assertIsNone(guard(d, "git checkout -b feat/REC-1-x && git commit -m x"))
            self.assertEqual(guard(d, "git commit -m x"), "deny")

    def test_checkout_head_keeps_the_branch(self):
        # A clone has refs/remotes/origin/HEAD: HEAD is no branch name.
        with tempfile.TemporaryDirectory() as d:
            git_repo(d, branch="main")
            sh(d, "git", "branch", "dev")
            sh(d, "git", "update-ref", "refs/remotes/origin/main", "HEAD")
            sh(d, "git", "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
            for command in ["git checkout HEAD && git commit --allow-empty -m x", "git checkout HEAD && git push origin",
                            "git status # check\ngit push origin main"]:
                self.assertEqual(guard(d, command), "deny", command)
            self.assertIsNone(guard(d, 'git log -1 --grep "#1" && git status'))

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
            self.assertEqual(guard(d, "git push origin @"), "deny")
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
