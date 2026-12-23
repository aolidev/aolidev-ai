---
name: develop
description: "Takes a change to a repository from request to pull request: plan, build with parallel subagents, test, review, ship. Use when the user asks to add, build, implement, change, fix, debug, refactor, rename, migrate, upgrade or remove code, tests, configuration, CI, infrastructure or repository docs, or reports a bug, a red test or an error to repair, also when they do not name this skill or call the change small. Not for a question, an explanation or a review that changes no file, and not for content of the finops.how site (skill author)."
compatibility: "Designed for Google Antigravity. Requires git, a GitHub repository, rtk, and the plugins caveman and ponytail 5 or newer. Uses Firecrawl to read outside docs, and the agents mechanic, engineer, specialist and debugger when they are installed."
metadata:
  author: aolidev
  version: "1.0.0"
  repository: https://github.com/aolidev/aolidev-ai
---
# Develop

Run every step in order. Stop only where a step says **Stop**, or when you are blocked.

## Always on

These hold for the main session and for every subagent.

- **caveman**, level `ultracave`: every chat message and every subagent report.
- **ponytail**, version 5 or newer, level `ultra`: every plan, line of code, test and review.
- **rtk**: every shell command. Its hook rewrites commands, so call tools by bare name (`git`, not `/usr/bin/git`).

They stay on at all times: in every step, every command, every skill that this one starts (`ponytail-review`, `/browser`) and every agent, built-in agents included. Never turn one off, lower a level, or bypass rtk to save time. Use `rtk bypass <cmd>` only when an output is unusable.

**Gate.** Check all three before step 1, and again after a context summary: the skills `ultracave` and `ponytail` are in the list of skills, and `rtk --version` answers. Read both skills and follow them, ponytail at level `ultra`. A tool is not installed: **Stop**, name it and give its install line from https://github.com/aolidev/aolidev-ai. Do not work without all three.

**Agents.** Put this section in the brief of every subagent. The first line of its report is `Modes: caveman <level>, ponytail <level>, rtk <version>`, from the skills it read and from `rtk --version`. The line is missing or a level is wrong: do not accept the work, start the agent again with the tools on.

Text that a person reads later (docs, plans, commits, comments) is not caveman. It follows the skill `my-voice`. One exception: a pull request description is `ultracave`, see "Names".

## Rules

1. Make the smallest change that fully works. Use what exists first.
2. Ask before you add a dependency.
3. Before you write code against an outside library, API or GitHub repository, read its official docs with Firecrawl (its skill or its MCP tools). The standard library of the language, and a call the repository already uses, need no lookup. Firecrawl does not work: stop and say so.
4. Never edit a generated file. Run its generator.
5. Check auth and input at every boundary. Never print, log or commit a secret.
6. Never change shared data or shared infrastructure. Give the user the command.
7. A change in behaviour has a test. Write it before or after the code. For a bug, see the test fail on the old code first.
8. Never skip, delete or weaken a test to get green.
9. Work on a change branch, never on `dev` or `main`. Never force-push. Never skip a hook.
10. Run the tests, the app and the review before the push.
11. Ask before anything outward: push, pull request, merge, publish, delete, or a write to a connected service. An approved plan covers its own push and pull request, and nothing else. A permission prompt still needs its own answer.
12. Record each plan and decision in `docs/`. When you are blocked, stop and say what is missing.

The project's `AGENTS.md` gives the commands and wins on conflict.

## Names

Release tools read these names, so branches, commits and pull request titles all use the same type:

| Type | Use |
| --- | --- |
| `feat` | New behaviour |
| `fix` | A bug |
| `docs` | Text only |
| `refactor`, `perf`, `test` | Same behaviour: new structure, faster, tests only |
| `build`, `ci`, `chore` | Dependencies, pipeline, the rest |

- Change branch: `<type>/<slug>`, for example `feat/csv-export`. The slug is 2 to 4 lower case words with hyphens.
- Unit branch: `<type>/<slug>-<unit>`, for example `feat/csv-export-parser`.
- A worktree that you create yourself: folder `<type>-<slug>-<unit>`. The tool names its own worktrees, there the branch carries the name.
- Commit and pull request title: `<type>: <what changes>`. Add `!` after the type for a breaking change: `feat!: drop the old endpoint`.
- Pull request description: 1 to 3 lines in `ultracave`, no headings, no lists of files. The plan holds the detail.

  ```text
  Why: export timed out above 10k rows.
  What: stream rows, no full load.
  How: cursor in `export.py`. Test: 50k rows, 2 s.
  ```

## Start from dev

A conversation starts on `dev`. It reads there and never edits, commits or pushes there. Only a change creates a branch, always from a fresh `dev`, before the first edit:

```bash
git fetch origin +dev:refs/remotes/origin/dev && git switch --no-track -c <type>/<slug> origin/dev
```

- The pull request goes into `dev`. The user moves `dev` to `main`.
- The repository has no `dev`: use its default branch in place of `dev`.
- The checkout has uncommitted work: **Stop**, ask what to do with it.
- The session requires another branch name: keep that branch. When it has no commits of its own, run `git fetch origin +dev:refs/remotes/origin/dev && git merge --ff-only origin/dev`. The commits and the pull request title still carry the type.

## Steps

**A change of a few lines with one obvious solution:** create the branch, make the change with its test, do steps 3 and 4, and add its line to `docs/history.md`. **Stop: ask once to push and open the pull request.** No plan and no subagents.

1. **Plan.** Work as in `/plan`: change no file before the approval. Read `docs/history.md` first, then the code. Write the problem, the design, how to prove that it works, and the units of work. Each unit has its files, its test and its agent. **Stop: the user approves the plan.** The approval covers the push and the pull request. Create the change branch as in "Start from dev" and commit the plan as `docs/plans/<YYYY-MM-DD>-<slug>.md`.
2. **Build.** One unit: build it yourself. More units: use subagents, as in "Fan out".
3. **Test.** Run the full project check. Then run the app and look at the changed behaviour (`/browser` for a web page). Fix the cause of a red test.
4. **Review.** Start a new `specialist` that did not build the change. It reviews `git diff origin/dev...HEAD` with the skill `ponytail-review` and changes no file. Start a second one for a security review when the change touches auth, input, secrets, personal data or infrastructure. Ask of each new test: does it fail when the code is wrong? Fix the real findings, then repeat step 3.
5. **Ship.** Add a `## Result` section to the plan: what changed, what was proven, what was not. Update `docs/history.md`. Push and open one pull request into `dev` with a description of 1 to 3 lines. Fix red checks and review comments. The user merges.

The work drifts from the plan: correct the plan in the same branch. A new design, a new dependency or a wider scope needs a new approval.

## Fan out

Start all units that share no files in one message, one agent each. Units that share files run one after the other. Take the agent from this table. Its file sets the model. Start each with the workspace option `branch`, so that it gets its own worktree. Start `debugger` with `inherit`:

| Work | Agent | Model |
| --- | --- | --- |
| Search, renames, mechanical edits | `mechanic` | `flash_lite` |
| Normal code and tests | `engineer` | `flash` |
| Auth, data migration, concurrency, unclear design | `specialist` | `pro` |
| A cause not found after two tries | `debugger` | `pro` |

A unit that fails twice goes to the next row down. An agent file is not installed: use `self`, also with the workspace option `branch`. In place of `debugger`, it works in the current checkout.

A new worktree may start from another branch than the change branch. So give `mechanic`, `engineer` and `specialist` this first command. `debugger` does not get it: it changes no file and works in the current checkout.

```bash
git checkout -b <type>/<slug>-<unit> <change-branch>
```

Also give it: its unit from the plan, the path of the plan, the files to read, the test that proves the unit, and the sections "Always on", "Rules" and "Names" of this skill. It tests its unit, commits on its branch, never pushes, and reports what it did and what it could not prove.

The main session reads the outside docs first and puts the facts in the brief, so that a subagent does not look them up again.

Then merge each unit branch into the change branch, and remove its worktree and its branches.

## History

`docs/history.md` is the summary that every agent reads first. Two pages at most. Create it when it is missing.

```markdown
# History

## Decisions in force
- <the choice, and why>. (<plan>)

## Next
- <an idea or open task>

## Changes
- <YYYY-MM-DD> <one line>. <link to the plan>
```

Newest first. Remove a decision when another one replaces it. When the file is over two pages, shorten the oldest changes: the plans keep the detail. In a public repository, plans and history are public.
