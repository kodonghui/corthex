---
name: corthex-ax
description: Entry point for an AX (AI transformation) consulting engagement, where a company asks for help applying generative AI to its work. Use when the user receives such a request, quotes or replies to it, prepares task designs, demo skill packages, demo videos or a presentation about AI for a client, delivers the result, or says AX, 업무개선, AI 도입 발표 or 시연 영상. Finds the current stage, applies the engagement rules and routes to the stage skill.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.1"
---

# CORTHEX AX

An AX engagement turns a client's request into a presentation the client gives to its own staff, with working demos on virtual data, and delivers it. This package is the way of working that one engagement settled on, in nine stages. It builds on the `corthex` skills: apply their working principles throughout, and use `corthex-present`, `corthex-uxui`, `corthex-video`, `corthex-diagram` and `corthex-record` where the stage tables below say.

Read [references/workflow.md](references/workflow.md) first: each stage's inputs, outputs, gate and owner, and how the stages hand over to each other and to the core skills.

## 1. Find the stage

1. Read the profile with the `corthex` skill: how to address the user, the language, where records go and what to ask before.
2. Find the engagement's records: the client row and the retrospective row in the records place, and the working document with numbered tabs. If none exist, the engagement is at stage 1: create them as [references/workflow.md](references/workflow.md) section 0 says.
3. The stage is the first one whose gate has not been passed in the user's own words. A file that exists is not a passed gate.
4. Load the stage skill.

| Stage | Output | Gate (the user says, in their words) | Skill |
| --- | --- | --- | --- |
| 1 Intake | All source material read, a paragraph on what we understood | none | `corthex-ax-intake` |
| 2 Task discussion | Per request: source, current way, discussion, reply wording, questions | each reply item's wording is right | `corthex-ax-intake` |
| 3 Quote and reply | Quote tab, reply drafted in the original thread | the quote and the reply | `corthex-ax-intake` |
| 4 Meeting and requirements | Notes from the transcript, the client requirement table | the table | `corthex-ax-requirements` |
| 5 Task design | Four columns and one pipeline figure per task | the designs | `corthex-ax-task-design` |
| 6 Demo packages | One demo skill per flow, virtual data, verify scripts | the rehearsal result | `corthex-ax-demo-package` |
| 7 Presentation | Problem statement, agenda, spoken lines, per-slide spec, deck | slides 1–3, then the lines against the checked screens before narration, then the whole deck | `corthex-ax-deck`, with `corthex-ax-script-voice` for the script and narration |
| 8 Demo recording | Real-app recordings; the voice demo the user films | edited picture and lines before any requested voice-over, then the QA'd videos | `corthex-ax-demo-recording` |
| 9 Delivery and retrospective | Deliverables archive, delivery mail draft, tidy drive, retrospective | the list before upload; the user sends | `corthex-ax-delivery` |

Stages 5 to 8 run in parallel once slides 1–3 are agreed. Delegation, model choice and independent review: [references/delegation.md](references/delegation.md). Roles: [references/roles.md](references/roles.md). Approvals and stops: [references/approval.md](references/approval.md). Read [references/lessons.md](references/lessons.md) before stage 7 and before any status report.

## 2. Rules that are easy to break

The rules preserve the lessons of the example engagement and later workflow decisions; [references/lessons.md](references/lessons.md) has the example engagement's incidents.

1. **Open the thing before you report on it.** When the user asks where things stand, open the live artefact (deck, drive folder, the latest bot reply) and answer with the time you read it. If you did not open it, start with "as of the last report" (마지막 보고 기준).
2. **Only the client's words become the client's plan.** A slide that states a schedule, a rollout order, owners or criteria cites the client's words (meeting transcript, mail or chat, with its date). Our proposals go to an open-decisions slide as blanks, never as decided plans.
3. **Problem statement first.** Open with the problem in one plain sentence the presenter would say. No headcount or revenue as the opener.
4. **Spoken lines before screens.** The lines decide what each slide must convey before anyone decides how it looks. Write the spoken lines for every slide first, then the screen spec, then build. Every slide gets the same depth.
5. **Record while talking.** In a voice session, write each decision into the working document as it is made, with the user's words and the time.
6. **Real app, virtual data, no send tool.** Demos run in the real assistant app with skills and connectors, on virtual data. Send, reply, forward, delete, share and trash tools are blocked. Demo mail moves only between the user's own accounts.
7. **The build does not depend on the OS setting.** The deck reveals each slide step by step, with easing and a highlight, whatever the presenting computer's animation setting is. Under the OS reduce-motion setting only movement (rising, scaling) is dropped; fading, order, glows and line drawing stay. The presenter switches automatic and manual reveal with M (`corthex-ax-deck` explains how this fits the screen-work rule).
8. **The delivery mail covers this stage only.** No contract terms, warranties or next-stage conditions. The user sends it.
9. **Every bot output gets an independent review.** A worker other than the author, on a different model where possible, reviews it and the author answers with a reflection table: applied, partly applied or not applied, each with a reason.
10. **Workers stop for sign-in, payment, external sending and merging, or at the final-line agreement before narration.** Say so in every brief. For the narration gate hand the checked picture and polished lines to the coordinator for the user's recorded agreement, and continue independent work; never generate audio while that agreement is missing. Otherwise keep going, so that an incidental confirmation prompt does not stall the work.

Run [scripts/ax_lint.py](scripts/ax_lint.py) on slide specs, decks, delivery mails and status reports before they go out. It checks rules 1, 2, 7 and 8 and names each finding's line; see section 4.

## 3. Hand-offs to the core skills

| Need | Skill | What this package adds |
| --- | --- | --- |
| Per-slide spec, SCENE table, per-screen line check, rehearsal | `corthex-present` | the client-sourced evidence column, the slides 1–3 standard, the open-decisions slide, and the user's personal line agreement before narration |
| Deck screens, motion, layout checks | `corthex-uxui` | the fixed deck template and its motion rule (rule 7); checked captures and lines go back before any narration audio |
| Opening video, edits of demo recordings | `corthex-video` | real-app demo recording on a separate machine, masking and frame QA |
| Pipeline figures, architecture and MCP figures | `corthex-diagram` | the task-design figure conventions at 1920×1080 in the deck's colours |
| Working-document tabs, decisions, handoffs, retrospective | `corthex-record` | the engagement's tab numbering and the retrospective sections |

A stage skill names the exact point where it hands over and what it passes.

## 4. Checks

`python3 '<absolute path of this skill>/scripts/ax_lint.py' <kind> '<file>'`, where kind is `slide-spec`, `deck`, `delivery-mail` or `status`. It reads only the file and prints findings with line numbers; exit 1 means a finding to fix or to keep with a reason. Then run the `corthex` term check on Korean text.

## 5. Records

Records go where the profile says. Each engagement keeps a client row, a retrospective row per phase (updated, not duplicated) and a working document with numbered tabs ([references/workflow.md](references/workflow.md) section 0). Write decisions with `corthex-record`: the user's exact words, where and when.

## Examples

[examples/orca-tasks.md](examples/orca-tasks.md) holds three delegation briefs from the example engagement with their receipts, anonymized.
