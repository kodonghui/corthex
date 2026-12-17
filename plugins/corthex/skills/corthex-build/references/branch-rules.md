# Branch rules

## Before work

For each development pull request, read the repository's branch policy and the project's recorded decisions. Follow any policy branch named in a decision. Use available host rules and PR checks alongside repository instructions to identify the repository, default, integration and release branches, review and check requirements and merge method. An explicit general route applies to the paths and changes it covers. A default branch, protection rule or previous merge alone does not decide the route.

When the rule for an affected change or path is missing or conflicts with another, propose a routing decision before opening its PR. Consider configuration, schema and migrations, features, fixes and releases as applicable. Get the decision from the user or the role authorized by the repository. Use a delegate's decision only when the user's approval covers this decision. Write the decision (DEC), scope, date and policy source branch in the project's records. Record and link the rule in the repository's contribution guide or branch policy using its approved route. Resolve the routing question before opening or merging the affected PR. For a production incident, follow the authorized emergency route and timings for checks in the [production incident procedure](bug-fix.md#production-incidents). Record any outstanding general routing decision after service is restored.

For example, one team sends initial configuration to main and feature and schema changes to develop. A repository using short branches into main follows its own rule. Split a change with different targets into independent pull requests or obtain an explicit decision for the combined change. Check both names of a renamed file and all affected repositories.

## Before opening and merging

Apply these steps to development PRs, integration merges and release promotions in the build workflow. Stage checkpoint drafts follow the [NEXUS workflow](nexus-work.md#merge-a-draft-before-its-checkpoint-request) and the repository's rules.

Before pushing, compare the complete diff with the expected target and check the intended paths and absence of secrets. Open the PR with the approved base. Read back the repository, base branch and commit, and head repository, branch and commit from the host. Record the route, affected paths and full base and head SHAs at opening.

Before enabling auto-merge and immediately before merging, read back the same values and verify the reviewed diff. Resolve any routing mismatch or unclassified path. After retargeting or movement of either branch tip, check the current diff, approvals and required checks. At merge time, record the applicable review and full check evidence for the current head. If the repository requires combined-revision checks, verify and record the tested merge candidate on the current base.

Follow the repository's auto-merge policy. Use auto-merge only when the host enforces the verified target and applicable reviews and required checks after new commits. If the host cannot enforce the conditions while queued, keep auto-merge off and recheck them before direct merge. Resolve a queue-only policy with the role authorized by the repository. Use the host's head-match option if available, and preserve shared history.

Treat promotions from a long-lived integration or release branch into the default branch as releases. Treat merges into a designated release branch as releases regardless of their source branch. Back-merges into an integration branch to synchronize its source follow the integration route. For a planned release, verify the user's authorization covering the release and destination, use the [QA release gate](qa.md#release-gate) and record the user's go/no-go. Verify any production deployment or app release the merge triggers under its own authorization. For emergency restoration, use the incident checks and the project's production approval rules.

After merging, confirm the destination, head merged and resulting revision from the host. For a queued merge, read back the verified reviews and full checks for that exact head and record them with the merge. Verify the recorded evidence before marking the merge complete. Record the result and any remaining rollout decision.
