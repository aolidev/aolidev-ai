---
name: api-contracts
description: "Rules for API routes and procedures: a schema at every boundary, a contract test per procedure, error shapes."
when_to_use: "Building or changing API routes and procedures."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# API contracts

The project skill holds the stack detail (framework, router, validator). This skill holds the rules.

1. Every route and procedure has an input schema and an output schema. Validate input at the boundary. Never trust a client type.
2. Reject unknown fields, or strip them. Choose one rule for the project.
3. One error shape for the whole API: a code, a short message, and no internals. Use the same HTTP status for the same cause.
4. Never return a stack trace, a database error or another user's data.
5. Check auth and ownership on every procedure, not only at the router.
6. A change to a public shape is additive. A breaking change needs a version or the operator.
7. Write one contract test per procedure: a valid call, an invalid call, an unauthorised call.
8. Keep generated clients and types in step. Regenerate them. Never edit them by hand.
9. Use idempotency keys for a write that a client may retry.
10. List endpoints have a page size limit.

Checklist:
- [ ] Input and output schemas exist.
- [ ] Error shape matches the others.
- [ ] Auth tested.
- [ ] Contract test per procedure.
- [ ] Generated files regenerated.
