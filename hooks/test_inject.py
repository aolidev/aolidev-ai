import tempfile
import unittest

from testkit import HOOKS, run_hook, write


def inject(mode, project="/", plugin=str(HOOKS.parent)):
    code, out, err = run_hook("inject.py", {"cwd": project}, mode, env={"CLAUDE_PLUGIN_ROOT": plugin, "CLAUDE_PROJECT_DIR": project})
    assert code == 0, err
    return out["hookSpecificOutput"] if out else None


class Inject(unittest.TestCase):
    def test_core_injects_plugin_rules_with_agents_fallback(self):
        with tempfile.TemporaryDirectory() as p:
            write(p, "AGENTS.md", "old rules\n")
            self.assertEqual(inject("core", plugin=p)["additionalContext"], "old rules\n")
            write(p, "CLAUDE.md", "# Team core\n")
            out = inject("core", plugin=p)
            self.assertEqual(out, {"hookEventName": "SessionStart", "additionalContext": "# Team core\n"})

    def test_subagent_gets_core_without_mode_lines(self):
        # caveman and ponytail add their own mode lines in their SubagentStart hooks; a copy here doubled them.
        with tempfile.TemporaryDirectory() as p:
            write(p, "CLAUDE.md", "# Team core\n")
            self.assertEqual(inject("subagent", plugin=p), {"hookEventName": "SubagentStart", "additionalContext": "# Team core\n"})


    def test_unknown_mode_fails_open(self):
        # The per-prompt card is gone: its mode name now fails open like any unknown mode.
        code, out, err = run_hook("inject.py", {}, "card")
        self.assertEqual((code, out), (0, None))
        self.assertIn("inject: skipped", err)


if __name__ == "__main__":
    unittest.main()
