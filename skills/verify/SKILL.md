---
name: verify
description: "Run the checks the diff needs, all in one message, and write verdicts/<ticket>.md with SHA and GATE for the push gate."
when_to_use: "A ticket or branch is built and has no PASS verdict for its HEAD."
argument-hint: "[slug] [ticket or branch]"
allowed-tools: "Read, Agent, Bash, Write"
effort: medium
user-invocable: true
disable-model-invocation: false
metadata:
  owner: Oliver Assad
  enforced-by: push_gate.py
  version: 1.0.0
---
# Verify

1. Get the HEAD of the lane: `git -C <worktree> rev-parse HEAD`. Get the diff against the base.
2. Pick the checks from the diff:
   - Project check: always. The `check` command in `.claude/project.json`.
   - `reviewer-bugs` and `reviewer-plan`: always.
   - `reviewer-security`: when the diff touches a trust boundary.
   - `verifier`: when the change has behaviour a person can see or call.
   - `tester`: milestone or integration branch, touched suites only.
3. Dispatch all of them in one message. Each gets the worktree, the base, the plan section and the HEAD.
4. Write `docs/changes/<slug>/verdicts/<ticket>.md`. One block per check (Skill `report-verdict`). The first lines name the SHA and the gate:

```
SHA: <full HEAD sha>
GATE: PASS | FAIL

CHECK: reviewer-bugs
SHA: <sha>
GATE: PASS
FINDINGS: none
RAN:
- <command> -> <result>
```

`GATE: PASS` at the top only when every block is PASS for this SHA. Else `GATE: FAIL`.

5. FAIL: one fix round. Send each Important finding to the ticket owner in one message, in the same worktree. Then verify again: new HEAD, new file. Red again: `debugger`, then the operator.
6. A new code commit makes the old verdict stale. A commit that only adds verdict files keeps it: the push gate compares the code tree with the verified SHA.
7. Never write PASS for a check you did not run. Never edit a verdict by hand to pass.

Checklist:
- [ ] `SHA:` equals `git rev-parse HEAD`.
- [ ] Every chosen check ran and has a block.
- [ ] `GATE:` is exactly PASS or FAIL.
- [ ] Verdict path is `docs/changes/<slug>/verdicts/<ticket>.md`.
