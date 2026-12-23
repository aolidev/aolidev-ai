SHA: d355d9cb18134f976dc6b5be44a6afb5e091f055
GATE: FAIL

CHECK: qa
SHA: d355d9cb18134f976dc6b5be44a6afb5e091f055
GATE: FAIL
FINDINGS:
- hooks/common.py:206 Important A regression in this commit: any gh call with `-h` counts as help, but in `gh repo create` and `gh repo edit` `-h` is the short form of `--homepage`. `gh repo create o/r --public -h https://x.io` asked at 8039d4c and now passes unasked. Count `-h` as help only when it is the last word, or remove it and keep `--help` only. Add the form to `test_gh_writes_ask`.
- hooks/common.py:173 Important A regression in this commit: `git_at` now also reads git calls inside a quoted `$(...)`, so a `-C` there moves the check to another repository. On `main`, `git commit -m "$(git -C <other> log -1 --format=%s)"` was denied by git_guard and now passes. `git push origin "$(git -C <other> branch --show-current)"` was denied by push_gate and now passes when the other repository has a PASS verdict. The unquoted form had this gap before. Take the `-C` of the push or commit call itself, not of the first git call that has one. Add both forms to the tests.
- hooks/common.py:158 Nit Text now reads as a command in two cases: `timeout 60 rg git push` and a single-quoted `git commit -m 'fix: $(git push origin main) is denied'` are refused as pushes. They fail closed, and a heredoc message still passes push_gate. Note the limit in the docstring.
RAN:
- python3 -m pytest hooks/ skills/ scripts/ -q -> 54 passed
- the ship order in a test repository -> after the verdict commit and the log commit, `git push` and `gh pr create` pass. The Important finding of round 1 is fixed.
- the round 1 nits, by reading the diff -> briefs, one verdict file per round and the required checks in the README are fixed. `gh issue develop --list` still asks, on purpose.
- the git forms behind `timeout`, `env`, `xargs` and `"$(...)"` through git_guard and push_gate -> denied, also with an absolute path, `--force` and `LEFTHOOK=0`
- the round 1 command lines and a set of new ones through git_guard, push_gate, outward_ask and test_guard at 8039d4c and at HEAD, on `main` -> no crash; the changed results are the intended ones and the findings above
- gh repo create --help, gh repo edit --help -> `-h, --homepage URL`
NOT PROVEN: the workflows in GitHub Actions; the hooks and plan mode in a live session; the `fable` alias in the operator's account; the evals; a real gh or connector write.
