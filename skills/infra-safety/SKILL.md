---
name: infra-safety
description: "Rules for Terraform, workflows and deploy: fmt, validate, plan only, never apply to shared, rollback path."
when_to_use: "Changing Terraform, CI workflows or deploy config."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: outward_ask.py
  version: 1.0.0
---
# Infra safety

1. Run `fmt`, `validate` and `plan`. The plan output is the test. Put it in the report.
2. Never `apply`, `destroy` or `import` against a shared or live environment. Give the operator the command and the plan.
3. Read the plan. List each resource that is replaced or destroyed, and say why that is safe.
4. A replace on a database, bucket, queue or DNS record needs the operator.
5. State is remote and locked. Never edit state by hand.
6. Pin provider and module versions. Take new versions from the official docs (Skill `firecrawl-docs`).
7. Least privilege: no wildcard role, no public bucket, no open port without a reason in the plan.
8. A secret lives in the secret manager. Never in code, variables files or workflow logs.
9. A workflow change: pin actions by version, limit `permissions`, never echo a secret.
10. Write the rollback path in `plan.md`: the exact steps and how long they take.
11. A production deploy asks the operator first.

Checklist:
- [ ] `fmt`, `validate`, `plan` output attached.
- [ ] Destroyed and replaced resources listed.
- [ ] Rollback path written.
- [ ] No secret in the diff.
- [ ] Nothing applied.
