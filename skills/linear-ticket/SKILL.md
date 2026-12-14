---
name: linear-ticket
description: "How to create or update a Linear ticket or milestone through Composio: project, body, owner, commit SHA."
when_to_use: "Creating or updating a Linear ticket or milestone."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: outward_ask.py
  version: 1.0.0
---
# Linear ticket

All Linear calls go through Composio: `COMPOSIO_SEARCH_TOOLS`, then `COMPOSIO_MULTI_EXECUTE_TOOL`. Many writes: one batch.

Rules:
1. The Linear project has the name of the repository. No project: create it first, with the description `GitHub: <owner>/<repo>`.
2. Team and project come from `## Tracker` in the project `CLAUDE.md`.
3. A milestone is a Linear milestone. Each ticket belongs to it.
4. The user asks for the write, or approves the plan first. A Linear write is outward.

Ticket body:
```
Intent: docs/changes/<slug>/intent.md
Plan: docs/changes/<slug>/plan.md, section <ticket>
Owner agent: <agent>
Kind: feature | fix | chore

Definition of Done
- [ ] <line, testable>
```

After the batch, write the real ids into `plan.md`.
Status: Backlog on create, In Progress at build, In Review at the pull request, Done after merge.
After merge, add the commit SHA to the ticket.

Checklist:
- [ ] Right project and team.
- [ ] Links to `intent.md` and `plan.md`.
- [ ] Each Definition of Done line can be tested.
- [ ] Owner agent named.
