import unittest

from testkit import decision, run_hook


class WebGuard(unittest.TestCase):
    def test_web_fetch_blocked_with_firecrawl_hint(self):
        code, out, _ = run_hook("web_guard.py", {"tool_name": "WebFetch", "tool_input": {"url": "https://x"}})
        self.assertEqual((code, decision(out)), (0, "deny"))
        self.assertIn("Firecrawl", out["hookSpecificOutput"]["permissionDecisionReason"])

    def test_bad_input_fails_open(self):
        code, out, err = run_hook("web_guard.py", "not an object")
        self.assertEqual((code, out), (0, None))
        self.assertIn("web_guard: skipped", err)


if __name__ == "__main__":
    unittest.main()
