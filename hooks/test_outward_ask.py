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
                        "gh pr new --fill", "gh repo create o/r --public -h https://x.io", "gh api -X PUT repos/o/r/pulls/1/merge", "gh api -XDELETE repos/o/r/git/refs/x", "gh api --method=patch repos/o/r",
                        "gh api repos/o/r/issues/1/comments -f body=hi", "gh api graphql -f query='mutation { x }'", "gh api graphql -F query=@q.graphql",
                        "gh project item-delete 1 --id x", "gh release delete-asset v1 a", "gh repo deploy-key add k.pub", "gh label clone o/r",
                        "gh api graphql --input body.json", 'gh api graphql -f query="$Q"', 'gh api graphql -f query="$(cat m.graphql)"',
                        "gh api graphql -f query=\"$(cat <<'EOF'\nmutation { x }\nEOF\n)\"", 'URL="$(gh pr create --fill)"',
                        "URL=\"$(gh pr create --body 'a) b')\"", "if gh pr merge 3 --squash; then echo ok; fi", "timeout 60 gh pr merge 3",
                        "env GH_TOKEN=x gh pr merge 3", "gh pr list | xargs -n1 gh issue close"]:
            self.assertEqual(ask("Bash", command), "ask", command)

    def test_gh_reads_and_text_pass(self):
        for command in ["gh pr list", "gh pr view 1", "gh run watch 1", "gh api repos/o/r/pulls --jq .[].title", "gh api -X GET search/code -f q=x",
                        "gh api graphql -f query='query { x }'", "echo 'gh pr merge 1'", "gh pr merge --help", "gh project item-list 1",
                        "gh repo deploy-key list", "gh repo clone o/r", "gh search prs x", 'X="$(gh pr view 1 --json title)"', "gh auth status", "git status", ""]:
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
