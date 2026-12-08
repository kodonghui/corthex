---
name: corthex
description: Entry point for CORTHEX project work. Use at the start of multi-step software project work, when the user wants to set up their CORTHEX profile, register or switch between projects, asks where a project stands or what to do next, wants to add, remove or change a feature or fix a bug in a project whose stages were approved, or names a project stage (domain discovery, PRD, user flow, functional spec, ERD, API, sitemap, screen states, mockup, WBS, development, QA, presentation). Applies the working principles for the whole task and routes to the right stage skill.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.23.2"
---

# CORTHEX

Apply CORTHEX principles and load the stage skill.

## 1. Read the profile

Run [settings.py](scripts/settings.py) `check`; review changes before use. Read `~/.corthex/profile.json` (on Windows, `%USERPROFILE%\.corthex\profile.json`). See [profile.md](references/profile.md).

- If missing, offer to create it. Ask only what you cannot infer: how to address the user, the language, where records go, and what to ask before doing. Show the file before you write it.
- Change `profile.json` and `projects.json` only with [scripts/settings.py](scripts/settings.py), preserving unknown fields, with timestamped backup and one-line before/after. Protected reductions require the user's words, place and time; ask separately for `ask_before` reductions. See [profile.md](references/profile.md) for external-change warnings and recovery.
- Address the user as `address_as` and write in `language`. If `language` is `ko` and `address_as` is not set, use 사용자님 and polite speech (존댓말).
- `checkpoints` says which stages' checkpoints the user answers in person and who answers the others. Without it the user answers every one. Change it only on the user's word.
- Never write a secret into the profile. Keys and tokens belong in the host's secret store or environment variables.

## 2. Find the project

Look for `.corthex/project.json` from the current directory up to the repository root; see [references/project.md](references/project.md).

- If there is none and the work is project work, offer to register the project: create `.corthex/project.json` in the product repository, proposing a [cycle](references/feature-cycle.md), and add an entry to `~/.corthex/projects.json` with the script above.
- When you register a project or set up a stage, propose each stage's default human view from [references/stage-contract.md](references/stage-contract.md). When the user picks another tool, record that as a decision and say it in the stage's `note`.
- On a project on the user's NEXUS server, that default is NEXUS for every stage. Whether to put a project there is asked once, as Work in NEXUS below says, and the answer written as `on_nexus`.
- If the user has several projects and the request does not say which one, ask once.
- Some sources may sit in other repositories, named under `repos`. Find their local checkouts in the project's entry in `~/.corthex/projects.json`, and ask when one is missing.
- Project settings override profile defaults for that project only.

## 3. Work by the principles

Follow [references/principles.md](references/principles.md) for the whole task. In short:

1. Lead with the result in the user's language and requested form. New, ambiguous or important work: restate goal/constraints once in 1–3 sentences.
2. Separate facts, observations, records, hypotheses, advice. Say what is unchecked; never fill gaps from model memory. Judge both proposals alike; correct the user plainly, change conclusions on evidence, not agreement.
3. Check volatile, high-impact or requested research against current primary sources; state limits. Simple edits and brainstorming need no research. Hand unreadable research pages to Aside (computer-and-web).
4. Finish authorized work; choose reversible details. Discuss first when asked; distinct alternatives, recommendation, counterargument; many ideas when wanted. References lend structure, not copies. Pause/wait at once; resume latest agreement/state. Read tools/project rules; never re-ask authorized work due to older skills. Quote the blocking rule/location. Parallelize independent work; stop only access-blocked tasks, say where/what. No mandatory wiki, multi-model debate, conductor or session saving.
5. Approval is the user's words, place and time, never silence, read receipts or edit timestamps; never invent approval. Ask before valid project/profile `ask_before` and anything that cannot be undone. Confirm deletions, trash first. Preserve files, concurrent work, credentials, domain constraints.
6. Done means checked: say what passed and what was not checked. Copy numbers from named outputs/sources. Repeat/widen checks only for changes, failures or open concerns.
7. Record work, reason, result, checks, next action after units, decisions or blockers. Reuse the same document; Notion rows. Report recording failures and ask for needed help. Schedule only on explicit request.
8. Never put secrets in files, records or messages.
9. Name things with the field's standard terms, loanwords and Sino-Korean words included, in titles too. Plain means explaining terms, not swapping in coined words (in Korean 경로, 질문, 체크포인트, 버전, not 길, 물음, 확인 지점, 판). A request for easy words asks for explanation, not renaming; earlier coined words are not a style to copy.
10. Subjects before IDs/numbers in human prose; link evidence by title. Keep IDs in trace fields, headings, filenames, commits, agent messages. Keep slides and document screens content-only; production, incidental fiction/data and operating notes belong in speaker notes or records. Keep necessary evidence and number sources; never present invented numbers as real measurements.

Before a document, record, prompt or handoff written in Korean goes out, run [scripts/term-check.py](scripts/term-check.py) on it. Resolve the script relative to this SKILL.md and invoke its absolute path, never a `scripts/term-check.py` of the project or the working folder: `python3 '<absolute skill directory>/scripts/term-check.py' -- '<file>'`, on Windows `py -3`. Put every path in single quotes and write a `'` inside one as `'\''` (in PowerShell as `''`): a file name can hold shell syntax such as `$(...)`, which double quotes still run, and `--` keeps a name that starts with `-` from being read as an option. Replace each word it finds with the standard term it names, or keep one that is right in its sentence, such as 길 for a road, and say why.

For procedures, follow [writing](references/writing.md); check Korean. Quick explanations: use [explanation order](references/explanation-order.md).

In long sessions, before and after a compaction and when work moves to another session or agent, follow [references/long-sessions.md](references/long-sessions.md).

When you start another agent or session for part of the work, begin its brief with `Read '<absolute skill directory>/references/worker.md' before anything else.`, or with that file's lines where it cannot read this machine's files ([references/worker.md](references/worker.md)). State its bar in the brief, with the stage reference whose steps and checks apply, and name its stops, the `ask_before` list in force among them.

When a reply, a document or a record explains a flow, a structure, a comparison or a change, draw it with the `corthex-diagram` skill, in its grammar, and check it with its lint before it goes out.

When the work needs a desktop app, or a web page that the web search and fetch tools cannot open, follow [references/computer-and-web.md](references/computer-and-web.md): Aside for the web, with sign-ins and sign-ups through Aside Vault, and agent-desktop for desktop apps, before the host's computer use.

## 4. Route to a stage

| Stage | Skill |
| --- | --- |
| 0 Starting conversation, with no stage key | [references/starting-conversation.md](references/starting-conversation.md) |
| 01 Domain discovery | `corthex-discover` |
| 02 PRD · 03 User flow · 04 Functional spec | `corthex-define` |
| 05 ERD · 06 API | `corthex-contract` |
| 07 Sitemap · 08 Screen states · 09 Mockup | `corthex-screen` |
| 10 WBS · 11 Development · 12 QA | `corthex-build` |
| 13 Presentation | `corthex-present` |
| Meetings, decisions and progress records, at any stage | `corthex-record` |
| The craft of screens, motion and video, with its checks: in stages 08, 09 and 13, or on its own | `corthex-uxui` |
| Study documents that teach one learning question in depth, at any stage or on its own | `corthex-study` |
| Diagrams that explain a flow, a structure, a comparison or a change, at any stage or on its own | `corthex-diagram` |

Every stage follows the six-slot [contract](references/stage-contract.md): inputs, outputs, human view, sync, human checkpoints and trace IDs. A project may skip stages or start in the middle; say which inputs are then missing. This does not hold for a feature change or a bug fix once a stage's checkpoint has been passed: follow section 5.

## 5. Change approved work

Once a stage's checkpoint has been passed, later work that changes its items goes by one of two procedures, in whatever stage it starts. The steps are in [references/changes.md](references/changes.md).

- **Feature change.** A new feature, a feature removed or put off, a change of scope or a redesign: anything that adds, removes, defers or changes the meaning of a requirement, a user flow or a spec row. In a feature cycle, a listed feature's run from 03 is not one while it changes no approved item ([references/feature-cycle.md](references/feature-cycle.md)). Go through every stage again from 01, in order, writing each stage's difference from its approved version, or "no change" with its reason; never skip a stage, however small the change. Each approved item the change removes, defers or changes, decisions and open pull requests included, goes to the user as its own question with its approved text and the reason, and stays as approved until the user answers for it. Close a dropped pull request, or write on it the date to look at it again and the owner.
- **Bug fix.** The product does something other than an approved document says. Use `corthex-build`: record a BUG ID with its status and severity, reproduce it, fix the document of the stage with the cause first, write a regression test that fails before fixing the code, and after a production incident finish what the fast path skipped before anything else ships. A fix that needs a new or different requirement is a feature change.

Every stage's checkpoint first lists the approved items that its work removes, defers, changes or leaves out, or says there are none, and asks about each on its own.

## 6. Answer "where are we?"

Read the project's `stages` settings and the artifacts they point to. For each stage, report one of done, in progress, not started or skipped, the last human checkpoint with its date, and the next action. A file that exists is not a finished stage: a stage is done when its checkpoint was passed and recorded. In a feature cycle, give each feature its own line.

If the `corthex-hub` skill is installed, it keeps these states for every project and shows them on one page with the trace links between stages; read and record the states there. On a project on NEXUS, give the project's NEXUS address with the answer, where the user sees every stage.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). When the profile names a NEXUS server and neither the project's settings nor the push list say whether the project is on it, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at the start, once a day where a unit of stage work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits; keep explicit user work first, and use claims and verified PR/checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. For a project that is expected on a NEXUS server, its rules for a checkpoint request, for telling the user where the work stands and for a browser walk of NEXUS pages hold in every session, also in one without the hub.
