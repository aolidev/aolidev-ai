"""install.sh runs each kit's own install steps, keeps other config keys, and reports failures."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "install.sh"
STUB = '#!/bin/sh\necho "$(basename "$0") $*" >> "$LOG"\n{extra}\n'


def run(rtk_version="rtk 1.4.0", fail=""):
    home = Path(tempfile.mkdtemp())
    bin_ = home / "bin"
    bin_.mkdir()
    extras = {"rtk": f'[ "$1" = --version ] && echo "{rtk_version}" || true', "curl": "echo 'cat >/dev/null'"}
    for name in ("curl", "rtk", "claude"):
        extra = extras.get(name, "") + (f'\ncase "$*" in *"{fail}"*) exit 1;; esac' if fail else "")
        (bin_ / name).write_text(STUB.format(extra=extra))
        (bin_ / name).chmod(0o755)
    for tool in ("node", "sh", "bash", "basename", "mkdir", "dirname", "cat"):
        os.symlink(shutil.which(tool), bin_ / tool)
    env = {"HOME": str(home), "PATH": str(bin_), "LOG": str(home / "log")}
    p = subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True)
    return p, home, (home / "log").read_text().splitlines()


class Install(unittest.TestCase):
    def test_runs_each_kit_install_and_sets_modes_keeping_other_keys(self):
        p, home, log = run()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("rtk-ai/rtk", " ".join(log))  # rtk already at the pinned version
        for line in ["rtk init -g --agent claude --auto-patch",
                     "claude plugin marketplace add JuliusBrussee/caveman",
                     "claude plugin marketplace add DietrichGebert/ponytail",
                     f"curl -fsSL https://raw.githubusercontent.com/aolidev/aolidev-ai/main/AGENTS.md -o {home}/.claude/rules/aolidev-ai.md",
                     "claude plugin uninstall aolidev-ai@aolidev-ai",
                     "claude plugin marketplace remove aolidev-ai",
                     "claude plugin install caveman@caveman",
                     "claude plugin install ponytail@ponytail",
                     "claude plugin marketplace update caveman",
                     "claude plugin update caveman@caveman",
                     "claude plugin update ponytail@ponytail"]:
            self.assertIn(line, log)
        cfg = home / ".config/caveman/config.json"
        self.assertEqual(json.loads(cfg.read_text()), {"defaultMode": "ultracave"})
        self.assertEqual(json.loads((home / ".config/ponytail/config.json").read_text()), {"defaultMode": "ultra"})

        cfg.write_text('{"reinforce": false, "defaultMode": "off"}')
        subprocess.run(["bash", str(SCRIPT)], env={"HOME": str(home), "PATH": str(home / "bin"), "LOG": str(home / "log")}, check=True, capture_output=True)
        self.assertEqual(json.loads(cfg.read_text()), {"reinforce": False, "defaultMode": "ultracave"})

    def test_a_machine_without_the_old_plugin_still_passes(self):
        p, _, _ = run(fail="aolidev-ai@aolidev-ai")
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_keeps_the_old_plugin_when_the_rules_download_fails(self):
        p, _, log = run(fail="AGENTS.md")
        self.assertEqual(p.returncode, 1)
        self.assertIn("failed: rules", p.stderr)
        self.assertNotIn("claude plugin uninstall aolidev-ai@aolidev-ai", log)

    def test_installs_rtk_when_version_differs(self):
        p, _, log = run(rtk_version="rtk 1.3.0")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh", log)

    def test_a_failed_step_runs_the_rest_and_exits_nonzero(self):
        p, _, log = run(fail="ponytail@ponytail")
        self.assertEqual(p.returncode, 1)
        self.assertIn("failed: ponytail@ponytail", p.stderr)
        self.assertIn("claude plugin uninstall aolidev-ai@aolidev-ai", log)


if __name__ == "__main__":
    unittest.main()
