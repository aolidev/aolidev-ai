# Drafts: overview

Drafts for review before the build. Each file here shows the final text of the files it names. Nothing is wired yet.

| Draft | Holds |
| --- | --- |
| [01-install.md](01-install.md) | One install path through the plugin: `plugin.json`, project settings, rtk bootstrap |
| [02-claude-md.md](02-claude-md.md) | The team core (injected) and the finops-how `CLAUDE.md` |
| [03-hooks.md](03-hooks.md) | Every hook: event, matcher, script, what it blocks |
| [04-agents.md](04-agents.md) | Every agent file: frontmatter and body |
| [05-skills.md](05-skills.md) | Every skill: frontmatter and body outline |

## Decisions from the operator feedback (2026-12-14)

1. **Tests, not TDD.** Test-first is required only for a bug fix: the test reproduces the bug before the fix. For new behaviour the engineer writes code and tests in the same change. Every change in behaviour ships with a test. Three checks enforce it: the commit hook (source staged without a test), `reviewer-plan` (test quality), `verifier` (runs it).
2. **Modes inside the workflow.** Every agent that writes code preloads `caveman:caveman`, `ponytail:ponytail` and `oa-agents:code-rules` through its `skills:` field. The full skill text is in its context from the first turn. rtk runs as a plugin hook on every Bash call, in the main session and in every subagent. Ponytail is also checked at review: `reviewer-plan` preloads `ponytail:ponytail-review`.
3. **One install path.** The project `.claude/settings.json` names the marketplace and enables `oa-agents`. `oa-agents` declares `caveman` and `ponytail` as `dependencies`. A SessionStart hook installs rtk when it is missing. A local machine and a cloud container go through the same steps. `install.sh` and `cloud-setup.sh` are removed.
4. **Rules where they apply.** The team core is 12 lines. Each agent body holds the rules of its own job. A rule that must hold everywhere is a hook, not text: lint and format on save, rtk, no `--no-verify`, the push gate, docs first.

## Where each rule lives

| Rule | Text (advisory) | Hook (enforced) | Checked again at |
| --- | --- | --- | --- |
| caveman, ponytail ultra | agent `skills:` preload; team core | SubagentStart and UserPromptSubmit card | `reviewer-plan` (ponytail-review) |
| rtk | team core | PreToolUse Bash: `rtk hook claude`, absolute path guard | none needed |
| Firecrawl before library code | engineer body, Skill `firecrawl-docs` | PreToolUse Edit/Write: `docs_first.py` needs a brief | `reviewer-plan` checks brief URLs |
| Every change has a test | Skill `testing` | PreToolUse Bash `git commit`: `test_guard.py` | `reviewer-plan`, `verifier` |
| Bug fix keeps the failing test | Skill `testing` | PreToolUse Edit/Write: `fix_guard.py` | `reviewer-plan` |
| Lint and format | none | PostToolUse Edit/Write: `format_on_save.py` | `/verify` runs the project check |
| No `--no-verify`, no commit on `main`/`dev` | team core | PreToolUse Bash: `git_guard.py` | none needed |
| Verify before push | Skill `verify` | PreToolUse Bash: `push_gate.py` | operator at PR |
| No WebSearch/WebFetch for code | team core | PreToolUse: `web_guard.py` | none needed |
| Ask before outward writes | team core | PreToolUse Composio: `outward_ask.py` (ask) | operator |
