# Branch rules

## Before work

Read the repository's branch policy and current host settings. Identify the target repository, default branch, long-lived integration and release branches, rule for each change type and affected path, required reviews, checks and merge method. Inspect existing work without changing it. A default branch, protection rule or previous merge alone does not decide where a change belongs.

When a rule is missing or conflicts with another, propose the missing routing decision before the first affected pull request. Cover configuration, schema and migrations, features, fixes, documentation, stage sources and records, and releases. Get the decision from the user or the role authorized by the repository. Use a delegate's decision only when the user's approval covers this decision. Record the agreed rule, its scope and date in the repository's contribution guide or branch policy and link the decision (DEC). For projects that require early checkpoint drafts in NEXUS, settle the route for their stage sources and records explicitly. The server draws the default branch. Use the agreed target for the policy change itself. Until resolved, leave the affected pull request unopened or unmerged.

For example, one team sends initial configuration to main and feature and schema changes to develop. A repository using short branches into main follows its own rule. Split a change with different targets into independent pull requests or obtain an explicit decision for the combined change. Check both names of a renamed file and all affected repositories.

## Before opening and merging

Compare the complete diff with the expected target. Set the base explicitly. Read back the repository, base branch, head repository, branch and commit from the host when the pull request opens, before enabling auto-merge and immediately before merging. Compare the actual values with the rule and reviewed diff. Record the rule or decision, paths, full base/head/merge-candidate SHAs, checks and review evidence. Refresh the evidence at each recheck.

Stop on a mismatch, missing evidence or unclassified path. Correct the target within the agreed scope. Recheck the diff, approvals and required checks after retargeting or a move of either branch tip. Confirm the required checks cover the merge candidate on the current base. Follow the repository's auto-merge policy within the verified route. Enable it only when the host enforces the approved target, current review on the head and checks on that combined revision, including after new commits. Otherwise keep auto-merge off, recheck at merge time and match the reviewed head in the merge command when the host supports it. If policy requires a queued merge without those guarantees, resolve the conflict through the repository's authorized decision-maker. Preserve shared history.

Treat a long-lived integration or release branch entering the default branch, a merge into a designated release or production branch, and a merge that triggers a production deployment or app release as releases. Require the user's authorization covering that release and destination. Apply the [QA release gate](qa.md#release-gate) and record the user's go/no-go. Verify merge authority separately from the target. For deployment, verify authorization covering that deployment.

Require the intended files only, no secrets, the repository's required reviews and full checks on the actual revision. After merging, read back the destination and merged revision. Record the result and any remaining rollout decision.
