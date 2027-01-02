---
name: corthex-define
description: CORTHEX product definition and integration. Use when writing or reviewing a PRD, product brief, requirements (EARS wording, REQ IDs) or policy definition (POL IDs), user flows or a user flow map (Mermaid, FL IDs), service flow (서비스 흐름도, 업무 흐름도), or a functional specification (SPEC rows with exceptions and acceptance criteria) or the integration freeze (final spec cases, CRUD matrix, contract pack), and when checking requirements and specs for gaps, duplicates and contradictions. Also use when a feature change adds, defers, removes or changes approved requirements, flows or spec rows. Use when working out how many sales or first users a product needs, or when people leave a live sign-up, booking, order or payment flow before finishing (중간에 다 나가).
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.53.0"
---

# Defining the product

This skill covers six stages. Each stage's contract, steps, checks and output template are in its reference file. Read only the files for the stage at hand. For definition items in Notion, also use [references/notion-database.md](references/notion-database.md) for sync and comments.

| Key | Stage | Contract |
| --- | --- | --- |
| `brief` | Product brief | [references/brief.md](references/brief.md) |
| `requirements` | Requirements and policies | [references/requirements.md](references/requirements.md) and [references/policies.md](references/policies.md) |
| `user-flow` | User flow | [references/user-flow.md](references/user-flow.md) |
| `service-flow` | Service flow | [references/service-flow.md](references/service-flow.md) |
| `functional-spec` | Functional spec | [references/functional-spec.md](references/functional-spec.md) |
| `integration` | Integration | [references/integration.md](references/integration.md) |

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

- For how many sales or first users a product needs, read the matching section of [brief-options.md](references/brief-options.md). If that is the whole request, give the calculation and stop.
- When people start a live sign-up, booking, order or payment flow and leave before finishing, read [flow-dropoff.md](references/flow-dropoff.md).
- Keep brief goals and success metrics in separate Notion databases. Give them distinct IDs and link metrics to goals with a relation. See the [brief contract](references/brief.md).
- The definition stages feed each other: each flow step names the requirements it serves, and each spec row names its requirements and flows. A requirement no flow or spec row uses is a gap to report.
- Where Notion is the human view, the database is often the truth in a team project. With `truth: human`, refresh the read-only repository copy for later stages.

## Changing approved requirements

Once a checkpoint of these stages has been passed, a new feature, a feature removed or put off, or any other change of scope goes by the `corthex` skill's change procedure. It starts again at stage `brief` and goes through every stage in order, writing each stage's difference from its approved version, or "no change" with the reason; no stage is skipped and the new design never starts at a later stage. In these stages that means:

- Each requirement, flow or spec row the change removes, defers or changes in meaning is listed with its ID, its approved text quoted and the reason, and asked about on its own. Approving the new design answers none of them, and one without its own answer stays as approved.
- A deferred item keeps its ID with the status `deferred`, the decision, the date to look at it again and its owner. A removed item keeps its ID with the status `removed`, the date and the decision.
- A bug whose fix needs a new or different requirement or flow is such a change.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). With a configured NEXUS server and unknown project status, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at startup, once daily where work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits. Prioritize explicit user work. Use claims and verify PR and checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. The NEXUS workflow's four local rules hold in every session, also in one without the hub.
