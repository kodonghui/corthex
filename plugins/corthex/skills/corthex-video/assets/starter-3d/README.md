# 3D starter

[Korean](README.ko.md)

The marble rolls onto a pressure plate, switches on a lamp, and comes to rest while the lamp stays lit. The timeline is 10 seconds at 30 fps, with a 2.8-second hold. Tested with Blender 5.3.1. Blockout uses Workbench and final uses Cycles CPU.

Run from this folder with your installed Blender:

```sh
python ../../scripts/timeline-check.py timeline.example.json
blender -b --factory-startup --python-exit-code 1 --python scene.py -- --timeline timeline.example.json --look blockout --range 0:300 --out blockout --layout blockout-layout.json --scale 25 --threads 8
blender -b --factory-startup --python-exit-code 1 --python scene.py -- --timeline timeline.example.json --look final --range 195:201 --out final --layout final-layout.json --threads 8
python ../../scripts/timeline-check.py --layout blockout-layout.json final-layout.json
ffmpeg -framerate 30 -start_number 1 -i blockout/%06d.png -c:v libx264 -pix_fmt yuv420p blockout.mp4
```

Ranges use zero-based indices and exclude the end. Output names use Blender numbering, starting at `000001.png`. Each layout reports the actual render scale and evaluates every frame, including those outside the PNG range. Keep a separate output folder for each scene revision, look and scale. Rerun the same command to skip complete PNGs of the expected size. Identical poses and lighting reuse a PNG through a hard link where supported, with a copy as a fallback.

Replace `build_scene` to set the camera, objects and layout reference points. Replace `make_motion` with a function that applies a pose directly from the timeline frame and returns a hashable tuple covering every changing part of the picture. Both looks use that camera and pose. Customize `apply_look` when you need different surfaces or lighting. The scene stays in memory between frames. Add text and sound in the final edit.

Each newly rendered frame logs a `RENDER` JSON object with its size, elapsed render time and PNG bytes for [render-estimate.py](../../scripts/render-estimate.py). Probe with the intended look at two or more scales and use a fresh output folder per scale. Count unique frames and budget extra space on filesystems that copy repeated PNGs.
