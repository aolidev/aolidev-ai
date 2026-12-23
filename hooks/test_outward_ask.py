import json
import re
import unittest

from testkit import HOOKS, decision, run_hook


def ask(name, command=""):
    code, out, _ = run_hook("outward_ask.py", {"tool_name": name, "tool_input": {"command": command}})
    assert code == 0
    return decision(out)


class OutwardAsk(unittest.TestCase):
    def test_tool_writes_ask(self):
        for name in ["mcp__Linear__CreateIssue", "mcp__Linear__BulkUpdateIssue", "mcp__Linear__MergePullRequest", "mcp__Linear__PostComment",
                     "mcp__Linear__RetryPullRequestCheck", "mcp__Linear__ShareDocument", "mcp__Gmail__send_message", "mcp__Gmail__reply",
                     "mcp__Notion__notion-create-pages", "mcp__github__create_pull_request", "mcp__github__issue_write",
                     "mcp__github__mark_all_notifications_read", "mcp__plugin_design_slack__slack_send_message"]:
            self.assertEqual(ask(name), "ask", name)

    def test_tool_reads_pass(self):
        for name in ["mcp__Linear__ListIssues", "mcp__Linear__SearchEntities", "mcp__Linear__GetProjectUpdateDraft", "mcp__Gmail__get_thread",
                     "mcp__Notion__notion-search", "mcp__Notion__notion-calendar-list-events", "mcp__github__pull_request_read"]:
            self.assertIsNone(ask(name), name)

    def test_gh_writes_ask(self):
        for command in ["gh pr merge 1 --squash", "gh -R o/r pr comment 1 -b hi", "git status && gh issue create -t x", "gh release create v1",
                        "gh pr new --fill", "gh api -X PUT repos/o/r/pulls/1/merge", "gh api -XDELETE repos/o/r/git/refs/x", "gh api --method=patch repos/o/r",
                        "gh api repos/o/r/issues/1/comments -f body=hi", "gh api graphql -f query='mutation { x }'", "gh api graphql -F query=@q.graphql"]:
            self.assertEqual(ask("Bash", command), "ask", command)

    def test_gh_reads_and_text_pass(self):
        for command in ["gh pr list", "gh pr view 1", "gh run watch 1", "gh api repos/o/r/pulls --jq .[].title", "gh api -X GET search/code -f q=x",
                        "gh api graphql -f query='query { x }'", "echo 'gh pr merge 1'", "git status", ""]:
            self.assertIsNone(ask("Bash", command), command)

    def test_wired_to_the_services(self):
        groups = json.loads((HOOKS / "hooks.json").read_text())["hooks"]["PreToolUse"]
        matchers = [g["matcher"] for g in groups if any("outward_ask" in h["command"] for h in g["hooks"])]
        def wired(name):
            return any(re.fullmatch(m, name) for m in matchers)
        for name in ["Bash", "mcp__Linear__CreateIssue", "mcp__claude_ai_Linear__CreateIssue", "mcp__github__create_issue",
                     "mcp__plugin_design_slack__slack_send_message", "mcp__Google_Drive__share_file"]:
            self.assertTrue(wired(name), name)
        for name in ["mcp__memory__memory_write", "mcp__Firecrawl__firecrawl_scrape", "mcp__Finops_MCP__recfo_create_draft"]:
            self.assertFalse(wired(name), name)


if __name__ == "__main__":
    unittest.main()
