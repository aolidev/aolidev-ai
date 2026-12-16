import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "agy-setup.sh"


def git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cwd, check=True, capture_output=True)


class AgySetup(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.src = self.tmp / "src"
        self.src.mkdir()
        git(self.src, "init", "-q", "-b", "main")
        (self.src / "f").write_text("main\n")
        git(self.src, "add", "f"); git(self.src, "commit", "-qm", "main")
        git(self.src, "checkout", "-qb", "gcp")
        (self.src / "f").write_text("gcp 1\n")
        git(self.src, "commit", "-qam", "gcp 1")
        self.home = self.tmp / "home"
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.log = self.tmp / "calls"

    def run_setup(self, *args, agy=True):
        for name in (["agy", "npx"] if agy else []):
            stub = self.bin / name
            stub.write_text(f'#!/bin/sh\necho "{name} $*" >> {self.log}\n')
            stub.chmod(0o755)
        env = {**os.environ, "HOME": str(self.home), "AOLIDEV_AI_REPO": f"file://{self.src}",
               "PATH": f"{self.bin}:/usr/bin:/bin"}
        return subprocess.run(["sh", str(SCRIPT), *args], env=env, capture_output=True, text=True)

    def test_global_install_takes_gcp_then_updates(self):
        r = self.run_setup()
        self.assertEqual(r.returncode, 0, r.stderr)
        dest = self.home / ".gemini/config/plugins/aolidev-ai"
        self.assertEqual((dest / "f").read_text(), "gcp 1\n")
        (self.src / "f").write_text("gcp 2\n")
        git(self.src, "commit", "-qam", "gcp 2")
        r = self.run_setup()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((dest / "f").read_text(), "gcp 2\n")
        self.assertEqual(self.log.read_text().splitlines()[:2], [
            "agy plugin install https://github.com/DietrichGebert/ponytail",
            "npx -y github:JuliusBrussee/caveman -- --only antigravity-cli"])

    def test_project_install(self):
        proj = self.tmp / "proj"
        r = self.run_setup("--project", str(proj))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((proj / ".agents/plugins/aolidev-ai/f").read_text(), "gcp 1\n")
        self.assertFalse((self.home / ".gemini").exists())

    def test_no_agy_skips_dependencies_and_says_so(self):
        r = self.run_setup(agy=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("agy not on PATH", r.stderr)
        self.assertFalse(self.log.exists())

    def test_unknown_option_fails(self):
        self.assertEqual(self.run_setup("--nope").returncode, 2)


if __name__ == "__main__":
    unittest.main()
