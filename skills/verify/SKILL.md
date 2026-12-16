---
name: verify
description: "Review and test passes for a branch and the verdict format the push gate reads: bugs, plan fit, security on trust boundaries, app Proof lines and slow suites. When to use: A change branch is built and has no PASS verdict for its HEAD. Loaded by reviewer and tester."
when_to_use: "A change branch is built and has no PASS verdict for its HEAD. Loaded by reviewer and tester."
user-invocable: false
disable-slash-command: true
---
# Verify

## Verdict file

`docs/changes/<slug>/verdicts/<ticket>.md`. The top two lines are for the push gate:

```
SHA: <full HEAD sha>
GATE: PASS | FAIL

CHECK: reviewer | tester | project-check
SHA: <full HEAD sha>
GATE: PASS | FAIL
FINDINGS:
- <path>:<line> Important|Nit <problem>. <fix>.
RAN:
- <command> -> <result>
NOT PROVEN: <what you could not run>
```

- `SHA` from `git rev-parse HEAD` in the tree you checked.
- `GATE: FAIL` when any finding is Important or any command is red. `PASS` only for checks you ran. Five nits at most. No findings: `FINDINGS: none`.
- A commit that adds only verdict files keeps the verdict. Any other commit makes it stale.
- Never write PASS for a check you did not run. Never edit a verdict to pass.

## Bugs pass (always)

Read the diff, then every caller and callee of each changed function. Look for: wrong conditions and off-by-one; empty, null, zero, large, unicode and time-zone inputs; swallowed errors, missing awaits, partial writes; races and double submits; callers that relied on the old behaviour; lost or duplicated data. Prove each Important finding with the input that breaks it. Skip what the linter or typechecker finds.

## Plan pass (always)

- The diff does what the ticket says and nothing else. Every Definition of Done line and every Proof line has evidence.
- Each changed behaviour has a test that fails without the change. A fix has the reproducing test, and does not edit an existing test to get green. No test is skipped or weakened.
- Each new library call has a source: a brief or a URL in a comment.
- Every line is needed: no wrapper, option or dependency nobody asked for.
- The work drifted from `plan.md`: the plan changes in the same branch.

## Security pass (trust boundary only)

When the diff touches auth, input, secrets, personal data or infrastructure. Trace data from the outside in: auth and ownership on each route and tool; schema validation at the boundary; no injection into SQL, shell, path, header or prompt; no secret or personal data in code, logs, errors or bundles; no stack trace or other user's data in a response; no public bucket, open port, wide role or unpinned action; a new package is needed and pinned. Give the attack in one line: who, what input, what result.

## App and suites (tester)

1. Start the app with the project command. Run the health check. Not healthy: FAIL with the log line.
2. Run each `## Proof` line of the plan, then the two nearest flows. UI: a screenshot at the width of the print, compared with it; the empty, error and loading states.
3. Run the slow suites of the touched areas, one at a time. Note each count.
4. Stop only what you started. Use the emulator or a throwaway database.
