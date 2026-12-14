---
name: flaky-triage
description: "How to decide if a red slow test is flaky or a real defect, with the log line that proves it."
when_to_use: "A slow test is red."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Flaky triage

A red test is real until you prove it flaky.

1. Copy the failing test name and the first error line.
2. Rerun that one test alone. Same command, same environment.
3. Red again: real. Report the first error line and the file that owns it.
4. Green: rerun it three more times. Then run the whole suite once.
5. Green alone and red in the suite: it depends on order or shared state. Find the shared state.
6. Flaky means green and red with no code change. Show both logs.

Common causes: a timeout, a fixed sleep, a shared port or database, test order, the clock, a network call, a race with the UI.

Rules:
- Name the log line that proves the verdict. "Flaky" with no log line is not a verdict.
- A test-side defect (bad wait, shared state in the test): fix the test. Commit `test(scope): ...`.
- A product defect: report it. Never fix it.
- Never skip, retry-wrap, quarantine or weaken a test to hide it.
- Report with Skill `report-verdict`.

Checklist:
- [ ] Reran alone.
- [ ] Verdict has a log line.
- [ ] No test was weakened.
