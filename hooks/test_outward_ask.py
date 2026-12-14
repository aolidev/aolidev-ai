import unittest

from testkit import decision, run_hook


def ask(*tools):
    code, out, _ = run_hook("outward_ask.py", {"tool_name": "mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL", "tool_input": {"tools": list(tools)}})
    assert code == 0
    return decision(out)


class OutwardAsk(unittest.TestCase):
    def test_writes_ask(self):
        for slug in ["GITHUB_MERGE_A_PULL_REQUEST", "GITHUB_CREATE_A_PULL_REQUEST", "GITHUB_CREATE_AN_ISSUE_COMMENT",
                     "GITHUB_CREATE_OR_UPDATE_FILE_CONTENTS", "LINEAR_CREATE_LINEAR_ISSUE", "LINEAR_UPDATE_ISSUE", "VERCEL_DEPLOY",
                     "GITHUB_UPDATE_A_PULL_REQUEST", "GITHUB_CREATE_A_RELEASE", "SLACK_SEND_MESSAGE", "GMAIL_SEND_EMAIL"]:
            self.assertEqual(ask({"tool_slug": "FIRECRAWL_SEARCH"}, {"tool_slug": slug}), "ask", slug)
        self.assertEqual(ask({"tool_slug": "LINEAR_RUN_QUERY_OR_MUTATION", "arguments": {"query": "mutation { x }"}}), "ask")

    def test_reads_pass(self):
        self.assertIsNone(ask({"tool_slug": "GITHUB_GET_A_PULL_REQUEST"}, {"tool_slug": "LINEAR_LIST_LINEAR_ISSUES"},
                                  {"tool_slug": "GITHUB_LIST_ISSUE_COMMENTS"}, {"tool_slug": "FIRECRAWL_SCRAPE"}))
        self.assertIsNone(ask({"tool_slug": "LINEAR_RUN_QUERY_OR_MUTATION", "arguments": {"query": "query { issues }"}}))
        self.assertIsNone(ask())


if __name__ == "__main__":
    unittest.main()
