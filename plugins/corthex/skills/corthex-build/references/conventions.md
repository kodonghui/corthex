# Project conventions

Use this reference when someone asks to create or update project conventions, including commit messages or branches, and when starting a repository without rules. For a new repository, recommend the templates and apply them when the user asks.

## Read the repository first

- Read the existing contribution guide, agent instructions, branch policy, and relevant project decisions on the current base. If a policy exists, compare it with these defaults and propose only missing rules or conflicts. Keep the existing files as the source of truth until a change is agreed.
- Read the project settings, profile, README, and build configuration for team size, language, stack, records location, and release or handoff method. Look for the actual commands and the approved default branch. Use confirmed project choices where available.
- Ask at most one question if its answer would change the result. Otherwise use a short-lived branch into the approved default branch, the profile language or English, and a repository-relative decision log such as `docs/decisions/` if no record location is known. When team size is unknown, use the solo wording and identify it as an assumption. Use a public-safe description for a private records location.

## Prepare the pull request

1. Start a working branch from the latest base allowed by repository policy. Use the initialized default branch for a requested first conventions-only PR in a repository without rules. The proposed policy takes effect after agreement.
2. Copy the matching starter files for the project language. Use the standard destination names in both languages.

| Destination | English asset | Korean asset |
| --- | --- | --- |
| `CONTRIBUTING.md` | [Contribution guide](../assets/conventions/CONTRIBUTING.md) | [Contribution guide](../assets/conventions/CONTRIBUTING.ko.md) |
| `AGENTS.md` | [Agent instructions](../assets/conventions/AGENTS.md) | [Agent instructions](../assets/conventions/AGENTS.ko.md) |
| `.github/pull_request_template.md` | [Pull request template](../assets/conventions/pull_request_template.md) | [Pull request template](../assets/conventions/pull_request_template.ko.md) |
| `.github/ISSUE_TEMPLATE/bug_report.md` | [Bug template](../assets/conventions/bug_report.md) | [Bug template](../assets/conventions/bug_report.ko.md) |
| `.editorconfig` | [EditorConfig](../assets/conventions/editorconfig) | Same asset |
| `.gitattributes` | [Git attributes](../assets/conventions/gitattributes) | Same asset |

Fill `{{version}}` with the loaded build skill's `metadata.version`. Fill `{{records}}` with the team's decision record location. If the project has explicitly opted out of decision records, remove the location-specific rule. Replace `{{review}}` with the matching text below.

| Team | English | Korean |
| --- | --- | --- |
| Two or more | Merge after one other person reviews the change. This includes changes written by AI. Always get that review for changes to saved data, payments, sign-in, or personal data, even when urgent. | 다른 사람 한 명이 보고 나서 합친다. AI가 쓴 변경도 같다. 저장 데이터, 결제, 로그인, 개인정보를 바꾸는 PR은 급해도 건너뛰지 않는다. |
| Solo | Read the whole change before merging and say in the PR that you reviewed it yourself. Have another person or a separate AI session review any PR that changes saved data, payments, sign-in, or personal data. | 합치기 전에 바뀐 곳을 처음부터 끝까지 다시 읽고 PR에 스스로 검토했다고 적는다. 저장 데이터, 결제, 로그인, 개인정보를 바꾸는 PR은 변경을 쓴 세션이 아닌 다른 사람이나 다른 AI 세션이 본다. |

3. Remove rules that do not apply and adapt the guide to confirmed project choices. Match the commit language and the examples to the team's working language. Add only the chosen stack's section from [stack conventions](conventions-stacks.md) to `docs/conventions/<stack>.md` and link it from the contribution guide. Fill the new `AGENTS.md` with a one-line product description and verified run and test commands. Omit unavailable commands and report the gap. For other existing files, propose targeted additions and preserve their instructions.
4. Point `AGENTS.md` to the contribution guide. Create `CLAUDE.md` with the single line `@AGENTS.md` when it is absent. If either instruction file exists, add only its equivalent pointer where needed and keep the rest. For an existing Claude instruction file in another directory, resolve the import relative to that file.
5. Check the proposed files before pushing.
   - Search the output for the literal `{{` and for unfilled starter notes in `AGENTS.md`. Check that newly added and tracked paths have no siblings that differ only by case. Use NUL-delimited Git paths if a program reads them.
   - Check the diff for unrelated changes. In a disposable checkout of the same base, apply only the proposed `.gitattributes`, run `git add --renormalize .`, and inspect `git diff --cached --name-only` for rewrites. Report mass line-ending changes for a separate decision and keep those rewrites out of the conventions PR.
   - From the repository root, start a fresh session using the project's coding tool. Check that it reads `AGENTS.md`, follows the pointer, and can name the applicable rule and its source. Verify each supported tool when its instruction file is added or changed. Record any host that could not be checked.
6. Open the PR using the [repository branch procedure](branch-rules.md#before-opening-and-merging). Report the defaults you used, the cases you checked, any existing rules that still need a decision, and any checks left open.

## Branch flow

| Flow | When it fits | Trade-off and sources |
| --- | --- | --- |
| Task branch to `main` | One active version, short changes, and continuous delivery or frequent integration | Keep the default branch runnable and integrate often. Use a release branch only when stabilizing a version alongside further development. Apply fixes to `main` as well. [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) · [DORA on trunk-based development](https://dora.dev/capabilities/trunk-based-development/) · [Branch for release](https://trunkbaseddevelopment.com/branch-for-release/) |
| Task branch to `develop`, then `main` | A team continuously tests an integration build and also maintains a separately released build, with an owner for synchronizing fixes | Two long-lived branches add promotion work. Use them if the QA and release boundaries have distinct owners and results. [Git-flow model](https://nvie.com/posts/a-successful-git-branching-model/) |
| Task branch to an area branch, then `develop` and `main` | Separate area owners have their own acceptance criteria and need to validate combined area work before shared integration | Every handoff adds another queue. Area branches are a team choice. Confirm whether a separate validation step is worth the cost before adopting them. [DORA on small batches](https://dora.dev/capabilities/working-in-small-batches/) |

The Git-flow author's March 2020 reflection recommends a simpler flow for continuous delivery. It also says Git flow can still suit explicitly versioned software or projects that support multiple versions in use. [2020 reflection](https://nvie.com/posts/a-successful-git-branching-model/#note-of-reflection-march-5-2020)

## Reasons for the defaults

| Rule | Reason and source |
| --- | --- |
| Branch names | Git restricts ref syntax and disallows overlapping ref names such as a branch and a branch nested under that name. Lowercase, the `-` separator, the type prefix, and an optional issue number are team choices. Preserve host-generated names where applicable. [Git ref names](https://git-scm.com/docs/git-check-ref-format) |
| Commits | A type and optional scope make the intent visible. Conventional Commits defines `feat`, `fix`, and breaking markings. The chosen extra types match commitlint's conventional config. Git recommends a short first line. The 72-character cap is a team choice. [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) · [Git commit](https://git-scm.com/docs/git-commit) · [commitlint config](https://github.com/conventional-changelog/commitlint/blob/master/@commitlint/config-conventional/src/index.ts) |
| PR size, tests and review | Independently reviewable work makes results easier to verify. Treat 400 lines of hand-written code as a signal to look for a split. The author cannot approve their own GitHub PR. A solo self-review is a record of what they checked. [Code-review case study](https://static0.smartbear.co/support/media/resources/cc/book/code-review-cisco-case-study.pdf#page=23) · [Google on small changes](https://google.github.io/eng-practices/review/developer/small-cls.html) · [GitHub PR reviews](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews) |
| Merge and revert | A squash gives a short-lived branch one commit that the team can revert through a PR. Follow the repository's merge policy for long-lived branches and propagate their fixes. [GitHub merge methods](https://docs.github.com/en/pull-requests/reference/pull-request-merges) · [Git revert](https://git-scm.com/docs/git-revert) |
| Issues and severity | Capture reproducible symptoms and use the same S1–S4 labels as [bug handling](bug-fix.md#status-severity-and-priority). GitHub's closing keywords apply when the PR targets the default branch. [Linking a pull request to an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) |
| Versions and releases | Three-part versions and release-candidate tags make distributed builds traceable. The guide treats changes to save data and other published contracts as compatibility changes and sets its own pre-release numbering policy. [Semantic Versioning](https://semver.org/) · [Git tags](https://git-scm.com/docs/git-tag) · [GitHub release notes](https://docs.github.com/en/repositories/releasing-projects-on-github/automatically-generated-release-notes) |
| Names and large files | Portable path names reduce failures across common case-insensitive volumes, shells and URLs. Keep received originals intact. Check a large file's storage and delivery path before adding it. Check how collaborators would fetch Git LFS objects and whether archives would include them. [Windows file names](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file) · [Apple file system guide](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/APFS_Guide/FAQ/FAQ.html) · [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) · [Git LFS archives](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-git-lfs-objects-in-archives-of-your-repository) |
| Encoding and formatting | EditorConfig sets editor defaults and Git attributes set line-ending behavior in Git. Formatters and linters cover repeatable code checks. [EditorConfig specification](https://spec.editorconfig.org/) · [Git attributes](https://git-scm.com/docs/gitattributes) · [Code review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html) |
| Behavior and tests | Capture the intent and failure boundary in code and comments. See a regression test fail before a bug fix and pass afterward. Test state and calculations separately from the UI, then verify user-visible behavior. [Test-driven development](https://martinfowler.com/bliki/TestDrivenDevelopment.html) · [Playwright practices](https://playwright.dev/docs/best-practices) |
| Secrets and logs | Limit what enters commits, client builds and logs. Revoke or rotate an exposed secret first. [OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [GitHub secret removal](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) |
| Decisions and instructions | Link to one contribution guide from the agent entry files. Keep decisions with their context and consequences where the team can find them. [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Claude Code imports](https://code.claude.com/docs/en/memory#import-additional-files) · [Architecture decision records](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) |

## What tools can enforce

- GitHub Free private repositories can run CI within their plan limits. Protected-branch requirements for checks or approvals and PR auto-merge are unavailable on that plan for private repositories. Use recorded test results and manual review, and check the applicable plan before promising enforcement. [GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans) · [Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [Auto-merge availability](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request)
- For a project that asks for commitlint, use the conventional config for its default type list. A Korean subject beginning with a capitalized English word or acronym can fail `subject-case`. Set `'subject-case': [0]` for Korean subjects and keep the other project checks. [commitlint conventional config](https://github.com/conventional-changelog/commitlint/blob/master/@commitlint/config-conventional/src/index.ts) · [commitlint rule configuration](https://commitlint.js.org/reference/rules.html#subject-case)
- Enable CI, hooks, or repository settings when the user asks. Recommend the PR title as the default squash commit subject and **Automatically delete head branches** for short-lived working branches where the branch policy permits it. Confirm the squash subject manually when the host setting differs. [Squash merge messages](https://docs.github.com/en/pull-requests/reference/pull-request-merges#merge-message-for-a-squash-merge) · [Automatic branch deletion](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches)

## Update an existing project

Find the conventions version marker near the top of its contribution guide. Compare that version's template with the current one and with the project's actual rules. Propose only changed upstream lines that apply in the project, then update the marker in the same PR. Keep the **Project exceptions** table and its local decisions. If the baseline version is unknown, propose only confirmed gaps or conflicts and keep the rest of the existing policy.
