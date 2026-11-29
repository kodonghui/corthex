# Changing approved work

Once a stage's checkpoint has been passed, its items are what the user approved. Later work that changes them goes by one of two procedures, whichever stage it starts in. The entry skill's note that a project may skip stages or start in the middle does not hold for either.

## Which procedure

| The work | Procedure |
| --- | --- |
| In a project whose `cycle` is `feature`, the cycle of a feature that 02's feature list already holds: its own flows, spec rows and later items, changing no approved item | Not a change: the feature's own cycle, from 03 ([feature-cycle.md](feature-cycle.md)). This row comes before the next; an approved item that the cycle changes goes by the next |
| A new feature, a feature removed or put off, a change of scope, a redesign or a merger with another product: anything that adds, removes, defers or changes the meaning of a requirement (REQ), a user flow (FL) or a spec row (SPEC) | [Feature change](#feature-change), below |
| The product does something other than an approved document says | The `corthex-build` skill's bug-fix procedure, in that skill's `references/bug-fix.md` |
| A bug whose fix needs a new or different requirement or user flow | Feature change |
| Work that changes no approved item, such as a refactor that keeps every behaviour | Stage 11 alone; the pull request says that no approved item changes |
| The user withdraws a checkpoint's pass | [A pass withdrawn](#a-pass-withdrawn), below |

When it is unclear which one applies, take the feature change and say why. Size is no reason to skip it: a small change goes through the same stages, with short results.

## Feature change

1. **Open the change.** Start a progress record of the change with the `corthex-record` skill: the request in the user's own words, where and when they said it, and the baseline, which is each stage's last passed checkpoint with its date and the commit or export it approved.
2. **Go through every stage from 01.** In order, from 01 domain discovery to 12 QA, and on to 13 when the project uses it, read each stage's approved items with its skill and write what the change does to them, as a proposed difference from the approved version: the items added, changed, deferred or removed, by ID. In stage 01 that is `corthex-discover`'s procedure for adding to an existing product, in which only the changed contexts go through the steps. A stage that does not change gets "no change" and one line of reason, written after reading its approved items, never assumed. Do not skip a stage because it looks unaffected, and do not start the new design at a later stage. A stage the project marks `skip: true` stays skipped and is listed as skipped, and a stage never done is listed as not started, with the inputs it would have given. New items get new IDs; an existing ID is never reused or renumbered. This pass proposes: the documents change in step 6, after the answers.
3. **List what the change takes away.** Collect every approved item that the change removes, defers or changes in meaning: requirements, flows, spec rows, tables, API operations, screens, tasks, decisions (DEC), and open pull requests with their branches. For each one give a readable name first, then its exact trace ID in parentheses or inside a titled source link, or the titled pull request link for a PR. Give its approved text quoted, where and when it was approved, what the change does to it and why.
4. **Ask about each item on its own.** Put the items from step 3 to the user in a message of their own, numbered for easy replies, each with a readable name, any evidence linked by its title, and the choices keep, change, defer or remove; a deferred item also needs a date to look at it again and an owner. Each item needs an answer that names it, such as "keep 1, defer 2 to March, remove 3" or "remove 1 to 5". Approval of the design or of a stage, or a yes to a message that also asks something else, answers none of them. An item without its own answer stays as it was approved. Record each answer as a decision (DEC) with the user's words, with the `corthex-record` skill. When an answer differs from the proposal, such as keeping an item the proposal removed, redo step 2 from the stage that owns the item before going on. Where the user has delegated checkpoints, "the user" in this step is whoever answers for the item: an item that the user approved in person, or that belongs to a stage the user answers, always goes to the user, and so does a decision in the user's words, an open pull request and any item that belongs to no stage. Any other item goes to whoever answers its stage's checkpoint, and a delegate's answer is recorded as the delegate's, never as the user's words, as the stage contract's Who answers a checkpoint says.
5. **Close or date pull requests and branches.** When the answers remove the work of an open pull request, close it then and there, with a comment that names the decision. When they defer it, write the date to look at it again and the owner on the pull request and in the change's record. No such pull request stays open without one or the other. Deleting a branch is a deletion: ask first.
6. **Change the documents stage by stage.** Following the answers, update each stage's source in order, from the first stage that changes, with its stage skill, its checks and its checkpoint, before the next stage uses it. Mark a deferred item `deferred` with the decision, the date to look at it again and its owner, and a removed item `removed` with the date and the decision; keep each ID. Each checkpoint's list of what was dropped or changed names the items answered in step 4 with their decisions, and asks only about items that are new since then.
7. **Close the change.** The change's record lists each stage's result, each item from step 3 with its answer and decision, and each pull request closed or dated, so that the user can later find what was dropped and why without asking again.

In a project whose `cycle` is `feature`, steps 1 to 5 read every stage from 01 with the approved items of every feature so far, the shared sources included. Step 6 then changes 01 and 02 as the answers say, and the feature that the change adds or changes goes through its own cycle from 03. An item of another feature that it changes is one of step 3's items.

## A pass withdrawn

The user can withdraw a checkpoint's pass at any time, in NEXUS or in their own words. The withdrawal takes effect at once, like a pause.

1. **Stop what started on the pass.** Stop the work that relies on the stage: a later stage that reads it, and the tasks and pull requests that build on it. Merge none of them meanwhile, and close or delete none either, since that waits for the user's answers as Feature change's step 5 says. Say on each open pull request that it waits for the stage again. A pull request that only records the withdrawn pass is handled as the NEXUS work reference says under Record the work and its checkpoint.
2. **Go back to the stage.** Set the stage to `in_progress`, with a next action that says it waits for the user. Set each later stage that passed on it back to `in_progress` as well, with a next action that names the withdrawn stage, until step 4 says whether it changes. Record the withdrawal with the user's words, where and when they said them, with the `corthex-record` skill.
3. **Ask what to change.** In one message, ask what the user wants changed in the stage, and list the work that started on the pass, each by name, with what was merged already.
4. **Change the stage, then ask again.** Change the stage as the answers say, and ask for its checkpoint again. After the new pass, compare each stopped piece of work with the stage's new version: work that the change touches goes back through its own stage, and the rest goes on, saying so.

Work built on the pass that has been released stays released: the withdrawal then opens a feature change, or a bug fix where the product does other than the new version says, as Which procedure says.

## At every checkpoint: what was dropped or changed

Every stage skill's checkpoint step does this, in a change and in first-time work alike.

- Compare the stage's source with the version its last passed checkpoint approved, by the commit or export that checkpoint recorded. List this stage's items that are now removed, deferred or changed in meaning, and the approved items of earlier stages that this stage should carry and does not, such as a requirement no spec row covers. Name each item in words first, then give its ID in parentheses or in a titled source link, its approved text, the change and the reason. Describe the decisions and open pull requests it touches and link them by title. Say "none" when there are none; at a stage's first checkpoint, compare only with the earlier stages.
- Ask about each listed item as a question of its own, before the checkpoint's question, as step 4 above says. Passing the checkpoint answers none of them. An item the user already answered, such as in a feature change's step 4, is listed with its decision and not asked again.
- Record the commit or export that the checkpoint approves, so that the next checkpoint can compare with it.
