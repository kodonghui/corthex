---
name: corthex-screen
description: CORTHEX wireframe and mockup stages. Use when building or changing a sitemap or wireframes (SCR IDs), writing screen definitions (the screen specification) with their states (normal, loading, empty, error, permission and stale), copy and components, writing the project's design policy, or producing mockups and design tokens, including how many design candidates to make and when to fix one direction.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.49.0"
---

# Screens

This skill covers two stages. It drafts the screen structure and specification at wireframe; completion of the specification belongs to integration. Read the current stage reference, its required linked references and the product sources in its Inputs slot; skip unrelated procedures. Stage `mockup` also uses [design-tools.md](references/design-tools.md) when working in Figma or Claude Design.

| Key | Stage | Contract |
| --- | --- | --- |
| `wireframe` | Wireframe | [references/wireframe.md](references/wireframe.md), [references/screen-spec.md](references/screen-spec.md) |
| `mockup` | Mockup | [references/mockup.md](references/mockup.md) |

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

- A request to see screens while the product is still being talked through, before there is a brief, goes to stage 0 for a reference mockup. Follow the `corthex` skill's starting conversation reference and skip this skill's stage inputs.
- Write or update the screen definition before changing a screen's code. It is the project's screen specification, whatever the project calls it: with its copy and components, not only its layout.
- On the first screen task that finds no root `DESIGN.md`, follow the Rules file step in `corthex-uxui`. Carry a pending proposal through direction selection and approval.
- Draft the design policy's baseline alongside API, after the wireframe checkpoint; approve it before integration freeze even when mockup is skipped, and add the approved taste rules after the vote; see [design-policy.md](references/design-policy.md).
- Before making a stage `mockup` mockup, read and reconcile the actual sources from brief through integration. Keep an input/coverage record, not just a list of IDs. For an open visual direction, compare distinct methods in a blind vote, then freeze the chosen direction and tokens; follow [mockup.md](references/mockup.md).
- Stage `mockup` starts from a default base, IBM Carbon's design tokens with a CORTHEX layer of rounded corners, fonts and the colours of AI proposals, stages and stickies. [scripts/tokens.py](scripts/tokens.py) copies it into the project, writes CSS from it and finds colours outside it; see Default base in [references/mockup.md](references/mockup.md).
- A passing design check is not a screen review. Say which widths and states you actually looked at.
- A capture is not a screen either. A screen definition says what each region does when used, a mockup is a link to press, and every route of the sitemap wears the same shell; say what you used by hand and what only a script opened.
- For the craft inside a screen, use the `corthex-uxui` skill. Record the design experiment for a new design in the working screen brief. For a mockup, link that brief from the candidate comparison record as [references/mockup.md](references/mockup.md) says. Use names and numbers for parts, spacing, type and motion, and check the real render (line breaks, including Korean, contrast, target size and what the screen does when used). The project's tokens and screen definitions win over its numbers.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). With a configured NEXUS server and unknown project status, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at startup, once daily where work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits. Prioritize explicit user work. Use claims and verify PR and checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. The NEXUS workflow's four local rules hold in every session, also in one without the hub.
