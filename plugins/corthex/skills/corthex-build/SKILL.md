---
name: corthex-build
description: CORTHEX WBS, development and QA. Use when breaking the spec into tasks (WBS, TASK IDs), planning or reviewing development work and pull requests, writing QA plans, API tests, end-to-end tests and bug files (TC and BUG IDs), fixing a bug with a failing regression test or handling a production incident, or preparing a requested learning guide or task HOWTO. Use for every QA run with browser, desktop and device walks, for formal verification of risky behaviour, for the release gate and after-release checks, and for a verification runbook.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.33.0"
---

# Building and testing

Read the stage's reference, relevant links and product inputs. For GitHub Projects or Notion tasks use [references/task-board.md](references/task-board.md).

| Key | Stage | Contract |
| --- | --- | --- |
| `wbs` | WBS | [references/wbs.md](references/wbs.md) |
| `development` | Development | [references/development.md](references/development.md) |
| `qa` | QA | [references/qa.md](references/qa.md) |

## How a stage runs

1. **Settings.** Read the stage's entry under `stages` in `.corthex/project.json`: `human` (where people look), `source` (the text in the repository) and `truth` (`source` or `human`, the side that wins when they differ). If there is no project file, use the `corthex` skill first. If the stage has no entry yet, propose the default human view that the stage's reference file names; when the user picks another, record the choice as a decision and write the entry with a `note`. On a project on NEXUS, NEXUS shows the stage whatever `human` names: give the stage's NEXUS address whenever you show its work ([references/nexus-work.md](references/nexus-work.md)).
2. **Inputs.** Read the inputs in the stage contract, with their trace IDs. Name any missing input and ask whether to go on without it. In a feature cycle, stages `user-flow` through `presentation` read the feature's inputs and the shared sources whole (`corthex` feature cycle).
3. **Outputs.** Write the outputs to `source` with the stage's trace IDs. Never reuse or renumber an ID; mark removed items as removed. On a revision, follow the `corthex` skill's `references/writing.md` on marking revised stage results.
4. **Checks.** Run the stage's checks. Report what passed, what failed and what you could not check.
5. **Sync.** Bring the human view and the source into line in the direction `truth` gives. When `truth` is `human`, refresh the source from the human view and do not edit the source directly. If this session cannot reach the human view through an MCP server, a connector or an API, work from a person's latest export: ask for a new export at the start and before each checkpoint, and give the date of the copy you used. With `truth: human`, hand over each change as steps a person can apply in the tool or as a file the tool can import, and report it as proposed, not as done, until a newer export shows it. With `truth: source`, a change is done once it is in the source: give the person the file or the steps for the tool, and report the tool as not yet updated until a newer export shows the change.
   In Notion, follow the `corthex` skill's `references/notion-database.md`: inline database first, one row per item, review outline only below it. Sort new views by row ID when present and omit the number column. Run the Notion check before reporting or checkpointing.
6. **Checkpoint.** Stop and ask its owner: the user, or the delegate that their `checkpoints` setting names for that stage (`corthex` stage contract). Before the pass question, list what the work drops or changes from earlier approvals: this stage's items removed, deferred or changed in meaning since its last pass, and approved items from earlier stages this stage should carry but omits, or say there are none. Name each item, give its approved text and reason, and include its exact ID in parentheses or inside a titled link. Ask about each unanswered item as a question of its own: passing the stage answers none of them. Without an answer it stays as approved. Record the commit or export the checkpoint approves. Silence, a read receipt or an edit is not approval. On NEXUS, follow its [draft and checkpoint rules](references/nexus-work.md#merge-a-draft-before-its-checkpoint-request). Then wait for the answer; a withdrawn pass goes by the `corthex` change procedure.
7. **Record.** Record decisions and the next action with `corthex-record`. If the `corthex-hub` skill is installed, also record the stage's state there.

## Notes for these stages

- For a requested guide, read [references/howto.md](references/howto.md). For async AI server implementation, the worked product example is in [references/fastapi-example.md](references/fastapi-example.md).
- For formal verification, read [references/formal-verification.md](references/formal-verification.md).
- Repository rules lead on branches, reviews and merges. Apply [branch target checks](references/branch-rules.md) and verify trace IDs.
- A test plan comes from the user flows and the acceptance criteria, not from the code, so it can find what the code forgot.
- QA starts and cleans up the product by its verification runbook ([how to write one](references/verify-runbook.md)).
- On every QA run, walk the screens using [browser and desktop agents](references/browser-agents.md) or [device agents](references/device-agents.md). Apply the [release gate](references/qa.md#release-gate) before go/no-go and record the [after-release check](references/qa.md#after-release).
- After the TC runs, consider [optional exploratory testing](references/qa.md#exploratory-testing-optional) when the AI subscription's usage limit has room to spare.
- A scope change to approved requirements, flows or specs is a feature change: follow the `corthex` skill's change procedure from `brief`. Keep it out of current tasks.

## Fixing a bug

For every bug, follow [references/bug-fix.md](references/bug-fix.md). Record and reproduce it, fix the owning document, then add a failing regression test before fixing the code. A production incident restores the service first. A fix that changes requirements or flows is a feature change.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). When the profile names a NEXUS server and neither the project's settings nor the push list say whether the project is on it, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at the start, once a day where a unit of stage work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits; keep explicit user work first, and use claims and verified PR/checkpoint outcomes. Merge and push document drafts before checkpoints when the approved target is the default branch. Give the stage's NEXUS address when showing its work. Continue local work when the hub or token is unavailable. For a project that is expected on a NEXUS server, its rules for a checkpoint request, for telling the user where the work stands and for a browser walk of NEXUS pages hold in every session, also in one without the hub.
