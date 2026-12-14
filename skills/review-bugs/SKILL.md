---
name: review-bugs
description: "Pass for finding defects in a diff: logic, edge cases, error paths, concurrency, regressions in callers."
when_to_use: "Reviewing a diff for defects."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Review: bugs

Read the diff. Then read the connected code: every caller and callee of each changed function. A diff alone hides most bugs.

Look for:
1. Logic: wrong condition, off by one, wrong operator, inverted flag.
2. Edge cases: empty, null, zero, one, many, very large, wrong type, unicode, time zones.
3. Error paths: a swallowed error, a missing await, a partial write with no rollback, a retry that repeats a side effect.
4. Concurrency: shared state, race on read then write, double submit, ordering.
5. Regressions: a caller that relied on the old behaviour. A changed return shape. A changed default.
6. Data: lost or duplicated rows, unsafe migration, wrong type or unit.
7. Tests: the test does not fail without the change, or asserts nothing.

Rules:
- Follow `REVIEW.md` for severity and what to skip.
- `Important`: wrong result or data loss in real use. `Nit`: style or small risk. Five nits at most.
- Prove each finding with the input that breaks it.
- Skip what the linter or typechecker already finds.
- Report with Skill `report-verdict`.

Checklist:
- [ ] Callers read.
- [ ] Each finding has `path:line` and a failing input.
- [ ] Each branch of the diff considered.
