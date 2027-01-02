---
name: corthex-discover
description: Use to prepare, run or read interviews with customers, staff or operators for a product (인터뷰 질문, 뭐 물어볼지), or review what happened when people tried a prototype or product (써 보게 했어). Use for event storming or domain workshops, alone or with a team, on a board such as Miro, or to review a domain's DDD board in NEXUS. Use to document bounded contexts, domain events, commands, aggregates, policies, read models, actors, a context map or a glossary before requirements. An interview or user-test request alone gets questions or findings. Domain work produces a domain design document with CTX and TERM IDs for later stages.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.52.0"
---

# Domain discovery

For an interview or user-test request, open [references/interviews.md](references/interviews.md) and pick the section that fits, "Staff who know the work", "Talks with possible customers" or "Watching people try it". If the request is only about the interview or test, give its questions or findings and stop there.

The domain stage's contract, ways of working, steps, checks and output template are in the reference file below. See [references/event-storming-board.md](references/event-storming-board.md) for the board's legend, layout and tools.

| Key | Stage | Contract |
| --- | --- | --- |
| `domain` | Domain discovery | [references/domain.md](references/domain.md) |

## How a stage runs

1. **Settings.** Read the stage's entry under `stages` in `.corthex/project.json`: `human` (where people look), `source` (the text in the repository) and `truth` (`source` or `human`, the side that wins when they differ). If there is no project file, use the `corthex` skill first. If the stage has no entry yet, propose the default human view that the stage's reference file names; when the user picks another, record the choice as a decision and write the entry with a `note`. On a project on NEXUS, NEXUS shows the stage whatever `human` names: give the stage's NEXUS address whenever you show its work ([references/nexus-work.md](references/nexus-work.md)).
2. **Inputs.** Read the inputs in the stage contract, with their trace IDs. Name each missing input and explain its impact. Ask for it when its answer could change the result. Otherwise record your assumption and continue. In a feature cycle, stages `user-flow` through `presentation` read the feature's inputs and the shared sources whole (`corthex` feature cycle).
3. **Outputs.** Write the outputs to `source` with the stage's trace IDs. Never reuse or renumber an ID; mark removed items as removed. On a revision, follow the `corthex` skill's `references/writing.md` on marking revised stage results.
4. **Checks.** Run the stage's checks. Report what passed, what failed and what you could not check.
5. **Sync.** Bring the human view and the source into line in the direction `truth` gives. When `truth` is `human`, refresh the source from the human view and do not edit the source directly. If this session cannot reach the human view through an MCP server, a connector or an API, work from a person's latest export: ask for a new export at the start and before each checkpoint, and give the date of the copy you used. With `truth: human`, hand over each change as steps a person can apply in the tool or as a file the tool can import, and report it as proposed, not as done, until a newer export shows it. With `truth: source`, a change is done once it is in the source: give the person the file or the steps for the tool, and report the tool as not yet updated until a newer export shows the change.
   In Notion, follow the `corthex` skill's `references/notion-database.md`: inline database first, one row per item, review outline only below it. Sort new views by row ID when present and omit the number column. Run the Notion check before reporting or checkpointing.
6. **Checkpoint.** Stop and ask its owner: the user, or the delegate that their `checkpoints` setting names for that stage (`corthex` stage contract). Before the pass question, list what the work drops or changes from earlier approvals: this stage's items removed, deferred or changed in meaning since its last pass, and approved items from earlier stages this stage should carry but omits, or say there are none. Name each item, give its approved text and reason, and include its exact ID in parentheses or inside a titled link. Ask about each unanswered item as a question of its own: passing the stage answers none of them. Without an answer it stays as approved. Record the commit or export the checkpoint approves. Silence, a read receipt or an edit is not approval. On a project on NEXUS, merge the stage's draft of documents and push it first, then ask with the stage's NEXUS address. Then wait for the answer; a withdrawn pass goes by the `corthex` change procedure.
7. **Record.** Record decisions and the next action with `corthex-record`. If the `corthex-hub` skill is installed, also record the stage's state there.

## Notes for this stage

- Start from the user's purpose in their own words, not from what is already built. Existing code and documents are material for the steps, not the goal.
- Run the steps in order and stop where the chosen way of working says. By default the AI drafts each step on the board, people correct it there, and the AI stops after steps 1-b, 7-b and 9. The optional step-by-step draft also stops after each other step for a short step note (at most two questions); these are not new checkpoints. A standing user preference can select this way without changing the core default.
- Copy the preceding frame for each new step through 7-b, with its own step title and one line of additions, in the board's chosen direction (down by default). From step 7-b through 9, fill the same context cards without copying them again; keep a dated capture at each step. In NEXUS these are the Context view.
- The steps run on a Miro board, also on a project on NEXUS: NEXUS draws a DDD board only once the contexts have their IDs, and it cannot be edited yet. Check before step 0 that the session has Miro's tools. Once the contexts have IDs, NEXUS draws the board step by step from the domain source, and checkpoint 3 and every later review happen there ([references/event-storming-board.md](references/event-storming-board.md)).
- A board is a picture of a conversation. Turn it into text, but keep its hotspots as questions, not as decisions.
- Put the earlier-approval list first and number its questions A1, A2 and so on. Permission to continue answers none of them. After that list, label the AI's confidence and use the three bundles in the reference: guesses, two or three questions and, at checkpoints 2 and 3, core aggregate rules. Record the human participation.
- Set the detail by context type; core contexts keep rule sources and Given–When–Then examples. For an addition to an existing product, use the changed-context procedure in the reference.
- Use the glossary's words in every later stage. When a later stage needs a new term, add it here first. Each term is the field's standard term; when one turns out to be a coined word, correct it here under its TERM ID instead of carrying it into later stages.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). With a configured NEXUS server and unknown project status, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at startup, once daily where work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits. Prioritize explicit user work. Use claims and verify PR and checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. The NEXUS workflow's four local rules hold in every session, also in one without the hub.
