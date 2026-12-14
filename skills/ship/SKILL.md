---
name: ship
description: "Push and open the pull request into dev after a PASS verdict and an operator yes; tickets to In Review; clean up after merge."
when_to_use: "The change branch has a PASS verdict for HEAD and the operator wants a pull request."
argument-hint: "[slug]"
allowed-tools: "Read, Bash(git *), Bash(gh *), mcp__Composio__COMPOSIO_SEARCH_TOOLS, mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL"
effort: low
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: push_gate.py
  version: 1.0.0
---
# Ship

1. Check the gate: `docs/changes/<slug>/verdicts/` has `SHA:` equal to `git rev-parse HEAD` and `GATE: PASS`. Else run `/verify`. `push_gate.py` blocks the push without it.
2. Ask the operator. One yes covers: push, one pull request into `dev`, every ticket to In Review.
3. Push the branch. Open the pull request into `dev`. Body: the problem and outcome from `intent.md`, links to `plan.md`, the Proof results, and what is not proven. Text follows Skill `my-voice`.
4. Through Composio, in one batch (Skill `linear-ticket`): each ticket to In Review, with the pull request link and the commit SHA.
5. The operator merges into `dev`. The operator releases `dev` to `main`. Never merge yourself. Never push to `main`.
6. After the merge: `git worktree remove .worktrees/<ticket>` for each lane, and delete the merged branches (confirm first). Tickets to Done with the SHA.
7. Deploy red after the merge: `debugger`, and revert first if production broke.
8. Move each trap seen twice in this change into `## Traps` in the project `CLAUDE.md`.

Checklist:
- [ ] Verdict SHA equals HEAD.
- [ ] Operator said yes.
- [ ] Pull request targets `dev`.
- [ ] Linear has the link and the SHA.
