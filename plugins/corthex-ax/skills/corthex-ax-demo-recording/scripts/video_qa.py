#!/usr/bin/env python3
"""Check demo videos before they go into a deck.

    video_qa.py FOLDER_OR_FILE --ffmpeg PATH --ffprobe PATH
                [--size 1920x1080] [--fps 30] [--min-seconds 30] [--max-seconds 45]
                [--max-mb 15] [--allow-audio] [--profile High] [--faststart] [--sheets DIR]
                [--mask X,Y,W,H[@START-END] ...] [--dark-below 100] [--max-dark-pixels 2]
                [--json]

For each local .mp4 file: the format (H.264, yuv420p, size, a frame rate whose
average equals its nominal rate, no audio track unless allowed, length, file
size, the H.264 profile when --profile is given, and the moov box before the
media data when --faststart is given); a decode of every frame with errors
fatal; black stretches (blackdetect, none allowed); still stretches of 2 s or
more (freezedetect, listed for a person to compare with the script); contact
sheets every 0.5 s when --sheets names a new or empty folder; and for every --mask region, each
frame's darkest pixels: on a light app background, a frame with more than
--max-dark-pixels pixels darker than --dark-below inside a mask shows text the
mask should hide. A detector that fails, a mask outside the frame or the
video's length, and a mask that yields too few or partial frames are findings,
never a pass.

FFmpeg and FFprobe come from the absolute paths given, or absolute PATH folders
other than the current folder; every input is opened with
``-protocol_whitelist file``, so they read local files only. Writes only the
sheets. Python 3.8+, standard library only.
Exit codes: 0 all pass, 1 a check failed, 2 usage, missing program or a tool
that could not run (or timed out).
"""

import argparse
import json
import os
import re
import struct
import subprocess
import sys
import threading
from pathlib import Path


class UsageError(Exception):
    pass


LOCAL = ["-protocol_whitelist", "file"]  # an input option: open local files only
RAW_CHUNK_FRAMES = 64  # mask frames read per chunk, so a long clip never sits in memory whole


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def find_program(value, name):
    """Return the program's absolute path: the absolute path given, or a bare name found
    only in absolute PATH folders other than the current folder (never the current folder)."""
    if not value:
        raise UsageError("give --%s" % name)
    if os.path.isabs(value):
        if os.path.isfile(value) and os.access(value, os.X_OK):
            return value
        raise UsageError("%s not found or not executable: %s" % (name, value))
    if os.sep in value or (os.altsep and os.altsep in value) or ":" in value:
        raise UsageError("give %s as an absolute path" % name)
    cwd = os.path.normcase(os.path.realpath(os.getcwd()))
    suffixes = [""]
    if os.name == "nt":
        suffixes = [s for s in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(os.pathsep) if s]
        if os.path.splitext(value)[1]:
            suffixes = [""] + suffixes
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        folder = folder.strip().strip('"')
        if not folder or not os.path.isabs(folder) or os.path.normcase(os.path.realpath(folder)) == cwd:
            continue
        for suffix in suffixes:
            candidate = os.path.join(folder, value + suffix)
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
    raise UsageError("%s is not in an absolute PATH folder; give its absolute path" % name)


def run(command, binary=False, timeout=600):
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError("%s did not finish within %d s" % (os.path.basename(command[0]), timeout))
    out = result.stdout if binary else result.stdout.decode("utf-8", "replace")
    return result.returncode, out, result.stderr.decode("utf-8", "replace")


# Longest time one mask read may take before FFmpeg is stopped; the last bytes of its messages kept.
RAW_TIMEOUT = 600.0
ERR_TAIL = 4096


def open_raw(command):
    """Start FFmpeg writing raw frames to a pipe. A thread drains its messages as they come and
    keeps only the last ERR_TAIL bytes in memory, so a talkative FFmpeg cannot block on a full
    pipe and nothing is written to disk; tests replace this."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    tail = bytearray()

    def drain():
        try:
            for chunk in iter(lambda: process.stderr.read(4096), b""):
                tail.extend(chunk)
                del tail[:-ERR_TAIL]
        except (OSError, ValueError):
            pass

    thread = threading.Thread(target=drain, daemon=True)
    thread.start()
    process.err_tail = tail
    process.err_thread = thread
    return process


def _err_tail(process):
    """The last bytes FFmpeg wrote to its messages, as text."""
    thread = getattr(process, "err_thread", None)
    if isinstance(thread, threading.Thread):
        thread.join(1.0)
        return bytes(process.err_tail).decode("utf-8", "replace")
    for stream in (getattr(process, "err_file", None), getattr(process, "stderr", None)):
        try:
            stream.seek(0, os.SEEK_END)
            size = stream.tell()
            stream.seek(max(0, size - ERR_TAIL))
            data = stream.read()
        except Exception:
            continue
        if isinstance(data, bytes):
            return data.decode("utf-8", "replace")
    return ""


def _stop(process):
    poll = getattr(process, "poll", None)
    try:
        if poll is None or poll() is None:
            process.kill()
    except Exception:
        pass


def parse_mask(text):
    match = re.match(r"^(\d+),(\d+),(\d+),(\d+)(?:@([\d.]+)-([\d.]+))?$", text.strip())
    if not match:
        raise UsageError("--mask takes X,Y,W,H or X,Y,W,H@START-END in seconds: %s" % text)
    x, y, w, h = (int(match.group(i)) for i in range(1, 5))
    start = float(match.group(5)) if match.group(5) else None
    end = float(match.group(6)) if match.group(6) else None
    if w <= 0 or h <= 0:
        raise UsageError("--mask needs a width and height above 0: %s" % text)
    if start is not None and end <= start:
        raise UsageError("--mask needs END after START: %s" % text)
    return {"x": x, "y": y, "w": w, "h": h, "start": start, "end": end, "text": text}


def probe(ffprobe, path):
    code, out, err = run([ffprobe] + LOCAL + ["-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    if code != 0:
        raise RuntimeError("ffprobe failed: %s" % err.strip()[:200])
    return json.loads(out)


def rate(text):
    """A frame rate such as '30/1' as a number, or None when missing, zero or malformed."""
    num, _, den = str(text or "").partition("/")
    try:
        value = float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        return None
    return value if value > 0 else None


def faststart(path):
    """Read the MP4's top-level boxes: None when moov comes before mdat, else what is wrong."""
    order = []
    with open(path, "rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        offset = 0
        while offset < size and len(order) < 1000:
            handle.seek(offset)
            header = handle.read(8)
            if len(header) < 8:
                return "a box header at byte %d is cut off" % offset
            length, kind = struct.unpack(">I4s", header)
            head = 8
            if length == 1:
                extended = handle.read(8)
                if len(extended) < 8:
                    return "the extended size of box %r at byte %d is cut off" % (kind, offset)
                length = struct.unpack(">Q", extended)[0]
                head = 16
            elif length == 0:
                length = size - offset
            if length < head:
                return "box %r at byte %d has an impossible size" % (kind, offset)
            if offset + length > size:
                return "box %r at byte %d runs past the end of the file" % (kind, offset)
            order.append(kind)
            offset += length
    if b"moov" not in order:
        return "no moov box"
    if b"mdat" in order and order.index(b"mdat") < order.index(b"moov"):
        return "the moov box comes after the media data (not faststart)"
    return None


def check_format(info, path, opts):
    findings = []
    video = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    audio = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if len(video) != 1:
        return [("format", "%d video streams" % len(video))], 0.0
    v = video[0]
    size, fps = opts["size"], opts["fps"]
    if v.get("codec_name") != "h264":
        findings.append(("format", "codec %s, expected h264" % v.get("codec_name")))
    if opts.get("profile") and str(v.get("profile", "")).lower() != opts["profile"].lower():
        findings.append(("format", "H.264 profile %s, expected %s" % (v.get("profile"), opts["profile"])))
    if v.get("pix_fmt") != "yuv420p":
        findings.append(("format", "pixel format %s, expected yuv420p" % v.get("pix_fmt")))
    if (v.get("width"), v.get("height")) != size:
        findings.append(("format", "%sx%s, expected %dx%d" % (v.get("width"), v.get("height"), size[0], size[1])))
    nominal, average = rate(v.get("r_frame_rate")), rate(v.get("avg_frame_rate"))
    if nominal is None or average is None:
        findings.append(("format", "frame rate missing or zero (r_frame_rate %s, avg_frame_rate %s)"
                         % (v.get("r_frame_rate"), v.get("avg_frame_rate"))))
    else:
        if abs(nominal - fps) > 0.01:
            findings.append(("format", "frame rate %s, expected %g" % (v.get("r_frame_rate"), fps)))
        if abs(average - nominal) > 0.01:
            findings.append(("format", "average frame rate %s differs from %s: not constant"
                             % (v.get("avg_frame_rate"), v.get("r_frame_rate"))))
    if audio and not opts["allow_audio"]:
        findings.append(("format", "has an audio track"))
    duration = float(info.get("format", {}).get("duration") or v.get("duration") or 0)
    min_s, max_s = opts["min_s"], opts["max_s"]
    if min_s is not None and duration < min_s or max_s is not None and duration > max_s:
        findings.append(("length", "%.2f s, expected %s to %s s" % (duration, min_s, max_s)))
    megabytes = Path(path).stat().st_size / 1e6
    if opts["max_mb"] is not None and megabytes > opts["max_mb"]:
        findings.append(("size", "%.1f MB, limit %g MB" % (megabytes, opts["max_mb"])))
    if opts.get("faststart"):
        problem = faststart(path)
        if problem:
            findings.append(("format", problem))
    return findings, duration


def decode(ffmpeg, path):
    code, _, err = run([ffmpeg, "-hide_banner", "-v", "error", "-xerror", "-err_detect", "explode"] + LOCAL
                       + ["-i", str(path), "-f", "null", "-"])
    return [] if code == 0 and not err.strip() else [("decode", "decoding failed: %s" % (err.strip().splitlines() or ["exit %d" % code])[-1][:200])]


def detect(ffmpeg, path, flt, start_key, end_key):
    """Return (findings, stretches); a detector that fails is a finding, never an empty pass."""
    code, _, err = run([ffmpeg, "-hide_banner"] + LOCAL + ["-i", str(path), "-vf", flt, "-an", "-f", "null", "-"])
    if code != 0:
        name = flt.split("=", 1)[0]
        return [("detect", "%s failed (exit %d): %s" % (name, code, (err.strip().splitlines() or [""])[-1][:200]))], []
    starts = [float(x) for x in re.findall(r"%s[:=]\s*([\d.]+)" % start_key, err)]
    ends = [float(x) for x in re.findall(r"%s[:=]\s*([\d.]+)" % end_key, err)]
    return [], [(s, ends[i] if i < len(ends) else None) for i, s in enumerate(starts)]


def sheets(ffmpeg, path, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pattern = out / ("%s-%%02d.png" % Path(path).stem)
    code, _, err = run([ffmpeg, "-hide_banner", "-v", "error", "-n"] + LOCAL
                       + ["-i", str(path), "-vf", "fps=2,scale=480:-1,tile=6x5", str(pattern)])
    return [] if code == 0 else [("sheets", "contact sheets failed: %s" % err.strip()[:200])]


def mask_frames(ffmpeg, path, mask, fps, dark_below, max_dark, frame_size=None, duration=None):
    """Count frames inside the mask with too many dark pixels. Fails closed: a mask outside the
    frame or the video, a reader error, too few frames or a partial last frame are findings."""
    label = mask["text"]
    if frame_size and (mask["x"] + mask["w"] > frame_size[0] or mask["y"] + mask["h"] > frame_size[1]):
        return [("mask", "%s: the region lies outside the %dx%d frame" % (label, frame_size[0], frame_size[1]))], 0
    start = mask["start"] or 0.0
    end = mask["end"] if mask["end"] is not None else duration
    if duration and (start >= duration or (mask["end"] is not None and mask["end"] > duration + 0.05)):
        return [("mask", "%s: the time range lies outside the %.2f s video" % (label, duration))], 0
    command = [ffmpeg, "-hide_banner", "-v", "error"]
    if mask["start"] is not None:
        command += ["-ss", "%.3f" % mask["start"]]
    command += LOCAL + ["-i", str(path)]
    if mask["end"] is not None and mask["start"] is not None:
        command += ["-t", "%.3f" % (mask["end"] - mask["start"])]
    # Grey first, so the crop is exact (no chroma alignment) and each pixel is one byte.
    command += ["-vf", "format=gray,crop=%d:%d:%d:%d" % (mask["w"], mask["h"], mask["x"], mask["y"]),
                "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    frame = mask["w"] * mask["h"]
    process = open_raw(command)
    bad, count, leftover = [], 0, b""
    expired = []

    def expire():
        expired.append(True)
        _stop(process)

    timer = threading.Timer(RAW_TIMEOUT, expire)
    timer.daemon = True
    timer.start()
    try:
        while True:
            chunk = process.stdout.read(frame * RAW_CHUNK_FRAMES)
            if not chunk:
                break
            data = leftover + chunk
            whole = len(data) // frame
            for index in range(whole):
                part = data[index * frame:(index + 1) * frame]
                if sum(1 for b in part if b < dark_below) > max_dark:
                    bad.append(count)
                count += 1
            leftover = data[whole * frame:]
        code = process.wait()
        err = _err_tail(process)
    except BaseException:
        _stop(process)
        raise
    finally:
        timer.cancel()
        for stream in (process.stdout, getattr(process, "stderr", None), getattr(process, "err_file", None)):
            try:
                stream.close()
            except Exception:
                pass
    findings = []
    if expired:
        return [("mask", "%s: FFmpeg did not finish within %g s and was stopped" % (label, RAW_TIMEOUT))], count
    if code != 0:
        return [("mask", "%s: could not read the region (exit %d): %s" % (label, code, err.strip()[:200]))], count
    if leftover:
        findings.append(("mask", "%s: the last frame was partial (%d of %d bytes)" % (label, len(leftover), frame)))
    if end:
        # One frame either way is allowed for rounding at the range's edges.
        expected = (end - start) * fps
        if count < max(1, round(expected) - 1) or count > round(expected) + 1:
            findings.append(("mask", "%s: read %d frames, expected about %d" % (label, count, round(expected))))
    elif count == 0:
        findings.append(("mask", "%s: no frames read" % label))
    if bad:
        findings.append(("mask", "%s: %d of %d frames show dark pixels inside the mask, first at %.2f s, last at %.2f s"
                         % (label, len(bad), count, start + bad[0] / fps, start + bad[-1] / fps)))
    return findings, count


def check_file(path, ffmpeg, ffprobe, opts):
    report = {"file": Path(path).name, "findings": [], "stills": []}
    info = probe(ffprobe, path)
    findings, duration = check_format(info, path, opts)
    report["findings"] += findings
    report["seconds"] = round(duration, 3)
    video = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    frame_size = (video[0].get("width"), video[0].get("height")) if len(video) == 1 else None
    if frame_size and not all(isinstance(v, int) for v in frame_size):
        frame_size = None
    report["findings"] += decode(ffmpeg, path)
    found, blacks = detect(ffmpeg, path, "blackdetect=d=0:pix_th=0.10:pic_th=0.98", "black_start", "black_end")
    report["findings"] += found
    for start, end in blacks:
        report["findings"].append(("black", "black from %.2f s to %s" % (start, "%.2f s" % end if end is not None else "the end")))
    found, stills = detect(ffmpeg, path, "freezedetect=n=-60dB:d=2", "freeze_start", "freeze_end")
    report["findings"] += found
    report["stills"] = [[s, e] for s, e in stills]
    if opts["sheets"]:
        report["findings"] += sheets(ffmpeg, path, opts["sheets"])
    for mask in opts["masks"]:
        found, _ = mask_frames(ffmpeg, path, mask, opts["fps"], opts["dark_below"], opts["max_dark"],
                               frame_size, duration or None)
        report["findings"] += found
    report["findings"] = [list(f) for f in report["findings"]]
    return report


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Check demo videos before they go into a deck.")
    parser.add_argument("target")
    parser.add_argument("--ffmpeg")
    parser.add_argument("--ffprobe")
    parser.add_argument("--size", default="1920x1080")
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--min-seconds", type=float)
    parser.add_argument("--max-seconds", type=float)
    parser.add_argument("--max-mb", type=float)
    parser.add_argument("--allow-audio", action="store_true")
    parser.add_argument("--profile", help="the H.264 profile required, such as High")
    parser.add_argument("--faststart", action="store_true", help="require the moov box before the media data")
    parser.add_argument("--sheets")
    parser.add_argument("--mask", action="append", default=[])
    parser.add_argument("--dark-below", type=int, default=100)
    parser.add_argument("--max-dark-pixels", type=int, default=2)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        ffmpeg = find_program(args.ffmpeg, "ffmpeg")
        ffprobe = find_program(args.ffprobe, "ffprobe")
        match = re.match(r"^(\d+)x(\d+)$", args.size)
        if not match:
            raise UsageError("--size takes WIDTHxHEIGHT")
        if args.fps <= 0:
            raise UsageError("--fps must be above 0")
        if args.sheets and Path(args.sheets).is_dir() and any(Path(args.sheets).iterdir()):
            raise UsageError("--sheets %s is not empty; give a new or empty folder so old sheets are not mixed in"
                             % args.sheets)
        target = Path(args.target)
        files = sorted(p for p in target.iterdir() if p.suffix.lower() == ".mp4" and p.is_file()) if target.is_dir() else [target]
        if not files or not all(f.is_file() and f.suffix.lower() == ".mp4" for f in files):
            raise UsageError("no local .mp4 files at %s" % target)
        opts = {"size": (int(match.group(1)), int(match.group(2))), "fps": args.fps, "min_s": args.min_seconds,
                "max_s": args.max_seconds, "max_mb": args.max_mb, "allow_audio": args.allow_audio, "sheets": args.sheets,
                "profile": args.profile, "faststart": args.faststart,
                "masks": [parse_mask(m) for m in args.mask], "dark_below": args.dark_below, "max_dark": args.max_dark_pixels}
        reports = [check_file(f, ffmpeg, ffprobe, opts) for f in files]
    except (UsageError, RuntimeError, OSError, ValueError) as error:
        print("video_qa: %s" % error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            print("%s: %.2f s, %s" % (r["file"], r["seconds"], "PASS" if not r["findings"] else "FAIL"))
            for rule, message in r["findings"]:
                print("  %s: %s" % (rule, message))
            for start, end in r["stills"]:
                print("  still: %.2f s to %s (compare with the script)" % (start, "%.2f s" % end if end is not None else "the end"))
    return 1 if any(r["findings"] for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
