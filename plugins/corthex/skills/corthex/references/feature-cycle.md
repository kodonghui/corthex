# Feature cycle

A project goes through its stages in one of two cycles, set by `cycle` in `.corthex/project.json` ([project.md](project.md)).

| `cycle` | Once per project | Once per feature |
| --- | --- | --- |
| `feature` | Stage 0, the starting conversation ([starting-conversation.md](starting-conversation.md)); 01 domain discovery; 02 PRD, which lists the features | 03 user flow to 13 presentation |
| `project`, or not set | Every stage, from 01 to 13 | None |

- Propose `feature` when a project is registered before any of its stages has started: each feature then reaches the user's mockup and release soon, instead of after the whole product has been designed. A repository whose stages are already under way is registered without `cycle`, so that its order stays as it is.
- A project without `cycle` goes through every stage once, as before, so an upgrade does not change the order of a project under way. Moving a project to `feature` is the user's choice: record it as a decision with the user's words.
- In any other form, `cycle` counts as not set, and the session says so once. Read `cycle` from `.corthex/project.json` itself, never from a summary of it such as a session-start context, which may leave it out.

## Stages and checkpoints

| Stage | Runs | Checkpoint in the arrangement below |
| --- | --- | --- |
| 0 Starting conversation | Once, before 01 | None: the transcript holds the user's own words, and stage 0 has no required parts |
| 01 Domain discovery | Once. A later feature that needs a new or changed context returns to it through a feature change | The user, once for the project |
| 02 PRD | Once. It holds the feature list; a feature that is not on it comes in through a feature change | The delegate, against the transcript: a feature, an order or a scope that the user did not decide in their own words in stage 0's transcript is product direction and goes up to the user |
| 03 User flow to 08 Screen states | Per feature | The delegate |
| 09 Mockup | Per feature | The user, for each feature |
| 10 WBS and 11 Development | Per feature | The delegate |
| 12 QA | Per feature, at the feature's release | The user: the go/no-go at the release gate |
| 13 Presentation | Per feature after its release, where the project uses it; a demo of several released features is one more run that names them | The delegate |

Who answers each checkpoint comes from the profile's `checkpoints`, as the stage contract says. Without that setting the user answers every checkpoint, in either cycle. The arrangement in the table keeps for the user only the pictures they must see and the release: `"user": ["01-domain", "09-mockup", "12-qa"]`, with a delegate for the documents, set in the user's own words as [profile.md](profile.md) says. The session that wrote a stage never passes it.

- For 01, offer the one-pass draft of `corthex-discover`'s ways of working when the user wants to look once: the AI drafts steps 1 to 9 and the user answers one checkpoint, after step 9. Mistakes in early steps are then harder to see, so say so when you offer it.
- At 09, the user looks at the mockup with data like the product's own: sample data shaped like the project's real records, with their fields, lengths and amounts, never placeholder text alone. Keep personal data and secrets out of the page, since NEXUS receives its whole text.
- A stage whose checkpoint the user does not answer is read to the user on request, as Reading a stage to the user says below.

## Features

- 02's feature list has one row per feature: its key, its name, what it is for, what is in and out of its scope, the features it depends on, its order and its status. The key is lowercase letters, digits and hyphens, such as `checkout`, and never `all`, which a requirement names when it holds for every feature. Each requirement names its feature.
- Cut each feature as a slice that the user can go through from its screen to its data, so that its mockup and its release show something whole. A feature too big for that is split into features of its own in 02.
- Features go through their cycle in the list's order, one at a time until the hub keeps features of their own: each stage has one record, and a part's stage one open checkpoint request. The next feature starts after the current one's release gate. While a feature waits for a checkpoint, nothing builds on the waiting work.
- Keep each stage's source where the stage contract or the project's `stages` puts it. In a folder source, such as 03's, a feature's items may sit in a file named by its key, such as `docs/03-user-flow/checkout.md`. In a one-file source, such as 04's `spec.md`, the feature's rows go into that file; to split it by feature, point the stage's `source` at a folder first. Each item traces to the requirements it comes from, and through them to its feature.
- A feature's status is one of `planned`, `in_progress`, `released`, `deferred` and `removed`. A deferred or removed feature keeps its row and its requirements' IDs, as Changing approved work says.

## Shared sources

In the feature cycle, 02 writes one product brief for the whole product; the feature list gives feature-specific goals and scope. The policy definition (02), the ERD (05), the API contract (06), the sitemap (07), and the design tokens and the frame that every screen shares (09) are one source each for the whole product, never one per feature. The policy definition stays live across releases; the policy change rules in [changes.md](changes.md) apply to later answers and changes.

- A feature changes a shared source as a difference from the version its last passed checkpoint approved: the items it adds, changes or removes, by ID. New items get new IDs, and a feature's documents name the shared items by ID instead of copying them.
- An item that an earlier feature's checkpoint approved, or that the shared tokens or frame hold, changes only through [changes.md](changes.md): each such item is asked about on its own, and it stays as approved until it has its own answer.
- The first feature's 09 sets the tokens and the shared frame. Later features use them; a change to them is a change to approved work for every feature that uses them.
- Before a feature's checkpoint, check the shared sources as a whole, not only the feature's part: no two features define the same table, operation or screen, and no item that an earlier feature relies on was changed without its answer.

## Records

- Keep one record per stage, as in a project cycle, and with parts one per part's stage. With parts, each part's 02 lists that part's features, and each part goes through its own list. To let the session-start context match a feature to its part, put each list under the 02 source in a part-named folder or file, such as `web/requirements.md` or `web.md`; an unassigned list needs a manual read. Start the stage's next action with the feature key and a colon, such as `checkout: review the mockup`, so the session-start context can identify the feature; an older record without that form needs a manual read. The context shows only validated feature and part keys and known stage IDs, not feature names or next-action prose. Read the PRD for names and the stage records for the full next actions. Name the feature in each checkpoint's text, such as `checkout: mockup passed`, so that each pass says which feature it belongs to. 02's feature list keeps each feature's status.
- When the next feature starts a stage that is `done` for the one before, set the stage's record back to `in_progress` with that feature in its next action. The record keeps the earlier feature's pass until this feature's own pass replaces it, so also record each pass with `corthex-record` in the project's records, with its feature, its words and its date.
- When the user asks where the work stands, report the stages that run once, then one line per feature: its current stage, its last checkpoint with the date, and the next action, from the feature list, the stage records and the records of each pass.
- The hub reads the feature list and requirements' `Feature` column for `req-without-spec`: planned, deferred and removed features do not produce that warning. Shared, unknown or ambiguous feature assignments remain checked, as do all of them in a project with parts whose list is not in a part-named folder or file; read those warnings against the feature list.
- Until the hub and NEXUS keep features of their own, NEXUS shows a project's stages in one row. When you give a feature's stage address, add `#item=` with one of the feature's items, and say that NEXUS does not show feature rows yet.

## Reading a stage to the user

A stage whose checkpoint the user does not answer is still the user's to read. When the user asks to go through one, such as "explain the PRD one item at a time":

- Read its items in order, in plain words and in the user's language, one at a time: what each says and why it is there, its name first, and its ID only when the user asks. Stop after each item for questions.
- On a project on NEXUS, give the stage's NEXUS address, and the item's with `#item=`, so that the user can look while listening.
- Reading passes nothing. What the user says about an item is a request for a change, taken up as a comment is in the NEXUS work reference; a change to an approved item goes through [changes.md](changes.md).
