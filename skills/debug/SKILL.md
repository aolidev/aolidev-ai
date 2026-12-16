---
name: debug
description: "Find a root cause by ranked hypotheses and cheap checks, and decide if a red test is flaky or real with the log line that proves it. When to use: A failure with no clear cause, a check red twice, or a red slow test. Loaded by debugger and tester."
when_to_use: "A failure with no clear cause, a check red twice, or a red slow test. Loaded by debugger and tester."
user-invocable: false
disable-slash-command: true
---
# Debug

## Root cause

Do not edit code to find a cause. Read, run and compare.

1. State the failure: what happens, what was expected, the exact error text.
2. Find the last known good state (`git log`, `git bisect`).
3. List three hypotheses, ranked. Name the cheapest check that proves or kills each.
4. Run the checks cheapest first. Stop at the first proof.
5. Write the cause with `path:line`, the proof, and the fix in one sentence. No hypothesis survives: say so, with what you learned.

## Flaky or real

A red test is real until proven flaky.

1. Rerun the one test alone, same command and environment. Red again: real.
2. Green: rerun three more times, then the whole suite once. Green alone and red in the suite: shared state or order.
3. Flaky means green and red with no code change. Show both log lines.
4. A test-side defect (wait, fixture, shared state): fix the test. A product defect: report it, never fix it.
5. Never retry-wrap, skip or weaken a test to hide it.
