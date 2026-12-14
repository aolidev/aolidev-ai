---
name: git-workflow
description: "Git rules for tickets: branch names, worktrees, commit form, merges, generated files."
when_to_use: "Branch, worktree, commit or merge."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: git_guard.py
  version: 1.0.0
---
# Git workflow

- One branch per ticket. Name it from the ticket id: `<ticket-id>-<short-slug>`. Content: `content/<slug>`.
- Never commit on `main` or `dev`. Never push to `main`.
- One worktree per ticket under `.worktrees/`:
  `git worktree add .worktrees/<ticket> -b <branch> <base>`
  Never use `isolation: worktree`. It breaks `rtk git`.
- Call `git` by its bare name. Never `/usr/bin/git`.
- Commit message: `type(scope): subject (<ticket>)`. Types: feat, fix, chore, docs, test, refactor.
- Never `--no-verify`. Never `LEFTHOOK=0`. Never force-push.
- Add files by name. Never `git add -A` in a shared tree.
- Merge the base branch last, so you test what ships.
- A generated file in conflict: take either side, run the generator, commit the result. Never merge it by hand.
- Remove a worktree only after its branch is merged: `git worktree remove .worktrees/<ticket>`.

Checklist:
- [ ] Branch name has the ticket id.
- [ ] `git status` shows only ticket files.
- [ ] The commit message has the ticket id.
- [ ] No hook was skipped.
