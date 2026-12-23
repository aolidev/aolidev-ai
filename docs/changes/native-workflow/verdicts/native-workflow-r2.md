SHA: 425f631ba41b05406f22f5cae23dca6d7211af91
GATE: PASS

CHECK: reviewer
SHA: 425f631ba41b05406f22f5cae23dca6d7211af91
GATE: PASS
FINDINGS:
- .github/workflows/ci.yml:36 Nit With `anthropic_api_key` set, the action sends each inline comment without `confirmed: true` to `claude-haiku-4-5` before it posts it (`src/entrypoints/post-buffered-inline-comments.ts`). The operator asked for no haiku. Add `classify_inline_comments: "false"`; the comments then post at once.
- .github/workflows/ci.yml:39 Nit Each push to the pull request starts a new review that does not know the earlier comments, so it can post the same finding again. The ruleset on main needs each review thread resolved before a merge. Put back the `concurrency` block, allow `gh pr view`, and tell the prompt not to repeat a comment that exists.
- .claude/settings.json:18 Nit `git commit -n` skips the commit hooks and matches no rule. Left open on purpose for the operator.
RAN:
- round 1 findings 1 to 4 -> fixed in the diff
- python3 -m pytest .claude/skills scripts -q -> 9 passed
- bash -n scripts/install.sh, YAML parse of ci.yml -> clean
- install.sh on stdin, stub claude and rtk, throwaway HOME, real download -> rules gave HTTP 404 (main has no AGENTS.md yet), exit 1, no uninstall call
- the action's own parsers (parseAllowedTools, parseSdkOptions) at bbf0250c on claude_args of ci.yml -> model opus, all 7 tool rules intact
- read of the action source at bbf0250c -> the prompt selects agent mode; the inline comment server starts because its tool is allowed; github_token replaces the app token, so no app and no id-token are needed; the action sets GH_TOKEN for gh
- token scope -> contents read, pull-requests write. The action refuses an actor without write access and skips forks by default. The prompt inserts only the pull request number, the repository name and the base branch, no text from the author
NOT PROVEN: a live run of the review job on GitHub, and so a posted comment. The rules download after the merge. If finops-how has moved off the plugin (no access to that repository); it must move before this merges. The real permission matcher. The upload of the skills to claude.ai.
