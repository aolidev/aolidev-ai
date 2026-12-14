---
name: db-migrations
description: "Rules for schema, migrations and queries: emulator only, rollback per migration, data-loss check."
when_to_use: "Changing schema, migrations or queries."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# DB migrations

1. Work on an emulator or a throwaway database. Never a shared or live one.
2. One migration, one change. Name it with the date and the purpose.
3. Every migration has a rollback. Test both directions on seeded data.
4. Data-loss check: list each column, table or index the migration drops or retypes. Say how the data is kept or why it is not needed. No answer: stop.
5. Make a change in steps when the app runs during deploy: add, backfill, switch the code, then drop. Each step ships alone.
6. A new required column has a default or a backfill.
7. A new query on a large table has an index. Show the plan or the index in the test.
8. Security rules and indexes change in the same ticket as the data shape.
9. Never edit a migration that has run in a shared environment. Write a new one.
10. Do not run a migration against a shared database. Give the operator the command.

Checklist:
- [ ] Emulator only.
- [ ] Rollback written and tested.
- [ ] Data-loss check in the report.
- [ ] Indexes and rules updated.
- [ ] Old migrations untouched.
