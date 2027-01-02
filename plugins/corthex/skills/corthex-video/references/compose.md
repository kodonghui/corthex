# Hybrid shots, composition and delivery

## Hybrid route

### When to choose it

Use a hybrid shot when sources from different routes must coexist. Examples are real screen capture with a timed callout, a rendered object over a filmed plate, or precise 3D contact against a generated background. See [the timeline](timeline.md) for layer and event fields.

### Sequence and deliverables

1. Secure the source of evidence, event layer and shared timeline. Identify what must remain visible, and lock the source versions and color spaces.
2. Composite the low-cost layers with matching view, size, timing, and color. Plan occlusion masks, contact shadows, reflections, attenuation and edge treatment. Save the editable composition, layer IDs, exact input versions and composited preview.
3. Replace each proxy with its selected final file. Keep the used layers, mattes and settings needed to rebuild the final shot. Mark the shot final only when every used layer and the composite are final. Apply [the final timeline check](timeline.md#replace-shots-and-check-the-timeline). [Blender image planes](https://docs.blender.org/manual/en/5.3/modeling/meshes/import_images_as_planes.html) · [Blender render passes](https://docs.blender.org/manual/en/5.3/render/layers/passes.html)

### Pass criteria

Compare perspective, parallax, focus, motion blur, light, colors, alpha edges and who occludes whom at the overlap. Compare contact and the intended event on its layer and in the final composite. Keep overlays clear of real results. In a tracking shot, review the horizon and scene landmarks across the entire span. Check whether the ending and cut work after the substitution.

### Cost and time

Add source costs once across the routes and estimate tracking, mattes, compositing and revisions. Sum sequential work. For independent work performed concurrently, use the slowest elapsed path plus merge work, with allowance for competing machine resources. Include plates, rendered layers and passes, composite frames and temporary encodes in peak disk use.

### Common defects and fixes

Fix the layer responsible for a sliding floor contact, wrong reflection, drifting background or visible matte fringe. A moving camera over a flat plate can need projection or tracking. Keep the exact-event layer untouched when a background alone needs repair. If a callout hides the product's result or an important final pose, move or retime that overlay within the agreed edit and check the result. [Blender UV Project](https://docs.blender.org/manual/en/5.3/modeling/modifiers/modify/uv_project.html)

### When blocked

Pause the layer that lacks its source, rights or required technical input. Continue independent routes. Keep the composite pending if a required layer or the combined shot still fails. A new route for a blocked dependency needs agreement before use.

## Exact overlays

Add exact text, numbers, units, authorized logos and captions as separate editable overlays. Draw them from the titled source and approved copy. Add them in composition after generation. Leave readable original UI strings inside the recording as evidence. Keep incidental production notes in records and retain necessary sources, accessibility captions and required disclosures in the deliverable. Verify Korean type with [korean-text.md](korean-text.md). [W3C Korean Layout Requirements](https://www.w3.org/TR/klreq/) · [YouTube text and timeline](https://support.google.com/youtube/answer/13380879)

## Local edit and picture lock

Use an existing local editor, Blender or FFmpeg. Resolve the exact approved executable from an absolute path or an absolute folder on PATH. Use local inputs and fonts and pin their hashes, editor and encoder versions, trim and speed, ordered layers, color transforms and sound settings. Ask before introducing a tool, transfer or cost that needs permission. Treat visual references as examples of techniques. Use original material and avoid copying an existing video or installing a prompt bundle.

- In the edit use source IDs and the selected ranges from [the timeline](timeline.md). Match picture, dialogue and captions through trims, transitions and retimes. Check both sides of each cut against the right source at its actual display time. Compare the locked edit with the agreed record using [the comparison](timeline.md#compare-against-agreement) when applicable.
- Composite scene-linear EXR passes in their recorded working space. Apply the display/look conversion once. Keep masks, normals and other data passes outside display transforms. Check alpha convention, color primaries, transfer, matrix and range for the chosen delivery. Decode the final video on the target player. [Blender color management](https://docs.blender.org/manual/en/5.3/render/color_management/displays_views.html)
- To test repeatability, render the fixed composition twice and compare decoded frames at the same times, e.g. with FFmpeg `framehash` in a fixed pixel format. Compare image pixels separately from container metadata and file integrity. Regeneration is outside that check. [FFmpeg framehash](https://ffmpeg.org/ffmpeg-formats.html#framehash)

### Reuse and resume shot renders

- Record the render revision and background used by each shot in the edit index. When fixing one shot, compare the source hashes in frame order before reusing the other shots' images.
- Resume with matching dimensions, sample count, render settings, camera, background and source versions. Use a new revision for changes. Skip only correctly numbered frames that decode at the expected size and have their required passes. Make that check before setting up each independent or baked frame. Save each new PNG to a temporary sibling file and rename it to the final name after a successful save and check.
- Blending whole frames for motion blur can make objects appear twice. Render with enough subframe samples across the shutter interval or use a sharp frame. Check the result at normal speed. [Cycles motion blur](https://docs.blender.org/manual/en/5.3/render/cycles/render_settings/motion_blur.html)

## Sound

Use the [workflow's picture and line checks](workflow.md#3-production) for final voice. Keep voice, effects, ambience and music on separate tracks or stems. Make effects audible on the actual playback device. For an impact such as a cup on a desk, layer a direct attack, the material's decaying resonance, any secondary movement, early reflections and the room tail. Use cleared recordings or original effects, and check speech and the cue on a phone speaker, mono output and the destination setup. Carry ambience across a cut if the point of listening stays put. When effects are tied to events, plan audible ambience, tails or a closing cue that serve the scene during the opening, gaps between events and the finish. Adjust music or effects when they obscure dialogue or the sound that makes the action intelligible. [OpenStax, sound intensity](https://openstax.org/books/university-physics-volume-1/pages/17-3-sound-intensity) · [Web Audio spatialization and convolution](https://www.w3.org/TR/2021/CR-webaudio-20210114/)

Choose the listening point. For a distant event, direct sound arrives at `event time + distance / 343 m/s` in the timeline model, an approximation for air near 20 °C. For example, 50 m gives about 146 ms of intentional delay. Record the event and `distance_m`, then set the sound onset at the corresponding output frame. With an existing recording, account for propagation already present in its synchronized sound. Compare the encoded onset with the intended arrival. Check close effects and lip sync near their actual cues, and distinguish an intended distance delay from playback or encoder offset. [OpenStax, speed of sound](https://openstax.org/books/university-physics-volume-1/pages/17-2-speed-of-sound) · [ITU-R BT.1359-1](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I%21%21PDF-E.pdf)

Choose the [destination's loudness limits](checklist.md#4-loudness). Measure integrated loudness and true peak for the actual mix and again after encoding. Keep the output audio rate explicit when resampling.

```sh
'<ffmpeg>' -i out.mp4 -vn -af ebur128=peak=true -f null -
'<ffmpeg>' -i out.mp4 -c:v copy -af 'loudnorm=I=-16:TP=-1.5' -c:a aac -ar 48000 adjusted.mp4
```

The second command illustrates adjustment to a local starting target on a file with audio. Match the settings to the actual destination and use a new path. Re-run the measurement on the decoded encode. Follow the delivery profile for sample rate, channel layout and any short-term loudness limit. [FFmpeg ebur128 and loudnorm](https://ffmpeg.org/ffmpeg-filters.html)

## Encode and hand over

Use the agreed dimensions, frame rate and audio layout. A common compatible MP4 is H.264 with `yuv420p`, AAC when sound is used, and fast start for network playback. Check the installed encoder and player support. For an image sequence, use its actual starting number and the timeline's frame rate at input, and verify duration and synchronization with the rendered output. [FFmpeg image sequences and MP4](https://ffmpeg.org/ffmpeg-formats.html) · [YouTube upload encoding](https://support.google.com/youtube/answer/1722171)

For a plate and region edit, keep the per-camera background plates, region images and a map from output frames to source frame numbers. Check that the map covers the expected output count, including repeated frames. Stream the full composited frames as packed RGB bytes to the encoder's standard input in output order. This video-only example assumes the bytes are already full-range Rec.709 RGB. [FFmpeg rawvideo](https://ffmpeg.org/ffmpeg-formats.html#rawvideo)

```sh
'<ffmpeg>' -n -f rawvideo -pixel_format rgb24 -video_size WIDTHxHEIGHT -framerate FPS -i pipe:0 \
  -vf 'setparams=color_primaries=bt709:color_trc=bt709,scale=in_range=full:out_range=tv:out_color_matrix=bt709' \
  -c:v libx264 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -movflags +faststart output.mp4
'<ffprobe>' -v error -select_streams v:0 -count_frames \
  -show_entries stream=nb_read_frames,color_space,color_transfer,color_primaries,color_range -of json output.mp4
```

Compare the decoded `nb_read_frames` with the expected output count. Record the input color space and verify output primaries, transfer, matrix and range. [FFmpeg scale and setparams](https://ffmpeg.org/ffmpeg-filters.html) · [ffprobe](https://ffmpeg.org/ffprobe.html)

Deliver the checked MP4, editable timeline and composition, selected permitted sources or retrieval references, captions, poster, applicable sound stems, rights and approvals index and review record. Include and test the required fallback. Do full playback and follow the [final checklist](checklist.md).
