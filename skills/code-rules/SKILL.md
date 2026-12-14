---
name: code-rules
description: "Rules for every code edit: reuse first, smallest complete change, one commit per ticket, fixed report format."
when_to_use: "Before any code edit."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: format_on_save.py, git_guard.py
  version: 1.0.0
---
# Code rules

Take the first option that fully works:

1. Does the code need to exist? If not, skip it.
2. Does the repository already have it? Reuse it the way nearby code does.
3. Does the standard library or the platform do it? Use that.
4. Does an installed dependency do it? Use that.
5. Can it be one clear line? Write one line.
6. Else write the minimum code that works.

Rules:
- Read every caller of a function before you change it. Fix the cause in the shared code, once.
- Add no dependency, option, wrapper or "for later" code. A new dependency needs the operator.
- Keep error handling and validation when you move code.
- Touch only the files of your ticket. Never edit a generated file.
- One commit per ticket: `type(scope): subject (<ticket>)`.
- Comment only the why. A known limit gets `shortcut: <limit>, <when to upgrade>`.

Report (verdict first):
```
VERDICT: done | blocked | not proven
FILES: <paths>
TESTS: <command> -> <counts>
NOT PROVEN: <what you could not check>
```

Checklist before you report:
- [ ] Project check is green.
- [ ] No stub, TODO, debug output or secret.
- [ ] Only ticket files changed.
