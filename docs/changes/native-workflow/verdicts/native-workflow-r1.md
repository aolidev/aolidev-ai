SHA: b27c2b68a86dd407feeef644f026e7de4ee0d396
GATE: FAIL

CHECK: reviewer
SHA: b27c2b68a86dd407feeef644f026e7de4ee0d396
GATE: FAIL
FINDINGS:
- docs/decisions.md:5 Important The merge removes the plugin that `aolidev/finops-how` still uses, and no file records this. Its `.claude/settings.json` enables `aolidev-ai@aolidev-ai` from `aolidev/aolidev-ai`, and its CLAUDE.md takes `/develop` and `/author` from the plugin. After the merge, a new machine cannot install it from `main`, because `.claude-plugin/marketplace.json` is gone. Move finops-how to the new setup first, or pin its marketplace to a commit before this one, and add the order to this entry.
- README.md:34 Important The project setup names the API secret but not the Claude GitHub App. `.github/workflows/ci.yml:34` passes no `github_token`, so the action exchanges an OIDC token for an app token (`src/github/token.ts` at the pinned SHA). In a repository without the app, the `review` job fails. The old workflow passed `github.token` and did not need the app. Add the step "Install https://github.com/apps/claude on the repository".
- .github/workflows/ci.yml:39 Nit The CI plugin `code-review` starts haiku agents (steps 1 and 2 of its command file), and the operator asked for no haiku. It also checks rules in CLAUDE.md files only, so it does not check AGENTS.md. Use a direct review prompt with a named model, or record the exception in docs/decisions.md.
- scripts/install.sh:32 Nit A failed download of the rules does not stop the removal of the old plugin at line 35. The machine then has no rules and no old plugin until a new run. Remove the old plugin only when the download succeeds.
- .claude/settings.json:18 Nit `git commit -n` skips the commit hooks and matches no rule. Add `Bash(git commit -n *)` and its `rtk` form to `deny`.
RAN:
- python3 -m pytest .claude/skills scripts -q -> 8 passed
- bash -n scripts/install.sh -> clean
- install.sh on stdin, real claude 2.1.357, stub rtk, throwaway HOME -> all plugin steps passed and the script ran to its end; exit 1, "failed: rules", because main has no AGENTS.md before the merge (HTTP 404)
- plugin uninstall and marketplace remove, real claude, old plugin installed from HEAD~1 -> both exit 0, settings clean
- git ls-remote of claude-code-action v1.0.298 -> the pinned SHA is correct
- git grep for removed names outside docs/changes -> no dangling reference
- gh search code --owner aolidev -> finops-how enables the plugin; no caller of ai-review.yml found
- gh api rulesets/28194250 -> main needs a pull request and blocks force-push; no required status check, 0 approvals
- permission globs compared with sample commands (fnmatch, not the real matcher) -> git push asks, --force and --no-verify are denied, commit -n matches nothing
NOT PROVEN: the CI review job on GitHub. The action skips the review when ci.yml is not the same as on main, and main has no ci.yml, so this pull request will probably get no AI review. Also not proven: if the Claude app is installed; if finops-how pins a ref (no access to that repository, code search only); the rules download after the merge; the real permission matcher; the upload of the skills to claude.ai.
