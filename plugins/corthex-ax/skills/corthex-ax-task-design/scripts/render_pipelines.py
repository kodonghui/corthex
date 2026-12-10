#!/usr/bin/env python3
"""Check and render AX pipeline figures.

    render_pipelines.py FOLDER [--out DIR] [--browser PATH] [--mmdc PATH]
                        [--size 1920x1080] [--min-font 13] [--check-only] [--json]
                        [--browser-arg ARG ...]

For every pipeline figure in FOLDER (``*.svg`` and ``*.mmd``):

* a Mermaid source that names no web address is rendered to SVG with the
  ``mmdc`` you name; its browser gets the same offline flags as below through a
  Puppeteer configuration (the Mermaid CLI's own Node process is not isolated);
* each SVG is checked: its size (width and height, or the viewBox) must be the
  expected size, no text may be smaller than ``--min-font`` pixels after
  ``pt`` units, transforms and the viewBox scale are applied (sizes in other
  units are reported as unchecked), it may load nothing from the web, and no
  production note may appear on it (the figure goes on a slide);
* each SVG is rendered to PNG with the Chromium-based browser you name, headless,
  with every host name mapped to nothing and the proxy pointed at a closed local
  port, so that the page reaches no network, and the PNG's size is read from its
  header.

A ``.svg`` and a ``.mmd`` with the same name are refused: one source per figure.
Extra browser flags may not change the network, profile, screenshot or headless
settings. Programs come from an absolute path you give, or from an absolute
folder on PATH, never from the current folder. Output goes only to ``--out``.
Without a browser, or with ``--check-only``, nothing is rendered and the PNGs are
reported as not rendered. Python 3.8+, standard library only.

Exit codes: 0 all checks passed, 1 findings, 2 usage error or missing program.
"""

import argparse
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

# Production and meta notes that must not appear on a figure shown to people.
BANNED_TEXT = (
    "해커톤",
    "가상의 이야기",
    "가짜 데이터",
    "누르면 설명",
    "lorem ipsum",
    "placeholder",
    "TODO",
    "TBD",
    "FIXME",
)

CSS_FONT = re.compile(r"font-size\s*:\s*([^;}\"']+)", re.I)
FONT_VALUE = re.compile(r"^\s*([0-9]*\.?[0-9]+)\s*([a-z%]*)\s*$", re.I)
NUMBER = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*(px)?\s*$")
EXTERNAL = re.compile(r"(?:href|src)\s*=\s*[\"']\s*(?:https?:)?//|url\(\s*[\"']?\s*(?:https?:)?//|@import", re.I)
TRANSFORM = re.compile(r"(matrix|scale)\s*\(([^)]*)\)", re.I)
UNIT_PX = {"": 1.0, "px": 1.0, "pt": 4.0 / 3.0, "pc": 16.0, "in": 96.0, "cm": 96.0 / 2.54, "mm": 96.0 / 25.4}
# Flags that would undo the offline, profile or screenshot settings.
LOCKED_FLAGS = ("--proxy", "--no-proxy", "--host-resolver-rules", "--host-rules", "--user-data-dir",
                "--remote-debugging", "--screenshot", "--headless", "--window-size", "--dump-dom", "--print-to-pdf")
OFFLINE_FLAGS = ["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND", "--proxy-server=127.0.0.1:9"]


class UsageError(Exception):
    pass


def find_program(value, name):
    """Return the program's absolute path, or None when none was asked for: the
    absolute path given, or a bare name found only in absolute PATH folders other
    than the current folder (never the current folder, also on Windows)."""
    if not value:
        return None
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


def check_browser_args(args):
    """Refuse extra browser arguments that could undo the locked flags.

    Chromium takes a switch after "--", "-" or, on Windows, "/", in any case, and a
    later switch overrides an earlier one, so each spelling is compared by its bare
    name. An argument that is not a switch would be opened as an address; it is refused."""
    locked = tuple(flag.lstrip("-") for flag in LOCKED_FLAGS)
    for arg in args:
        if not arg.startswith("-"):
            raise UsageError("--browser-arg takes browser switches that start with -, not %r" % arg)
        name = arg.lstrip("-/").split("=", 1)[0].strip().lower()
        if not name or any(name.startswith(flag) for flag in locked):
            raise UsageError("--browser-arg may not change %s" % arg.split("=", 1)[0])
    return list(args)


def _length(text):
    if text is None:
        return None
    match = NUMBER.match(text)
    return float(match.group(1)) if match else None


def svg_size(root):
    width = _length(root.get("width"))
    height = _length(root.get("height"))
    if width and height:
        return width, height
    box = root.get("viewBox")
    if box:
        parts = re.split(r"[\s,]+", box.strip())
        if len(parts) == 4:
            try:
                return float(parts[2]), float(parts[3])
            except ValueError:
                pass
    return None


def _text_of(root):
    parts = []
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1]
        if tag in ("text", "tspan", "title", "desc") or tag == "foreignObject":
            parts.append("".join(element.itertext()))
    return "\n".join(parts)


def _font_px(value):
    """Return (pixels, None) for an absolute size, or (None, value) when it cannot be checked."""
    match = FONT_VALUE.match(value or "")
    if not match or match.group(2).lower() not in UNIT_PX:
        return None, (value or "").strip()
    return float(match.group(1)) * UNIT_PX[match.group(2).lower()], None


def _transform_scale(text):
    scale = 1.0
    for kind, args in TRANSFORM.findall(text or ""):
        numbers = [float(n) for n in re.findall(r"[-+]?[0-9]*\.?[0-9]+(?:e[-+]?\d+)?", args, re.I)]
        if kind.lower() == "scale" and numbers:
            sx = numbers[0]
            sy = numbers[1] if len(numbers) > 1 else sx
            scale *= abs(sx * sy) ** 0.5
        elif kind.lower() == "matrix" and len(numbers) >= 4:
            scale *= abs(numbers[0] * numbers[3] - numbers[1] * numbers[2]) ** 0.5
    return scale


def _root_scale(root):
    width, height = _length(root.get("width")), _length(root.get("height"))
    box = re.split(r"[\s,]+", (root.get("viewBox") or "").strip())
    if width and height and len(box) == 4:
        try:
            return min(width / float(box[2]), height / float(box[3]))
        except (ValueError, ZeroDivisionError):
            return 1.0
    return 1.0


def font_sizes(root, raw):
    """Rendered font sizes in pixels, and the values that could not be checked."""
    sizes, unchecked = [], []
    base = _root_scale(root)

    def walk(element, scale, inherited):
        # A font size is inherited in user units; the transforms in force scale it on screen.
        scale *= _transform_scale(element.get("transform"))
        declared = [element.get("font-size")] + CSS_FONT.findall(element.get("style") or "")
        for value in (v for v in declared if v):
            px, bad = _font_px(value)
            if px is None:
                unchecked.append(bad)
                inherited = None
            else:
                inherited = px
        tag = element.tag.rsplit("}", 1)[-1]
        if tag == "foreignObject":
            # HTML inside an SVG: inline sizes are carried down the HTML tree and each text node is
            # measured at the size in force there; stylesheet sizing inside it is not measured.
            def html(node, size):
                for value in CSS_FONT.findall(node.get("style") or ""):
                    px, bad = _font_px(value)
                    if px is None:
                        unchecked.append(bad)
                        size = None
                    else:
                        size = px
                if size is not None and (node.text or "").strip():
                    sizes.append(size * scale)
                for child in node:
                    html(child, size)
                    if size is not None and (child.tail or "").strip():
                        sizes.append(size * scale)
            html(element, inherited)
            return
        if tag in ("text", "tspan", "textPath") and inherited is not None and (element.text or "").strip():
            sizes.append(inherited * scale)
        for child in element:
            walk(child, scale, inherited)
            # Text after a child (its tail) belongs to this element and takes this element's size.
            if tag in ("text", "tspan", "textPath") and inherited is not None and (child.tail or "").strip():
                sizes.append(inherited * scale)

    walk(root, base, 16.0)
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "style":
            for value in CSS_FONT.findall(element.text or ""):
                px, bad = _font_px(value)
                if px is None:
                    unchecked.append(bad)
                else:
                    sizes.append(px * base)
    return sizes, unchecked


def check_svg(path, size, min_font):
    findings = []
    raw = Path(path).read_text(encoding="utf-8")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as error:
        return [("svg", "not readable as XML: %s" % error)]
    got = svg_size(root)
    if got is None:
        findings.append(("size", "no width and height or viewBox"))
    elif (round(got[0]), round(got[1])) != size:
        findings.append(("size", "%gx%g, expected %dx%d" % (got[0], got[1], size[0], size[1])))
    if min_font:
        sizes, unchecked = font_sizes(root, raw)
        small = sorted({round(s, 1) for s in sizes if s < min_font - 0.05})
        if small:
            findings.append(("font", "text below %g px: %s" % (min_font, ", ".join("%g" % s for s in small))))
        if unchecked:
            findings.append(("font-unchecked", "font sizes in units this check cannot measure: %s" % ", ".join(sorted(set(unchecked)))))
    text = _text_of(root)
    lowered = text.lower()
    for phrase in BANNED_TEXT:
        if phrase.lower() in lowered:
            findings.append(("meta", "production note on the figure: %r" % phrase))
    if EXTERNAL.search(raw):
        findings.append(("external", "the figure loads an external resource"))
    return findings


def png_size(path):
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def render_mermaid(mmdc, source, target, size, config):
    """Render one Mermaid source; return (ok, error). ``config`` is the Puppeteer file with the offline flags."""
    if re.search(r"(?:https?:)?//[A-Za-z0-9.-]+\.[A-Za-z]{2,}", Path(source).read_text(encoding="utf-8")):
        return False, "the source names a web address; figures may load nothing from the web"
    command = [mmdc, "-i", str(source), "-o", str(target), "-w", str(size[0]), "-H", str(size[1]),
               "-b", "transparent", "-p", str(config)]
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except subprocess.TimeoutExpired:
        return False, "mmdc did not finish in 180 s"
    if result.returncode == 0 and Path(target).is_file():
        return True, ""
    tail = result.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or ["exit %d" % result.returncode]
    return False, tail[0][:300]


def render_png(browser, svg, target, size, profile, extra=()):
    command = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
    ] + OFFLINE_FLAGS + [
        "--user-data-dir=%s" % profile,
        "--hide-scrollbars",
        "--window-size=%d,%d" % size,
        "--screenshot=%s" % target,
    ] + list(extra) + [Path(svg).resolve().as_uri()]
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except subprocess.TimeoutExpired:
        return False, "the browser did not finish in 180 s"
    if result.returncode == 0 and Path(target).is_file():
        return True, ""
    tail = result.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or [""]
    return False, tail[0][:300]


def parse_size(text):
    match = re.match(r"^(\d+)x(\d+)$", text or "")
    if not match:
        raise UsageError("--size takes WIDTHxHEIGHT, such as 1920x1080")
    return int(match.group(1)), int(match.group(2))


def run(folder, out=None, browser=None, mmdc=None, size=(1920, 1080), min_font=13.0, check_only=False, browser_args=()):
    folder = Path(folder)
    if not folder.is_dir():
        raise UsageError("not a folder: %s" % folder)
    sources = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".svg", ".mmd"))
    if not sources:
        raise UsageError("no .svg or .mmd files in %s" % folder)
    stems = {}
    for source in sources:
        stems.setdefault(source.stem.lower(), []).append(source.name)
    shared = sorted(" and ".join(names) for names in stems.values() if len(names) > 1)
    if shared:
        raise UsageError("one source per figure; these share a name: %s" % "; ".join(shared))
    browser_args = check_browser_args(browser_args)
    rendering = not check_only and (browser or mmdc)
    if rendering and not out:
        raise UsageError("give --out for the rendered files")
    out_dir = Path(out) if out else None
    if rendering:
        out_dir.mkdir(parents=True, exist_ok=True)

    report = []
    svgs = []
    config = None
    if rendering and mmdc and any(s.suffix.lower() == ".mmd" for s in sources):
        settings = {"args": ["--no-first-run", "--disable-extensions"] + OFFLINE_FLAGS + browser_args}
        if browser:
            settings["executablePath"] = browser
        config = out_dir / ".mermaid-puppeteer.json"
        if config.is_symlink() or config.resolve().parent != out_dir.resolve():
            raise UsageError("%s is a link or leaves --out; remove it first" % config)
        config.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    for source in sources:
        if source.suffix.lower() == ".svg":
            svgs.append((source, source))
            continue
        entry = {"file": source.name, "findings": [], "png": "not rendered"}
        if check_only or not mmdc:
            entry["findings"].append(["mermaid", "not rendered: give --mmdc to render Mermaid sources"])
            report.append(entry)
            continue
        target = out_dir / (source.stem + ".svg")
        if target.is_symlink() or target.resolve().parent != out_dir.resolve():
            entry["findings"].append(["mermaid", "the output path is a link or leaves --out; not rendered"])
            report.append(entry)
            continue
        ok, error = render_mermaid(mmdc, source, target, size, config)
        if ok:
            svgs.append((source, target))
        else:
            entry["findings"].append(["mermaid", "not rendered: %s" % error])
            report.append(entry)

    profile_holder = None
    if rendering and browser:
        profile_holder = tempfile.TemporaryDirectory(prefix=".browser-profile-", dir=str(out_dir))
    try:
        for source, svg in svgs:
            entry = {"file": source.name, "findings": [list(f) for f in check_svg(svg, size, min_font)], "png": "not rendered"}
            if any(rule in ("external", "svg") for rule, _ in entry["findings"]):
                report.append(entry)  # never hand a figure that names a web resource to the browser
                continue
            if profile_holder is not None:
                target = out_dir / (source.stem + ".png")
                if target.is_symlink() or target.resolve().parent != out_dir.resolve():
                    entry["findings"].append(["png", "the output path is a link or leaves --out; not rendered"])
                    report.append(entry)
                    continue
                ok, error = render_png(browser, svg, target, size, profile_holder.name, browser_args)
                if ok:
                    got = png_size(target)
                    entry["png"] = str(target)
                    if got != size:
                        entry["findings"].append(["png", "PNG is %s, expected %dx%d" % ("x".join(map(str, got)) if got else "unreadable", size[0], size[1])])
                else:
                    entry["findings"].append(["png", "the browser did not write a PNG: %s" % error])
            report.append(entry)
    finally:
        if profile_holder is not None:
            profile_holder.cleanup()
    return report


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Check and render AX pipeline figures.")
    parser.add_argument("folder")
    parser.add_argument("--out")
    parser.add_argument("--browser", help="absolute path of a Chromium-based browser, or its name on PATH")
    parser.add_argument("--mmdc", help="absolute path of the Mermaid CLI, or its name on PATH")
    parser.add_argument("--size", default="1920x1080")
    parser.add_argument("--min-font", type=float, default=13.0)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--browser-arg", action="append", default=[], help="extra browser flag, such as --no-sandbox where the host has no sandbox")
    args = parser.parse_args(argv)
    try:
        size = parse_size(args.size)
        browser = None if args.check_only else find_program(args.browser, "browser")
        mmdc = None if args.check_only else find_program(args.mmdc, "mmdc")
        report = run(args.folder, args.out, browser, mmdc, size, args.min_font, args.check_only, args.browser_arg)
    except UsageError as error:
        print("render_pipelines: %s" % error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for entry in report:
            status = "ok" if not entry["findings"] else "%d finding(s)" % len(entry["findings"])
            print("%s: %s; png: %s" % (entry["file"], status, entry["png"]))
            for rule, message in entry["findings"]:
                print("  %s: %s" % (rule, message))
    return 1 if any(entry["findings"] for entry in report) else 0


if __name__ == "__main__":
    sys.exit(main())
