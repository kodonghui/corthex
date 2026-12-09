#!/usr/bin/env python3
"""Audio lengths for narration, and voice-over placement on a demo video.

    audio_durations.py check FOLDER [--plan timing.csv] [--tolerance 3]
    audio_durations.py plan CUES.csv --video-length SECONDS [--audio-folder DIR]
                       [--lead 0.2] [--gap 0.2] [--tail 0.25]

check: reads the length of every MP3 (complete MPEG audio layer III frames; a
file that ends inside a frame is reported as truncated) and WAV file (its data
must hold every frame its header announces) in FOLDER and prints them with the
total. With a plan (the timing.csv from split_script.py, or any CSV with
``slide`` and ``id``, and ``planned_seconds`` for the comparison) it reconciles
both ways: every slide whose status is ``spoken`` (every row with syllables, or
every row, when the CSV has no status) needs exactly one audio file, a silent
slide has none, a slide whose status is ``missing`` (no spoken lines written yet)
is always a failure, and every file must belong to a slide. Missing, duplicate,
unmatched and off-plan files are failures. Files are matched by the number in
their name to the slide's position (``--match number``, default) or by name to
the slide id (``--match id``).

plan: reads cue lines (``cue_seconds,line,audio_file`` or ``…,duration``) and
places each line LEAD seconds after its cue on the original video. Cues must be
numbers from 0 to the video's length; durations, lead, gap and tail finite and
not negative. When a line would still be speaking GAP seconds before the next
line starts, the video is frozen at the next cue for the difference; when the
last line runs past the video's end, the last frame is held. Prints each line's
start and end on the voice-over timeline, the freezes, and the new length.

Python 3.8+, standard library only; reads files and writes nothing.
Exit codes: 0 done, 1 a file missing, extra, duplicate or off its plan, 2 error.
"""

import argparse
import csv
import math
import re
import struct
import sys
import wave
from pathlib import Path

BITRATES = {
    (1, 3): [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],
    (2, 3): [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160],
}
RATES = {1: [44100, 48000, 32000], 2: [22050, 24000, 16000], 25: [11025, 12000, 8000]}


class AudioError(ValueError):
    pass


def _skip_id3(data):
    if data[:3] == b"ID3" and len(data) >= 10:
        size = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
        footer = 10 if data[5] & 0x10 else 0
        return 10 + size + footer
    return 0


def mp3_seconds(path):
    data = Path(path).read_bytes()
    index = _skip_id3(data)
    frames = 0
    seconds = 0.0
    while index + 4 <= len(data):
        header = struct.unpack(">I", data[index:index + 4])[0]
        if (header >> 21) & 0x7FF != 0x7FF:
            if frames:
                break  # trailing tag or junk after the audio
            index += 1
            continue
        version_bits = (header >> 19) & 3
        layer_bits = (header >> 17) & 3
        bitrate_index = (header >> 12) & 0xF
        rate_index = (header >> 10) & 3
        padding = (header >> 9) & 1
        if version_bits == 1 or layer_bits != 1 or bitrate_index in (0, 15) or rate_index == 3:
            if frames:
                break
            index += 1
            continue
        version = {3: 1, 2: 2, 0: 25}[version_bits]
        bitrate = BITRATES[(1 if version == 1 else 2, 3)][bitrate_index] * 1000
        rate = RATES[version][rate_index]
        samples = 1152 if version == 1 else 576
        length = (144 if version == 1 else 72) * bitrate // rate + padding
        if length < 4:
            break
        if index + length > len(data):
            if frames:
                raise AudioError("%s: ends inside frame %d; the file looks truncated" % (path, frames + 1))
            index += 1  # a false sync word before the audio, not a frame
            continue
        frames += 1
        seconds += samples / rate
        index += length
    if not frames:
        raise AudioError("%s: no MPEG audio frames" % path)
    return seconds


def wav_seconds(path):
    with wave.open(str(path), "rb") as handle:
        announced = handle.getnframes()
        rate = handle.getframerate()
        frame_bytes = handle.getsampwidth() * handle.getnchannels()
        present = 0
        while True:
            chunk = handle.readframes(65536)
            if not chunk:
                break
            present += len(chunk) // frame_bytes
    if not rate:
        raise AudioError("%s: sample rate 0" % path)
    if present < announced:
        raise AudioError("%s: header says %d frames, the data holds %d; the file looks truncated" % (path, announced, present))
    return announced / float(rate)


def seconds(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".mp3":
        return mp3_seconds(path)
    if suffix == ".wav":
        return wav_seconds(path)
    raise AudioError("%s: only .mp3 and .wav are read" % path)


def _read_plan(plan):
    """Rows of the plan: (key by number, id, required, planned seconds or None)."""
    with open(plan, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if "id" not in fields or "slide" not in fields:
            raise AudioError("%s needs the columns slide and id" % plan)
        rows = []
        for row in reader:
            sid = (row.get("id") or "").strip()
            slide = (row.get("slide") or "").strip()
            if not sid or not slide.isdigit():
                raise AudioError("%s: every row needs a slide number and an id" % plan)
            if "status" in fields:
                status = (row.get("status") or "").strip().lower()
                if status not in ("spoken", "silent", "missing"):
                    raise AudioError("%s: slide %s has status %r; expected spoken, silent or missing" % (plan, sid, status))
            elif "syllables" in fields:
                status = "spoken" if (row.get("syllables") or "0").strip() not in ("", "0") else "silent"
            else:
                status = "spoken"
            planned = (row.get("planned_seconds") or "").strip()
            target = float(planned) if planned else None
            if target is not None and not (math.isfinite(target) and target >= 0):
                raise AudioError("%s: slide %s has planned seconds %r" % (plan, sid, planned))
            rows.append({"number": int(slide), "id": sid, "status": status, "planned": target})
    numbers = [r["number"] for r in rows]
    ids = [r["id"] for r in rows]
    if len(set(numbers)) != len(numbers) or len(set(ids)) != len(ids):
        raise AudioError("%s repeats a slide number or id" % plan)
    return rows


def _slide_for(name, rows, match_by):
    stem = Path(name).stem
    if match_by == "id":
        return next((r for r in sorted(rows, key=lambda r: len(r["id"]), reverse=True)
                     if stem == r["id"] or stem.startswith(r["id"] + "_") or stem.startswith(r["id"] + "-")), None)
    digits = re.search(r"(\d+)", stem)
    return next((r for r in rows if digits and r["number"] == int(digits.group(1))), None)


def check(folder, plan=None, tolerance=3.0, match_by="number"):
    """Return (lengths, problems): lengths as (file, seconds); problems as (kind, name, message)."""
    files = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in (".mp3", ".wav"))
    if not files:
        raise AudioError("no .mp3 or .wav files in %s" % folder)
    lengths = [(p.name, round(seconds(p), 2)) for p in files]
    problems = []
    if plan:
        rows = _read_plan(plan)
        found = {}
        for name, length in lengths:
            row = _slide_for(name, rows, match_by)
            if row is None:
                problems.append(("extra", name, "%s matches no slide in the plan" % name))
                continue
            found.setdefault(row["id"], []).append((name, length))
        for row in rows:
            files_for = found.get(row["id"], [])
            if row["status"] == "spoken":
                if not files_for:
                    problems.append(("missing", row["id"], "slide %s (%s) has no audio file" % (row["number"], row["id"])))
                elif len(files_for) > 1:
                    problems.append(("duplicate", row["id"], "slide %s (%s) has %d files: %s" % (
                        row["number"], row["id"], len(files_for), ", ".join(n for n, _ in files_for))))
                elif row["planned"] is not None and abs(files_for[0][1] - row["planned"]) > tolerance:
                    problems.append(("off-plan", files_for[0][0], "%s is %.1f s, planned %.1f s" % (
                        files_for[0][0], files_for[0][1], row["planned"])))
            else:
                if row["status"] == "missing":
                    problems.append(("missing-lines", row["id"], "slide %s (%s) has no spoken lines in the plan; write them or mark the slide silent" % (
                        row["number"], row["id"])))
                for name, _ in files_for:
                    problems.append(("extra", name, "%s is for slide %s, which is %s" % (name, row["id"], row["status"])))
    return lengths, problems


def _finite(value, name, positive=False):
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise AudioError("%s must be a finite number %s, not %r" % (name, "above 0" if positive else "of 0 or more", value))
    return value


def plan(cues_path, video_length, audio_folder=None, lead=0.2, gap=0.2, tail=0.25):
    _finite(video_length, "--video-length", positive=True)
    for value, name in ((lead, "--lead"), (gap, "--gap"), (tail, "--tail")):
        _finite(value, name)
    rows = []
    with open(cues_path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            cue = _finite(float(row["cue_seconds"]), "cue_seconds")
            if cue > video_length:
                raise AudioError("cue %.2f s is after the video's end (%.2f s)" % (cue, video_length))
            if row.get("duration"):
                duration = _finite(float(row["duration"]), "duration of the line at %.2f s" % cue, positive=True)
            elif row.get("audio_file") and audio_folder:
                duration = seconds(Path(audio_folder) / row["audio_file"])
            else:
                raise AudioError("cue %.2f: give a duration column or --audio-folder with audio_file" % cue)
            if rows and cue < rows[-1][0]:
                raise AudioError("cue %.2f s comes after a later cue (%.2f s); list cues in time order" % (cue, rows[-1][0]))
            rows.append((cue, duration, row.get("line", "")))
    if not rows:
        raise AudioError("no cue lines")
    freezes = []
    added = 0.0
    placed = []
    previous_end = None
    for cue, duration, line in rows:
        start = cue + added + lead
        if previous_end is not None and previous_end + gap > start:
            hold = round(previous_end + gap - start, 2)
            freezes.append((cue, hold))
            added += hold
            start += hold
        end = start + duration
        placed.append((cue, round(start, 2), round(end, 2), line))
        previous_end = end
    video_end = video_length + added
    if previous_end + tail > video_end:
        hold = round(previous_end + tail - video_end, 2)
        freezes.append((video_length, hold))
        added += hold
    return placed, freezes, round(video_length + added, 2)


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Audio lengths and voice-over placement.")
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("folder")
    c.add_argument("--plan")
    c.add_argument("--tolerance", type=float, default=3.0)
    c.add_argument("--match", choices=("number", "id"), default="number",
                   help="match a file to the plan by the number in its name (s01.mp3 = slide 1) or by the slide id")
    p = sub.add_parser("plan")
    p.add_argument("cues")
    p.add_argument("--video-length", type=float, required=True)
    p.add_argument("--audio-folder")
    p.add_argument("--lead", type=float, default=0.2)
    p.add_argument("--gap", type=float, default=0.2)
    p.add_argument("--tail", type=float, default=0.25)
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            if not (math.isfinite(args.tolerance) and args.tolerance >= 0):
                raise AudioError("--tolerance must be zero or more seconds")
            lengths, problems = check(args.folder, args.plan, args.tolerance, args.match)
            for name, length in lengths:
                print("%s\t%.2f s" % (name, length))
            total = sum(l for _, l in lengths)
            print("total\t%d:%05.2f" % (total // 60, total % 60))
            for kind, _, message in problems:
                print("%s: %s" % (kind, message))
            return 1 if problems else 0
        placed, freezes, new_length = plan(args.cues, args.video_length, args.audio_folder, args.lead, args.gap, args.tail)
        print("cue\tstart\tend\tline")
        for cue, start, end, line in placed:
            print("%.2f\t%.2f\t%.2f\t%s" % (cue, start, end, line))
        for at, hold in freezes:
            print("freeze at %.2f s of the original for %.2f s" % (at, hold))
        print("voice-over length %.2f s (original %.2f s)" % (new_length, args.video_length))
        return 0
    except (AudioError, OSError, KeyError, ValueError, wave.Error) as error:
        print("audio_durations: %s" % error, file=sys.stderr)
        return 2


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


if __name__ == "__main__":
    sys.exit(main())
