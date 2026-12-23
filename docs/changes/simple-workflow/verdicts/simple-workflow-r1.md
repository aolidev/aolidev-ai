SHA: 8039d4cf47ebc04c11b22b3629f9d80250f6005f
GATE: FAIL

CHECK: reviewer
SHA: 8039d4cf47ebc04c11b22b3629f9d80250f6005f
GATE: FAIL
FINDINGS:
- skills/develop/SKILL.md:72 Important The documented ship order is refused by the push gate. Step 1 says "commit the verdict and the log", but the log is in `plan.md`, and `only_verdicts_since` (hooks/push_gate.py:38) accepts only files in `verdicts/`. In a test repository: PASS verdict committed, push passes; one line added to `## Log` and committed, `git push` and `gh pr create` are both denied. A new qa run does not help, because its result needs a new log line. The log lines of the ship stage have the same problem. Let the gate also accept `docs/changes/<slug>/plan.md`, and add the case to `test_verdict_commit_keeps_gate`.
- skills/develop/SKILL.md:60 Nit No step makes the library briefs. Plan mode is read-only, step 1.4 saves only the plan, and the dispatch names no brief. But `agents/engineer.md:18` lists the briefs as an input, and a missing input means `blocked`. Save the briefs with the plan in step 1.4, pass their paths or `none` at dispatch, and write "its briefs, if any" in engineer.md.
- agents/qa.md:32 Nit Each qa round writes the same file, and the ship stage commits the verdict only after a PASS. The findings of a failed round are lost, but the operator wants the full history in the repository. Write `<slug>-r<N>.md` for round N, and commit each verdict.
- hooks/common.py:156 Nit The new wrapper handling covers `gh` only. `timeout 60 git push origin feat`, `env X=1 git push origin feat` and `OUT="$(git push origin feat 2>&1)"` pass push_gate with no verdict, and the same forms with `main` pass git_guard. The gap is older than this branch. Use the wrapper and `$(...)` handling of `gh_words` in `git_calls` too.
- README.md:62 Nit A red AI review does not block a merge in this repository: the `Protect main` ruleset has no `required_status_checks` rule. Only new-project step 7 tells the operator to make the jobs required. Add that step here, and the operator sets it in the ruleset after the first CI run.
- hooks/outward_ask.py:30 Nit Two harmless forms still ask: `gh pr merge -h` and `gh issue develop --list 3` (the second was in the earlier verdict). Skip `-h` as the only argument after the verb, and `--list`.
RAN:
- python3 -m pytest hooks/ skills/ scripts/ -q -> 54 passed
- git grep -il composio -- . ':!docs/changes' -> hooks/test_plugin.py only
- the 23 gh forms of the earlier verdict through outward_ask.py and push_gate.py -> all ask; the three pull request creates are also denied without a verdict. All three Important findings are fixed.
- 67 read, local and odd command lines through both hooks -> no crash on valid shell; no normal read asks, except the two forms above, `gh skill search`, a graphql query that starts with a comment or a fragment, and a single-quoted `$(gh ...)` text
- 19 connector tool names through both hooks -> reads pass, writes ask, `create_pull_request_with_copilot` is denied without a verdict
- the ship order in a test repository -> verdict commit passes, verdict and log commit is denied
- git ls-remote on the three pinned actions -> each SHA is the commit of the tag in its comment
- source of claude-code-action at the pinned SHA -> `structured_output` exists, forks are skipped (so the gate step fails), config files come from the base branch, a full clone keeps its history
- pip download pytest==9.1.1 -> exists
- gh api on the repository and its ruleset -> public; no required status checks
NOT PROVEN: the workflows in GitHub Actions (secret, model, structured output, a pull request opened by a bot); the hooks and plan mode in a live session; the `fable` alias in the operator's account; the evals; a real gh or connector write.
