---
name: corthex-present
description: "Use when preparing an overall CORTHEX stage 13 presentation or project demo: audience, evidence, script, five-column SCENE table, presentation path (Marp slides or an interactive HTML deck, a timed video or live demo) and full rehearsal. Not for designing deck screens (corthex-uxui), making videos or MP4s (corthex-video), or diagrams in documents (corthex-diagram)."
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.25.1"
---

# Presentation

This skill covers one stage. Its contract, steps, checks and output template are in the reference file.

| Key | Stage | Contract |
| --- | --- | --- |
| `13-presentation` | Presentation | [references/13-presentation.md](references/13-presentation.md) |

## How a stage runs

1. **Settings.** Read the stage's entry under `stages` in `.corthex/project.json`: `human` (where people look), `source` (the text in the repository) and `truth` (`source` or `human`, the side that wins when they differ). If there is no project file, use the `corthex` skill first. If the stage has no entry yet, propose the default human view that the stage's reference file names; when the user picks another, record the choice as a decision and write the entry with a `note`. On a project on NEXUS, NEXUS shows the stage whatever `human` names: give the stage's NEXUS address whenever you show its work ([references/nexus-work.md](references/nexus-work.md)).
2. **Inputs.** Read the inputs in the stage contract, with their trace IDs. Name any missing input and ask whether to go on without it. In a feature cycle, stages 03 to 13 read the feature's inputs and the shared sources whole (`corthex` feature cycle).
3. **Outputs.** Write the outputs to `source` with the stage's trace IDs. Never reuse or renumber an ID; mark removed items as removed.
4. **Checks.** Run the stage's checks. Report what passed, what failed and what you could not check.
5. **Sync.** Bring the human view and the source into line in the direction `truth` gives. When `truth` is `human`, refresh the source from the human view and do not edit the source directly. If this session cannot reach the human view through an MCP server, a connector or an API, work from a person's latest export: ask for a new export at the start and before each checkpoint, and give the date of the copy you used. With `truth: human`, hand over each change as steps a person can apply in the tool or as a file the tool can import, and report it as proposed, not as done, until a newer export shows it. With `truth: source`, a change is done once it is in the source: give the person the file or the steps for the tool, and report the tool as not yet updated until a newer export shows the change.
6. **Checkpoint.** Stop and ask its owner: the user, or the delegate that their `checkpoints` setting names for that stage (`corthex` stage contract). Before the pass question, list what the work drops or changes from earlier approvals: this stage's items removed, deferred or changed in meaning since its last pass, and approved items from earlier stages this stage should carry but omits, or say there are none. Name each item, give its approved text and reason, and include its exact ID in parentheses or inside a titled link. Ask about each unanswered item as a question of its own: passing the stage answers none of them. Without an answer it stays as approved. Record the commit or export the checkpoint approves. Silence, a read receipt or an edit is not approval. On a project on NEXUS, merge the stage's draft of documents and push it first, then ask with the stage's NEXUS address. Then wait for the answer; a withdrawn pass goes by the `corthex` change procedure.
7. **Record.** Record decisions and the next action with `corthex-record`. If the `corthex-hub` skill is installed, also record the stage's state there.

## Notes for this stage

- Every claim on a slide comes from a record, a test result or a demo the audience can see. Mark plans as plans.
- Choose Marp slides, an interactive HTML presentation or a timed video using the [path selection and checks](references/13-presentation.md#choose-the-path); keep the chosen path, engine and fallback tied to the scene table. Record the reason before any change; if the script has already been approved, ask its owner before changing the path or engine, wherever it was recorded. Rebuild and check the affected deliverables, and repeat the rehearsal if it already happened.
- Decide each slide's message and visuals with [slide-visuals.md](references/slide-visuals.md). After script approval, use `corthex-uxui` for deck screen implementation and checks. For timed media or MP4 use `corthex-video` with the [approved presentation handoff](references/13-presentation.md#video). The video skill requires an agreed scene document in the project records before making assets or rendering; link chapters to the approved SCENE IDs and keep the existing five-column table. This stage retains the messages, claims, path, SCENE table, rehearsal and checkpoint.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). When the profile names a NEXUS server and neither the project's settings nor the push list say whether the project is on it, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at the start, once a day where a unit of stage work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits; keep explicit user work first, and use claims and verified PR/checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. For a project that is expected on a NEXUS server, its rules for a checkpoint request, for telling the user where the work stands and for a browser walk of NEXUS pages hold in every session, also in one without the hub.
