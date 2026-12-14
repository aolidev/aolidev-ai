---
name: debug-hypotheses
description: "Method for finding the root cause of a failure with no clear cause: ranked hypotheses, cheapest check first."
when_to_use: "A failure with no clear cause."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Debug hypotheses

Do not edit code to find a cause. Read, run and compare.

1. State the failure: what happens, what you expected, the exact error text.
2. Find the last known good state: a commit, a version, a date. Use `git log` and `git bisect` if it helps.
3. List three hypotheses. Rank them by how likely they are.
4. For each, name the cheapest check that proves or kills it: one command, one log, one read.
5. Run the checks in order of cost, not in order of rank, when a cheap check kills a hypothesis.
6. Stop at the first proof. Do not collect more.
7. Write the root cause in one sentence, the proof, and the fix in one sentence.
8. No hypothesis survives: say so. Add what you learned. Ask the operator.

Rules:
- You read and run only. Never fix.
- A library fact: Skill `firecrawl-docs`.
- Name the file and line of the cause.
- Do not blame the test, the network or "flaky" with no proof.

Report:
```
VERDICT: found | not found
CAUSE: <path:line> <one sentence>
PROOF: <command> -> <output>
FIX: <one sentence>
RULED OUT: <hypothesis, check>
```

Checklist:
- [ ] Three hypotheses.
- [ ] Each has a check.
- [ ] The cause has a proof.
