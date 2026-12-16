"""scripts/agy_sync.sh on a throwaway clone: generated conflicts take main and are built again, others stop (REC-2202)."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sh(cwd, *cmd, check=True, env=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=check, env=env, timeout=300)


@unittest.skipIf(os.environ.get("AGY_SYNC"), "agy_sync.sh runs this suite: no nested sync")
@unittest.skipIf(sh(ROOT, "git", "rev-parse", "--verify", "-q", "main", check=False).returncode, "no local main")
class Sync(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = d = Path(self.tmp.name, "repo")
        sh(ROOT, "git", "clone", "-q", "--no-local", str(ROOT), str(d))
        for k, v in [("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false")]:
            sh(d, "git", "config", k, v)
        sh(d, "git", "checkout", "-q", "-B", "main", "origin/main")
        sh(d, "git", "checkout", "-q", "-B", "gcp", "origin/gcp")
        # gcp in the clone = this working tree, committed or not.
        files = sh(ROOT, "git", "ls-files", "-co", "--exclude-standard").stdout.split("\n")
        for gone in sh(d, "git", "ls-files").stdout.split("\n"):
            if gone and gone not in files:
                sh(d, "git", "rm", "-q", gone)
        for rel in filter(None, files):
            if (ROOT / rel).is_file():
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, d / rel)
        sh(d, "git", "add", "-A")
        sh(d, "git", "commit", "-qm", "wip", "--allow-empty")

    def tearDown(self):
        self.tmp.cleanup()

    def on_main(self, edits):
        sh(self.d, "git", "checkout", "-q", "main")
        for rel, old, new in edits:
            path = self.d / rel
            text = path.read_text()
            self.assertIn(old, text, rel)
            path.write_text(text.replace(old, new, 1))
        sh(self.d, "git", "commit", "-qam", "main change")
        sh(self.d, "git", "checkout", "-q", "gcp")

    def sync(self):
        # AGY_SYNC: the suite the sync runs skips this class, so it never recurses.
        return sh(self.d, "sh", "scripts/agy_sync.sh", check=False, env={**os.environ, "AGY_SYNC": "1"})

    def test_generated_conflicts_take_main_and_are_built_again(self):
        self.on_main([("agents/engineer.md", "description: \"Builds one ticket", "description: \"SYNCDESC Builds one ticket"),
                      ("agents/engineer.md", "Role: build one ticket", "Role: SYNCBODY build one ticket"),
                      ("skills/debug/SKILL.md", 'description: "Find a root cause', 'description: "SYNCSKILL Find a root cause')])
        done = self.sync()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("agents/engineer.md", done.stdout)  # the conflicts are listed
        self.assertEqual(sh(self.d, "git", "grep", "-n", "-E", "^(<<<<<<<|>>>>>>>)", check=False).stdout, "")
        agent = (self.d / "agents/engineer.md").read_text()
        self.assertIn('description: "SYNCDESC Builds one ticket', agent)
        self.assertIn("Role: SYNCBODY build one ticket", agent)
        self.assertIn("subagent: true", agent)
        skill = (self.d / "skills/debug/SKILL.md").read_text()
        self.assertIn("SYNCSKILL Find a root cause", skill)
        self.assertIn("disable-slash-command: true", skill)
        self.assertNotIn("when_to_use:", skill)
        self.assertEqual(sh(self.d, "git", "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode, 0)  # not committed
        self.assertFalse(any(l.startswith("??") for l in sh(self.d, "git", "status", "--porcelain").stdout.splitlines()))

    def test_dirty_tree_refuses(self):
        self.on_main([("skills/debug/SKILL.md", "# Debug", "# Debug (main)")])
        (self.d / "notes.txt").write_text("x\n")
        done = self.sync()
        self.assertEqual(done.returncode, 1)
        self.assertIn("notes.txt", done.stderr)
        self.assertNotEqual(sh(self.d, "git", "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode, 0)

    def test_stages_only_what_merge_and_build_changed(self):
        # A scratch file made while the sync runs (here: by the build step's tests) is never staged.
        self.on_main([("skills/debug/SKILL.md", "# Debug", "# Debug (main)")])
        build = self.d / "scripts/agy_build.py"
        build.write_text(build.read_text() + "\nPath(__file__).resolve().parent.parent.joinpath('skills', 'scratch.txt').write_text('x')\n")
        sh(self.d, "git", "commit", "-qam", "scratch maker")
        done = self.sync()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        staged = sh(self.d, "git", "diff", "--cached", "--name-only").stdout.split()
        self.assertIn("skills/debug/SKILL.md", staged)
        self.assertNotIn("skills/scratch.txt", staged)
        self.assertTrue(any(l.startswith("?? skills/scratch.txt") for l in sh(self.d, "git", "status", "--porcelain").stdout.splitlines()))

    def test_other_conflict_stops_and_names_the_file(self):
        self.on_main([("hooks/test_plugin.py", 'named = set(re.findall(r"hooks/(\\w+\\.py)", (HOOKS / "hooks.json").read_text()))',
                       'named = set(re.findall(r"hooks/(\\w+\\.py)", (HOOKS / "hooks.json").read_text()))  # main')])
        done = self.sync()
        self.assertEqual(done.returncode, 1)
        self.assertIn("hooks/test_plugin.py", done.stderr)
        self.assertIn("<<<<<<<", (self.d / "hooks/test_plugin.py").read_text())  # left for a person


if __name__ == "__main__":
    unittest.main()
