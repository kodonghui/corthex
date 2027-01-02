# Timeline and shot revisions

Keep one working `timeline.json` for the rough cut, shot production and finishing. Store versioned media under `shots/<id>/<revision>/`, the editable cut under `edit/` and final files under `delivery/` or the project's equivalents. Keep the approved records and the [manifest](manifest.example.json) linked to the timeline. The manifest indexes rights, approval records, file hashes and deliverables. Put edit times, source spans, cues and frame rate in the timeline.

## Format

This fictional example uses one 3D shot. `frames` at the top level is the output count. A range is zero-based, start-inclusive and end-exclusive, so `[0, 48)` is Blender frames 1–48. Let the starter and check tools handle the conversion. A handle outside the cut and a simulation preroll stay out of the output range.

```json
{
  "video": "VID-lamp",
  "storyboard": "r1",
  "fps": "30/1",
  "size": [1080, 1920],
  "frames": 300,
  "inputs": {
    "marble": "1",
    "ramp": "2",
    "lamp": "1",
    "camera": "1",
    "roll-cache": {"version": "1", "made_with": {"marble": "1", "ramp": "2"}}
  },
  "shots": [
    {"id": "S01", "frames": [0, 300], "route": "3d", "stage": "proxy",
     "source": "shots/S01/r1", "uses": {"marble": "1", "ramp": "2", "lamp": "1", "camera": "1", "roll-cache": "1"}}
  ],
  "events": [
    {"id": "E01", "shot": "S01", "frame": 196, "timing": "exact", "what": "Marble touches the plate"},
    {"id": "E02", "shot": "S01", "frame": 200, "timing": "exact", "what": "Lamp turns on"}
  ],
  "ending": {"shot": "S01", "frames": [216, 300], "state": "Marble rests on the plate and the wall stays lit"},
  "sounds": [{"id": "A01", "event": "E01", "frame": 196, "what": "Soft click"}],
  "overlays": [{"id": "T01", "frames": [0, 75], "text": "켜질까?", "lang": "ko"}],
  "lines": []
}
```

| Field | Record |
| --- | --- |
| `video`, `storyboard`, `fps`, `size` | Video ID, storyboard version, output fps as a whole number or rational string such as `30000/1001`, and width/height in pixels |
| `inputs` | Current version of each shared input, such as a rig, set, material, camera, plate or font. A cache has `version` and `made_with`, the input versions that produced it. Keep evaluated camera settings with their scene revision |
| `shots[].id`, `shots[].source`, `shots[].uses` | Stable shot ID, source folder for one immutable picture revision, and versions of inputs that actually built the shot |
| `shots[].route`, `shots[].stage` | `3d`, `generation`, `capture`, `motion-graphics` or `hybrid`. Stage is `placeholder`, `proxy` or `final`. |
| `shots[].layers` | Required for `hybrid`, e.g. `[{"id":"L1","route":"3d","stage":"final"},{"id":"L2","route":"generation","stage":"proxy"}]`. A layer can have its own `uses` and `media`. The shot can be final only when all its used layers and its composite are final |
| `shots[].media` | Source span for a recorded, filmed or generated clip, e.g. `{"id":"REC-01","fps":"30/1","frames":[300,600],"speed":1}`. For variable frame rate use actual presentation timestamps in `"seconds":[10.0,20.0]` in place of source `fps` and `frames`. Link the media ID to the exact original and hash in the manifest |
| `shots[].transition` | Optional declared main-track overlap with the next shot, e.g. `{"type":"dissolve","frames":12}` in output frames. Concurrent layers and overlays sit on top of the main track |
| `events[]` | Event ID, `shot`, output `frame`, `what` and `timing`. `exact` must land on that frame. `order` follows the listed order within any supplied `window` `[a,b)`. For hybrid use `layer` for the layer showing the event. Exact events cannot be on a generation shot or generation layer |
| `ending` | Shot ID, output range and visible final state |
| `sounds[]` | Sound ID, linked `event`, `what` and onset `frame`, including any delay. Optional `distance_m` uses the delay in [compose.md](compose.md#sound) |
| `overlays[]`, `lines[]` | Overlay ID, output range, text and language. Spoken lines are `{"id":"N01","shot":"S01","text":"..."}`, including lines edited from an existing recording. Use an empty list for a video without speech |

A span of 300 source frames at 30 fps and normal speed uses 240 output frames at 24 fps. Distinguish identity from length. Using `[0,300)` in place of agreed `[300,600)` can satisfy length while showing a different action. [OpenTimelineIO time ranges](https://opentimelineio.readthedocs.io/en/latest/tutorials/time-ranges.html)

## Replace shots and check the timeline

Keep the same output span while replacing a placeholder or proxy with a finished source. Give a changed picture a new `source` revision. Keep the old sources and their hashes while reviewing the replacement. Check both neighboring cuts, sound and caption cues, the event and the ending in context. When an input changes, review every shot or layer that used it, including through `made_with`. Update `uses` only after the affected work is revised and checked. Rebuild a stale cache under its own version using [the 3D route](route-3d.md). [Blender Studio workflow](https://studio.blender.org/tools/pipeline/workflow)

```sh
python3 '<skill>/scripts/timeline-check.py' timeline.json
python3 '<skill>/scripts/timeline-check.py' timeline.json --final
```

Use the absolute path to the installed skill in the commands here. On Windows use `py -3` or the installed Python executable. The [checker](../scripts/timeline-check.py) fails on gaps, undeclared overlaps, incomplete coverage, misplaced or disordered events, exact events assigned to generation, missing hybrid layers, stale input or cache versions, invalid ending ranges, unknown sound events and sound onset over one output frame from the expected arrival. It checks source duration at the declared speed to within one output frame. By default it reports unfinished shots, the ending length and overlays over the ending. `--final` fails on a non-final shot or a required hybrid layer whose stage is absent or non-final, naming the affected IDs. Check visually that the chosen layers and expected evidence are actually in the composite. Use `--json` for machine output. Exit 0 passes, 1 reports findings and 2 indicates unreadable input.

## Compare against agreement

At the picture-and-lines checkpoint save the exact reviewed timeline as an immutable file and link its path and SHA-256 hash to the user's agreement and the manifest. For existing-footage edits, do the same for the agreed edit list in timeline format, including actual source IDs and spans. Use the applicable checkpoint in [workflow.md](workflow.md#when-to-ask). Keep every saved agreement copy intact.

```sh
python3 '<skill>/scripts/timeline-check.py' --against edit/agreed.json timeline.json
```

Before final recording and before final rendering, verify the saved file against its recorded hash and run this comparison. The checker reports changes to the shot source, media, inputs in use, layer content, output range, overlays, spoken lines and ending. Use `--final` to check shot and layer readiness. A same-length source replacement still changes the edit list. Compare the actual immutable pictures, lines and associated source hashes as well. On findings stop that operation, get renewed agreement for the affected scenes, save a new agreed snapshot and replace the affected voice where needed. If the storyboard itself changed, use its new version and agreement under the [render check](workflow.md#render-agreement).

## Measure time and disk

Use [render-estimate.py](../scripts/render-estimate.py) with probe objects `{"width", "height", "seconds", "bytes"}` from representative frames at two or more sizes with the same scene and settings. Use more than one frame per size when costs vary. The tool takes medians by size and fits time and bytes against pixel count with nonnegative slope and intercept. Supply the number of frames that actually differ and any fixed seconds, such as initialization and a reusable background render.

```sh
python3 '<skill>/scripts/render-estimate.py' PROBES.json --size 1080x1920 --frames 306
python3 '<skill>/scripts/render-estimate.py' PROBES.json --size 1080x1920 --frames 306 --fixed SECONDS --max-seconds N --max-bytes N --out DIR --reserve BYTES
```

Use actual limits in place of placeholders. The tool reports time, disk and probe count. With `--out` it checks the selected volume's free space less the reserve. Add other simultaneous storage such as original media, caches, alpha passes, composition frames and temporary encodes to the budget. Use actual measured wall time for each part of the job. The observed time errors in a CPU-only experiment ranged from −3.5% to +15.9% over four comparisons. Exit 0 is within the supplied limits, 1 is above a limit, and 2 indicates unreadable input.
