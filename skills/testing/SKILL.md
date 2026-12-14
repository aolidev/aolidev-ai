---
name: testing
description: "Test rules: a test with every change in behaviour, a failing test first for a bug fix, the right test level, never skip or weaken."
when_to_use: "Writing or changing code or tests."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: test_guard.py, fix_guard.py
  version: 1.0.0
---
# Testing

1. Every change in behaviour has a test in the same commit.
2. A bug fix starts with a test that reproduces the bug. Run it. See it fail for the reported reason. Then fix.
3. A test that passes before the change proves nothing. Check that it fails without the change.
4. In a ticket of kind `fix`, never edit a test that exists on the base branch. Add a new test file or a new case.
5. Never skip, quarantine, delete or weaken a test to get green. A wrong test is a finding: report it.

Pick the level:

| Change | Test |
| --- | --- |
| Logic, pure function | Unit test |
| API route or procedure | Contract test: input, output, error shape |
| Data, rules, migration | Test on an emulator or a throwaway database |
| Screen or flow | Playwright journey |

A change with no test needs the commit line `no-test: <reason>`. The reviewer reads the reason.

Checklist:
- [ ] The test names the behaviour, not the function.
- [ ] It fails without the change.
- [ ] It uses no network and no real secret.
- [ ] It passes alone and in the suite.
