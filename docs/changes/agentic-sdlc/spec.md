# Spec: agentic SDLC

From [intent.md](intent.md). Sources, read 2026-12-14 with Firecrawl:

- AI-native SDLC playbook: https://claude.com/blog/the-ai-native-sdlc-playbook
- What are subagents: https://academy.claude.com/courses/introduction-to-subagents/what-are-subagents
- Multiplayer agents: https://academy.claude.com/courses/building-effective-human-agent-teams/how-multiplayer-agents-differ
- Claude Code docs: https://code.claude.com/docs/en/sub-agents, /skills, /hooks

## 1. The first proposal compared with the playbook

| Topic | First proposal | Playbook | Decision |
| --- | --- | --- | --- |
| Artifacts | intent, plan, ADR | intent, spec, plan, diff and tests, PR findings, incident record. Each stage commits one; the next stage reads it. | Add `spec.md`. One folder per change. |
| Where intent lives | `docs/intents/` | An `intent/` folder in the product repo | `docs/changes/<slug>/` holds intent, spec and plan together. ADRs stay in `docs/adr/`. |
| Intent gate | Operator yes | The product owner corrects and accepts. The merge is the record. | Same. |
| Spec | none | Claude writes it from the intent with the policy skills. Flags concerns. A person accepts it. | Required for a milestone. Skipped for a small change (the plan holds the design). |
| Plan | architect writes | Plan mode. It names files, order, risks and proof. Update `plan.md` in the same commit when the work drifts. | Add a `## Proof` section. A hook warns when code changes and the plan does not. |
| CLAUDE.md | main file, short | Under one page. A mistake made twice goes in. | Same. Details go in `.claude/rules/`. |
| Skills | many, per agent | A skill is advisory. A rule that must hold needs a hook behind it. | Each must-hold rule gets a hook. The skill explains, the hook enforces. |
| Feedback loop | tester after build | The session checks its own work: one command, a healthy output in CLAUDE.md, failing test first, no edits to tests during a fix. | Engineers run the loop. A hook blocks test edits in a fix ticket. |
| Verifier | `qa` agent | `verifier`: fresh context, runs the app, compares with `plan.md`, reports only, tools `Bash, Read`. | Name it `verifier`. |
| Review | correctness, security, test quality | `REVIEW.md` with passes: bugs, security, compliance with spec and plan. Severity Important or Nit. Cap nits. The writer cannot approve. | Three reviewers: `reviewer-bugs`, `reviewer-security`, `reviewer-plan` (includes test quality). `REVIEW.md` per project. |
| Gates | hooks block push | Hooks allow, ask or block. A block explains itself and names the route to approval. | Same. Push needs a verdict for HEAD. Production deploy asks. |
| Evals | none | Run evals in CI on every change to `CLAUDE.md`, skills or hooks, and on a schedule. | Add `evals/` to oa-agents. Weekly run. |
| CI/CD | milestone 2 | `claude -p` for judgement steps. Autonomy per environment: free in dev, a person authorises prod. Rollback is rehearsed. | Milestone 2 input. |
| Maintain | none | A monitor writes `intent.md` when a band is breached. | Later. Not in this change. |
| Source of truth | repo, Linear links | Name one system per artifact. Minimum: link both ways (record id in the file, commit SHA in the record). | Repo is the source. Linear holds the path and SHA. |
| Subagent nesting | "subagents cannot dispatch" | A subagent can start subagents, up to 3 layers. | Fix the team rule. The orchestrator stays in the main session (it talks to the operator). |
| Plugin agent fields | "fill all fields" | Plugin agents ignore `hooks`, `mcpServers`, `permissionMode`, `initialPrompt`. | Fill every field that a plugin agent reads. Put agent hooks in the plugin hooks with a `SubagentStart` or tool matcher. |
| Identity and memory | none | A team agent has its own identity, shared memory, shared context. Its keys stop at its job. | `tools` and `disallowedTools` per agent. `memory: project` for reviewers and the debugger. Bot identity in milestone 2. |

## 2. Artifact layout (each project)

```
CLAUDE.md                     under one page: commands with healthy output, conventions, traps
REVIEW.md                     review passes, severity, what to skip
.claude/rules/*.md            path-scoped detail (paths: frontmatter)
.claude/skills/<stack>/       project skills
.claude/agents/<name>.md      project agents (may use hooks, mcpServers, permissionMode)
docs/changes/<slug>/
  intent.md                   problem, outcome, users and systems, constraints, open questions
  spec.md                     milestone only: design, contracts, flagged concerns
  plan.md                     tickets, files, order, risks, proof, owner agent
  verdicts/<ticket>.md        gate reports, one block per check, with the HEAD SHA
docs/adr/NNNN-<title>.md      one decision per file
```

Linear: the milestone or ticket body holds the path to `intent.md` and `plan.md` and the commit SHA. Status moves stay in Linear.

## 3. The stages and the orchestrator

The main session runs Skill `sdlc` (replaces `orchestrator`). It reads the change folder and decides the next stage. Each stage is also a command the operator can type.

| Stage | Command | Who works | Output | Gate |
| --- | --- | --- | --- | --- |
| Intent | `/intent` | main session with the operator | `intent.md` | Operator accepts |
| Spec | `/spec` | `architect` (+ `docs-scout` per library) | `spec.md`, ADRs | Operator accepts (milestone only) |
| Plan | `/plan` | `architect` in plan mode | `plan.md`, Linear tickets | Operator accepts |
| Build | `/build` | one engineer per ticket, in a worktree, code with its tests | diff and tests | fast checks green (engineer) |
| Verify | `/verify` | in one message: `verifier`, `reviewer-bugs`, `reviewer-security` (when the diff touches auth, input, secrets, infra), `reviewer-plan`; `tester` for touched suites | `verdicts/<ticket>.md` | `hooks/gate.py`: every block PASS for HEAD. Else one fix round, then escalate. |
| Integrate | `/integrate` | main session; `integrator` on conflict; then `/verify` on the merged branch | merged change branch | gate green on the change branch |
| Ship | `/ship` | main session | PR into `dev` | Operator merges. Release `dev` to `main`: operator. |

Judgement rules in `sdlc`:

- Size: a question gets an answer. A small change (one area, no new contract) skips `spec.md`. Everything else is a milestone.
- Pick the engineer from `## Paths` in the project CLAUDE.md.
- Pick reviewers from the diff: security only when it touches a trust boundary. `verifier` only when the change has behaviour a person can see or call.
- A red check: send it back to the owner once. Red twice: `debugger`, then escalate to the operator.
- Content work keeps its own path: `content-writer`, `editor`, `graphics-architect`, `graphics-builder`.

## 4. Agents

Every agent file fills: `name`, `description`, `tools`, `disallowedTools`, `model`, `effort`, `skills`, `color`, `maxTurns`, and where it helps `memory`, `background`, `isolation`. Example:

```yaml
---
name: reviewer-bugs
description: Reviews one diff for logic errors, broken edge cases and regressions against REVIEW.md. Use in /verify. Reports only.
tools: Read, Grep, Glob, Bash
disallowedTools: Edit, Write, NotebookEdit
model: opus
effort: high
skills: [review-bugs, report-verdict]
color: red
maxTurns: 40
memory: project
---
```

| Agent | Stage | Job | Model, effort | Writes |
| --- | --- | --- | --- | --- |
| architect | spec, plan | spec, plan, ADRs, ticket list | fable, medium | `docs/changes/`, `docs/adr/` |
| docs-scout | spec, build | library brief from Firecrawl | sonnet, low | `.claude/briefs/` |
| engineer | build | one ticket, no specialist area | sonnet, medium | its ticket files |
| engineer-ui, -api, -db, -mcp, -infra | build | one ticket in the area | sonnet, medium (infra high) | its ticket files |
| verifier | verify | runs the app, checks plan Proof, screenshots | sonnet, medium | verdict block |
| tester | verify | slow suites of touched areas, flaky or real | sonnet, low | verdict block, test-side fixes |
| reviewer-bugs | verify | logic and regression pass | opus, high | verdict block |
| reviewer-security | verify | trust boundaries, secrets, infra | opus, high | verdict block |
| reviewer-plan | verify | diff against spec and plan, test quality | opus, medium | verdict block |
| integrator | integrate | conflicts, generated files | haiku, low | merge commit |
| debugger | any | root cause of a red with no clear cause | fable, high | report |
| scribe | any | README, ADR text, runbooks | sonnet, low | docs |
| content-writer, editor, graphics-architect, graphics-builder, design-auditor, design-import | content | unchanged jobs | unchanged | unchanged |

Removed: `ticket-writer` (the architect or the main session writes tickets with Skill `linear-ticket`). Removed: `MODELS.md` (model and effort are in each file).

## 5. Skills

Stage skills (user-invocable, `disable-model-invocation` false, `argument-hint` set): `sdlc`, `intent`, `spec`, `plan`, `build`, `verify`, `integrate`, `ship`.

Knowledge skills (`user-invocable: false`, preloaded through the agent `skills:` field):

| Skill | Preloaded by |
| --- | --- |
| testing (test with every change; test-first for bug fixes only) | all engineers |
| firecrawl-docs | docs-scout, architect, all engineers |
| git-workflow (branch, worktree, commit, no `--no-verify`) | engineers, integrator |
| linear-ticket | main session, architect |
| adr | architect, scribe |
| report-verdict (verdict block format, SHA, PASS or FAIL) | verifier, tester, all reviewers |
| review-bugs, review-security, review-plan | the reviewer of the same name |
| verify-app (run, Playwright, screenshot, compare) | verifier, engineer-ui |
| flaky-triage | tester |
| debug-hypotheses | debugger |
| api-contracts, db-migrations, mcp-tools, ui-a11y-tokens, infra-safety | the engineer of that area |
| my-voice, svg-figures, new-project | unchanged owners |

finops-how project skills (`.claude/skills/`, with `paths:`): `sveltekit`, `bun-turbo`, `firestore-emulator`, `terraform-gcp`, `playwright-journeys`, `recfo-mcp`. The project agent `model-author` moves to `.claude/agents/`.

Each skill fills: `name`, `description`, `when_to_use`, `argument-hint` (stage skills), `allowed-tools`, `user-invocable`, `disable-model-invocation`, `paths` (stack skills), `effort` where it matters, `metadata.owner`.

## 6. Hooks (plugin `hooks/hooks.json`)

| Event | Matcher | Does |
| --- | --- | --- |
| SessionStart | `startup\|resume\|clear\|compact\|fork` | Injects the team rules and the boot status. Today it runs on startup only. |
| UserPromptSubmit | none | Injects a short rule card on every prompt: caveman ultra, ponytail ultra, rtk bare names, Composio first, Firecrawl for docs, and the current stage of the active change. |
| SubagentStart | none | Injects the subagent card: modes, rtk, Composio, report format. |
| PreToolUse | `Bash` | rtk path guard (absolute tool path: block). Block `--no-verify`, `LEFTHOOK=0`, commit on `main` or `dev`, push to `main`. |
| PreToolUse | `Bash` | Gate: `git push` and `gh pr create` need a PASS verdict for HEAD in `docs/changes/*/verdicts/`. The block names the missing check. |
| PreToolUse | `mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL` | Ask before a GitHub merge or a production deploy tool. |
| PreToolUse | `WebFetch\|WebSearch` | Block with the reason: use Firecrawl through Composio. |
| PreToolUse | `Edit\|Write` | In a fix ticket (`plan.md` marks it), block edits to test files that exist on the base branch. |
| Stop | none | Main session: code changed since the last verdict, no `/verify` run: block once with "run /verify". |

Each hook is a small Python script with a test, like `hooks/status.py`.

## 7. Removed

- `gemini-extension.json`, `cloud-setup.sh`, `.agents/environment.json`, the Gemini part of `install.sh`, `MODELS.md`.
- finops-how: `.agents/models.json`, `bun run agents:sync`, Gemini text in plans stays as history.
- `AGENTS.md` in both repos becomes `CLAUDE.md`.

## 8. Concerns

- UserPromptSubmit text costs tokens on every prompt. Keep the card under 15 lines.
- The Stop hook can loop. It blocks only once per HEAD.
- Plugin agents cannot carry hooks. A rule for one agent goes in the plugin hooks with a matcher, or in a project agent.
- Removing `MODELS.md` removes the per-agent fallback. On a model error the main session retries with `model` set to the next tier.
