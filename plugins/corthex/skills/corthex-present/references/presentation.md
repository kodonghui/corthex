# Presentation (`presentation`)

| Slot | This stage |
| --- | --- |
| Inputs | The records and decision log, test results, the working product or a demo recording, and the audience and time limit from the user |
| Outputs | `script.md`, by default `docs/presentation/script.md`, and its unchanged five-column scene table (one SCENE per row), linked to the complete storyboard and section-detail review document |
| Human view | On a project on NEXUS, by default NEXUS's list of the scenes beside the presentation files; link the whole review document before approval. Otherwise use the project-designated review document first; after agreement, by default presentation files built from the scene table (slides, interactive HTML or video), or another approved tool, as set in `human`. See Presentation files below |
| Sync | Keep the scene review document, stage scene table and all deliverables in agreement. Change the document/table first, obtain renewed approval for changed content or motion, then rebuild affected deliverables. If the scene review is in Notion, create the inline scene database first. Keep each scene's storyboard and review details in its own row and only the review outline below the database. |
| Human checkpoints | The script and complete scene document are approved before production; the lines are agreed against the built screens before narration audio or the final video; then one rehearsal at full length |
| Trace IDs | SCENE-001… |

## Steps

1. Ask for the audience, the time limit and the one thing they should remember. Use [message.md](message.md) to identify who decides and what they should do next.
2. Draft the story from the records. Use [message.md](message.md) for the opening scene and the main action. Explain the problem, the users, what was built, the evidence and what comes next. Write the review document at the project-designated stage or records location (respect `human`, `source` and `truth`); retain the configured or default source copy of the five-column SCENE table and link it to this document.
3. Write the one-line narration of every section first and settle what each section must convey; then add each section's screen. Turn the story into the complete scene review document, in this order: first the whole storyboard as one overview table with section number (linked to SCENE ID), title, intended content and duration; then each section in that order, **title → one-line narration → screen**. Specify what moves, where and how while that line plays, or that the screen stays still. For video give the ordered cuts, movement/location/how, duration of each cut and transitions/sound where applicable. Keep a named source or basis for every number beside the relevant content. Keep the linked five-column stage table unchanged in format; do not create a second set of SCENE IDs. Keep narration and audience-facing copy content-only: no incidental production notes, fictional-story/data disclaimers or operating instructions such as "click a dot to change the explanation". Keep technical screen/shot details in the review document and needed notes in speaker notes or records, not on the rendered surface. Preserve evidence, actual source titles, captions and accessible controls.
   In Notion, use the first-block scene database for the overview and keep the ordered section details inside the scene rows. The page body below the database is the shared review outline.
4. Choose the presentation path. For an open direction, agree the message and visuals of each slide or screen with the owner, offering two or three distinct directions based on reference principles, not copied colours or layouts. Do not reopen an approved direction. At the existing script checkpoint give the complete linked storyboard, script and shot detail and **stop**: wait for recorded agreement before generating any asset, building any moving screen or rendering even a preview. If video is involved, obtain the user's personal agreement on the same revision and scope under the video skill's first approval; then its separate gates A–C still apply. After agreement, build the chosen screens or video picture within the approved scope, not the final narration or final video yet. If agreed content or motion changes, return the affected document for agreement before rebuilding.

   When the look of slides or screens is still open after that agreement, do not choose it from descriptions. Render two or three candidates of the same two slides, the cover and one content slide, with the same agreed copy, at actual size, one at a time, under neutral labels. Record the owner's pick in their words, with the candidates' revision, before building the rest. Reusing the look of an earlier deck is a pick too, and is recorded the same way.
5. **Per-screen line check.** When the deck screens pass `corthex-uxui`'s checks, or the video picture is locked, put each scene's final capture beside its line, using the review sheet from `corthex-uxui` for a deck or captures of the locked picture for a video. For a live demo, use the captures of the rehearsed product states before the full-length rehearsal. Change a line that repeats the screen's text, names what the screen no longer shows, disagrees with its number or source, or no longer fits the scene's duration. Write the changes into the scene review document and its linked SCENE table as a new revision, then **stop**: get the checkpoint owner's agreement on that revision, the user's own for lines that become narration audio or video, before making narration audio or rendering the final video. When nothing changes, still get and record agreement on the lines checked against the screens. Name the exact reviewed screen/picture revision. Record the deck or live presentation's line agreement as `checkpoint_passed`; for each video record the user's `storyboard_agreed` for the agreed storyboard revision (use that video ID as `target_id`). A deck that includes video keeps both records for their respective scope.
6. **Narration audio last.** Until step 5 passes, estimate the duration from the lines or read them aloud; do not make paid scratch narration. Make narration audio, synthesized or recorded, only from the revision agreed in step 5, one file per scene or cue line, and check each file's words and length against it. A later change to a line or a screen means going back to step 5 and making that scene's audio again. Only after the line agreement and audio checks (when there is audio) render the final video; the separate video gates still apply.
7. For a live demo, freeze a rehearsal script with exact actions, data, expected results and duration. Record a matching successful run on the rehearsed revision as a local backup; test playback and switching to it during rehearsal. Do not use production secrets or customer data. If a recording cannot be made, record the fallback and its untested risk.

## Checks

At the first checkpoint run document checks only; after approval run the screen or picture checks and the per-screen line check. After that agreement, make any narration audio and final video, run the final rendered checks and rehearse.

- The storyboard overview precedes each section's title, narration and screen detail, including ordered cuts, durations and sourced numbers. The linked five-column stage table and the document agree. Verify the approval record predates any asset generation, moving-screen build or render.
- Read the script and rendered copy against the natural-writing guidance in the presentation skill: no translationese or stock AI prose; run its term check for Korean text and keep exact quotations, evidence and trace IDs. Keep content-only copy and sources/bases on the relevant audience-facing content; needed production and operating notes go in speaker notes or records.

- When the look was open, the owner's pick of a rendered candidate is recorded with their words and predates the full build; the built deck uses that candidate's revision.
- Narration audio and the final video come from the revision agreed at the per-screen line check, and that agreement is recorded before them. If the screen or its line changed, the affected agreement and audio have been renewed.
- The total time fits the limit.
- Every claim traces to a record, a test result or the demo.
- Each scene has one message. Apply the retell check in [message.md](message.md) to the one message the audience should take from the presentation.
- Every scene is in the chosen deliverable, in the table's order; the fallback preserves the main story and its evidence. Optional detail does not interrupt the main story.
- Narration and on-screen material complement one another rather than repeating the same full sentences; keep accessible captions, short labels, exact quotations and necessary technical text. See the [redundancy principle](https://doi.org/10.1017/CBO9781139547369.015).
- A live demo has a rehearsed script and a playable backup recording, or a named fallback and limitation.

## Presentation files

Build from the approved scene document and its linked scene table, never the other way round. Each scene becomes one or more slides, steps or video scenes in the table's order; keep its SCENE ID and narration in the speaker notes where the tool supports them.

- While a speaker explains a diagram, show the diagram and key terms, not a second copy of the narrated paragraph; never remove captions needed when sound is off.
- Generate the diagram with `corthex-diagram` in the stage theme. For narration about existing exchanges, highlight one arrow and its participants per beat and finish with the full map. Check every rendered frame before rehearsal.

### Choose the path

| Path | Choose when | Build and hand over |
| --- | --- | --- |
| Marp slides (default) | The content needs frequent edits, the talk is mostly explanation or evidence, or the venue needs a conventional deck | Markdown source and local HTML, PDF or PPTX |
| Interactive HTML presentation | The presenter needs click-by-click reveals, branching to detail in Q&A, interactive comparisons or spatial explanation that a static slide cannot show as well | Local browser deck, with PDF or PPTX of the same story and, for motion essential to the message, an MP4 fallback |
| Video | The audience should see an exact timed sequence, such as a product walkthrough, opening sequence or a talk without a live presenter | Approved shot list, source assets and editable composition, MP4, captions, poster frame and manifest; use a static fallback for essential information |

- The agent chooses the simplest path that fits the audience, time limit, venue's hardware and file requirements, accessibility, editing time and available tools. Record why, the tool and pinned version, license, cost, data leaving the device and fallback in the script or its accompanying record. Respect the project settings and checkpoint owner. Keep the chosen path and engine once work begins. Record the reason before any change; if the script and scene document have already been approved, ask their checkpoint owner before changing the path or engine, wherever it was recorded. Rebuild and check the affected deliverables, and repeat the rehearsal if it already happened. With NEXUS or the default `human: presentation-files` view, the three paths are deliverables within that view; where no particular tool or output has been fixed, the agent chooses without a separate tool-choice checkpoint. If the project fixed the human view to a particular tool or output, keep it and ask its owner before switching away from it. An existing `human: slides` entry may reflect approval of the former default even without a separate decision or note. Keep slides as its human view; video or HTML may supplement it, but ask its owner before replacing slides or switching to `presentation-files`. This protection holds even on NEXUS, which remains the stage view while the approved output is preserved. Do not rewrite the settings until approved. A changed human view, spending or sending material to a new service still follows the project's approval rules.
- Decide each slide's message and visuals with [slide-visuals.md](slide-visuals.md). Use [deck-tools.md](deck-tools.md) for deck engines and `corthex-uxui` after script approval for deck screen craft and checks. Use `corthex-video` for MP4 production and its current media providers and terms. These references record the checked terms and local versus hosted paths. Prefer local, project-scoped tools; do not install a new global skill or send files, enable telemetry, create an account or spend money without the applicable permission.
- If combining a live deck and an opening or demo video, make both from the same scene table and count the video's length in the talk. Rehearse the whole sequence and the fallback, not only the individual files.

### Marp slides

- Write Markdown for Marp, by default `docs/presentation/slides.md`. Use an approved, verified Marp CLI. For setup, follow the [deck tools boundary](deck-tools.md) in a fresh cache outside the project. From that cache, use the verified npm with the isolated configuration and `npm --prefix "$tool_dir" --registry=https://registry.npmjs.org/ --strict-ssl=true --userconfig="$tool_dir/user.npmrc" --globalconfig="$tool_dir/global.npmrc" install --ignore-scripts --save-exact @marp-team/marp-cli@<exact-version>` once the release is reviewed. Run from the cache with absolute paths, for example `"$tool_dir/node_modules/.bin/marp" "$source" -o "$output"` (on Windows use its verified `marp.cmd`). Add `--pdf` or `--pptx` for those. Marp CLI needs Node.js 18 or later; PDF and PPTX also need Chrome, Edge or Firefox. Its ordinary PPTX is rendered slide images with notes; editable PPTX (`--pptx --pptx-editable`) is experimental, needs LibreOffice and does not retain the notes. If the required runtime is missing, name it and use the Markdown source or another already available, approved path until it is installed.
- If the project already uses a hosted human view and sending the material there is allowed, Claude Slides (`/slides <brief>` where available) or Claude Design can build the deck from that scene table and export PPTX or PDF. Do not assume that a hosted artifact is a local file.

### Interactive HTML presentation

- Use reveal.js or Slidev for a content-led interactive deck, HyperFrames' local presenter mode for a deck already built for that engine, or custom HTML/CSS/JS (with three.js only where 3D earns its place) for a story whose visual space itself conveys the message. Do not layer deck engines. A striking opening and a visual metaphor that returns at the end can help a story; they are not reasons to use 3D for readable charts.
- Break a scene into presenter-triggered beats when new information needs to be revealed. Give each beat a stable location, what changes on screen and notes. Preserve next/previous, direct scene navigation, presenter notes and a timer; make skipping a long transition possible. Optional branches return to the beat that opened them. Keep all essential text available as text, make keyboard controls usable and support reduced motion. Do not force the presenter to wait for a movie to play.
- Bundle local fonts and assets. On the actual presentation machine, rehearse without the network, with the projector's resolution, and with WebGL unavailable if used. Inspect stills at several intermediate points of important transitions as well as their endpoints; a stated duration is not proof that the visual change occupies that duration. Measure playback performance and reduce visual detail or use the fallback when needed.
- From the same table, export the settled view of each scene as PDF or PPTX and keep its notes with that export, and delegate a separate timed video to `corthex-video` for motion that a still cannot explain. Keep these locally and test opening them. HyperFrames' slideshow and video are different formats: use its presenter mode for a live deck, not the video render command (which may render only the first slide).

### Video

Hand the approved inputs to `corthex-video`; it owns media production, not this stage's presentation decisions. Provide this handoff:

- The approved script revision, unchanged five-column SCENE table and relevant SCENE IDs, one message per scene, exact narration and claims with their sources, and how the scenes fit the total talk time.
- Audience, scene durations and total duration, target aspect ratio, resolution/playback environment, sound and caption requirements, deliverables, approved path/engine constraints and fallback for the venue.
- Authorized actual product recordings, their revisions, rehearsed actions, test inputs and expected results, permitted assets/rights, the available tool/provider constraints, intended budget and any already approved transfer scope. Do not invent missing evidence or presume that a file/provider is authorized.
- The user's agreement to the linked scene document, with its record and revision, meeting the video skill's document contract: whole storyboard table first (chapter number with SCENE ID, title, intended content, duration), then each chapter's title → spoken sentence → screen, with what moves where and how, ordered cuts, lengths, numbers and sources. If a new or amended video scene document is needed, write it at the project's chosen records location (else the profile's) and obtain the user's agreement before production. No assets, video generation or rendering before that agreement, including for a draft. It precedes the video production plan/budget approval. Keep this detail in the separate scene document, not new columns or trace IDs in the stage table.

At picture lock, receive the final captures and lines for step 5's per-screen line check; return the user's recorded agreement to the exact revised storyboard for the video before final narration or the final video. Then receive the linked shot list, selected media with rights/hashes, editable composition, MP4, captions, poster, manifest and approval/measurement record, with an appropriate fallback. Use the approved source material and exact sourced overlays, not redrawn product evidence or pictorial code scenes. Follow the video skill's separate production approvals and full playback checks. The present skill keeps responsibility for the scene table, overall narrative, claims, format and full-length rehearsal. If the table changes, rebuild affected deliverables and check them again.

## Scene review document example

The linked review document (separate from the trace table) begins with this overview, then the sections in order:

```markdown
| Section (SCENE ID) | Title | Content | Duration |
| --- | --- | --- | --- |
| 1 (SCENE-001) | Ordering | Demo of FL-001 | 0:40 |

### 1. Ordering

Narration: "Three steps lead to the order confirmation."
Screen: Three planned steps (basis: example flow FL-001, to be verified at rehearsal).

| Cut | What moves, where and how | Duration |
| --- | --- | --- |
| 1 | First tap target highlighted in its view | 0:10 |
| 2 | Second view enters, its tap target highlighted | 0:10 |
| 3 | Third view enters, confirmation remains visible | 0:20 |
```

For still sections, give the screen details without cuts. The example is a planning document, not a measured product claim.

## Output template

```markdown
| ID | Message | On screen | Narration | Time |
| --- | --- | --- | --- | --- |
| SCENE-001 | Ordering takes three taps | Demo of FL-001 | "..." | 0:40 |
```
