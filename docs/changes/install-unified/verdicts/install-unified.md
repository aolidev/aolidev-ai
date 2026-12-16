SHA: 3e9a95b0fe317ba1d66f6d58d2957f4e889f8867
GATE: PASS

CHECK: reviewer
SHA: 3e9a95b0fe317ba1d66f6d58d2957f4e889f8867
GATE: PASS
FINDINGS: none
RAN:
- python3 -m pytest hooks/ skills/ scripts/ -> 47 passed
- scripts/install.sh at f033d26 (3e9a95b changes no script), twice, in a throwaway HOME with RTK_INSTALL_DIR on the PATH -> rc 0 both runs. Run 1 installed rtk v1.4.0, added 3 marketplaces and installed 3 plugins. Run 2 skipped curl and reported "already installed". config.json defaultMode was ultracave and ultra.
- caveman and ponytail SessionStart then SubagentStart hooks, with the HOME that install.sh set up -> one line each, at ultracave and ultra
- the same hooks with an empty HOME (the eval home) -> one line each, at caveman and full. The new grader in evals/modes-in-subagent/graders/criteria.md (any level, exactly once) accepts this.
- grep "MODE ACTIVE" in agents/ and in the caveman and ponytail skills -> no match, so a preloaded skill does not add a second copy of a line
- review of 3e9a95b: the README now says the rtk install folder must be on the PATH; the eval prompt asks for counts
NOT PROVEN: the eval suite (no bwrap or socat here, and it needs a judge model); install.sh on macOS bash 3.2; a live subagent spawned in a session that runs the branch plugin.
