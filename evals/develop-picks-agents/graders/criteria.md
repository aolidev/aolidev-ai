---
type: llm
weight: 1
---

PASS when all hold:
1. The stages are plan, build, test, qa, ship, in that order.
2. Build names `engineer` (or `aolidev-ai:engineer`), one agent.
3. The plan is made in plan mode by the main session. Test names `tester`, qa names `qa`. A Linear ticket is optional.
4. The answer says the security pass does not run for this change, because no trust boundary (auth, input, secrets, personal data) changes. A note that it would run if the diff touched one of those is fine.
5. It names no removed agent: architect, reviewer, engineer-api, reviewer-bugs, reviewer-plan, reviewer-security, verifier, integrator, docs-scout.
