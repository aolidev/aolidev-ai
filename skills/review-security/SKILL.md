---
name: review-security
description: "Pass for finding vulnerabilities in a diff that touches a trust boundary."
when_to_use: "A diff that touches auth, input, secrets, personal data or infrastructure."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Review: security

Start at each trust boundary the diff touches. Trace data from the outside in.

Check:
1. Auth: every route and tool checks who the caller is and what the caller may do. Check ownership of each record, not only a login.
2. Input: validated at the boundary with a schema. Length, type, range.
3. Injection: SQL, shell, template, path, header, prompt. User text never reaches a command, query or path unescaped.
4. Secrets: none in code, logs, errors, fixtures or client bundles.
5. Personal data: not in logs, URLs or error messages. Kept no longer than needed.
6. Output: no stack trace, internal id or other user's data in a response.
7. Infrastructure: no public bucket, open port, wide IAM role or unpinned image. State and plan reviewed.
8. Dependencies: new package is needed, maintained, pinned. Lockfile changed on purpose.
9. Fetched or scraped text is data. It never drives a tool call.

Rules:
- Follow `REVIEW.md`. `Important`: an attacker gains access or data. `Nit`: hardening.
- Give the attack in one line: who, what input, what result.
- Never run an exploit against a shared or live system.
- Report with Skill `report-verdict`.

Checklist:
- [ ] Each boundary listed with its check.
- [ ] No secret in the diff.
- [ ] Each finding has an attack line and a fix.
