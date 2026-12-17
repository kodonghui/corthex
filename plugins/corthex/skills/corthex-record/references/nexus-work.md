# NEXUS work

This is the agent workflow for a project on the user's NEXUS server, with the `corthex-hub` skill installed. A project is on NEXUS when it is expected there, as the next paragraph says. On such a project NEXUS is every stage's default human view: the user reads each stage there, as the DDD board of `domain`, the ERD of `erd` and the sitemap of `wireframe` or as a list of its items or flow files, talks about the items and passes the checkpoints, while the AI writes the stage's text source, which NEXUS draws from the default branch. The hub's own skill and command help define its CLI. Use its installed `scripts/hub.py`, not a program in the current directory. Local stage work does not require the hub, a service token or a server.

Three sections need no hub and no token: Ask for a checkpoint, Tell the user where the work stands, and Walk a NEXUS server's pages in a browser. They hold in every session of a project that is expected on a NEXUS server, also in a session that cannot send. A project is expected there when the hub's `can-send` answers `expected`, which it does when the project's settings say `on_nexus` or the push list names the project, or when the user says so.

## Put a project on NEXUS

When the profile names a NEXUS server (`nexus.url`) and a project's settings have no `on_nexus` while the push list does not name the project, ask the user once, when the project is registered or first worked on, whether to put it on NEXUS. Recommend yes, and say in plain words what it means: from then on the project's stage sources and records on its default branch are sent to the user's own server, and every stage, its talk and its checkpoints are there. Ask nothing when the profile names no server, so that a user without NEXUS hears nothing of it.

- Write the answer in the project settings as `on_nexus`, `true` or `false`, so that it is asked once, also in later sessions and on other devices. A `false` keeps the project off NEXUS until the user asks again, and the stage contract's tools are then its human views.
- A yes in the user's own words for this project lets you add its name to the profile's `nexus.push`, after showing the change. Use the CORTHEX entry skill's settings script. One yes covers one project; never add another one with it. Its first push still has a yes of its own: once the default branch holds the project's work, show `push PROJECT --dry-run`, ask, and send it with `--first` on that yes, as Source annotations and sending says.
- The project's settings travel with its repository, but each device has its own push list. On a device whose `nexus.push` does not name a project whose `on_nexus` is `true`, `can-send` names `nexus.push` as missing: offer once to add the project on this device, and add it on a yes in the user's own words, after showing the change. Use the CORTHEX entry skill's settings script. A project that the server already holds needs no `--first` from this device.
- The token stays the user's own. When `can-send` names its variables as missing, say so in the one line of step 1 below; never set the token or ask for its value.
- A project whose repository has no default branch on a Git host yet cannot be drawn. Say so, and keep the stage contract's tools as its human views until it has one.

## At a session's start

After identifying the project, take these steps once per project in this session, from either the entry skill or the first stage skill reached. Carry the result in the session; changing stages does not repeat them. An explicit request to refresh work may read again.

1. Run `hub.py can-send PROJECT`. It contacts no server, sends nothing and needs no session label. Its answer gives `can_send`; `missing`, the names of the settings or variables that are not set, never a value; and `expected`, whether the project is expected on a NEXUS server.
   - `can_send` is true: go on with step 2.
   - `can_send` is false and `expected` is true: tell the user once in this session, in one line in their language, what is `missing` and that these are their own settings; when `missing` is only `nexus.push`, make that line the offer to add the project on this device, as Put a project on NEXUS says. Then continue the user's work. Say nothing again for this project, also when another skill starts.
   - `expected` is false: when the profile names a NEXUS server and the project's settings have no `on_nexus`, ask once as Put a project on NEXUS says. Otherwise say nothing, and continue local work.
   - The hub is not installed: read `on_nexus` in `.corthex/project.json` yourself. When it is `true`, the same one line names the hub as missing; when it is not set and the profile names a NEXUS server, ask once as Put a project on NEXUS says; otherwise say nothing.
   - The hub does not know `can-send`: it is older than these rules. Say so once, go on with the user's work, and follow that hub's own command help: it sends for a project in the profile's `nexus.push` with a configured `nexus.url`, takes no `--first`, `--if-due` or `--look-first`, and a checkpoint request's thing to look at first is then the last line of its text.

   Never set the token, in a profile, in a session's environment or in a repository, and never ask for its value. Change the address or the push list only on the user's word: an address that they give, and one project at a time as Put a project on NEXUS says, each shown before it is written. Never enable sending, register a new address or add a project to this list on your own.
2. Choose one stable session label without personal data. Use it in `--session` on `todo`, claims and writes. Keep the service credentials in the host's environment; never print them or pass them as command arguments.
3. At the start of work and after a source/record PR merge or checkpoint, fetch the configured default branch under the repository rules and synchronize that fetched commit before reading the to-do, once for this start/event. For a first send that the user already agreed to for this project, run `push PROJECT --dry-run` and `push PROJECT --first` under the hub and repository rules; the hub checks held-commit ancestry. If the first send is not approved, show the dry-run and ask once, continue local work while waiting, and honor any existing instruction to defer that question. Do not push a worktree commit or enable an automatic network hook. A missing token/server response does not stop local work.
4. Run `hub.py todo PROJECT --session SESSION --json`. It drains the project's outbox before reading. A kept write is pending delivery, not a received comment; report the hub's result accurately.
5. A missing space is empty: say nothing. With no token or no server answer, say once that comments may be waiting, and continue the user's work. Do not keep retrying or ask for a token merely to finish local work.
6. Give one short list if work is waiting: open comments oldest first; open discrepancies, warn before info; pending reflections without a PR before those in review; then checkpoints waiting for their record or withdrawal correction. Include waiting-for-user and taken counts. Each group's returned 50 entries are a page with a total, not proof that no more exist.
7. Do the user's explicit task first. Work through the available to-do afterwards, in that order. Never infer that a proposal or a discrepancy authorizes a different change.

## Show the work in NEXUS

On a project on NEXUS, NEXUS is where the user looks at the work, so point them there.

- When a session starts work on the project, give the project's address once: `<nexus.url>/p/<project>`, which opens at its current stage.
- Whenever you show the user a stage's work or ask about it, give the stage's address, `<nexus.url>/p/<project>/<part>/<stage>`, with `_` as the part of a project without parts, and `#item=<ID>` for one item. On the DDD board of stage `domain`, `#step=` with `1-b`, `2`, `3`, `4`, `5`, `6` or `7` opens Flow board; `7-b`, `8` or `9` opens Context view (the default). Earlier `8-a` and `8-b–9` links still open; `#item=CTX-###` opens that context card.
- NEXUS draws the default branch as it was last pushed. Branch work shows there once it reaches the default branch and is pushed, as Merge a draft before its checkpoint request says; until then, say that NEXUS does not show it yet, and show the draft in the session.
- The user's comments and passes in NEXUS come back through the to-do; take them up as the sections below say. A comment there is the user's word on the item, as in the conversation.
- NEXUS cannot edit yet. When the user or a team wants to move stickies, drag tables or hold a live workshop, do that part in the stage's tool from the stage contract, such as the Miro board on which stage `domain`'s steps run, and bring the result into the source, which NEXUS then draws.
- These addresses name the user's own server: give them in the conversation, the project's records and NEXUS itself, and ask before writing one into a file of a public repository.

## Read the to-do again

A session that can send reads the project's to-do again at these moments. A session that cannot send reads nothing, and says nothing again.

- Where a unit of stage work starts or ends, run `todo PROJECT --session SESSION --if-due --json`. The hub reads only when the session's last read is more than a day old; otherwise it contacts no server, and the result's `read` is false.
- Before each checkpoint request, run `todo` without `--if-due`, whatever the time of the last read. Answer the entries on the stage that you are about to ask for, or name them in the request as open.
- Before each merge of stage work, such as a stage's draft of documents or a pull request of a later stage, also without `--if-due`, as Take up a pass or a withdrawal says: the withdrawal of a pass that the work builds on shows only in a fresh read.
- While a checkpoint request waits, at the start of each turn, also without `--if-due`, as Take up a pass or a withdrawal says: the read before the request was fresh, so `--if-due` would not read again for a day and would miss the pass.
- After a read that follows the session's first, tell the user only what the result's `new` holds, and take it up as step 7 says. When nothing is new, say nothing about it.
- No answer from the server is said once, as in step 5, and the work and the checkpoint request go on.

## Take an entry safely

Read the full entry and the latest relevant stage source, using `show PROJECT ENTRY` for comments, proposals, reflections and checkpoints. The to-do/overview contains discrepancies; `show` does not accept `nd_` IDs.

- Before acting, run `claim PROJECT ENTRY --session SESSION`. A failed claim is never queued. If another session holds it, skip it; a lost session label does not grant a new claim. Do not invent a new label to evade a hold.
- Claims last 60 minutes from the session's last write on the entry. Renew through a claim or a successful write, and release when leaving the work open. User writes are not blocked by an agent's claim.
- A reported open PR holds a reflection or checkpoint for every session until it is merged or closed, even after 60 minutes. Do not take it or open a second PR. Read the PR and report its actual state only after checking it.
- Read a refusal's status and code. Do not turn `claimed`, a changed source or a withdrawn checkpoint into a blind retry. Offline writes retain their original ID/session for seven days; use the outbox, never manufacture a replacement ID.

## Comments and decisions

Reply on the comment when the discussion continues in the session. A reply that leaves a question open stays a reply. When the user's choice settles it, write their words, where and when they said them in the project's records. Change stage sources through a PR as the repository requires.

While that PR is open, reply with its link and leave the comment open. After the decision is written in the records or the source PR is merged, use `decide PROJECT COMMENT --link HTTPS_URL` to link the written decision; it closes the comment. For a fix discussed on a picture, use the pin rule and close it once the drawing shows the fix. A link is required and must not contain secrets or an email address. If the user answered outside NEXUS, include their exact words without changes using `--evidence-text-file`, with `--evidence-source-kind`, `--evidence-location` (item number or event ID) and `--evidence-at` (UTC `YYYY-MM-DDTHH:MM:SS.sssZ`). Supply all four together; never invent evidence. A matching answer can resolve the conversation; otherwise the owner can confirm closure. A closed unmerged PR requires another question to the user on the comment. Never claim an AI recommendation was the user's decision.

## Pins on a picture

A pin is a note on one spot of a stage's picture, such as a sticky of the DDD board or a part of a mockup screen, left by the user or by an AI that the user talked to. Pins come with a NEXUS server and a hub that know them, with the hub's commands to read and close them. Until then this section holds for comments on a picture's items, which the to-do lists and `decide` closes.

- Read the stage's open pins when you read its to-do, and before its checkpoint request. Take each one as Take an entry safely says.
- A pin that the user wrote is the user's request. In a pin that an AI wrote, only the words it quotes from the user are; the rest is a proposal.
- Fix the open pins of one picture where the stage's truth is, together in one pull request, and reply on each pin with the pull request's link: in the source, or in the human view and then its copy where `truth` is `human`, as the stage contract's sync says. Fix what the user asked; an AI's own proposal in a pin goes to the user first, as Propose a change says.
- A pin that changes an item that a passed checkpoint approved, or that conflicts with another pin or a recorded decision, is asked about on its own first, as the `corthex` skill's change procedure says. Fix the other pins meanwhile, and this one after the answer, in a pull request of its own.
- After the merge and the push that let NEXUS draw the fix, mark each pin handled: a comment with `decide PROJECT COMMENT --link HTTPS_URL` and the merged pull request's link, a pin with the hub's command for it once it has one. A pin that the current drawing does not settle stays open, with a reply that says why. Link the merge if it is on a branch NEXUS has yet to draw.

## Propose a change

A proposal puts a change on a stage's picture for the user to accept or reject, with the change and its reason. NEXUS has no field for another way. When you have another way worth weighing, write it inside the proposal's reason, as its last sentence, in the form NEXUS shows, in the user's language: `Other way: …` in English, `다른 방법: …` in Korean. The hub's own skill gives the command and what it checks before it sends.

## Reflect an accepted change

An accepted proposal authorizes preparing its described change. It does not authorize release, unrelated edits or overriding the project's permissions.

1. Read the project's reflection record before claiming. If its waiting reason still applies, leave the entry pending. Otherwise claim the reflection and use `show` to read its proposal in full. Check the approved target with the `corthex-build` branch rules. Read the affected items from the proposal's recorded document version. Check whether the proposed change still applies in the approved target's latest fetched source.
2. If the source still needs the described change and it still fits, make one source PR under the project's rules and report `reflect PROJECT EDIT opened --pr HTTPS_URL`. The report releases the claim and the PR holds the entry.
3. If the change is already drawn, use the full SHA of the snapshot containing it for `reflected --commit FULL_COMMIT`. On servers that require a linked PR, link the verified source PR if one exists. If a direct edit has no PR and the report is refused, link the verified snapshot in the related conversation. If the change is only on the approved target, link its source in the conversation. If it no longer fits the affected items, ask the user there and use `needs-user` if the server accepts that report. For an unresolved case, record its next action and waiting reason in the project record and release the claim. Check it again when the evidence or the user's answer changes.
4. Report `merged --pr HTTPS_URL` after verifying the merge and its approved target. If the target is another branch, reply with the merge link and record a next action to confirm the drawing once the change reaches the default branch. Report `closed --pr HTTPS_URL` for an unmerged closure; ask the user again unless a replacement PR was opened and reported. Never open a duplicate merely because another session's claim expired.
5. After the change reaches the default branch, send a fresh snapshot only within the existing server/project authorization and after the first-send confirmation below. Read back the drawing. If reflection is still pending, verify the snapshot commit that contains the change before reporting `reflected`. A queued write is not a redraw.

## Merge a draft before its checkpoint request

NEXUS draws the default branch, so a draft that waits on a branch cannot be seen there. For a project that is expected on a NEXUS server, a stage's draft is therefore merged before the user is asked to pass it, when the approved target is the default branch and the pull request contains only the stage's sources, as named by its contract, and its record. This holds in every session of such a project, with or without the hub.

1. Write the stage's record in that pull request as `in_progress`, with a next action that says that the stage waits for its checkpoint. A merged file is not a finished stage.
2. Verify the approved target using the `corthex-build` skill's branch rules. Once the project's checks pass, merge it into the verified default branch. Where the project's rules ask the user before a merge, ask once, or follow the user's standing answer.
3. Push the merged commit as the hub and repository rules say, so that NEXUS draws the draft. When NEXUS does not draw it yet, because the session cannot send, the project's first push waits for the user's yes (`--first`), the server refused the push or no server answered, say in the request's lines that NEXUS does not show the draft yet.
4. Only then make the checkpoint request. Use the verified merged source and follow [Ask for a checkpoint](#ask-for-a-checkpoint) to choose where to send it.
5. A change that the user asks for at the checkpoint, and any change after the pass, is another pull request. The stage stays `in_progress` until the user passes it, and the merged source stays in place.

- The default-branch draft merge and checkpoint request wait for the verified target, passing checks and any required merge permission.
- When the target is pending or differs from the default, include the `in_progress` record with the waiting next action. Run the stage's checks. Once the required checks for reviewing the draft pass, follow the project's review rules and request a checkpoint in the session against its verified source. That source can be in an open pull request. A pending target still holds the affected PR. Before merging an approved draft, compare its stage sources with the merge candidate. When the content matches, record both the approved and merged SHAs. When it changes, request approval of the new content.
- The pull request also changes code, settings or anything that a merge would release: this section does not hold, and the project's own rules for merging do. Split the draft's documents into a pull request of their own first, or make the request in the session and name in its lines what NEXUS does not show yet.
- The project is not expected on a NEXUS server: this section does not hold, and the project's own rules say when a draft is merged.

## Ask for a checkpoint

Use the project's current key layout for requests and links. Old keys remain readable until migration; a new-key project needs NEXUS support for snapshot 0.4. Never ask for a new-scope pass from a legacy approval.

A checkpoint request is what the user reads before passing a stage, so it has one form.

- Ask for one part's stage in one request, never for several stages. Stages that wait together get a request each, asked one at a time, the earliest stage first.
- Write at most ten lines and 1,200 characters in all, in the user's language and in plain words: what changes for the user, not how the work went. The detail stays in the stage's source.
- Name one thing to look at first, and only one. Describe the item, page, stage picture or list in words so the request reads clearly in a plain-text NEXUS comment. When it has an address, link it by title alongside the request in the session. In a hub checkpoint request, use the corresponding trace ID, HTTPS address or `stage` in `--look-first`. If the hub lacks that flag, keep the description and put the target ID or address on the last line.
- Ask the checkpoint's question alone. Another open choice gets a question of its own, with its recommendation and the other choices.
- A short answer that names no item, such as "all approved", answers one question at most: the request it replies to, when that message asked nothing else. It never passes several stages, or a stage together with another question in the same message, or a decision that another message asked or that is still to be asked. Where it could cover more than one, ask for an answer that names each, such as by number, as the `corthex-record` decision log says.
- For a stage of screens (the wireframe, integration and mockup stages, or a unit of stage `development` or `qa` that adds or changes a screen), show something that the user can press: the built screen, or a mockup that answers presses where nothing is built yet. A picture of a screen alone is not enough. The thing to look at first is then the address where it opens on the user's own phone or PC, or the named screen with its ID in parentheses and a line that says where its file is. Say at which widths and in which states you looked yourself, and which you did not.
- Use an address that needs no new permission and shows project data to nobody else: the project's own preview behind the same sign-in, an address in the session, or a file that opens by itself. Showing a screen releases nothing: a deploy that the project asks about first is still asked.
- Where nothing can be pressed yet, such as a sitemap with no screen drawn, say so in one of the lines and name the stage's picture first.

Make the request in the session and record the full SHA of the source being reviewed. Link the stage's NEXUS address for the review only when the drawing shows the same stage sources. Otherwise lead with the verified source link and identify any NEXUS address as the previous drawing. When the drawing matches and the session can send, also send the request through the hub as a comment on the whole stage: `comment PROJECT --stage STAGE [--part PART] --asks checkpoint --look-first ID|URL|stage`, with the same lines as its text and without `--item`. `--look-first` takes the item's trace ID, the `https` address, or the word `stage` for the stage's own picture or list. The hub checks the form before it sends, and says what to shorten or add. When NEXUS later draws the same stage content, read the to-do afresh and send the same unanswered request if it is neither open nor queued there. If the content changes, ask for approval of the new source instead. When the user already answered in the session, record that answer.

- `refused` with `read the to-do first`: the hub's read before the request brought entries that are new. Answer those on the stage, or name them in the request as open, and send it again.
- The remark `sent-as-reply`: the part's stage already had an open request, and the hub sent this one as a reply on it. A part's stage has one open request at a time.
- The remark `server-older`: the server does not know the new form yet, and the hub sent what that server takes. Nothing more is needed.
- The request waits in the outbox, the server refuses it, or the session cannot send: the request in the session stands. Do not reword it to get it through.

Once the request is made, wait for the answer. Start no work that depends on the pass, such as a later stage that reads this one; other work goes on. When the turn ends, end it with one line that says whose turn it is, the user's or the delegate's, in the user's language and with `address_as` for the user, and the request's verified review link. Where the session works under a coordinator, such as a worker in Orca, send the coordinator that line as well. Until NEXUS can wake a waiting session, say in that line, for a request sent to NEXUS, that a pass there takes effect when the user, or the coordinator, next writes to the session. Do not poll or schedule a wake-up for the answer: take it up when the next turn starts, as Take up a pass or a withdrawal says: from the user's own words in the session, from the delegate's answer for a delegated stage, or, where the session can send, from the to-do.

A stage whose checkpoint the user has delegated, as the `corthex` skill's stage contract says, is asked of the delegate in this same form, in the session or wherever the delegate is reached. It is not sent with `--asks checkpoint`, which asks the user. What a delegation never covers, such as the go/no-go of QA, is still asked of the user as above, and so is a checkpoint that falls to the user because the delegate cannot be reached or does not answer. Where these sections say that the user passes a checkpoint, the delegate passes that stage's. After the pass, leave one comment on the stage, without `--asks` and so without `--look-first`, whose text says who passed it and names one thing to look at first, so that the user can look at any time. A delegate never presses a pass in NEXUS, where the server records every press as the user's own: record the pass with the delegate's role in `--by` and in the `--checkpoint` text, since a record on the device keeps only that text, and without `--nexus`.

## Take up a pass or a withdrawal

A session that can send reads the to-do first at each of two moments: when a turn starts while its stage waits for a pass, and before each merge of stage work. It runs `todo PROJECT --session SESSION --json`, without `--if-due` whatever the turn's message says, since a pass or a withdrawal in NEXUS shows only in a fresh read, and `show` for the stage's checkpoint once the to-do lists one.

- **Passed.** For a NEXUS answer, compare the source from the checkpoint's document version (`version` in the current server's `show` result) with the source recorded for the request. If the version is unavailable or the stage content differs, ask for approval of the verified source in the session. Record a matching pass as Record the work and its checkpoint says, then start the work that waited for it, and say in one line what comes next.
- **Withdrawn**, before or after the pass was recorded: stop the work that started on it and go back to the stage, as the `corthex` skill's change procedure says under A pass withdrawn, and correct the stage record as Record the work and its checkpoint says.
- **Still waiting.** Say so in one line, and end the turn again with whose turn it is and the request's review link.
- An answer in the session, in the user's own words, counts the same as a press in NEXUS. Record it with where and when they said it, and send no press for it. Where the session can send and the record has a safe HTTPS link, for the open request use `decide PROJECT COMMENT --link HTTPS_URL --session SESSION --text-file ANSWER --evidence-source-kind KIND --evidence-location LOCATION --evidence-text-file ANSWER --evidence-at TIME`, with the safe link to that record and the exact answer in the file. The hub describes the source, location and UTC time formats; never invent evidence. Read the returned thread state: if it remains open, ask the owner to close that request in NEXUS. If the record has no safe HTTPS link, do not invent one; ask the owner to close the request after recording the answer. Verify it is closed before a later checkpoint request on that stage. When the session cannot send, keep the answer in its record and tell the user that a request already received remains open; one in the outbox may not have reached NEXUS. Reconcile a queued request after the next contact, then close it as above. A pending outbox write or a decision link alone does not close it, and no agent reports a pass as a user press.
- A delegate's answer, over its `reach` or the way the user named, is taken up the same way for a delegated stage and recorded as the delegate's, as Ask for a checkpoint says.

## Tell the user where the work stands

The user cannot see the work between checkpoints. Say each of these once, in the session and in the user's language. A notice asks nothing.

- A plan of tasks is agreed on its own, at stage `wbs`'s checkpoint: the plan gets a checkpoint request of its own, and no task of it starts before the user passes that checkpoint. The pass of an earlier stage, or of the design that the plan follows, does not agree the plan.
- When building starts (stage `development`), say so in one line: that building has started, the first task, and where the work shows.
- Each time a stage passes or a group of tasks ends, send one short notice: where the work stands, what changed for the user in at most ten lines, and one thing to look at first. When a checkpoint is due at that point, the stage's request takes the notice's place.

## Walk a NEXUS server's pages in a browser

A NEXUS server cannot tell a browser agent in the user's signed-in browser from the user: what the agent presses there is recorded as the user's own act. So every brief for a walk of NEXUS pages, in stage `qa` or elsewhere, carries these rules.

- A project is synthetic only when the brief names it as made for the test. Every other project counts as real.
- On a real project the walk only reads. It never makes a press that is the user's own: passing or withdrawing a checkpoint, accepting or dismissing a proposal, taking a recommendation, marking a comment answered, removing a project, or any other press that the page offers the user for deciding, sending or removing something. It leaves no comment and no reply there either, since the server would record them as the user's.
- Up to such a press the walk reports what the page offers, and stops. The acts themselves are walked on a synthetic project, on a server or in a space that holds no real project.
- A brief that names no synthetic project makes the whole walk read-only, and the report says so.
- After a press made by mistake on a real project, stop and report at once what it changed. Do not undo it yourself: taking it back is the user's act too.

## Record the work and its checkpoint

Write the stage's state, next action and checked findings in the same PR as the work. Use `status PROJECT STAGE --repository` for the first record; later calls update repository records automatically. For a configured part use `--part PART`: it writes `.corthex/stages/PART.json`; an unpartitioned project uses `.corthex/stages.json`. Never copy one part's state over another. The hub writes files only; the agent follows the repository's commit/PR rules.

- Keep `in_progress` until the user passes the required checkpoint. `done` requires completed stage work and its last human checkpoint. A file, a read receipt and permission to continue are not approval.
- A checkpoint records what the user approved (their words when given), `--by` as a role such as `the maintainer`, `--date`, and a safe `--where` link to the approval. No personal name or email belongs in the repository. Session approvals link to their record in the project's records.
- For a checkpoint passed in NEXUS, claim it first; include its `--nexus CHECKPOINT` ID. The hub links the checkpoint's stage page from this device's last `todo` or `push` against the server, without contacting it; when it has no such read, it records no link and you pass the link with `--where`. Once the PR is open, report `record PROJECT CHECKPOINT opened --pr HTTPS_URL`.
- Immediately before merge, use `show` to confirm the NEXUS checkpoint is still passed. A withdrawal means close the PR unmerged or remove that checkpoint. Report the actual merged/closed outcome. If the approved destination differs from the default branch, verify the merged record and link its commit as waiting to appear in NEXUS. Call it recorded in NEXUS only after it has been pushed and read back.
- A pushed withdrawn checkpoint produces `checkpoint-withdrawn`. Correct the repository record through a PR; never erase the server warning by pretending the checkpoint is passed.

## Source annotations and sending

Keep the stage's existing six-slot contract and source-of-truth direction. In stage `domain` preserve an existing explicit event timeline and its lane/place order in the domain source; do not infer one from a context table. In `erd` and `wireframe` name the glossary terms of the aggregates/read models each table or screen represents, or `terms: none`, and explicitly list the part's terms without a table/screen. The individual stage references give the forms the hub reads.

Once a source or record reaches the default branch, `push --dry-run` describes the snapshot from the latest fetched default commit. Before a project's first real send, show that description and obtain the user's confirmation, even if the project is already allowlisted. Existing approval applies only to its configured server and project. Then `push PROJECT --first` sends it: add `--first` only after the user's yes for that one project, never for several projects and never on your own. Without it the hub sends no first push and says that the push waits for the user's yes. A project that the user removed is a first push again. `push` never commits or opens a PR. Follow the held-commit result; divergence needs agreement before `--replace-held`. Do not expose a token, send to a redirect, delete a project or mark a checkpoint passed to make a sync succeed.

Removing a project from the server is the user's own act. `remove PROJECT` sends no removal: it shows what a removal would delete, with the open comments, open proposals, pending reflections and unrecorded checkpoints by ID, and gives the address of the project's data, where the user removes the project under their own sign-in. Show the user both. Offer to answer, reflect or record those entries first. Say that a removed project comes back only by a first push that the user agrees to, and, while the project is still in the push list, how to take it off the list. Never open that address to press the removal yourself. A server from before the design revision has no project's data yet: there `remove` shows that server's dry run instead, with the remark `server-older`, and gives no address. Until the server of the revision runs, the project cannot be removed: say so, and never remove it another way, such as with an older hub.


## Project approval categories

Apply the core's project settings rule before a NEXUS action: a valid project `ask_before` list replaces the profile list, including an empty list; invalid categories preserve the profile list. Read the complete list when the session context says it was shortened. Existing explicit user authorization still applies, and irreversible actions keep their confirmation boundary. A claim, accepted proposal or passed checkpoint does not remove that rule or authorize a different release/send/delete action.
