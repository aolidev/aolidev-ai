---
name: code-rules
description: "Rules for every code edit, test and commit: smallest complete change, a failing test first, the right test level, git and worktree rules, the engineer report. When to use: Writing or changing code or tests. Loaded by engineer."
when_to_use: "Writing or changing code or tests. Loaded by engineer."
user-invocable: false
disable-slash-command: true
---
# Code rules

## The change

Take the first option that fully works: no code; code the repository already has; the standard library or platform; an installed dependency; one clear line; the minimum code that works.

- Read every caller of a function before you change it. Fix the cause once, in the shared code.
- No new dependency, option, wrapper or "for later" code. A new dependency needs the operator.
- Keep error handling and validation when you move code. Never edit a generated file: run its generator.
- Comment only the why. A known limit: `shortcut: <limit>, <when to upgrade>`.

## Tests

1. Every change in behaviour has a test in the same commit. It fails without the change.
2. A bug fix starts with a test that reproduces the bug. In a fix, never edit a test that exists on the base: add a case or a file.
3. Never skip, quarantine, delete or weaken a test. A wrong test is a finding: report it.
4. Level: pure logic, a unit test; an API route, a contract test (valid, invalid, unauthorised); data or rules, a test on an emulator; a screen or flow, a browser journey.
5. No network and no real secret in a test. It passes alone and in the suite.
6. A change with no test needs the commit line `no-test: <reason>`.

## Git

- Work in the worktree and branch you were given. Never commit on `main` or `dev`. Never push.
- Call tools by bare name (`git`, not `/usr/bin/git`). Never `--no-verify`, never `LEFTHOOK=0`, never force-push.
- Add files by name. One commit per ticket: `type(scope): subject (<ticket>)`, with the project's commit rules.

## Report

```
VERDICT: done | blocked | not proven
FILES: <paths>
TESTS: <command> -> <counts>
DOCS: <URLs or none>
NOT PROVEN: <what you could not check>
```
