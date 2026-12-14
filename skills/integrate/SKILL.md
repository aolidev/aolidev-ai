---
name: integrate
description: "Merge each green lane into the change branch, resolve conflicts with integrator, merge the base last, then verify the branch."
when_to_use: "Two or more lanes have a PASS verdict and must join one change branch."
argument-hint: "[slug]"
allowed-tools: "Read, Agent, Bash(git *)"
effort: medium
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: push_gate.py
  version: 1.0.0
---
# Integrate

1. List the lanes with `git worktree list`. Merge only lanes with `GATE: PASS` for their HEAD.
2. In the change branch, merge each lane in wave order: `git merge --no-ff <ticket-branch>`. After each merge run the project check from `.claude/project.json`.
3. A conflict in a generated file or a real conflict: dispatch `integrator` with the branches and the files. It regenerates, never hand-merges.
4. Merge the base last: `git fetch origin` then `git merge origin/<base>`. You then test what ships.
5. Run `/verify` on the change branch: new HEAD, new verdict. `tester` runs on the slow suites of touched areas.
6. The union of fix commits after a red: one round. One engineer per owner, in one message, in the kept lane worktrees. Review only the fix commits.
7. Do not remove lane worktrees yet. `/ship` removes them after the merge.

Checklist:
- [ ] Only PASS lanes merged.
- [ ] Project check green after each merge.
- [ ] Base merged last.
- [ ] `/verify` PASS on the change branch HEAD.
