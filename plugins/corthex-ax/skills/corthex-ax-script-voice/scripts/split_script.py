#!/usr/bin/env python3
"""Split a presentation script per slide and time it.

    split_script.py DECK.html|SCRIPT.md --out FOLDER [--rate 300] [--tolerance 10]

From an HTML deck: each ``section.slide`` is a slide; its script is the
``.talk-script`` element inside ``<aside class="notes">`` when there is one,
otherwise the notes without lines that start with "참고", "Note", "근거",
"Source" or a "4장 · 1:30" header; its planned time is the ``data-time``
attribute in seconds (or m:ss). A slide with ``data-silent`` is silent; notes
marked ``data-missing`` count as missing lines. From Markdown: each
``## <id> [m:ss]`` heading starts a slide and the text below is its script; a
script of just "(silent)" or "(무음)" marks a silent slide.

Writes FOLDER/<id>.txt per spoken slide (the text to read or send to a voice
service) and FOLDER/timing.csv with each slide's status (spoken, silent or
missing), syllables, the estimated seconds at RATE Korean syllables a minute,
the planned seconds and the difference. FOLDER must be new or empty, and slide
ids must give distinct file names, so no file is overwritten or left over from
an earlier run. Prints the slides that run over by more than TOLERANCE seconds
and the slides with missing lines. Python 3.8+, standard library only.
Exit codes: 0 within the plan, 1 slides over or lines missing, 2 error.
"""

import argparse
import csv
import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HANGUL = re.compile(r"[가-힣]")
LATIN_WORD = re.compile(r"[A-Za-z]+")
NUMBER = re.compile(r"\d[\d,.]*")
SKIP = re.compile(r"^\s*(참고|근거|note\b|source\b|\d+\s*장\s*·\s*\d+:\d\d)", re.I)
SILENT_TEXT = re.compile(r"^\(?\s*(silent|무음|silent slide)\s*\)?$", re.I)
WINDOWS_RESERVED = {"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)} | {"lpt%d" % i for i in range(1, 10)}


class Notes(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.slides = []
        self.stack = []
        self.slide_depth = None
        self.notes_depth = None
        self.talk_depth = None
        self.block = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag in ("br", "img", "input", "meta", "link", "source", "hr"):
            if tag == "br":
                self._data("\n")
            return
        self.stack.append(tag)
        depth = len(self.stack)
        if tag == "section" and "slide" in classes and self.slide_depth is None:
            self.slides.append({"id": a.get("data-id") or "s%02d" % (len(self.slides) + 1),
                                "time": a.get("data-time"), "talk": "", "notes": "",
                                "silent": "data-silent" in a and (a.get("data-silent") or "true").lower() != "false",
                                "missing": False})
            self.slide_depth = depth
        elif self.slide_depth is not None and tag == "aside" and "notes" in classes and self.notes_depth is None:
            self.notes_depth = depth
            if "data-missing" in a:
                self.slides[-1]["missing"] = True
        elif self.notes_depth is not None and "talk-script" in classes and self.talk_depth is None:
            self.talk_depth = depth
        if self.notes_depth is not None and tag in ("p", "div", "li", "strong"):
            self._data("\n")

    def handle_endtag(self, tag):
        if tag not in self.stack:
            return
        while self.stack:
            depth = len(self.stack)
            closed = self.stack.pop()
            if self.talk_depth == depth:
                self.talk_depth = None
            if self.notes_depth == depth:
                self.notes_depth = None
            if self.slide_depth == depth:
                self.slide_depth = None
            if self.notes_depth is not None and closed in ("p", "div", "li", "strong"):
                self._data("\n")
            if closed == tag:
                break

    def _data(self, data):
        if self.notes_depth is None or not self.slides:
            return
        slide = self.slides[-1]
        slide["notes"] += data
        if self.talk_depth is not None:
            slide["talk"] += data

    def handle_data(self, data):
        self._data(data)


def _planned(value):
    value = (value or "").strip()
    if re.match(r"^\d+(\.\d+)?$", value):
        return float(value)
    clock = re.match(r"^(\d+):(\d{2})$", value)
    return float(int(clock.group(1)) * 60 + int(clock.group(2))) if clock else None


def from_html(text):
    """Return (id, script, planned seconds, status) per slide; status is spoken, silent or missing."""
    parser = Notes()
    parser.feed(text)
    result = []
    for slide in parser.slides:
        if slide["silent"]:
            script, status = "", "silent"
        elif slide["missing"]:
            script, status = "", "missing"
        else:
            if slide["talk"].strip():
                script = slide["talk"]
            else:
                script = "\n".join(l for l in slide["notes"].splitlines() if l.strip() and not SKIP.match(l))
            script = " ".join(script.split())
            status = "spoken" if script else "missing"
        result.append((slide["id"], script, _planned(slide["time"]), status))
    return result


def from_markdown(text):
    result = []
    current = None
    for line in text.splitlines():
        match = re.match(r"^##\s+(\S+)(?:\s+\[?(\d+):(\d\d)\]?)?\s*$", line)
        if match:
            planned = int(match.group(2)) * 60 + int(match.group(3)) if match.group(2) else None
            current = [match.group(1), [], planned]
            result.append(current)
        elif current is not None and line.strip() and not SKIP.match(line):
            current[1].append(line.strip().lstrip("->").strip())
    slides = []
    for sid, lines, planned in result:
        script = " ".join(" ".join(lines).split())
        if SILENT_TEXT.match(script):
            slides.append((sid, "", planned, "silent"))
        else:
            slides.append((sid, script, planned, "spoken" if script else "missing"))
    return slides


def syllables(text):
    """Spoken syllables, estimated: Hangul syllables, plus about 2 per Latin word and per number."""
    return len(HANGUL.findall(text)) + 2 * len(LATIN_WORD.findall(text)) + 2 * len(NUMBER.findall(text))


def file_name(sid):
    """The .txt name for a slide id: word characters, dots and hyphens only, never a Windows device name."""
    safe = re.sub(r"[^\w.-]+", "_", sid).strip(".") or "_"
    if safe.split(".")[0].lower() in WINDOWS_RESERVED:
        safe = "_" + safe
    return safe + ".txt"


def run(source, out, rate=300.0, tolerance=10.0):
    """Split and time; returns (rows, over). Each row: slide, id, status, syllables, estimate, planned, difference."""
    if not (rate > 0 and rate != float("inf")):
        raise ValueError("--rate must be a positive number of syllables a minute")
    if not (tolerance >= 0 and tolerance != float("inf")):
        raise ValueError("--tolerance must be zero or more seconds")
    text = Path(source).read_text(encoding="utf-8")
    slides = from_html(text) if re.search(r"<section\b", text) else from_markdown(text)
    if not slides:
        raise ValueError("no slides found in %s" % source)
    names = {}
    for sid, _, _, _ in slides:
        key = file_name(sid).lower()  # case-insensitive file systems would merge s1.txt and S1.txt
        if key in names:
            raise ValueError("slide ids %r and %r would share the file %s; give every slide its own id" % (names[key], sid, file_name(sid)))
        names[key] = sid
    out = Path(out)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("%s is not a new or empty folder; choose a new one so no earlier file is left over" % out)
    out.mkdir(parents=True, exist_ok=True)
    root = out.resolve()
    rows, over = [], []
    for number, (sid, script, planned, status) in enumerate(slides, 1):
        if script:
            target = (out / file_name(sid))
            if target.resolve().parent != root:
                raise ValueError("slide id %r does not give a file inside %s" % (sid, out))
            target.write_text(script + "\n", encoding="utf-8")
        count = syllables(script)
        estimate = round(count / rate * 60.0, 1)
        diff = round(estimate - planned, 1) if planned is not None and status == "spoken" else ""
        rows.append([number, sid, status, count, estimate, planned if planned is not None else "", diff])
        if status == "spoken" and planned is not None and estimate - planned > tolerance:
            over.append((sid, estimate, planned))
    with open(out / "timing.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["slide", "id", "status", "syllables", "estimated_seconds", "planned_seconds", "difference"])
        writer.writerows(rows)
    return rows, over


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Split a presentation script per slide and time it.")
    parser.add_argument("source")
    parser.add_argument("--out", required=True)
    parser.add_argument("--rate", type=float, default=300.0, help="Korean syllables a minute")
    parser.add_argument("--tolerance", type=float, default=10.0, help="seconds over the plan before a slide is reported")
    args = parser.parse_args(argv)
    try:
        rows, over = run(args.source, args.out, args.rate, args.tolerance)
    except (OSError, ValueError) as error:
        print("split_script: %s" % error, file=sys.stderr)
        return 2
    total = sum(r[4] for r in rows)
    planned = sum(r[5] for r in rows if r[5] != "")
    print("%d slides, estimated %d:%02d, planned %d:%02d" % (len(rows), total // 60, total % 60, planned // 60, planned % 60))
    for sid, estimate, plan in over:
        print("over: %s estimated %.0f s, planned %.0f s" % (sid, estimate, plan))
    silent = [r[1] for r in rows if r[2] == "silent"]
    missing = [r[1] for r in rows if r[2] == "missing"]
    if silent:
        print("silent: %s" % ", ".join(silent))
    if missing:
        print("missing lines: %s" % ", ".join(missing))
    return 1 if over or missing else 0


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


if __name__ == "__main__":
    sys.exit(main())
