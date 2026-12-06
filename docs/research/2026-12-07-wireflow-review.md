# wireflow-review: design analysis and ideas for CORTHEX

[한국어](2026-12-07-wireflow-review.ko.md)

- **Subject:** [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) (product name "XU Wireflow Review", skill v0.7.1)
- **Checked:** 2026-12-07 01:44 to 02:10 KST (server clock). Commit read: `094b1c6f12b0368d8e38e511cb66190bc9587eaf` (2026-11-30 12:01 KST, the last commit on the default branch `main`).
- **Nature:** a research report. No code in this repository was changed. The decision on how to take this candidate in, and the pull request plan, are in [External skills and tools: decision table and plan](../external-skills-plan.md).

## 1. Conclusion first

- **What it is.** An AI skill. The AI turns a planning memo or existing screens into one "flow JSON" file, and from that file a **clickable map of grey dummy screens (a wireflow)** is built as a single HTML file. A wireflow is a set of wireframes, which are screens drawn in a simple way, joined by arrows that show movement.
- **What it is for.** Before the design is decided, you press through the **paths that are easy to miss**, such as back, cancel and retry after a failure. Then you copy what needs fixing as **a prompt to paste to the AI as it is**.
- **Recommendation: (c) rebuild only the ideas as our own.** The repository has no license, so there is no right to copy its code, screens or font files, or to fork and distribute it (section 3). The way it works is simple enough to rebuild from CORTHEX's FL and SCR sources, and only then does it connect to our trace IDs.
- **Where.** First in the public `corthex` plugin at stage 08 (screen-state wireframes) and stage 12 (draft TCs), then in NEXUS (path overlay, several pins → one development prompt). Almost nothing goes into the personal plugin.
- **The five most valuable** (numbers from section 7):
  1. Join the stage 08 wireframes by their actions so that they can be pressed through (idea 1)
  2. A static check of the flow graph: broken links, unreachable screens, screens with no exit (idea 2)
  3. Copy several NEXUS pins as one "development request prompt" and split the status into two steps (ideas 9 and 10)
  4. Draft the stage 12 TCs from the transition list, and use the list as the common denominator of the mobile QA comparison experiment (ideas 21 and 22)
  5. Mark every screen as "from the plan" or "AI guess" and attach its open questions (idea 4)

## 2. What was checked, and how

This section holds facts and methods only. Estimates are marked `[estimate]`.

| What | How | Result |
| --- | --- | --- |
| Repository state | `gh api repos/JeongK7998/wireflow-review` | Created 2026-11-21, last push 2026-11-30, 30 stars and 5 forks, 1 contributor, 14 commits, `license: null` |
| Clone | `git clone` into a new empty folder. None of the repository's scripts was run | 83 tracked files |
| Read | In `.agents/skills/wireflow-review/`: `SKILL.md`, 2 files in `references/`, 2 in `scripts/`, and part of the engine and the viewer in `assets/`. In `release/`: `HOW_TO_USE.md`, `APPLY.md` and 2 READMEs. The example's description and flow JSON, and 3 files in the root `scripts/` | Section 4 |
| Skill ZIP | Listed only, with Python `zipfile` (not unpacked and not run) | `wireflow-review-v0.7.1.zip` holds 38 files, about 1.96 MB unpacked. Its SHA-256 equals the one in `release/SHA256SUMS`, and all 38 files are byte-identical to the repository's `.agents/skills/wireflow-review/` |
| Driving the example | Opened `release/example/pottery-booking.ko.html` in the server's `chrome-headless-shell` (Playwright build 1255) and sent real click and input events from a driver script written for this study. Window 1440×1000, then 390×844 | Section 5. 30 captures |
| Outside traffic | Intercepted every browser request, and blocked and logged anything outside `file://` | 0 requests to an outside host and 0 page errors in every run |
| Hosted demo | Status only, with `curl` | `https://jeongk7998.github.io/wireflow-review/example/pottery-booking.ko.html` answers HTTP 200 with 2,308,152 bytes, the size of the example file in the repository. It is an address that opens without installing anything |
| This document's diagrams | The three diagrams of the Korean version were checked with `corthex-diagram`'s `diagram-check.py` and rendered on the server with Mermaid 12.3.0 and 12.1.0, the versions that skill's `targets.md` gives for GitHub and Notion. Light theme in both versions, dark theme in 12.3.0. The diagrams of this English version, which differ only in their labels, went through the same check. The research folder holds only the 9 renders of the Korean version's three diagrams in three conditions, so the renders of the English diagrams could not be confirmed again when this document was moved into the repository. Figure 3 had the boxes with the thick border changed after it was rendered, and the changed figure was checked again with `diagram-check.py` only | 0 findings from the check in both languages. No word is broken in the middle and no line crosses a box's text. Lines that come from another lane cross a lane title in 4 places (② and ③ of the diagram in 4.1, ② and ③ of the diagram in section 6); the titles stay readable, so they were left |

These were not done. What this report says about them comes from reading the code and the documents.

- Running the repository's Node scripts (`check`, `build`, `serve` and `verify` of `wireflow.cjs`)
- The "connected preview", which uses the Codex CLI
- The independent verification with XState and Playwright
- Driving the English example and the Night Atlas example
- Touch on a real phone

The captures and logs are not in this repository. They are in a research folder outside it, and the folder's location is written in a private record (the folder holds 30 captures in `shots/`, the action log and the text of 2 copied prompts in `logs/`, the driver scripts in `driver/`, and 9 renders in `diagrams/`, the Korean version's three diagrams in three conditions). This repository is public, and this keeps another person's unlicensed screens out of it.

## 3. License check

| Where | Result |
| --- | --- |
| Repository root and every tracked file | No `LICENSE`, `COPYING` or `NOTICE` |
| GitHub API | `license: null`; `GET /repos/…/license` answers 404 |
| Front matter of the skill's `SKILL.md` | No `license` field |
| License text inside the repository | Only the OFL notices of 4 fonts (Inter, Patrick Hand, Gaegu, Noto Sans KR) |
| The author's own words | `release/README.ko.md`, line 84, says in Korean that the license for public redistribution of the skill's code and promotional material is "an item for the author to decide" |
| Descriptions of the 4 GitHub releases (v0.5.0 to v0.5.4) | No mention of a license |

What this means: GitHub's document "Licensing a repository" says that without a license the default copyright laws apply and "no one may reproduce, distribute, or create derivative works from your work". Section D.5 of the GitHub Terms of Service allows viewing and forking a public repository inside GitHub and nothing more. So **its code, CSS, example JSON, pictures and font files cannot be copied into our plugins, and a changed version cannot be distributed.** A fork is possible inside GitHub, but changing the fork and handing it out as our plugin meets the same problem. Whether a person may download it and try it in their own project is not settled in writing `[estimate: the author's README recommends installing it, but does not set the scope of the rights]`.

## 4. Design analysis

### 4.1 The whole flow

```mermaid
---
config:
  flowchart:
    wrappingWidth: 240
---
flowchart TB
  subgraph L1["① Build: AI agent"]
    BRIEF@{ shape: doc, label: "Planning memo,<br/>existing screens,<br/>routes" }
    AGENT@{ shape: fr-rect, label: "Agent writes<br/>the flow JSON" }
    FLOW@{ shape: cyl, label: "Flow JSON<br/>(*.flow.json)" }
    CHECK@{ shape: rect, label: "check:<br/>broken links,<br/>unreachable,<br/>no exit,<br/>path replay" }
    BUILD@{ shape: rect, label: "build:<br/>bundle into<br/>one HTML file" }
    HTML@{ shape: doc, label: "Single HTML<br/>viewer<br/>(offline)" }
  end
  subgraph L2["② Review: person, browser"]
    WALK@{ shape: rect, label: "Pick a path,<br/>press the<br/>dummy buttons" }
    REQ@{ shape: rect, label: "Write a change<br/>request beside<br/>the screen" }
    LS@{ shape: cyl, label: "Browser<br/>localStorage<br/>(requests, drafts)" }
    COPY1@{ shape: rect, label: "Copy pending<br/>requests<br/>to the chat" }
    EDIT@{ shape: fr-rect, label: "Agent edits<br/>the JSON, logs<br/>the request" }
  end
  subgraph L3["③ Hand-off to development"]
    COPY2@{ shape: rect, label: "Copy the<br/>development<br/>request prompt" }
    DEV@{ shape: fr-rect, label: "AI in the dev<br/>chat changes<br/>the real code" }
    DONE@{ shape: stadium, label: "Check in<br/>the real app" }
  end

  BRIEF e01@--> AGENT
  AGENT e02@==> FLOW
  FLOW e03@==> CHECK
  CHECK e15@-->|list of problems| AGENT
  FLOW e04@==> BUILD
  BUILD e05@--> HTML
  HTML e06@--> WALK
  WALK e07@--> REQ
  REQ e08@==> LS
  LS e09@==> COPY1
  COPY1 e10@--> EDIT
  EDIT e11@==>|original text<br/>and what changed| FLOW
  WALK e12@-->|pick applied<br/>items| COPY2
  COPY2 e13@--> DEV
  DEV e14@--> DONE
  %% legend: below

  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef doc fill:#fff9db,stroke:#e67700,color:#212529
  classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef llm fill:#fff0f6,stroke:#c2255c,stroke-width:2px,color:#212529
  classDef key stroke:#e03131,stroke-width:4px
  classDef write stroke:#e8590c,stroke-width:3px
  classDef read stroke:#1971c2,stroke-width:3px
  classDef pass stroke:#868e96,stroke-width:1.5px

  class DONE term
  class BRIEF,HTML doc
  class FLOW,LS store
  class CHECK,BUILD,WALK,REQ,COPY1,COPY2 proc
  class AGENT,EDIT,DEV llm
  class COPY1,COPY2 key
  class e02,e08,e11 write
  class e03,e04,e09 read
  class e01,e05,e06,e07,e10,e12,e13,e14,e15 pass
```

| Shape or line | Meaning |
| --- | --- |
| Document shape | One body of text: the planning memo, the HTML that is built |
| Cylinder | A store that is read again later: the flow JSON, the browser's storage |
| Rectangle | One action by code or by a person (checks included) |
| Rectangle with lines inside its border | Work done by an AI model |
| Rounded ends | The end of the flow |
| Thick red border | This tool's two key steps: copying a prompt |
| Thick orange line / thick blue line / grey line | Write to a store / read from a store / pass on without storing |

Figure 1. One flow JSON file is the source, and a person's request becomes a prompt twice: a prompt that changes the dummy and a prompt that changes the real app. This is the standalone HTML. In the "connected preview", which starts a local server, the server hands the change to the Codex CLI in place of the copy step in ② (read in the code, not run).

### 4.2 What it reads as input

- The user's **planning memo, existing screens and the app's routes**. `APPLY.md` tells the agent to ask for a short plan when there is none.
- The agent reads these and **writes the flow JSON by hand.** There is no separate converter; `SKILL.md` and `references/flow-model.md` are the rules for writing it.
- An image it is given goes into the JSON's `images` as a data URI, and the areas to press on the picture are written as `hotspots` in percentage coordinates.
- Installing is pasting two lines into the chat: the repository's address, and a request to apply this skill to my project. The agent downloads the ZIP and unpacks it under the project's `.agents/skills/`.

### 4.3 Data model

```mermaid
flowchart LR
  %% grammar: structure
  FLOW["Flow<br/>id, title, goal, device,<br/>start, entries, stages, vars"]
  SCREEN["Screen<br/>id, number, stage, origin,<br/>tone, end, brief,<br/>uxConditions, ui.blocks"]
  ACTION["Action<br/>id, label, to, kind,<br/>when, set, inc, validate"]
  SCEN["Path<br/>(scenarios)<br/>steps: action →<br/>expected screen,<br/>expected variables"]
  PROP["Proposal<br/>(proposals)<br/>finding, changes:<br/>replace an action"]
  DEC["Open question<br/>(decisions)<br/>screen, question"]
  REVIEW["review"]
  RQ["Requirement<br/>(requirements)<br/>origin, expected,<br/>suggestedScreens"]
  AUDIT["Browser check<br/>(audit)<br/>journeys, recovery,<br/>fixtures, explore,<br/>testMode"]
  CR["Change request<br/>(changeRequests)<br/>id, screen, action,<br/>text, applied"]
  FLOW --> SCREEN --> ACTION
  FLOW --> SCEN
  FLOW --> PROP
  FLOW --> DEC
  FLOW --> REVIEW
  REVIEW --> RQ
  REVIEW --> AUDIT
  REVIEW --> CR
```

Figure 2. What the flow JSON holds. An arrow means "contains". The IDs of screens, actions and proposals are fixed IDs made of lower-case letters, digits and hyphens.

| Question | This tool's answer (sources: `references/flow-model.md`, `assets/engine.js`) |
| --- | --- |
| Screen | `screens[]`. A fixed `id` and a display number `number` (for example `02.03`), a feature group `stage`, a source `origin` (`source` for the plan's own text, `inferred` for an AI guess), a mood `tone` (normal, success, error, pending), and `end` for a final screen. Inside a screen only set blocks are used (`visual`, `rows`, `input`, `select`, `toggle` and others) |
| A screen's states | Two things are mixed. An empty result or a failure is drawn as **a screen of its own** (`search-empty`, `payment-error`), while input and selection values travel as **variables** in `vars`. An action has `when` (the condition for showing it) and `set` and `inc` (the values it changes) |
| Path | `scenarios[]`. A start screen, initial values, and for each step an assertion: "press this action and you get this screen and these variable values". For a person it becomes numbered arrows and step guidance; for the check it is a script to replay |
| Question | `decisions[]`. An undecided policy question attached to a screen. The verification panel counts it as "needs a planning decision" |
| Requirement | `review.requirements[]`. One for each behaviour that can be observed, with `origin` separating the plan's requirement from an AI assumption. When the target is undecided, candidate screens go in `suggestedScreens` |
| Proposal | `proposals[]`. **The first dummy keeps the broken current flow as it is**, and the repaired link is kept apart as a proposal. The same path is run before and after the proposal to compare (`check --with ID`) |
| Change request | `review.changeRequests[]`. Required: `id`, `screen`, `text` (the original words) and `applied` (what actually changed) |

These are counts from the flow JSON of the example (booking a pottery studio, in Korean).

- 16 screens, 5 feature groups, 21 variables
- 39 actions. 3 of them have their target left empty on purpose
- 7 scenarios, 3 proposals, 2 open questions
- Browser check: 1 journey (27 steps) and 11 recovery checks

All 16 screens of this example are `origin: inferred`, and its requirement list is empty. The requirement list is used in the Night Atlas example (8 screens, 7 requirements).

### 4.4 Three layers of checks

| Layer | Where it runs | What it looks at | What it needs |
| --- | --- | --- | --- |
| Model check `check` | A Node command | Broken links (`missing-link`), screens that cannot be reached from the start (`unreachable`), screens with no way out to completion or back (`no-exit`), and failed scenarios (`scenario-failed`). Exit code 1 while problems remain | Node.js 18 or later |
| In-page check | A script inside the open HTML | Presses the buttons that were really drawn to check journeys, recovery and representative states, and counts each action as pass, problem, unverified or needs a planning decision. With `explore: true` it walks up to 256 states | A browser only |
| Independent verification `verify` | Node + Playwright + XState | Builds a state graph from a planning baseline `*.plan.json` that is **written apart from** the dummy, and compares it in a real Chromium. At most 256 states and 4,096 transitions | Node.js 20 or later, `playwright` 1.65.1, `xstate` 5.33.4 |

One sentence of the independent verification document shows the intent of the design. In translation from the Korean: "If the expected behaviour is generated from the implementation, the difference between the implementation and the plan is hard to find." That is why the file of expected behaviour is kept apart from the dummy.

### 4.5 How a change request becomes a reproducible prompt

A request changes state in this order. The words in bold and in quotation marks are translations of the Korean text the example showed on screen.

1. You write in **Change request** beside a screen and save ("waiting to be applied to the wireflow"). These are saved with the text.
   - A random Request ID, and the screen's ID and number
   - The screen size (for example `390 × 844 CSS px`)
   - **The state values at that moment** (the class, date, number of people, search term and so on that were chosen)
   - The source mark (whether the screen is an AI guess)
   - For a request made with **Add to the AI change request** from a problem item in the verification panel: the action ID, the steps to reproduce, and the dummy's check criterion with the actual result
2. **Copy pending requests to the chat** turns these into one prompt. Its first line is the instruction to the agent: apply the requests, write each Request ID with the original text and what was applied in `review.changeRequests`, and build the same HTML again.
3. When the agent changes the JSON by the fixed IDs and builds again, the open page reloads itself and the request becomes "applied to the wireflow". The viewer matches the requests stored in the browser with the JSON's records by the same Request ID. (Step 3 is what the documents and `viewer.js` say; it was not run with an agent attached. That applying a proposal inside the dummy leads to the same state was confirmed by pressing.)
4. Choosing applied items and pressing **Copy the development request prompt** gives a second prompt. Its first line asks to apply the changes below to the real app's code and to test the related behaviour, and each item carries its original text and "what was applied to the wireflow".
5. After sending it to the development chat, the person presses **I sent it to the development chat**, and the item becomes "development request delivered". This tool does not check whether the real app was changed.

This is the skeleton of a development request prompt that was really copied (read from the clipboard after applying one proposal; the original is in Korean and 473 characters long, and is translated here).

```text
Apply the changes below to the real app's code and test the related behaviour.
<flow title> · screen change requests
Flow file: <repository path of the flow JSON>
Flow ID: <flow ID>

1. [02.03] <screen title> (<screen ID>)
Request ID: <request ID>
Action ID: <action ID>
Change request: <the person's original words, or the proposal's title and reason>
Applied to the wireflow: <action name> → <number and title of the target screen>
<JSON of the changed action: id, label, to, set>
```

There are four reasons it is "reproducible".

- **Fixed IDs.** Screens, actions and requests all have IDs, so the prompt points at `clear` on `search-empty`, not at "that button".
- **The original words and the result as a pair.** What the person said travels with what really changed in the dummy. The AI on the development side receives a **confirmed result** as its scope, not words.
- **State and order included.** A request made from a problem holds the order of clicks and inputs from the start screen, with the expected and the actual result (17 steps in the example).
- **The path of the source file.** The prompt names the path of the flow JSON and the flow ID, so the receiver opens the same source.

There are weak links too. Pending requests live only in the browser's `localStorage`, so they are not seen from another device or another address (the document says "Browser storage is scoped to the preview URL"). "Delivered to development" is only a mark that a person presses.

### 4.6 What is done well, and what is weak

Done well

- It **shows the broken current flow first, and lets the repaired version be switched on and off**. The reviewer meets the problem in person, then presses through the proposal again with the same input.
- It carries the difference between **the plan's requirement, an AI guess and an open question** all the way through screens, requirements and prompts.
- The default font is a handwriting font and the screens are grey dummies, so there is **little chance of taking them for a finished design** `[estimate: the documents do not state the intent]`.
- The result is **one HTML file** and sends nothing outside (measured: 0 outside requests).
- The verification panel counts **unverified** apart from "pass". When an earlier step stops, the later assertions stay unverified.
- A test mode shows that the check catches errors planted on purpose (the example plants 2 errors in the cancel pop-up).

Weak points and risks

- **No license** (section 3), 16 days old, 1 contributor. It went from v0.5.0 to v0.7.1 in 4 days, and the GitHub releases (up to v0.5.4) do not match the ZIP inside the repository (v0.7.1).
- **The AI writes the flow JSON by hand.** Nothing connects it to the planning document, so nothing catches a difference between the two. Requirement IDs hold only inside this file.
- A screen's states are split between "a screen of its own" and "variables", and there is **no set list of states** such as loading, no permission or stale data. Nothing connects them to API responses either.
- One example HTML is 2.3 MB. In the ZIP's list the 4 font files add up to about 1.47 MB, so embedding them is a large share of it `[estimate: the share inside the HTML was not measured]`.
- The connected preview is **for the Codex CLI only** (it runs `codex exec` in a read-only sandbox). In Claude Code only copy and paste works.
- The viewer is made for wide screens. At a 390px window nothing overflowed sideways, but the overview shrinks to 11% and the tool buttons are 29 to 30px high, small for a finger (measured).

## 5. What pressing through it showed

The Korean pottery studio booking example, headless Chromium, real click and input events. It was not pressed by a hand or by touch, and no window appeared on a screen. A capture number is the leading number of a file name in the `shots/` folder. Button names are translations of the Korean labels.

| What was tried | Expected | Actual | Capture |
| --- | --- | --- | --- |
| First open | The whole map shows | 16 screens in 5 groups, zoom 20% | 00 |
| Choose the path "first use · booking complete" from the ⋯ menu | Only that path is emphasised | A border on the buttons to press, numbers 1 to 7 and button names on the arrows | 01, 02 |
| First screen → settings → **back** | Back to the first screen | Returned to `welcome` | 03 |
| Pick the 28th, 16:00 and 2 people in the schedule, go on, then **confirm** without the required input | Blocked | Stayed on the booking details screen | 06 |
| Enter name, email, memo and consent, press **back**, then go forward again | Values kept | The schedule (the 28th, 16:00, 2 people) and the four inputs were unchanged | 07 |
| Open the payment confirmation pop-up and **close** it (cancel) | Back to booking details, values kept | As expected. The pop-up showed a calculated amount of 76,000 won (for 2 people) | 08 |
| **Reproduce a payment failure** (mock input at the bottom) | The failure screen | The failure screen, with the same schedule, people and amount | 09 |
| **Retry the payment** on the failure screen | (the example leaves this broken on purpose) | No move; a notice that the link is broken, "path needs checking" and **Show the proposal** at the bottom, and one open question | 10 |
| Show the proposal → **Apply the proposal** → retry | Back to payment confirmation with the same booking | The payment confirmation pop-up, values unchanged. Pay → booking complete | 11, 12, 13 |
| My bookings → details → cancel pop-up → **close** | (left broken on purpose) | Stopped, with a notice of the proposal | 14 |
| **Flow verification** panel (before applying anything) | A summary and items | "20 pass · 4 problems · 16 unverified · 4 need a planning decision". Scope: 4 of 7 scenarios, 0 of 1 whole journeys, 74 of 78 screen actions run passed, 39 of 39 model links compared, 9 of 11 exceptions and recoveries | 20 |
| Press the problem item "Retry the payment" | The path and the steps to reproduce | A 16-step path drawn with numbers on the canvas, and in the panel the criterion, the actual result and 17 lines of steps to reproduce | 21 |
| Open **Planning grounds** (the no-search-results screen) | That screen's intent | A mark saying the AI added the screen, one sentence of planning intent, and two lines of conditions and branches | 22 |
| Write and save a **change request** → the list → **Copy pending requests to the chat** | A prompt | 1,461 characters on the clipboard. 2 requests, each with a Request ID, screen size, state values and source mark | 23, 24 |
| After applying a proposal, the list → **Copy the development request prompt** → **I sent it to the development chat** | A second prompt and a status change | 473 characters on the clipboard, and the item became "development request delivered" | 25, 26, 27 |
| **Save the flow JSON** | Download the changed JSON | `…-reviewed.json`: the applied proposal is recorded in `changeRequests` and the action is replaced; 2 proposals remain | - |
| The situation to try, "payment failure · retry" | Step guidance | "Step 1 of 3 … press 'Reproduce a payment failure'" | 28 |
| **Test mode** (switched on with one proposal, the search reset, applied) | The prepared errors are detected | 3 problems: retry the payment, cancel the booking, close the booking cancellation. Test mode changes two actions of the cancel pop-up, close and cancel (`audit.testMode` in the example's flow JSON). "Close the booking cancellation" was already a problem in the list taken before the proposal was applied, and the count went from 2 before test mode to 3 after. So the one newly caught by test mode is taken to be "cancel the booking" `[estimate: the run record does not name the 2 problems just before]` | 29 |
| Device size, tablet landscape | The frame changes | A 1024 × 768 frame | 30 |
| A 390 × 844 window | Whether it can be read | No sideways overflow, overview at 11%, 45% when a screen is selected | 31, 32 |

Not pressed: zoom with the mouse wheel and pan by dragging, layout editing (an experimental feature), changing the font, closing a pop-up with Escape, moving with the keyboard alone, and "apply to the wireflow" in the connected preview.

## 6. Compared with CORTHEX

Documents read, under `plugins/corthex/skills/`: `corthex-define/references/03-user-flow.md`; `corthex-screen/SKILL.md` with `references/07-sitemap.md`, `08-screen-states.md`, `09-mockup.md` and `nexus-work.md` (the part on pins); `corthex-build/references/12-qa.md` and `interaction-walk.md`; the header of `corthex-uxui`'s `scripts/interaction-check.py`; and `corthex/references/stage-contract.md` (0.18.0, commit `cb9b1d1`).

| CORTHEX stage | What we already have | Where this tool overlaps | What we do not have |
| --- | --- | --- | --- |
| 03 user flows (FL) | A Mermaid diagram for each flow, with REQ and SCR IDs on the steps. Checks: every branch of every decision, and the failure paths | Its `scenarios` are our flows, and it has the same rule that failure and recovery must be drawn | A flow is a **picture** and cannot be run. There is nowhere to write "does the value stay when I go back". Broken links and missing exits are found by eye (`diagram-check.py` reads only the grammar) |
| 07 sitemap (SCR) | `sitemap.yaml`: the screen tree, routes, access rights and the flows that pass through. Three views: board, list and slides | It gathers screens into feature groups and shows them on one sheet | **A view that lays one flow's path over the screen map.** Our board is a parent and child tree, and movement is in the stage 03 diagrams |
| 08 screen states | Screen definitions (six states, response → state, each action's result and failure, behaviour by region) and one page of grey wireframes by state | Grey dummy screens, empty and failure states, and the planning intent and conditions of each screen | The wireframes are **separate sheets by state** and cannot be pressed from one to the next. No value travels between screens. Nothing switches between the current behaviour and a proposed change to compare them |
| 09 mockup | "A mockup is something you press", tokens, two candidates, and behaviour measured with `interaction-check.py` | A result that can be pressed, handed over as a link | The least overlap. This tool is work **before** stage 09. Still, the `corthex.ai` token that colours an AI suggestion is the same thought as its "AI guess" mark |
| 12 QA (TC) | One arrow of stage 03 is one transition, a TC for each transition, five status values, and a walk report that says "N of M transitions" | Journey and recovery checks, counting unverified apart, and coverage numbers for actions and links | TCs **cannot be drawn from a machine-readable transition list** (a person or an agent reads the Mermaid arrows and writes them). Fault injection, which checks that the walk tool catches defects |
| NEXUS | A view for each stage, comments, **pins** left on a point of a picture, checkpoints and to-dos. The agent rule "the open pins of one picture are fixed together in one pull request" | A pin stands where its per-screen change request stands | Whether a pin automatically carries the screen ID, the action ID, the state values and the screen size `[estimate: it does not. This repository's documents do not list a pin's stored fields, so the product repository must be checked]`. A way for a person to copy several pins as **one development prompt**, and the two-step status "applied to the source / delivered to development". The hub has no pin command yet either (`nexus-work.md`: "once it has one") |

There are also things it lacks and we have.

- A system of trace IDs (REQ → FL → SCR → TC)
- Six states and how they answer API responses
- Access rights, routes and the shell, design tokens
- The walk rule that someone other than the maker walks the product
- The record of checkpoint approvals

### Where each part goes

| Where | What goes there | How it meets the repository's rules |
| --- | --- | --- |
| `corthex-screen` (08) | Build links between frames from the action table of the screen definition, so that `wireframes.html` becomes **a page you walk by pressing**. Choose one flow to emphasise its path. A source mark and open questions on every screen | The generator must be rewritten to fit the rule that scripts use the Python standard library only. Its Node, Playwright and XState cannot go into the core plugin |
| `corthex-define` (03) | Read the transition list from the flow diagrams and check for broken links, unreachable screens and screens with no exit. One line of checks for each journey: "missing input, failure, cancel or back, retry, and whether values stay" | `diagram-check.py` already reads Mermaid, so the check can sit beside it `[estimate]` |
| `corthex-uxui` | The behaviour of the walkable wireframe page itself (zoom and pan of the canvas, the side panel, showing the frame size) is already in sections 2, 3 and 6 of `references/interaction.md` (scrolling, zoom and pan of pictures, preview frames). What is new is little more than a rule for dummy rendering that shows "this is not the design yet" | The in-page check stays one JavaScript file with no dependencies that only reads |
| `corthex-build` (12) | Draft TCs from the transition list, and the steps to reproduce a failed walk in the BUG file format | The hub reads the `test-plan.md` format, so the format stays and only rows are filled |
| NEXUS (product repository) | Path overlay on the stage 07 view, context attached to pins automatically, several pins → copy as a prompt, a two-step status | If the hub's snapshot format or page template changes, a linked product pull request and a compatibility check are needed |
| Personal plugin | No more than a personal template that writes Orca work orders on the same skeleton | Not content for the public plugin |

```mermaid
---
config:
  flowchart:
    wrappingWidth: 240
---
flowchart TB
  subgraph S1["① CORTHEX sources that exist"]
    FL@{ shape: doc, label: "03 user flows<br/>(FL, Mermaid)" }
    SM@{ shape: doc, label: "07 sitemap<br/>(SCR, YAML)" }
    SD@{ shape: doc, label: "08 screen<br/>definitions<br/>(states, actions)" }
  end
  subgraph S2["② To build (proposal)"]
    GEN@{ shape: rect, label: "Extract the<br/>transition list<br/>(Python)" }
    TR@{ shape: cyl, label: "Transition list<br/>(FL, SCR,<br/>action, target)" }
    CHK@{ shape: rect, label: "Graph check:<br/>broken,<br/>unreachable,<br/>no exit" }
    RPT@{ shape: doc, label: "Problem list" }
    WF@{ shape: rect, label: "Wireframes<br/>you walk<br/>by pressing" }
    TC@{ shape: rect, label: "Draft<br/>the TCs" }
    PLAN@{ shape: doc, label: "Stage 12<br/>test-plan.md" }
  end
  subgraph S3["③ Human review"]
    PIN@{ shape: rect, label: "Pin on a screen<br/>(IDs and state<br/>values attached)" }
    PR@{ shape: rect, label: "Copy as one<br/>development<br/>prompt" }
    CP@{ shape: stadium, label: "Checkpoint" }
  end
  FL f01@--> GEN
  SM f02@--> GEN
  SD f03@--> GEN
  GEN f04@==> TR
  TR f05@==> CHK
  CHK f11@--> RPT
  TR f06@==> WF
  TR f07@==> TC
  TC f12@--> PLAN
  WF f08@--> PIN
  PIN f09@--> PR
  PR f10@--> CP
  %% legend: below

  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef doc fill:#fff9db,stroke:#e67700,color:#212529
  classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef key stroke:#e03131,stroke-width:4px
  classDef write stroke:#e8590c,stroke-width:3px
  classDef read stroke:#1971c2,stroke-width:3px
  classDef pass stroke:#868e96,stroke-width:1.5px

  class CP term
  class FL,SM,SD,RPT,PLAN doc
  class TR store
  class GEN,CHK,WF,TC,PIN,PR proc
  class WF,CHK key
  class f04 write
  class f05,f06,f07 read
  class f01,f02,f03,f08,f09,f10,f11,f12 pass
```

| Shape or line | Meaning |
| --- | --- |
| Document shape | A stage source that already exists, and a document that is produced |
| Cylinder | New intermediate data (the transition list) |
| Rectangle | An action to build (checks included) |
| Rounded ends | The end of the flow |
| Thick red border | The two things to build first (the first piece in section 8) |
| Thick orange line / thick blue line / grey line | Write / read / pass on |

Figure 3. A proposal (none of this exists yet). The difference from that tool is that the AI does not write a new flow JSON; the **transition list is drawn from the FL, SCR and screen definitions that already exist**. That keeps one source and keeps the trace IDs connected. The thick red border marks what section 8 names as the first piece: the walkable wireframes and the graph check. The [plan document](../external-skills-plan.md) takes the transition list and the graph check as its new pull request candidate 5 and keeps the walkable wireframes as a plan after it.

## 7. Ideas for use

Every difficulty is an `[estimate]`. Low: only documents and templates change. Medium: one script and its tests. High: several repositories or a server change together.
The real screens of the product projects under way were not read in this work, so where each project would use an idea is an `[estimate]`. This public document does not name those projects; it describes them by their nature.

### A. Reviewing CORTHEX stages

| # | What | Stage | Difficulty | Where |
| --- | --- | --- | --- | --- |
| 1 | Join the per-state frames of the stage 08 wireframe page by their actions, so that one flow can be walked by pressing from start to end | 08 | Medium | Public `corthex-screen` |
| 2 | A static check of the flow graph: broken links, screens that cannot be reached from the start, and screens with no way out to completion or back, in one command | 03, 07 | Low to medium | Public `corthex-define` |
| 3 | On a feature change, "the current behaviour first, the change switched on and off": press through the stage 08 table of kept, changed and dropped as a before and after comparison | 08 (change procedure) | Medium | Public `corthex-screen` |
| 4 | Mark each screen and requirement as "from the plan" or "AI guess", and attach open questions to screens. Draw the question list of a checkpoint request from them | 03, 08, checkpoints | Low | Public, NEXUS |
| 5 | Lay one flow's path over the sitemap board as numbered arrows | 07 | Medium | NEXUS |
| 6 | One line of recovery checks for each journey: missing input, failure, cancel or back, retry, and "does the value stay" | 03, 12 | Low | Public (documents only) |
| 7 | Count each requirement in the hub summary with four values: pass, problem, unverified, needs a planning decision | 12, hub | Medium | `corthex-nexus` hub |
| 8 | Fault injection: on a copy broken on purpose, first confirm that the walk tool and the tester catch the defect | 12 | Medium | Public `corthex-build` |

### B. Change requests and prompts

| # | What | Stage | Difficulty | Where |
| --- | --- | --- | --- | --- |
| 9 | When a pin is left, store the screen ID, the action ID, the screen size and the state values of that moment with it automatically | Reviews at 08 and 09 | Medium | NEXUS |
| 10 | Copy several chosen pins as one development prompt. Split the status into "applied to the source" and "delivered to development" | 09 → 11 | Medium | NEXUS, hub |
| 11 | A template that writes Orca work orders on the same skeleton (source file, IDs, original words, confirmed result) | Every stage | Low | Personal plugin |
| 12 | Fill the Steps, Expected and Actual of a BUG file automatically from the steps to reproduce a failed walk | 12 | Low to medium | Public `corthex-build` |

### C. Reviewing the plan of each project

| # | What | Stage | Difficulty | Where |
| --- | --- | --- | --- | --- |
| 13 | A product project close to release: lay out two or three main journeys as walkable wireframes, and check recovery after failure and kept values again before the release `[estimate]` | 08, 12 | Medium | That project's repository |
| 14 | A product project where first use matters: press through the first-use path and the empty state (with no data at all) on one sheet `[estimate]` | 03, 08 | Medium | That project's repository |
| 15 | A product project with several roles: switch paths to compare how the paths open from the same screen differ by role `[estimate]` | 07, 08 | Medium | That project's repository |
| 16 | NEXUS itself: draw the movement from project → stage → item → pin and the "new tab address" as a wireflow, to find a missing way back | 07, 08 | Medium | Product repository |
| 17 | Work flows of a company's business system: check that input values stay through state changes such as submit → reject → submit again. Share one HTML file with colleagues who are not developers (nothing is sent outside) | 03 | Low (when trying that tool as it is) | Outside the repository |
| 18 | The final project of a training course: in a team meeting turn the planning memo into a walkable flow to agree on it, and make the list of open questions the agenda of the next meeting | 02, 03 | Low | Outside the repository |

### D. Presentations and demos

| # | What | Stage | Difficulty | Where |
| --- | --- | --- | --- | --- |
| 19 | A click demo for a presentation: take the order of the stage 13 scene table (SCENE) as the path and demonstrate along the numbered arrows. A spare demo for when the real app is unsteady | 13 | Low to medium | Public `corthex-present` |
| 20 | Replay a path in a headless browser while recording, to make a draft of a demo video | 13 | Medium | Public `corthex-uxui` (video) |

### E. QA and TCs

| # | What | Stage | Difficulty | Where |
| --- | --- | --- | --- | --- |
| 21 | Draft TCs from the transition list: one row for each transition (From, Steps, Expected), recovery cases included | 12 | Medium | Public `corthex-build` |
| 22 | Connect it with the mobile QA comparison experiment: give the TCs drawn from the same transition list to every tool under comparison alike, and compare transition coverage "N of M" on the same denominator | 12 | Medium | The experiment's repository |
| 23 | Compare the dummy with the real app: write the plan's expected behaviour apart from the implementation, run the same expectations on both the wireframes and the real app, and make a table of the differences | 11, 12 | High | Public, product repository |
| 24 | Device frame switching (watch, phone, tablet, typed size) for the stage 08 wireframes. Tie it to the rule "the narrowest and the widest width" | 08 | Low | Public `corthex-screen` |
| 25 | Areas to press on a picture (hotspots): planning review of screens that use a floor plan or a map | 08 | Medium | Public `corthex-screen` |

## 8. One row for the decision table

| Item | Recommendation | Why | Where | Value | Cost | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| JeongK7998/wireflow-review (v0.7.1, commit `094b1c6`, checked 2026-12-07) | **(c) Rebuild only the ideas as our own** | No license file, `null` in the API, and the author's own text leaves it undecided as "an item for the author to decide" → no copying, and no distributing a fork. Its dependence on Node, Playwright, XState and the Codex CLI does not fit the core plugin's rule (Python standard library only). It has its own ID system, which does not connect to REQ, FL, SCR and TC tracing | Public `corthex` at 08, 03 and 12 first, then NEXUS. One template in the personal plugin | High: the "review by pressing" between 08 and 09 and the draft TCs of 12 are empty today | Medium `[estimate]`: the first piece (walkable wireframes and the graph check) is one script and its tests. The NEXUS side is separate work in the product repository | When rebuilding, work only from the behaviour described in this report, so that none of its code, CSS, examples or wording is copied. Its work overlaps the stage 09 mockup, so there could be two tools. Its features overlap NEXUS pins |

Why the other choices were not taken

- (a) Depend as is: until a license is set it cannot go into a plugin and be handed out, and a 16-day-old repository of one person keeps changing its format. Still, **one person trying it once for a presentation demo or a meeting** only needs an install and is the fastest. That the scope of the rights is not set in writing remains.
- (b) Fork: a fork is possible inside GitHub, but there is no right to distribute a changed version, the same wall as (a).
- (d) Do not use: four things we do not have at all are too good to drop. They are wireframes joined by actions, switching between the current flow and a proposal to compare them, the two-step hand-over that bundles requests into a prompt, and fault injection. The rest (grey dummies, one file, counting unverified apart, separating sources) is already in our rules or exists as a written rule.

The strongest counterargument: rebuilding takes days, and that tool keeps improving meanwhile. If the author adds a license such as MIT or Apache-2.0, using the viewer as it is and building only a converter is cheaper. Asking the author about a license means opening an issue outside, so it was not done in this work; it is for the user to decide.

## 9. What was not checked

- The repository's Node commands, the connected preview and the independent verification were not run. What is said about them comes from reading the code and the documents.
- This repository's documents do not show which fields a NEXUS pin stores today. That has to be checked in the product repository (`corthex-nexus`).
- The real screens and documents of the three product projects under way, the company business system and the training course project were not read.
- Nothing was pressed by a hand, by touch or on a real phone. For the hosted demo, only that its address opens was confirmed.
- The judgement about the license is a plain reading of sentences in GitHub's documents and terms, and is not legal advice.
- The diagrams in this document were rendered on the server with Mermaid 12.3.0 and 12.1.0. How GitHub and Notion really draw them was not looked at.

## 10. Sources

- The subject repository: `README.ko.md`, `release/README.ko.md` (the license sentence at line 84, the verification record), `release/HOW_TO_USE.md`, `release/APPLY.md`, `release/SHA256SUMS`, `.agents/skills/wireflow-review/SKILL.md`, `references/flow-model.md`, `references/independent-verification.md`, `scripts/wireflow.cjs`, `scripts/live-preview.cjs`, `assets/engine.js` (lines 271 to 329, the checks), `assets/viewer.js` (lines 1276 to 1296, saving a request; lines 1530 to 1575, building the prompt), `verification/package.json`, `release/example/pottery-booking.ko.flow.json`, `scripts/package-wireflow.py`
- GitHub documents: [Licensing a repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository), [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) D.5 (read 2026-12-07)
- Commands: `gh api repos/JeongK7998/wireflow-review`, `gh api repos/JeongK7998/wireflow-review/license` (404), `gh api repos/JeongK7998/wireflow-review/releases`, `git clone`, `git log`, Python `zipfile` and `hashlib`, the driver scripts `walk1` to `walk4` (Node 22 + `playwright-core` 1.63.0; the executable is `chrome-headless-shell` build 1255)
- Diagram checks: `diagram-check.py`, `dist/mermaid.min.js` of `mermaid@12.3.0` and `mermaid@12.1.0` from `cdn.jsdelivr.net`, and a render script and an overlap measuring script written for this study (the same browser, 0 requests outside `file://`)
- This repository: the skill documents named at the head of section 6
