---
name: develop
description: "Takes a code change from request to pull request: plan, build with parallel subagents, test, review, ship. Use for any request to add, change, fix or refactor code, tests, infrastructure or repository docs, also when the user does not name this skill. Not for questions."
---
# Develop

Run every step in order without waiting for the user. Stop only at the two marked points, or when blocked.

A change of a few lines with one obvious solution skips steps 1 and 2: make it with its test, then go to step 3.

1. **Plan.** Enter plan mode. Read the code and `docs/decisions.md`. Write what changes, how to prove it works, and the units of work. **Stop: the user approves the plan.** Commit the plan file from `docs/plans/` on the change branch.
2. **Build.** Units that share no files run at the same time, one subagent each in its own worktree. Units that share files run one after the other. Give each subagent its unit, the plan, the files to read and the test that proves it. It commits its work and never pushes. Merge the units into the change branch.
3. **Test.** Run the full project check, then run the app and look at the changed behaviour (skill `run`). Fix the cause of a red test.
4. **Review.** Run `/code-review`. Add `/security-review` when the change touches auth, input, secrets, personal data or infrastructure. Fix the real findings and repeat step 3.
5. **Ship.** Add new decisions to `docs/decisions.md`. **Stop: ask once to push and open the pull request.** Then fix red checks and review comments. The user merges.

## Models

Set `model` on every subagent you start, and `effort` where the table names one.

| Work | Model |
| --- | --- |
| Search, renames, mechanical edits | `sonnet`, effort `low` |
| Normal code and tests | `sonnet` |
| Auth, data migration, concurrency, unclear design | `opus` |
| A cause not found after two tries | `fable` |

A unit that fails twice goes to the next row down.
