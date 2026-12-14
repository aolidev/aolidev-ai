---
name: review-plan
description: "Pass for checking a diff against intent, spec and plan, plus test quality and doc briefs."
when_to_use: "Checking a diff against its change artifacts."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Review: plan

Read `intent.md`, `spec.md` (milestone), and the ticket section of `plan.md`. Then read the diff.

Check:
1. The diff does what the ticket says and nothing else. Extra files, features or options are findings.
2. Every Definition of Done line has a change or a test that proves it.
3. Every `Proof` line in `plan.md` has a test or a command that matches it.
4. Tests: each changed behaviour has a test. The test fails without the change. A bug fix has the reproducing test. No skipped or weakened test.
5. Briefs: each outside library used has a brief with a URL and a version in `docs/changes/<slug>/briefs/`, or the plan says `docs: none (<reason>)`.
6. Ponytail: every line is needed. No new dependency, wrapper or option nobody asked for.
7. Drift: the work differs from `plan.md`. The plan must change in the same commit. Missing update is a finding.
8. Files: only the files the ticket owns changed.

Rules:
- The writer of the code never reviews it.
- Follow `REVIEW.md`. Five nits at most.
- Report with Skill `report-verdict`.

Checklist:
- [ ] Each Done line mapped to evidence.
- [ ] Each Proof line mapped to a test.
- [ ] Briefs present.
- [ ] Plan matches the diff.
