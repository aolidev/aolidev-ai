SHA: a2b9f4094175e2c39be3fb4edbcafd9adb908f37
GATE: FAIL

CHECK: reviewer
SHA: a2b9f4094175e2c39be3fb4edbcafd9adb908f37
GATE: FAIL
FINDINGS:
- hooks/outward_ask.py:14 Important `GH_WRITE` holds exact verbs, so hyphenated and nested gh writes pass unasked: `gh project item-delete 1 --owner o --id X`, `gh project item-add|item-edit|item-create|field-create`, `gh project copy|link|mark-template`, `gh release delete-asset v1 app.zip --yes`, `gh repo deploy-key add k.pub`, `gh repo autolink create A- u`, `gh label clone o/r --force`. Match any `-` part of the verb, read the third word for `repo deploy-key` and `repo autolink`, and add copy, link, unlink, mark and label clone (not `repo clone`). Add each form to the test.
- hooks/common.py:193 Important A graphql call with fields counts as a read unless "mutation" is visible in a field, so a mutation the hook cannot see passes unasked: `gh api graphql --input body.json`, `-f query="$(cat m.graphql)"`, `-f query="$Q"`, and an inline mutation in `-f query="$(cat <<'EOF' ... EOF)"` (heredoc bodies are stripped before the check). Reverse the rule: GET only when the query text is visible and starts with `query` or `{`; else POST.
- hooks/common.py:175 Important `gh_calls` does not see gh in common wrappers, so the write passes unasked and a pull request create also passes push_gate: `PR_URL="$(gh pr create --fill)"`, `if gh pr merge 3 --squash; then ...`, `timeout 60 gh pr merge 3`, `env GH_TOKEN=x gh pr merge 3`, `xargs -n1 gh issue close`. The parser limit is older than this commit, but the new guard depends on it. Add `if`, `while`, `until`, `env` and `timeout` (with their arguments) and `xargs` to the prefix handling, and parse the text inside `$(...)` in double quotes.
- hooks/common.py:182 Nit The value flags `--hostname`, `--cache`, `-p` and `--preview` are missing, so their value is read as the path: `gh api --hostname github.com repos/a/b/pulls -f title=x` asks but skips the verdict gate. Add them to the list.
- hooks/push_gate.py:13 Nit `create_pull_request\w*` also matches `create_pull_request_review`, so a review is denied for a missing verdict. A graphql `createPullRequest` mutation asks but is not gated. Name the create tools exactly and gate that mutation.
- hooks/outward_ask.py:30 Nit Local or read-only calls ask: `gh pr merge --help`, `gh issue develop --list 3`, `gh config set`, `gh alias set`. Skip `--help` and `--list`, and the config and alias groups.
- agents/writer.md:4 Nit The tool list names only `mcp__Firecrawl__*`. The hook test expects connectors named `mcp__claude_ai_*` too; there writer has no Bash and no Firecrawl tool, so it reports blocked. Add the `mcp__claude_ai_Firecrawl__*` names here and in architect, debugger and engineer.
RAN:
- python3 -m pytest hooks/ skills/ scripts/ -q -> 51 passed
- git grep -in composio -- ':!docs/changes' -> only the guard test in hooks/test_plugin.py; docs/changes is unchanged by the commit
- outward_ask.py run as a process on 22 gh command lines -> the unasked writes above confirmed
- outward_tool on the Linear, Gmail, Notion and Google tool names listed in this session -> no write passes, no read asks
- push_gate gated() on the gh forms, HEAD and origin/main -> the wrapper forms were ungated before this commit too
NOT PROVEN: the hooks in a live Claude Code session (matcher and ask prompt); GitHub, Slack and Vercel connector names (not in this session); connector names outside this session; the Firecrawl CLI and tools; a real gh write.
