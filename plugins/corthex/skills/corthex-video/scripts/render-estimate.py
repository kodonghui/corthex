#!/usr/bin/env python3
"""Estimate render time and PNG storage from representative frame measurements."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import shutil
from statistics import median
import sys


BENCHMARK = "Measured render-time error on one CPU server was -3.5% to +15.9%."


def size_arg(value):
    match = re.fullmatch(r"([0-9]+)[xX×*]([0-9]+)", value.strip())
    if match:
        width, height = map(int, match.groups())
        if width and height:
            return width, height
    raise argparse.ArgumentTypeError("Write --size like 1080x1920")


def nonnegative_int(value):
    result = int(value)
    if result < 0:
        raise argparse.ArgumentTypeError("Expected a non-negative integer")
    return result


def nonnegative_seconds(value):
    try:
        result = Fraction(value)
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError("Expected finite, non-negative seconds")
    if result < 0:
        raise argparse.ArgumentTypeError("Expected finite, non-negative seconds")
    return result


def reject_constant(value):
    raise ValueError("Invalid number %s" % value)


def read_probes(path):
    try:
        rows = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Fraction,
                          parse_constant=reject_constant)
        if not isinstance(rows, list):
            raise ValueError("Expected a list of frame probes")
        sizes = defaultdict(list)
        for index, row in enumerate(rows, 1):
            if not isinstance(row, dict):
                raise ValueError("Probe %d must be an object" % index)
            width, height, seconds, png_bytes = (row.get(key) for key in ("width", "height", "seconds", "bytes"))
            if (type(width) is not int or width <= 0 or type(height) is not int or height <= 0
                    or type(seconds) not in (int, Fraction) or seconds < 0
                    or type(png_bytes) is not int or png_bytes <= 0):
                raise ValueError("Probe %d needs a positive size and byte count and non-negative seconds" % index)
            sizes[width, height].append((Fraction(seconds), Fraction(png_bytes)))
        if len({width * height for width, height in sizes}) < 2:
            raise ValueError("Need probes at two or more different pixel counts")
        return rows, sizes
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError("Could not read %s (%s)" % (path, error)) from error


def estimate(points, pixels):
    """Fit y = intercept + slope*x, constraining both coefficients to be non-negative."""
    count = len(points)
    mean_x = Fraction(sum(x for x, _ in points), count)
    mean_y = sum(y for _, y in points) / count
    slope = (sum((x - mean_x) * (y - mean_y) for x, y in points)
             / sum((x - mean_x) ** 2 for x, _ in points))
    if slope < 0:
        return mean_y
    intercept = mean_y - slope * mean_x
    if intercept < 0:
        intercept = 0
        slope = sum(x * y for x, y in points) / sum(x ** 2 for x, _ in points)
    return intercept + slope * pixels


def available(path):
    """Use the existing parent when the render directory has yet to be created."""
    folder = path.resolve()
    while not folder.exists() and folder.parent != folder:
        folder = folder.parent
    if not folder.is_dir():
        raise ValueError("Output directory is unavailable: %s" % path)
    return shutil.disk_usage(folder).free


def main(argv=None):
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probes", type=Path, help="JSON list of saved-frame measurements")
    parser.add_argument("--size", type=size_arg, required=True, help="Target size, e.g. 1080x1920")
    parser.add_argument("--frames", type=nonnegative_int, required=True, help="Number of distinct frames to render")
    parser.add_argument("--fixed", type=nonnegative_seconds, default=0, help="Fixed time cost in seconds")
    parser.add_argument("--max-seconds", type=nonnegative_seconds)
    parser.add_argument("--max-bytes", type=nonnegative_int)
    parser.add_argument("--out", type=Path, help="Check space on this output filesystem")
    parser.add_argument("--reserve", type=nonnegative_int, help="Bytes to keep free on the output filesystem")
    parser.add_argument("--json", action="store_true", help="Print the result as JSON")
    args = parser.parse_args(argv)
    if args.reserve is not None and args.out is None:
        parser.error("--reserve needs --out")
    checks = []
    report = {"tool": "corthex-video render-estimate", "version": "1.0", "file": str(args.probes),
              "checks": checks}

    def limit(check, message):
        checks.append({"level": "error", "check": check, "msg": message})

    try:
        rows, sizes = read_probes(args.probes)
        width, height = args.size
        area = width * height
        medians = [(w * h, median(sample[0] for sample in samples), median(sample[1] for sample in samples))
                   for (w, h), samples in sizes.items()]
        seconds = estimate([(count, time) for count, time, _ in medians], area) * args.frames + args.fixed
        png_bytes = math.ceil(estimate([(count, size) for count, _, size in medians], area) * args.frames)
        report.update(size=[width, height], frames=args.frames, seconds=float(seconds),
                      bytes=png_bytes, probeCount=len(rows), sizeCount=len(sizes), benchmark=BENCHMARK)
        if args.max_seconds is not None and seconds > args.max_seconds:
            limit("time-limit", "Estimated time %.3f s exceeds %.3f s" % (seconds, args.max_seconds))
        if args.max_bytes is not None and png_bytes > args.max_bytes:
            limit("disk-limit", "Estimated disk %d bytes exceeds %d bytes" % (png_bytes, args.max_bytes))
        if args.out is not None:
            free, reserve = available(args.out), args.reserve or 0
            report.update(freeBytes=free, reserveBytes=reserve, usableBytes=free - reserve)
            if png_bytes > free - reserve:
                limit("disk-reserve", "Estimated disk %d bytes exceeds %d bytes free minus the %d byte reserve" % (
                    png_bytes, free, reserve))
    except (OSError, ValueError, OverflowError, RuntimeError) as error:
        report["error"] = str(error)
    code = 2 if "error" in report else int(bool(checks))
    report["pass"] = code == 0
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        print("render-estimate 1.0 · %s" % args.probes)
        if "error" in report:
            print("Could not estimate: " + report["error"])
        else:
            print("%.3f s · %d bytes of PNGs · %d probes at %d sizes" % (
                report["seconds"], report["bytes"], report["probeCount"], report["sizeCount"]))
            if args.out is not None:
                print("Output filesystem: %d bytes free · %d bytes reserved" % (
                    report["freeBytes"], report["reserveBytes"]))
            print(BENCHMARK)
            for row in checks:
                print("  error %s: %s" % (row["check"], row["msg"]))
            print("Result: " + ("pass" if code == 0 else "fail"))
    return code


if __name__ == "__main__":
    sys.exit(main())
