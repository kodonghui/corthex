# Stage 13 · Presentation

| Slot | This stage |
| --- | --- |
| Inputs | The records and decision log, test results, the working product or a demo recording, and the audience and time limit from the user |
| Outputs | `script.md`, by default `docs/13-presentation/script.md`, is the review document: a whole-storyboard table (one SCENE per section), then per-section title, narration, screen details and video shot list; approved presentation files follow |
| Human view | On a project on NEXUS, NEXUS remains the default stage view: give its scene list and link the complete review document at the designated stage or project records location before approval; presentation files follow after approval. Otherwise review the document at that location first, then presentation files built from the scene table (slides, interactive HTML or video) or another approved tool as set in `human`. See Presentation files below |
| Sync | All chosen presentation deliverables follow the approved scene document. Change the document first, obtain agreement on affected content, then rebuild affected deliverables |
| Human checkpoints | The script and complete scene document are approved before any asset or render, then one rehearsal at full length |
| Trace IDs | SCENE-001… |

## Steps

1. Ask for the audience, the time limit and the one thing they should remember.
2. Draft the story from the records: problem, users, what was built, evidence, what comes next. Write the review document at the stage's project-designated location (respect `human`, `source` and `truth`), or the project's records location when it has no stage-specific review location; retain the configured or default source copy.
3. Turn the draft script into one document, in this order (see Output template): first the whole storyboard as one overview table with section number, title, content and duration (keep one SCENE ID per row); then each section in table order, with **title → one-line narration → screen**. In the screen detail specify what moves, where and how while the narration plays, or that it stays still. For a video section, give the detailed shot order there: each cut, the object/location/movement, its timing and duration, and transitions/sound where applicable. Keep a named source or basis for the numbers used, alongside the relevant content. Keep the narration and the words that will appear on screen free of incidental production commentary, incidental disclaimers such as "a made-up story built at a hackathon" or "fake data", and presenter instructions such as "click a dot to change the explanation". Keep technical screen and shot details in the review document; put needed operating notes in speaker notes or records, never copy them onto the rendered surface. Preserve number sources and state the basis of illustrative values alongside the relevant content.
4. Choose the presentation path; for an open visual direction, describe two or three distinctly different directions in the review document, using structural principles, not exact colours or layouts, from references. Do not reopen an approved direction. At the existing script checkpoint, give the complete storyboard, script and shot list (link the full document as well as the NEXUS stage address where applicable) and **stop**: wait for the checkpoint owner's agreement on the document before generating any asset, building any moving screen, or rendering anything, including draft previews and storyboard stills. No agreement, no production. After the recorded approval, build the chosen deliverables from that document (see Presentation files below). If an agreed scene's content or motion changes, take the affected document back for approval before rebuilding it.
5. For a live demo, freeze a rehearsal script with exact actions, data, expected results and duration. Record a matching successful run on the rehearsed revision as a local backup; test playback and switching to it during rehearsal. Do not use production secrets or customer data. If a recording cannot be made, record the fallback and its untested risk.

## Checks

At the first checkpoint run the document/claim/source checks only; build and measure nothing yet. After agreement, run the remaining rendered and rehearsal checks.

- The whole-storyboard overview comes first; detail for every section is title, narration, screen in that order. Every video cut names what moves where and how, its duration, and any number sources/bases. Check that the approved document revision and approval record precede all generated assets, moving screens and renders.
- The total time fits the limit.
- Every claim traces to a record, a test result or the demo.
- Each scene has one message.
- Read the script, slide titles, section labels and rendered copy for natural language, not translationese or stock AI prose: short topic nouns and order-plus-topic section labels in Korean, no English-style nominalized or rhetorical question titles, no stock contrast phrases or exaggerated parallelism. Run the `corthex` skill's term check by its absolute path, with every path in single quotes, on Korean text before delivery. Preserve verbatim evidence.
- Read the delivered slides, interactive steps and video frames as the audience: only content is visible, with no production commentary, incidental fictional-story or data disclaimers, or extraneous operating instructions. Keep meaningful control labels and accessible text. Necessary evidence, number sources and the basis of illustrative values remain visible with the relevant content; invented numbers are not presented as real measurements.
- Every scene is in the chosen deliverable, in the table's order; the fallback preserves the main story and its evidence. Optional detail does not interrupt the main story.
- Narration and on-screen material complement one another rather than repeating the same full sentences; keep accessible captions, short labels, exact quotations and necessary technical text. See the [redundancy principle](https://doi.org/10.1017/CBO9781139547369.015).
- A live demo has a rehearsed script and a playable backup recording, or a named fallback and limitation.

## Presentation files

Build from the approved scene document, never the other way round. Each scene becomes one or more slides, steps or video scenes in the table's order; keep its SCENE ID and narration in the speaker notes where the tool supports them.

- While a speaker explains a diagram, show the diagram and key terms, not a second copy of the narrated paragraph; never remove captions needed when sound is off.

### Choose the path

| Path | Choose when | Build and hand over |
| --- | --- | --- |
| Marp slides (default) | The content needs frequent edits, the talk is mostly explanation or evidence, or the venue needs a conventional deck | Markdown source and local HTML, PDF or PPTX |
| Interactive HTML presentation | The presenter needs click-by-click reveals, branching to detail in Q&A, interactive comparisons or spatial explanation that a static slide cannot show as well | Local browser deck, with PDF or PPTX of the same story and, for motion essential to the message, an MP4 fallback |
| Video | The audience should see an exact timed sequence, such as a product walkthrough, opening sequence or a talk without a live presenter | Source scenes, MP4, captions and a poster frame; use a static fallback for essential information |

- The agent chooses the simplest path that fits the audience, time limit, venue's hardware and file requirements, accessibility, editing time and available tools. Record why, the tool and pinned version, license, cost, data leaving the device and fallback in the script or its accompanying record. Respect the project settings and checkpoint owner. Keep the chosen path and engine once work begins. Record the reason before any change; if the script and scene document have already been approved, ask their checkpoint owner before changing the path or engine, wherever it was recorded. Rebuild and check the affected deliverables, and repeat the rehearsal if it already happened. With NEXUS or the default `human: presentation-files` view, the three paths are deliverables within that view; where no particular tool or output has been fixed, the agent chooses without a separate tool-choice checkpoint. If the project fixed the human view to a particular tool or output, keep it and ask its owner before switching away from it. An existing `human: slides` entry may reflect approval of the former default even without a separate decision or note. Keep slides as its human view; video or HTML may supplement it, but ask its owner before replacing slides or switching to `presentation-files`. This protection holds even on NEXUS, which remains the stage view while the approved output is preserved. Do not rewrite the settings until approved. A changed human view, spending or sending material to a new service still follows the project's approval rules.
- Use the `corthex-uxui` skill's tools and video references before selecting a tool. They record the checked terms and local versus hosted paths. Prefer local, project-scoped tools; do not install a new global skill or send files, enable telemetry, create an account or spend money without the applicable permission.
- If combining a live deck and an opening or demo video, make both from the same scene table and count the video's length in the talk. Rehearse the whole sequence and the fallback, not only the individual files.

### Marp slides

- Write Markdown for Marp, by default `docs/13-presentation/slides.md`. Use an approved, verified project-local Marp CLI. If missing, prepare a dedicated tool-only npm folder and manifest inside the project, following the `corthex-uxui` tools setup rule; do not change the product manifest or lockfile. For example, from the project root use `npm --prefix .external-tools/npm install --ignore-scripts --save-dev --save-exact @marp-team/marp-cli@<exact-version>` (replace the placeholder after checking the release, then review the package and dependency lock). Run the verified local binary, for example `./.external-tools/npm/node_modules/.bin/marp docs/13-presentation/slides.md`, from the project root to write HTML (on Windows use its `marp.cmd`). Use the actual approved binary and source path if different. Add `--pdf` or `--pptx` for those. Marp CLI needs Node.js 18 or later; PDF and PPTX also need Chrome, Edge or Firefox. Its ordinary PPTX is rendered slide images with notes; editable PPTX (`--pptx --pptx-editable`) is experimental, needs LibreOffice and does not retain the notes. If the required runtime is missing, name it and use the Markdown source or another already available, approved path until it is installed.
- If the project already uses a hosted human view and sending the material there is allowed, Claude Slides (`/slides <brief>` where available) or Claude Design can build the deck from that scene table and export PPTX or PDF. Do not assume that a hosted artifact is a local file.

### Interactive HTML presentation

- Use reveal.js or Slidev for a content-led interactive deck, HyperFrames' local presenter mode for a deck already built for that engine, or custom HTML/CSS/JS (with three.js only where 3D earns its place) for a story whose visual space itself conveys the message. Do not layer deck engines. A striking opening and a visual metaphor that returns at the end can help a story; they are not reasons to use 3D for readable charts.
- Break a scene into presenter-triggered beats when new information needs to be revealed. Give each beat a stable location, what changes on screen and notes. Preserve next/previous, direct scene navigation, presenter notes and a timer; make skipping a long transition possible. Optional branches return to the beat that opened them. Keep all essential text available as text, make keyboard controls usable and support reduced motion. Do not force the presenter to wait for a movie to play.
- Bundle local fonts and assets. On the actual presentation machine, rehearse without the network, with the projector's resolution, and with WebGL unavailable if used. Inspect stills at several intermediate points of important transitions as well as their endpoints; a stated duration is not proof that the visual change occupies that duration. Measure playback performance and reduce visual detail or use the fallback when needed.
- From the same table, export the settled view of each scene as PDF or PPTX and keep its notes with that export, and capture a separate timed video for motion that a still cannot explain. Keep these locally and test opening them. HyperFrames' slideshow and video are different formats: use its presenter mode for a live deck, not the video render command (which may render only the first slide).

### Video

- HyperFrames is the first choice for HTML motion graphics and explainers; use local Playwright and FFmpeg for a small custom capture, and consider Remotion only for an existing React scene stack or many data-driven variants when its license permits it. Stageshow is optional for a scripted product illustration, not proof of a live feature. State the source or basis of illustrative values beside the relevant content, for example in a figure caption or assumption label. Use recorded evidence for actual claims, not a blanket disclaimer.
- OpenMontage is an optional, separately installed tool for a larger production workflow, not part of CORTHEX. Do not mix its AGPL code or prompts into the plugin. Check the engine it selects, provider costs and transfers before it runs.
- Follow the `corthex-uxui` video procedure, including a deterministic frame at a given time, review of key stills, captions, flash and loudness measurements and its two human gates. Keep the scene table and the actual render together. When the table changes, rebuild affected deliverables and check them again.

## Output template

```markdown
| ID | Section | Title | Content | Duration |
| --- | --- | --- | --- | --- |
| SCENE-001 | 1 | Ordering takes three taps | Demo of FL-001 | 0:40 |

### 1. Ordering takes three taps

Narration: "Three steps lead to the order confirmation."
Screen: The demo follows the three steps; number source/basis: the planned example flow above, to be verified at rehearsal.

For a video section, the screen detail includes its shot order:

| Cut | Motion (what, where and how) | Duration |
| --- | --- | --- |
| 1 | The first tap target is highlighted in its own view | 0:10 |
| 2 | The second view enters and its tap target is highlighted | 0:10 |
| 3 | The third tap and confirmation appear in their planned view | 0:20 |
```
