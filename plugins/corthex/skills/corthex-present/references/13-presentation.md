# Stage 13 · Presentation

| Slot | This stage |
| --- | --- |
| Inputs | The records and decision log, test results, the working product or a demo recording, and the audience and time limit from the user |
| Outputs | `script.md`, by default `docs/13-presentation/script.md`, and a scene table: one SCENE per row with what is shown, the narration and the time |
| Human view | On a project on NEXUS, by default NEXUS's list of the scenes beside the presentation files; otherwise by default presentation files built from the scene table (slides, interactive HTML or video), or another approved tool, as set in `human`. See Presentation files below |
| Sync | All chosen presentation deliverables follow the scene table. Change the table first, then rebuild the affected deliverables |
| Human checkpoints | The script is approved, then one rehearsal at full length |
| Trace IDs | SCENE-001… |

## Steps

1. Ask for the audience, the time limit and the one thing they should remember.
2. Draft the story from the records: problem, users, what was built, evidence, what comes next.
3. Turn the story into scenes, each with one message, one thing on screen and a time. Keep the audience-facing script text and on-screen column free of production commentary, incidental disclaimers such as "a made-up story built at a hackathon" or "fake data", and presenter instructions such as "click a dot to change the explanation". Put needed production or operating notes in the speaker notes or record; preserve number sources and state the basis of illustrative values alongside the relevant content.
4. Agree on what each slide or scene contains at the script checkpoint before building. For an open visual direction, offer two or three distinctly different directions; take structural principles, not exact colours or layouts, from references. Do not reopen an approved direction. Choose the presentation path and build from the scene table (see Presentation files below).
5. For a live demo, freeze a rehearsal script with exact actions, data, expected results and duration. Record a matching successful run on the rehearsed revision as a local backup; test playback and switching to it during rehearsal. Do not use production secrets or customer data. If a recording cannot be made, record the fallback and its untested risk.

## Checks

- The total time fits the limit.
- Every claim traces to a record, a test result or the demo.
- Each scene has one message.
- Read the delivered slides, interactive steps and video frames as the audience: only content is visible, with no production commentary, incidental fictional-story or data disclaimers, or extraneous operating instructions. Keep meaningful control labels and accessible text. Necessary evidence, number sources and the basis of illustrative values remain visible with the relevant content; invented numbers are not presented as real measurements.
- Every scene is in the chosen deliverable, in the table's order; the fallback preserves the main story and its evidence. Optional detail does not interrupt the main story.
- Narration and on-screen material complement one another rather than repeating the same full sentences; keep accessible captions, short labels, exact quotations and necessary technical text. See the [redundancy principle](https://doi.org/10.1017/CBO9781139547369.015).
- A live demo has a rehearsed script and a playable backup recording, or a named fallback and limitation.

## Presentation files

Build from the scene table, never the other way round. Each scene becomes one or more slides, steps or video scenes in the table's order; keep its SCENE ID and narration in the speaker notes where the tool supports them.

- While a speaker explains a diagram, show the diagram and key terms, not a second copy of the narrated paragraph; never remove captions needed when sound is off.

### Choose the path

| Path | Choose when | Build and hand over |
| --- | --- | --- |
| Marp slides (default) | The content needs frequent edits, the talk is mostly explanation or evidence, or the venue needs a conventional deck | Markdown source and local HTML, PDF or PPTX |
| Interactive HTML presentation | The presenter needs click-by-click reveals, branching to detail in Q&A, interactive comparisons or spatial explanation that a static slide cannot show as well | Local browser deck, with PDF or PPTX of the same story and, for motion essential to the message, an MP4 fallback |
| Video | The audience should see an exact timed sequence, such as a product walkthrough, opening sequence or a talk without a live presenter | Source scenes, MP4, captions and a poster frame; use a static fallback for essential information |

- The agent chooses the simplest path that fits the audience, time limit, venue's hardware and file requirements, accessibility, editing time and available tools. Record why, the tool and pinned version, license, cost, data leaving the device and fallback in the script or its accompanying record. Respect the project settings and checkpoint owner. Keep the chosen path and engine once work begins. Record the reason before any change; if the script has already been approved, ask its owner before changing the path or engine, wherever it was recorded. Rebuild and check the affected deliverables, and repeat the rehearsal if it already happened. With NEXUS or the default `human: presentation-files` view, the three paths are deliverables within that view; where no particular tool or output has been fixed, the agent chooses without a separate tool-choice checkpoint. If the project fixed the human view to a particular tool or output, keep it and ask its owner before switching away from it. An existing `human: slides` entry may reflect approval of the former default even without a separate decision or note. Keep slides as its human view; video or HTML may supplement it, but ask its owner before replacing slides or switching to `presentation-files`. This protection holds even on NEXUS, which remains the stage view while the approved output is preserved. Do not rewrite the settings until approved. A changed human view, spending or sending material to a new service still follows the project's approval rules.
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
| ID | Message | On screen | Narration | Time |
| --- | --- | --- | --- | --- |
| SCENE-001 | Ordering takes three taps | Demo of FL-001 | "..." | 0:40 |
```
