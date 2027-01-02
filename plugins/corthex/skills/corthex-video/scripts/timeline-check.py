#!/usr/bin/env python3
"""Check an edit timeline, an agreed revision or two evaluated 3D layouts."""
import argparse
from collections import defaultdict, deque
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys


ROUTES = ("3d", "generation", "capture", "motion-graphics", "hybrid")
STAGES = ("placeholder", "proxy", "final")
POINTS = "major_objects_top_left_px_and_depth_m"


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def nat(value):
    return type(value) is int and value >= 0


def number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def frame_range(value):
    return (isinstance(value, list) and len(value) == 2 and all(map(nat, value))
            and value[0] < value[1])


def contains(outer, inner):
    return outer[0] <= inner[0] < inner[1] <= outer[1]


def intersects(left, right):
    return max(left[0], right[0]) < min(left[1], right[1])


def rate(value):
    if nat(value) and value > 0:
        return Fraction(value)
    if isinstance(value, str) and re.fullmatch(r"[0-9]+/[0-9]+", value):
        numerator, denominator = map(int, value.split("/"))
        if numerator and denominator:
            return Fraction(numerator, denominator)
    return None


def nonfinite(value):
    raise ValueError("Invalid number %s" % value)


def finite_float(value):
    result = float(value)
    if not math.isfinite(result):
        nonfinite(value)
    return result


def unique_fields(fields):
    result = {}
    for key, value in fields:
        if key in result:
            raise ValueError("Duplicate field %r" % key)
        result[key] = value
    return result


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), parse_float=finite_float,
                          parse_constant=nonfinite, object_pairs_hook=unique_fields)
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError("Could not read %s (%s)" % (path, error)) from error


def ids(data, key, add, label=None, required=False):
    label = label or key
    value = data.get(key, None if required else [])
    if not isinstance(value, list):
        add("error", "format", "%s must be a list" % label)
        return {}
    result = {}
    for index, record in enumerate(value):
        if not isinstance(record, dict) or not nonempty(record.get("id")):
            add("error", "format", "%s[%d] must have an ID" % (label, index))
        elif record["id"] in result:
            add("error", "format", "%s repeats ID %s" % (label, record["id"]))
        else:
            result[record["id"]] = record
    return result


def version_map(value):
    return isinstance(value, dict) and all(nonempty(k) and nonempty(v) for k, v in value.items())


def input_versions(data, add):
    raw = data.get("inputs")
    if not isinstance(raw, dict):
        add("error", "format", "inputs must be an object")
        return {}, {}
    current, caches = {}, {}
    for name, value in raw.items():
        if nonempty(name) and nonempty(value):
            current[name] = value
        elif (nonempty(name) and isinstance(value, dict) and nonempty(value.get("version"))
              and version_map(value.get("made_with"))):
            current[name], caches[name] = value["version"], value["made_with"]
        else:
            add("error", "format", "inputs.%s needs a version or an object with version and made_with" % name)
    parents, stale = defaultdict(list), {}
    for name, dependencies in caches.items():
        for dependency, version in dependencies.items():
            parents[dependency].append(name)
            if current.get(dependency) != version:
                stale[name] = "%s was %s, current version is %s" % (
                    dependency, version, current.get(dependency, "unlisted"))
    queue = deque(stale)
    while queue:
        dependency = queue.popleft()
        for parent in parents[dependency]:
            if parent not in stale:
                stale[parent] = "depends on stale cache %s" % dependency
                queue.append(parent)
    return current, stale


def check_media(media, label, span, fps, add):
    if not isinstance(media, dict) or not nonempty(media.get("id")):
        add("error", "format", "%s media needs a source ID" % label)
        return
    speed = media.get("speed")
    if not number(speed) or speed <= 0:
        add("error", "format", "%s media needs a positive speed" % label)
        return
    source_frames, seconds = media.get("frames"), media.get("seconds")
    if "seconds" in media:
        if ("fps" in media or "frames" in media or not isinstance(seconds, list)
                or len(seconds) != 2 or not all(map(number, seconds))
                or not 0 <= seconds[0] < seconds[1]):
            add("error", "format", "%s media needs one source interval, in seconds or in frames with fps" % label)
            return
        duration = Fraction(str(seconds[1])) - Fraction(str(seconds[0]))
        units, interval = "source seconds", seconds
    else:
        source_fps = rate(media.get("fps"))
        if not source_fps or not frame_range(source_frames):
            add("error", "format", "%s media needs source frames and fps" % label)
            return
        duration = (source_frames[1] - source_frames[0]) / source_fps
        units, interval = "source frames at %s fps" % source_fps, source_frames
    where = "%s uses %s [%s, %s) %s at %sx speed" % (
        label, media["id"], *interval, units, speed)
    add("info", "media-source", where)
    if span and fps:
        length = duration * fps / Fraction(str(speed))
        if abs(length - (span[1] - span[0])) > 1:
            add("error", "media-duration", "%s, covering %.2f output frames, expected %d" % (
                where, length, span[1] - span[0]))


def check_shots(data, count, fps, final, add):
    shots = ids(data, "shots", add, required=True)
    versions, stale = input_versions(data, add)
    intervals, layer_routes, transitions = [], {}, {}

    def check_source(record, label, span, require_stage):
        stage = record.get("stage")
        if stage not in STAGES and (require_stage or "stage" in record):
            add("error", "format", "%s needs a stage: placeholder, proxy or final" % label)
        elif stage != "final":
            add("error" if final else "warn", "stage", "%s is %s" % (label, stage or "missing a stage"))
        uses = record.get("uses", {} if not require_stage else None)
        if not version_map(uses):
            add("error", "format", "%s uses must be an object of input versions" % label)
        else:
            for name, version in sorted(uses.items()):
                if versions.get(name) != version:
                    add("error", "stale-input", "%s uses %s version %s, current version is %s" % (
                        label, name, version, versions.get(name, "unlisted")))
                if name in stale:
                    add("error", "stale-cache", "%s uses stale cache %s (%s)" % (label, name, stale[name]))
        if "media" in record:
            check_media(record["media"], label, span, fps, add)

    for name, shot in shots.items():
        label = "Shot %s" % name
        span = shot.get("frames")
        if not frame_range(span):
            add("error", "format", "%s needs a non-empty frame range [start, end)" % label)
            span = None
        else:
            intervals.append((span[0], span[1], name))
            if count and span[1] > count:
                add("error", "shot-range", "%s ends after frame %d" % (label, count))
        route = shot.get("route")
        if route not in ROUTES or not nonempty(shot.get("source")):
            add("error", "format", "%s needs a known route and a source revision" % label)
        check_source(shot, label, span, True)

        if route == "hybrid":
            layers = ids(shot, "layers", add, label + " layers", required=True)
            if not layers:
                add("error", "hybrid", "%s has no layers" % label)
            layer_routes[name] = {}
            for layer_id, layer in layers.items():
                layer_label = "%s layer %s" % (label, layer_id)
                layer_route = layer.get("route")
                if layer_route not in ROUTES[:-1]:
                    add("error", "format", "%s needs a route" % layer_label)
                layer_routes[name][layer_id] = layer_route
                check_source(layer, layer_label, span, False)

        if "transition" in shot:
            transition = shot["transition"]
            if (not isinstance(transition, dict) or not nonempty(transition.get("type"))
                    or not nat(transition.get("frames")) or transition["frames"] == 0):
                add("error", "format", "%s transition needs a type and a positive frame count" % label)
            else:
                transitions[name] = transition["frames"]

    cursor, earlier_end, previous = 0, 0, None
    for start, end, name in sorted(intervals):
        if start > cursor:
            add("error", "shot-gap", "Shot %s follows a gap [%d, %d)" % (name, cursor, start))
        if previous is not None:
            previous_end, previous_name = previous
            overlap = max(0, min(previous_end, end) - start)
            declared = transitions.get(previous_name, 0)
            if overlap != declared:
                add("error", "shot-overlap", "Shots %s and %s overlap by %d frames, transition declares %d" % (
                    previous_name, name, overlap, declared))
            if earlier_end > start:
                add("error", "shot-overlap", "Shot %s has an undeclared overlap before its preceding shot" % name)
            earlier_end = max(earlier_end, previous_end)
        cursor, previous = max(cursor, end), (end, name)
    if previous and previous[1] in transitions:
        add("error", "shot-overlap", "Shot %s has a transition without a next shot" % previous[1])
    if not intervals or (count and cursor != count):
        add("error", "shot-coverage", "Shots must cover [0, %s), last covered end is %d" % (count, cursor))
    return shots, layer_routes


def check_timeline(data, final, add):
    if not isinstance(data, dict):
        add("error", "format", "Timeline must be an object")
        return
    fps, count, size = rate(data.get("fps")), data.get("frames"), data.get("size")
    if not fps:
        add("error", "format", "fps must be a positive integer or num/den")
    if not nat(count) or count == 0:
        add("error", "format", "frames must be a positive integer")
        count = None
    if not isinstance(size, list) or len(size) != 2 or not all(nat(v) and v > 0 for v in size):
        add("error", "format", "size must contain two positive integers")
    for key in ("video", "storyboard"):
        if not nonempty(data.get(key)):
            add("error", "format", "%s must be non-empty text" % key)
    shots, layers = check_shots(data, count, fps, final, add)
    events = ids(data, "events", add)

    def shot_for(value):
        return shots.get(value, {}) if isinstance(value, str) else {}

    previous_order = None
    for name, event in events.items():
        frame, timing = event.get("frame"), event.get("timing")
        shot_name, layer = event.get("shot"), event.get("layer")
        shot = shot_for(shot_name)
        span = shot.get("frames")
        if (not nat(frame) or not frame_range(span) or not span[0] <= frame < span[1]
                or count is not None and frame >= count):
            add("error", "event-range", "Event %s is outside its shot %s" % (name, shot_name))
        if timing not in ("exact", "order") or not nonempty(event.get("what")):
            add("error", "format", "Event %s needs timing (exact or order) and a description" % name)
        route = shot.get("route")
        if route == "hybrid":
            route = layers[shot_name].get(layer) if isinstance(layer, str) else None
            if route is None:
                add("error", "event-layer", "Event %s needs a known layer in shot %s" % (name, shot_name))
        elif "layer" in event:
            add("error", "event-layer", "Event %s names a layer outside a hybrid shot" % name)
        if timing == "exact" and route == "generation":
            location = "shot %s" % shot_name
            if shot_name in layers:
                location += " layer %s" % layer
            add("error", "exact-event", "Exact event %s is on generation %s" % (name, location))
        if timing == "order" and nat(frame):
            window = event.get("window")
            if "window" in event and (not frame_range(window) or not window[0] <= frame < window[1]):
                add("error", "event-window", "Order event %s is outside its window %s" % (name, window))
            if previous_order and frame <= previous_order[0]:
                add("error", "event-order", "Event %s is out of order after %s" % (name, previous_order[1]))
            previous_order = frame, name

    ending = data.get("ending")
    ending_seconds, end_span = None, None
    if not isinstance(ending, dict) or not nonempty(ending.get("state")):
        add("error", "ending", "Missing ending with a visible final state")
    else:
        end_span = ending.get("frames")
        shot_span = shot_for(ending.get("shot")).get("frames")
        if (not frame_range(end_span) or not frame_range(shot_span)
                or not contains(shot_span, end_span) or count is not None and end_span[1] > count):
            add("error", "ending", "The ending is outside its shot or past the last frame")
            end_span = None
        elif fps:
            ending_seconds = float((end_span[1] - end_span[0]) / fps)
            add("info", "ending", "The ending lasts %.3f s" % ending_seconds)

    for name, sound in ids(data, "sounds", add).items():
        event_id, frame, distance = sound.get("event"), sound.get("frame"), sound.get("distance_m", 0)
        event = events.get(event_id) if isinstance(event_id, str) else None
        if event is None:
            add("error", "sound-event", "Sound %s names unknown event %s" % (name, event_id))
        if (not nat(frame) or count is not None and frame >= count or not number(distance)
                or distance < 0 or not nonempty(sound.get("what"))):
            add("error", "format", "Sound %s needs an in-range frame, a description and a non-negative distance" % name)
        elif event and nat(event.get("frame")) and fps:
            expect = event["frame"] + Fraction(str(distance)) * fps / 343
            if abs(expect - frame) > 1:
                add("error", "sound-timing", "Sound %s is at frame %d, expected %.2f (within 1 frame)" % (
                    name, frame, expect))

    for name, overlay in ids(data, "overlays", add).items():
        span = overlay.get("frames")
        if (not frame_range(span) or count is not None and span[1] > count
                or not nonempty(overlay.get("text")) or not nonempty(overlay.get("lang"))):
            add("error", "format", "Overlay %s needs an in-range frame span, text and language" % name)
        elif end_span and intersects(span, end_span):
            add("warn", "ending-overlay", "Overlay %s overlaps the ending" % name)
    for name, line in ids(data, "lines", add).items():
        if not shot_for(line.get("shot")) or not nonempty(line.get("text")):
            add("error", "format", "Line %s needs a known shot and text" % name)
    return ending_seconds


def agreed_shots(data):
    def records(key):
        group = data.get(key)
        if not isinstance(group, list):
            return []
        return [row for row in group if isinstance(row, dict) and nonempty(row.get("id"))]

    shots = {}
    events, sounds, lines, overlays = map(records, ("events", "sounds", "lines", "overlays"))
    for shot in records("shots"):
        name = shot["id"]
        picture = {key: value for key, value in shot.items() if key not in ("id", "stage")}
        layers = picture.get("layers")
        if isinstance(layers, list):
            picture["layers"] = [
                {key: value for key, value in layer.items() if key != "stage"}
                if isinstance(layer, dict) else layer
                for layer in layers
            ]
        picture["events"] = [event for event in events if event.get("shot") == name]
        picture["lines"] = [line for line in lines if line.get("shot") == name]
        event_ids = {event["id"] for event in picture["events"]}
        picture["sounds"] = [sound for sound in sounds
                             if isinstance(sound.get("event"), str) and sound["event"] in event_ids]
        span = shot.get("frames")
        picture["overlays"] = [overlay for overlay in overlays if frame_range(span)
                               and frame_range(overlay.get("frames")) and intersects(span, overlay["frames"])]
        shots[name] = picture
    return shots


def compare_agreed(agreed, current, add):
    before, after = agreed_shots(agreed), agreed_shots(current)
    for name in sorted(before.keys() | after.keys()):
        if name not in before or name not in after:
            add("error", "agreement-shot", "Shot %s was %s" % (name, "added" if name in after else "removed"))
            continue
        old, new = before[name], after[name]
        fields = [key for key in sorted(old.keys() | new.keys()) if old.get(key) != new.get(key)]
        if fields:
            add("error", "agreement-shot", "Shot %s changed in %s" % (name, ", ".join(fields)))
    for key in ("video", "storyboard", "size", "frames", "inputs", "ending"):
        if agreed.get(key) != current.get(key):
            add("error", "agreement-" + key, "Timeline %s changed" % key)
    if rate(agreed.get("fps")) != rate(current.get("fps")):
        add("error", "agreement-fps", "Timeline fps changed")


def vector(value, length):
    return isinstance(value, list) and len(value) == length and all(map(number, value))


def layout_size(layout):
    if not isinstance(layout, dict):
        raise ValueError("Expected a layout object")
    size, percent = layout.get("resolution_xy"), layout.get("resolution_percentage")
    if (not isinstance(size, list) or len(size) != 2 or not all(nat(v) and v > 0 for v in size)
            or not nat(percent) or not 0 < percent <= 100):
        raise ValueError("Layout needs resolution_xy and resolution_percentage")
    for key in ("frame_start", "frame_end", "frame_step", "fps"):
        if not nat(layout.get(key)) or not layout[key]:
            raise ValueError("Layout needs a positive %s" % key)
    if (not number(layout.get("fps_base")) or layout["fps_base"] <= 0
            or not vector(layout.get("pixel_aspect"), 2) or min(layout["pixel_aspect"]) <= 0):
        raise ValueError("Layout needs a positive fps_base and pixel_aspect")
    return tuple(max(1, dimension * percent // 100) for dimension in size)


def layout_frames(layout):
    first, last, step = (layout[key] for key in ("frame_start", "frame_end", "frame_step"))
    frames = layout.get("frames")
    if first > last or not isinstance(frames, dict) or len(frames) != (last - first) // step + 1:
        raise ValueError("Layout needs one record per evaluated frame")
    result = {}
    for frame in range(first, last + 1, step):
        row = frames.get(str(frame))
        if not isinstance(row, dict):
            raise ValueError("Layout is missing frame %d" % frame)
        points = row.get(POINTS)
        if (not vector(row.get("position_m"), 3) or not vector(row.get("rotation_quaternion_wxyz"), 4)
                or not number(row.get("lens_mm")) or not isinstance(points, dict)
                or any(not vector(point, 3) for point in points.values())):
            raise ValueError("Frame %d needs evaluated camera values and reference points" % frame)
        result[frame] = row
    return result


def differences(left, right, tolerance, path=""):
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(left.keys() | right.keys()):
            field = path + "." + key if path else key
            if key not in left or key not in right:
                yield field
            else:
                yield from differences(left[key], right[key], tolerance, field)
    elif isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        for index, (a, b) in enumerate(zip(left, right)):
            yield from differences(a, b, tolerance, path + "." + str(index))
    elif number(left) and number(right):
        if not math.isclose(left, right, abs_tol=tolerance, rel_tol=0):
            yield path
    elif type(left) is not type(right) or left != right:
        yield path


def compare_layout(proxy, final, value_tol, pixel_tol, add):
    small, large = layout_size(proxy), layout_size(final)
    refs, full = layout_frames(proxy), layout_frames(final)
    if small[0] * large[1] != large[0] * small[1]:
        add("error", "layout-aspect", "Render aspect ratios differ: %sx%s and %sx%s" % (*small, *large))
    for key in ("frame_start", "frame_end", "frame_step", "fps", "fps_base", "pixel_aspect", "crop"):
        if list(differences(proxy.get(key), final.get(key), value_tol, key)):
            add("error", "layout-field", "Layout %s differs" % key)
    compare_size = max(small, large)
    scales = [[Fraction(target, value) for target, value in zip(compare_size, size)]
              for size in (small, large)]
    different_frames = 0
    for frame in sorted(refs.keys() | full.keys()):
        if frame not in refs or frame not in full:
            changed = ["missing frame"]
        else:
            left, right = refs[frame], full[frame]
            changed = list(differences({k: v for k, v in left.items() if k != POINTS},
                                       {k: v for k, v in right.items() if k != POINTS}, value_tol))
            for name in sorted(left[POINTS].keys() | right[POINTS].keys()):
                a, b = left[POINTS].get(name), right[POINTS].get(name)
                if a is None or b is None:
                    changed.append(POINTS + "." + name)
                    continue
                for axis in range(3):
                    tolerance = pixel_tol if axis < 2 else value_tol
                    if axis < 2:
                        # Convert the two recorded pixel positions to the larger canvas.
                        aa = Fraction(str(a[axis])) * scales[0][axis]
                        bb = Fraction(str(b[axis])) * scales[1][axis]
                    else:
                        aa, bb = Fraction(str(a[axis])), Fraction(str(b[axis]))
                    if abs(aa - bb) > Fraction(str(tolerance)):
                        changed.append("%s.%s.%d" % (POINTS, name, axis))
        if changed:
            different_frames += 1
            if different_frames <= 10:
                add("error", "layout-frame", "Frame %d differs in %s" % (frame, ", ".join(changed)))
    if different_frames > 10:
        add("error", "layout-frame", "%d more differing frames" % (different_frames - 10))
    return len(refs.keys() & full.keys())


def tolerance_arg(value):
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise argparse.ArgumentTypeError("Tolerance must be finite and non-negative")
    return result


def main(argv=None):
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", nargs="?", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--layout", nargs=2, type=Path, metavar=("PROXY", "FINAL"))
    modes.add_argument("--against", type=Path, metavar="AGREED")
    parser.add_argument("--final", action="store_true", help="Require final shots and layers")
    parser.add_argument("--value-tol", type=tolerance_arg, default=0.00001)
    parser.add_argument("--pixel-tol", type=tolerance_arg, default=0.1)
    parser.add_argument("--json", action="store_true", help="Print the result as JSON")
    args = parser.parse_args(argv)
    if args.layout and (args.timeline or args.final) or not (args.layout or args.timeline):
        parser.error("Supply TIMELINE or --layout PROXY FINAL")
    path = args.layout[0] if args.layout else args.timeline
    checks = []
    report = {"tool": "corthex-video timeline-check", "version": "1.0", "file": str(path), "checks": checks}

    def add(level, check, msg):
        checks.append({"level": level, "check": check, "msg": msg})

    try:
        if args.layout:
            report["comparedFrames"] = compare_layout(
                *map(load_json, args.layout), args.value_tol, args.pixel_tol, add)
        else:
            current = load_json(path)
            report["endingSeconds"] = check_timeline(current, args.final, add)
            if args.against:
                agreed = load_json(args.against)
                validation = []
                check_timeline(agreed, False, lambda level, _, msg: validation.append(msg)
                               if level == "error" else None)
                for message in validation:
                    add("error", "agreed-format", "Agreed timeline: " + message)
                if isinstance(agreed, dict) and isinstance(current, dict):
                    compare_agreed(agreed, current, add)
    except (ValueError, OverflowError, RecursionError) as error:
        report["error"] = str(error)
    code = 2 if "error" in report else int(any(row["level"] == "error" for row in checks))
    report["pass"] = code == 0
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        print("timeline-check 1.0 · %s" % path)
        if "error" in report:
            print("Could not check: " + report["error"])
        else:
            if args.layout:
                print("Compared %d frame records" % report["comparedFrames"])
            for row in checks:
                print("  %s %s: %s" % (row["level"], row["check"], row["msg"]))
            print("Result: " + ("pass" if code == 0 else "fail"))
    return code


if __name__ == "__main__":
    sys.exit(main())
