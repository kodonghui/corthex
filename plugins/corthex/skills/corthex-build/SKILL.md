---
name: corthex-build
description: Load before investigating or fixing a bug or failure in software the user builds or runs (고쳐줘, 안 돼, 왜 이래), or a slow page (너무 느려), even when the cause looks obvious. Use for splitting or re-planning development work (할 일 쪼개기, 작업 계획, WBS, TASK IDs), developing or reviewing changes and pull requests, changing tests or CI checks, QA plans, API and end-to-end tests, bug files (TC and BUG IDs), every QA run with browser, desktop or device walks, formal verification, production incidents, the release gate and after-release checks, verification runbooks and requested learning guides or task HOWTOs. Conventions (컨벤션, 커밋 규칙, 브랜치 규칙).
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.53.0"
---

# Building and testing

Read stage references, relevant links and product inputs. [references/task-board.md](references/task-board.md) covers GitHub Projects and Notion tasks.

For convention requests, read [conventions](references/conventions.md).

| Key | Stage | Contract |
| --- | --- | --- |
| `wbs` | WBS | [references/wbs.md](references/wbs.md) |
| `development` | Development | [references/development.md](references/development.md) |
| `qa` | QA | [references/qa.md](references/qa.md) |

## How a stage runs

1. **Settings.** Read the stage's entry under `stages` in `.corthex/project.json`: `human` (where people look), `source` (the text in the repository) and `truth` (`source` or `human`, the side that wins when they differ). If there is no project file, use the `corthex` skill first. If the stage has no entry yet, propose the default human view that the stage's reference file names; when the user picks another, record the choice as a decision and write the entry with a `note`. On a project on NEXUS, NEXUS shows the stage whatever `human` names: give the stage's NEXUS address whenever you show its work ([references/nexus-work.md](references/nexus-work.md)).
2. **Inputs.** Read the inputs in the stage contract, with their trace IDs. Name each missing input and explain its impact. Ask for it when its answer could change the result. Otherwise record your assumption and continue. In a feature cycle, stages `user-flow` through `presentation` read the feature's inputs and the shared sources whole (`corthex` feature cycle).
3. **Outputs.** Write the outputs to `source` with the stage's trace IDs. Never reuse or renumber an ID; mark removed items as removed. On a revision, follow the `corthex` skill's `references/writing.md` on marking revised stage results.
4. **Checks.** Run the stage's checks. Report what passed, what failed and what you could not check.
5. **Sync.** Bring the human view and the source into line in the direction `truth` gives. When `truth` is `human`, refresh the source from the human view and do not edit the source directly. If this session cannot reach the human view through an MCP server, a connector or an API, work from a person's latest export: ask for a new export at the start and before each checkpoint, and give the date of the copy you used. With `truth: human`, hand over each change as steps a person can apply in the tool or as a file the tool can import, and report it as proposed, not as done, until a newer export shows it. With `truth: source`, a change is done once it is in the source: give the person the file or the steps for the tool, and report the tool as not yet updated until a newer export shows the change.
   In Notion, follow the `corthex` skill's `references/notion-database.md`: inline database first, one row per item, review outline only below it. Sort new views by row ID when present and omit the number column. Run the Notion check before reporting or checkpointing.
6. **Checkpoint.** Stop and ask its owner: the user, or the delegate that their `checkpoints` setting names for that stage (`corthex` stage contract). Before the pass question, list what the work drops or changes from earlier approvals: this stage's items removed, deferred or changed in meaning since its last pass, and approved items from earlier stages this stage should carry but omits, or say there are none. Name each item, give its approved text and reason, and include its exact ID in parentheses or inside a titled link. Ask about each unanswered item as a question of its own: passing the stage answers none of them. Without an answer it stays as approved. Record the commit or export the checkpoint approves. Silence, a read receipt or an edit is not approval. On a project on NEXUS, merge the stage's draft of documents and push it first, then ask with the stage's NEXUS address. Then wait for the answer; a withdrawn pass goes by the `corthex` change procedure.
7. **Record.** Record decisions and the next action with `corthex-record`. If the `corthex-hub` skill is installed, also record the stage's state there.

## Notes for these stages

- Use [requested guides](references/howto.md), the [async AI example](references/fastapi-example.md), or [references/formal-verification.md](references/formal-verification.md) as needed.
- Repository rules lead. Check [branches](references/branch-rules.md) and trace IDs for development, integration and release PRs.
- Plan tests from user flows and acceptance criteria.
- Stop only processes this run started, by PID, port or handle recorded at launch. Verify that a port's current listener belongs to this run before stopping it. Never stop by name (`pkill`, `killall`, `taskkill /IM`).
- QA setup and cleanup follow its verification runbook ([guide](references/verify-runbook.md)).
- Walk screens every QA run with [browser and desktop agents](references/browser-agents.md) or [device agents](references/device-agents.md). Apply the [release gate](references/qa.md#release-gate) before go/no-go and record the [after-release check](references/qa.md#after-release).
- After TC runs, consider [exploratory testing](references/qa.md#exploratory-testing-optional).
- Changing approved requirements, flows or specs is a feature change: follow the `corthex` skill's change procedure from `brief` outside current tasks.

## Fixing a bug

Follow [references/bug-fix.md](references/bug-fix.md). Take its short path when all conditions hold. Otherwise record and reproduce the bug, fix its owning document and write a failing regression test before coding. A production incident restores the service first. Requirement or flow changes are feature changes.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). With a configured NEXUS server and unknown project status, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at startup, once daily where work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits. Prioritize explicit user work. Use claims and verify PR and checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. The NEXUS workflow's four local rules hold in every session, also in one without the hub.
