# Working agreements

<!-- conventions: corthex {{version}} -->

These rules apply to people and AI coding tools working in this repository. Keep the rules in this file and link to it from other documents. Open a pull request that updates this file when a rule changes.

## Branches

- Keep `main` ready to build and run at all times.
- Start a branch from the latest `main` for each task. Merge it into `main` through a PR, then delete it. Split work so it can be merged in a day or two.
- Use `type/short-description`. Use lowercase English letters and digits, with `-` between words. If there is an issue, put its number first. Examples include `feat/find-id` and `fix/12-upload-retry`.
- Keep branch names created by AI coding tools, such as `claude/…` and `codex/…`.
- Create a branch such as `release/0.2` only when you need to fix a release while work on the next version continues. Apply its fixes to `main` as well.

## Commits

- Write the subject in English using `type: summary`. Use `type(scope): summary` when the scope helps people find the change.

| Type | When to use it | Example |
| --- | --- | --- |
| `feat` | Add or change a feature people use | `feat: let users add list entries` |
| `fix` | Correct faulty behavior | `fix: handle photo upload failures` |
| `docs` | Change only documentation | `docs: clarify how to run the app` |
| `test` | Add or change only tests | `test: cover failed sign-ins` |
| `refactor` | Change structure while preserving behavior, including removing unused code | `refactor: deduplicate list queries` |
| `perf` | Improve speed or memory use | `perf: lazy-load images on the first screen` |
| `style` | Change only formatting such as spacing or indentation. Use `feat` or `fix` for screen design | `style: align indentation` |
| `build` | Change build configuration or a dependency | `build: add the search library` |
| `ci` | Change automated checks or deployment configuration | `ci: run tests on every PR` |
| `chore` | Other repository maintenance | `chore: add environment variable examples` |
| `revert` | Revert a previous change | `revert: undo item deletion` |

- Aim for about 50 characters in the subject. Use at most 72.
- Explain why in the commit body when the code alone does not show the reason.
- When a change breaks an existing contract such as saved data or an API, put `!` at the end of the type or scope. Add a `BREAKING CHANGE:` footer stating what breaks and how to migrate. For example, use `feat(save)!: change the save format`.

## Pull requests

- Give each PR one purpose. Open it when the change can be checked on its own, even if the feature is unfinished. Open it as a draft if it is not ready to merge.
- Use the commit subject format for PR titles. When squash merging, set the commit subject to the PR title.
- In the body, say why and what changed, what you checked and the results. Include anything left unchecked.
- Consider splitting a change with more than 400 lines of hand-written code. Exclude generated files, image and sound files, and files that were only renamed.
- {{review}}
- Once checks pass and review comments are resolved, the person who opened the PR squash merges it and deletes the branch.
- To revert a change, open a revert PR with the original PR number and the reason.

## Issues

- Open an issue as soon as you find a bug you will not fix on the spot, a task for later, or a question that needs a decision.
- Put the visible problem or desired outcome in the issue title. For example, use `The last day's progress disappears after restarting the app`.
- For a bug, record the steps to reproduce it, the expected result, the actual result, and the version.
- Assign the issue to yourself when you take it on.
- Give a bug one severity label. Decide the order of work separately from severity.

| Label | Meaning |
| --- | --- |
| `S1` | The product does not run, data is lost or exposed, an amount is wrong, or there is a security vulnerability. There is no workaround |
| `S2` | A main feature fails with no workaround |
| `S3` | Something fails and there is a workaround |
| `S4` | A typo, a cosmetic problem, or a minor inconvenience |

- Use `Closes #12` in the body of a PR into the default branch to close the issue when the PR is merged.

## Versions and releases

- Use three-part versions such as `0.2.1`. Increment the middle number for new features or content and the last number for fixes. Use `0.x` before public release.
- After public release, increment the first number for a breaking change to a contract such as saved data or an API. Before public release, increment the middle number for that change.
- Tag the commit that produced each distributed build, for example with `v0.2.0`. Tag a trial build with a name such as `v0.2.0-rc.1`. Keep published tags where they are.
- Start release notes with three to five lines about what changed for users, then append the automatically generated PR list.

## Files and folders

- Use English names without spaces for files read by code, a game engine, or a web URL. Follow the language or engine's official conventions for casing and separators.
- Korean names are fine for documents people read and for source materials you receive. Keep the names and locations of received originals.
- Avoid names that differ only in case. Windows and macOS treat them as the same file by default.
- Save text as UTF-8 with LF line endings, except Windows batch files (`.bat`, `.cmd`), which use CRLF. Set these defaults with `.editorconfig` and `.gitattributes`.
- Keep build outputs, caches, and downloaded packages out of Git. Commit lockfiles that pin dependency versions.
- Decide where to store any file over 50 MiB before committing it. GitHub blocks files over 100 MiB.

## Code

- Let the formatter handle indentation, line length, and blank lines. Follow the official style of the language or engine for naming.
- Use descriptive names and avoid abbreviations. Use the same name for the same thing, and include a unit when a value has one. For example, use `timeoutSeconds`.
- Use comments to explain why the code does something.
- Give each function one job. Base a split on what you want to test separately, regardless of function length.
- Handle an error or pass it on with its cause intact.
- Remove unused code, commented-out code, and code written for hypothetical future use.
- Keep edits within the task. File an issue for unrelated problems you find.

## Tests and verification

- Add or update tests when behavior changes. For a bug, write a test that fails before fixing it.
- Test rules such as scores, amounts, and time separately from the UI. Let tests supply the time and random values.
- Name tests for the situation and its outcome. Keep real external services out of the tests.
- Change expected results only when the requirement changes.
- Run a changed screen and look at it yourself. Attach a capture to the PR.

## Secrets and personal data

- Keep passwords, tokens, and API keys out of commits. List only the variable names in `.env.example`. Keep secret values out of shipped apps and web code too.
- Keep secret values, email addresses, and user-written content out of logs and error messages.
- If you publish a secret, revoke it and issue a replacement first. Its old value remains usable if you only delete the commit.

## Decisions and records

- Record decisions, including spoken ones, in {{records}} that day. Include what was decided and why, along with who decided and when.
- Write each piece of information in one place and link to it elsewhere.
- Treat each other with respect and start with how to solve the problem before discussing who caused it.

## Project exceptions

| Rule | Local decision | Reason | Date decided |
| --- | --- | --- | --- |
