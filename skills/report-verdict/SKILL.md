---
name: report-verdict
description: "Exact block format for a verify report. The push gate reads it."
when_to_use: "Writing a verify report."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: push_gate.py
  version: 1.0.0
---
# Report verdict

Every check reports one block. The block starts at the first column.

```
CHECK: <name: verifier | tester | reviewer-bugs | reviewer-security | reviewer-plan | project-check>
SHA: <full HEAD sha of the code you checked>
GATE: PASS | FAIL
FINDINGS:
- <path>:<line> <Important|Nit> <text>
RAN:
- <command> -> <result>
```

Rules:
- Get the SHA with `git rev-parse HEAD` in the worktree you checked. Never write an old SHA.
- `GATE: FAIL` when any finding is Important, or when a command is red.
- `GATE: PASS` only when you ran the checks. List each one under `RAN`.
- A finding has a path, a line, a severity and one sentence with the fix.
- Nits: five at most.
- No findings: write `FINDINGS: none`.
- You report only. Never fix, unless your agent file says so.
- Not proven is a finding. Name what you could not run.

Checklist:
- [ ] `SHA` equals `git rev-parse HEAD`.
- [ ] `GATE` is exactly `PASS` or `FAIL`.
- [ ] Every finding has `path:line`.
- [ ] `RAN` lists real commands with results.
