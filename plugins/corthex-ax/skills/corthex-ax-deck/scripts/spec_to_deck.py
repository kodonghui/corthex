#!/usr/bin/env python3
"""Make a first deck skeleton from a per-slide spec.

    spec_to_deck.py SPEC.md --out deck/index.html [--title TITLE]

Reads slide headings (``### 4장 · Title (약 1분 30초)`` or ``### Slide 4 · Title
(about 1:30)``); the time in brackets becomes the slide's planned seconds
(``data-time``). From each slide's spoken lines (field 가 / "Spoken lines") the
lines themselves go into ``<div class="talk-script">`` inside the speaker notes,
and source or evidence lines (근거 / "Source") into the notes beside it, so the
narration never reads a source aloud. A slide whose spoken-lines field says
``대사: 없음`` (or ``lines: none``, ``silent``, ``무음``) is marked silent
(``data-silent="true"``); a slide with no spoken lines at all gets notes marked
``data-missing="lines"``, which ``deck_check.py --notes-required`` reports.
Each bullet of the text placement (field 다 / "Text placement") becomes one
reveal step. The page is built on this skill's deck template: same styles, same
step engine, same keys. The skeleton is a start for the build, not the design.
Refuses to overwrite a file. Python 3.8+, standard library only.
"""

import argparse
import html
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "deck-template.html"
HEADING = re.compile(r"^#{2,4}\s*(?:화면\s*)?(?:(\d+(?:-\d+)?)\s*장|slide\s+(\d+(?:-\d+)?))\s*[·:\-–—]?\s*(.*?)\s*(?:\(((?:약|about)[^)]*)\))?\s*$", re.I)
FIELD = re.compile(r"^\*\*\s*([가-자])\.\s*([^*]*)\*\*\s*$|^\*\*\s*(\d)\.\s*([^*]*)\*\*\s*$")
LINES_FIELDS = {"가", "1"}
TEXT_FIELDS = {"다", "3"}
LABEL = re.compile(r"^(청중[^:：]*|audience[^:：]*|설득[^:：]*|path[^:：]*|근거[^:：]*|source[^:：]*|evidence[^:：]*|대사|lines|spoken lines)\s*[:：]\s*(.*)$", re.I)
EVIDENCE = re.compile(r"^(근거|source|evidence)", re.I)
SPOKEN = re.compile(r"^(대사|lines|spoken lines)$", re.I)
SILENT = re.compile(r"^\(?\s*(없음|무음|none|silent)\b", re.I)


class SpecError(ValueError):
    pass


def planned_seconds(text):
    """'약 20초' → 20, '약 1분 30초' → 90, 'about 1:30' → 90, 'about 2 min' → 120; None when unreadable."""
    if not text:
        return None
    clock = re.search(r"(\d+):(\d{2})", text)
    if clock:
        return int(clock.group(1)) * 60 + int(clock.group(2))
    minutes = re.search(r"(\d+(?:\.\d+)?)\s*(?:분|min)", text, re.I)
    secs = re.search(r"(\d+(?:\.\d+)?)\s*(?:초|s\b|sec)", text, re.I)
    if not (minutes or secs):
        return None
    total = (float(minutes.group(1)) * 60 if minutes else 0) + (float(secs.group(1)) if secs else 0)
    return int(round(total))


def parse(text):
    slides = []
    current = None
    field = None
    for raw in text.splitlines():
        line = raw.rstrip()
        heading = HEADING.match(line)
        if heading:
            number = heading.group(1) or heading.group(2)
            title = heading.group(3).strip() or "slide %s" % number
            current = {"number": number, "title": title, "time": planned_seconds(heading.group(4)),
                       "talk": [], "evidence": [], "steps": [], "silent": False}
            slides.append(current)
            field = None
            continue
        if current is None:
            continue
        if line.startswith("## ") or line.startswith("# "):
            current, field = None, None
            continue
        match = FIELD.match(line.strip())
        if match:
            field = match.group(1) or match.group(3)
            continue
        bullet = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if not bullet:
            continue
        indent, content = len(bullet.group(1)), bullet.group(2).strip()
        if field in LINES_FIELDS:
            label = LABEL.match(content) if indent == 0 else None
            if label is None:
                current["talk"].append(content)
            elif EVIDENCE.match(label.group(1)):
                current["evidence"].append(content)
            elif SPOKEN.match(label.group(1).strip()):
                rest = label.group(2).strip()
                if rest and SILENT.match(rest):
                    current["silent"] = True
                elif rest:
                    current["talk"].append(rest)
        elif field in TEXT_FIELDS and indent == 0:
            current["steps"].append(content)
    if not slides:
        raise SpecError("no slide headings such as '### 4장 · Title' or '### Slide 4 · Title'")
    for slide in slides:
        if slide["silent"] and slide["talk"]:
            raise SpecError("slide %s is marked silent but has spoken lines" % slide["number"])
    return slides


def _visible(text):
    # "kicker (sky 24px): words" → "words"; keep the words, not the spec's sizing notes.
    match = re.match(r"^[^:：]{1,40}[:：]\s*(.+)$", text)
    words = match.group(1) if match else text
    return html.escape(words)


def render(slides, title):
    template = TEMPLATE.read_text(encoding="utf-8")
    sections = []
    for index, slide in enumerate(slides, 1):
        attrs = 'class="slide" data-id="s%d"' % index
        if slide["time"] is not None:
            attrs += ' data-time="%d"' % slide["time"]
        if slide["silent"]:
            attrs += ' data-silent="true"'
        parts = ['  <section %s aria-label="%s">' % (attrs, html.escape(slide["title"], quote=True))]
        parts.append("    <h2>%s</h2>" % html.escape(slide["title"]))
        for step, item in enumerate(slide["steps"], 1):
            parts.append('    <p class="lead" data-step="%d">%s</p>' % (step, _visible(item)))
        evidence = "".join("<p>%s</p>" % html.escape(e) for e in slide["evidence"])
        if slide["talk"]:
            talk = "".join("<p>%s</p>" % html.escape(line) for line in slide["talk"])
            parts.append('    <aside class="notes"><div class="talk-script">%s</div>%s</aside>' % (talk, evidence))
        elif slide["silent"]:
            parts.append('    <aside class="notes"><p>(silent slide)</p>%s</aside>' % evidence)
        else:
            parts.append('    <aside class="notes" data-missing="lines"><p>(spoken lines missing)</p>%s</aside>' % evidence)
        parts.append("  </section>")
        sections.append("\n".join(parts))
    start = template.index('  <section class="slide"')
    end = template.index('  <nav class="foot"')
    page = template[:start] + "\n\n".join(sections) + "\n\n" + template[end:]
    # A function, not a template: backslashes in the title stay as written.
    return re.sub(r"<title>.*?</title>", lambda _: "<title>%s</title>" % html.escape(title), page, count=1)


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Make a deck skeleton from a per-slide spec.")
    parser.add_argument("spec")
    parser.add_argument("--out", required=True)
    parser.add_argument("--title", default="Presentation")
    args = parser.parse_args(argv)
    out = Path(args.out)
    try:
        if out.exists():
            raise SpecError("%s exists; choose a new file" % out)
        slides = parse(Path(args.spec).read_text(encoding="utf-8"))
        page = render(slides, args.title)
    except (SpecError, OSError) as error:
        print("spec_to_deck: %s" % error, file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    missing = [s["number"] for s in slides if not s["talk"] and not s["silent"]]
    untimed = [s["number"] for s in slides if s["time"] is None]
    print("wrote %s: %d slides" % (out, len(slides)))
    if missing:
        print("slides without spoken lines (marked data-missing): %s" % ", ".join(missing))
    if untimed:
        print("slides without a planned time: %s" % ", ".join(untimed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
