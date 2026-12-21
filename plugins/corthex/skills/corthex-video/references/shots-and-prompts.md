# Shots, visual assets and prompts

## One source for each shot

Draft the shot list from the agreed scene document during planning and obtain gate A approval before making assets (see [workflow.md](workflow.md)); never render a shot before agreement. For a talk, link a shot to its approved SCENE without changing the scene table; use a suffix such as `SCENE-001/01`. For a standalone work, use local shot numbers. These are production references, not new CORTHEX stage IDs.

| Field | What belongs here |
| --- | --- |
| Scene/shot, edit IN/OUT, source duration | Planned seconds and frames at output fps, plus any handles and the actual selected trim |
| Message, purpose and picture kind | One visual change; generated asset, real footage, real recording or specifically approved informational code scene |
| Composition and continuity | Shot scale, subject/eyeline, camera axis, light, art direction, identity and props; space for later copy/captions |
| Asset references | IDs/versions of character, style, background, object, first frame, optional last/intermediate frames |
| Motion and camera | Main and secondary action, camera direction and speed, one intended end state |
| Cut, overlays, sound | Connection to preceding and next shot, exact copy source, narration/effect cues, audio track |
| Generation and selection | Provider, model ID/version, mode, duration, ratio, resolution, references, candidate IDs/files, cost and selected file hash |
| Rights and checkpoints | Rights for every file, scope of transfer, scene document agreement and gates A/B/C with the recorded approval references |

## Lock the artwork before motion

| Asset | Make or select | Review |
| --- | --- | --- |
| Style sheet | A small set of named colours, light direction/quality, material, depth, framing, reference rights | One visual world, chosen by the message and the brand, not random style words |
| Character sheet | Front, three-quarter, side and full figure plus necessary expressions and detail | Face, silhouette, proportions, wardrobe, hair, hands and any asymmetric features stay fixed |
| Object sheet | Several angles, relative scale, texture, real shape, actual logo file kept separately | Correct number, form and identity of objects; no made-up product feature |
| Background plate | Clean room/space without the subject, wide and closer views, camera axis and light | Stable geometry, clear reserved title/safe areas |
| Keyframes | A complete composed still for each shot, optional ending/intermediate anchors | Same character, room, proportions, light and plausible action between anchors; no intended text or logo in generated pixels |
| Actual product evidence | Recording or supplied original of the approved real screen and result | Trace to revision, test run, approved actions and result, permissions and safe data |

Do not pass a multi-pose character sheet as the first video frame; the first frame is the intended full composed view. Use the sheet as a separate identity reference if supported and authorized. With an image editor, state precisely which region may change and which identity/style properties to keep. Review the stills side by side. Freeze selected files and hashes before the image-to-video call. A seed is a request setting, not proof of identity or deterministic output.

## Prompt structure

Use [OpenAI image prompting](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.6), [Veo prompt guide](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/video-gen-prompt-guide), [Omni prompt guide](https://aistudio.google.com/docs/omni#prompt-guide) and [Runway image-to-video guide](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide) for current mode-specific limits and instructions (checked 2026-12-08). Keep prompts and parameters for each candidate. Do not install or paste prompts or copy frames from a third-party catalog merely because they are public.

- **Image:** subject + role of each reference + environment + framing/eyeline + lighting/material/colour/style + identity and elements to keep + space for overlays. Example (written for this workflow):

```text
Reference 1 defines the same person's face, silhouette and wardrobe. Reference 2
defines the room, materials and light. Medium wide view of the person on the
right at the worktable, looking left toward the object. Preserve identity,
object shape and coherent shadows. Leave the lower-left area clear for a title
to be composed later. No written text or logo in the generated image.
```

- **Image-to-video:** one continuous shot if that is intended + concrete main movement + one secondary motion + camera position/direction/speed + ending pose + features that must remain. Do not replace the entire still with a new verbal image prompt. Set duration/aspect/resolution through supported API fields, not just prose. Separate reference/anchor modes where required. Example:

```text
One continuous view. Begin from the first approved image. The person reaches
for the object and places it in the position in the end image. A small fabric
movement follows the arm. The camera gently tracks right once. Keep the face,
clothing, proportions, object shape, room and light consistent; hold the ending
pose. Keep the later title area calm. Room ambience only; no speech or music.
```

Check the chosen model's audio mode; keep any generated sound only after review. Prefer a separate approved narration for exact spoken terminology. Use positive action directions; if the API has a distinct negative-prompt field, follow its own guide. Do not assume every model provides such a field. If anchors conflict, fix the stills and shorten or divide the shot. Do not solve an unavailable model by making a pictorial scene in code.

## Camera, action and cuts

| Term | Meaning and useful request |
| --- | --- |
| Establishing / wide / medium / close-up / insert | Space first, an action in context, then a significant detail |
| Locked-off | Camera stationary; complex subject motion or important detail remains clear |
| Pan / tilt | Rotate the camera from one position horizontally / vertically; "pan slowly across the room" |
| Dolly / push-in / pull-back | Camera moves toward or away from subject; perspective and near/far relationships change |
| Zoom | Lens/field of view changes, not camera position; do not substitute it for a dolly without reason |
| Track / truck / pedestal | Camera body moves sideways / vertically; guide a single direction |
| Orbit / arc | Camera moves around the subject; unseen surfaces make identity consistency harder, so check them |
| Rack focus | Focus plane changes from one object to another; avoid hiding essential copy |
| Anticipation / follow through / overlap | A preparatory move / lingering secondary movement / parts moving with slightly different timing |
| Hard cut / match cut / dissolve | Direct change / align shape, motion or eyeline / soften continuity where meaningful |
| Hold / slow motion / speed ramp | Keep the state for understanding / stretch uniformly / vary velocity. Record intentional holds |
| Whip pan / snap zoom / punch-in | Very fast pan that smears the frame (about 11 frames at 30 fps) / zoom in a few frames (about 4 at 30 fps) / a cut to a tighter framing with no move. Hide a cut in the whip; see [transitions.md](transitions.md) |
| Dolly zoom | Camera moves while the zoom compensates, so the subject keeps its size and the background stretches or squeezes; use once, for a realisation |
| Parallax / 2.5D camera | Layers move at different speeds by depth (for example near 100%, middle 50%, far 20%); a still split into layers with a small camera move |
| Motion blur | Blur along the direction of motion only; for film the shutter angle sets it (180° ≈ 1/48 s at 24 fps). In composed overlays, blur one axis only |
| Mask reveal / iris | Content appears through a growing shape; an iris opens or closes as a circle, often from the point that caused it |
| Zoom through | The camera rushes into an opening or object and comes out in the next scene; see [transitions.md](transitions.md) |
| Moving hold | A hold that keeps a small motion so the frame does not die; never a breathing or floating loop on titles |
| Stagger | Items start one after another (words 60–120 ms, list items 40–80 ms apart) |
| Squash and stretch | Shape compresses on impact and stretches in speed while keeping its volume (width × height ≈ constant); on letters and logos 1–3% at most |
| Count-up | A number rolls to its final value; the final value is exact, sourced and holds still |
| Kinetic typography | Type itself moves to carry meaning; composed as an overlay, never drawn by the generation model |

Camera directions refer to generated or filmed views, not drawing a person or room by moving HTML rectangles. Modest pan/zoom of an existing approved plate, crop, overlay transition, and the explicitly approved chart/diagram/kinetic type scene are composition operations (see [compose.md](compose.md)). Keep transitions meaningful; verify the whole cut, including the frames on both sides.

## Select with evidence

Start with two motion candidates from the approved still. Compare their first/middle/last frames and the entire action at playback speed: face, hands, poses, shape, colour, count, geometry, light, correct interaction with props, unwanted text or cuts, shot-to-shot gaze and timing. Record a reason for rejection and a variable to change in the next attempt. Do not let an attractive still hide broken movement; do not let an attractive single shot destroy continuity. A P0 blocks the selected file. See [checklist.md](checklist.md).
