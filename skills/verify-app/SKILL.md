---
name: verify-app
description: "How to run the app and check a change as a user: start, health check, plan Proof lines, screenshots."
when_to_use: "Running the app to check a change."
user-invocable: false
metadata:
  owner: Oliver Assad
  enforced-by: review
  version: 1.0.0
---
# Verify app

Check the change in the running app, not only in tests.

1. Read the `Proof` lines of the ticket in `plan.md`. They are your test script.
2. Start the app with the command in `## Commands` of the project `CLAUDE.md`. Never guess a command.
3. Run the health check from the same file. Not healthy: report `GATE: FAIL` with the log line.
4. Exercise each Proof line. Record the command or the click path, and the result you saw.
5. Exercise the two nearest flows. A change often breaks its neighbour.
6. UI: take a Playwright screenshot at scale 1, at the width of the print or mock. Compare it with the print or mock. List each visible difference: spacing, text, colour, state.
7. Check the empty, error and loading states.
8. Stop the app. Kill only the process you started.

Rules:
- Use a throwaway database or the emulator. Never real data.
- You report only. Never fix.
- A Proof line you could not run is a finding.
- Report with Skill `report-verdict`. Put each command under `RAN`.

Checklist:
- [ ] Every Proof line run.
- [ ] Two neighbour flows run.
- [ ] Screenshot attached for UI changes.
- [ ] App stopped.
