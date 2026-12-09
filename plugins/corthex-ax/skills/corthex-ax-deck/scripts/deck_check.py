#!/usr/bin/env python3
"""Static checks of an HTML presentation deck.

    deck_check.py DECK.html [--notes-required] [--json]

Checks without a browser: every slide (``section.slide``) has a label; with
``--notes-required`` every slide has speaker notes, except a slide marked
``data-silent``, and notes marked ``data-missing`` (or reading "(spoken lines
missing)") count as missing; ``data-step`` values on a slide are whole numbers
running 1, 2, 3 without gaps; the screen text (outside the notes) carries no
production or operating notes and no model names.

Resources: every URL in ``src``, ``href``, ``data-src``, ``poster``, ``srcset``,
SVG ``href``/``xlink:href``, inline ``style`` attributes and ``<style>`` blocks
(``url()`` and ``@import``) is read. A remote URL is a finding unless it is a
web font: a stylesheet ``<link>`` or CSS ``@import`` from fonts.googleapis.com,
or a CSS ``url()`` or preconnect to fonts.gstatic.com, matched by exact host.
Links (``<a href>``) to other sites are not resources and are skipped. A local
resource must be a file inside the deck's folder. A local stylesheet the deck
links (and the local stylesheets it imports) is read too, and its ``url()``
references are resolved from the stylesheet's own folder. ``srcset`` is split by
candidate, so a ``data:`` URL with commas stays whole. References built at run time
by a script cannot be read statically; the rendered checks cover those.
Rendered checks (overflow, contrast, keys, loads) are `corthex-uxui`'s page and
interaction checks. Reads only. Python 3.8+, standard library only.

Exit codes: 0 no findings, 1 findings, 2 error.
"""

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

BANNED_SCREEN = re.compile(
    r"해커톤|가상의\s*이야기|가짜\s*데이터|목업|예시\s*화면|점을\s*누르면|클릭하세요|누르면\s*설명"
    r"|mock-?up|fake data|click here|lorem ipsum|(?<![A-Za-z])(?:TODO|TBD)(?![A-Za-z])",
    re.I,
)
# Hangul counts as a word character, so ASCII lookarounds stand in for \b ("Opus가" must match).
MODEL_NAMES = re.compile(r"(?<![A-Za-z0-9])(?:Opus|Sonnet|Haiku|GPT-?\d[A-Za-z0-9.-]*|Gemini\s*\d)(?![A-Za-z])", re.I)
FONT_CSS_HOST = "fonts.googleapis.com"
FONT_FILE_HOST = "fonts.gstatic.com"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
CSS_URL = re.compile(r"""url\(\s*(['"]?)(.*?)\1\s*\)""", re.I)
# @import url(x), @import url("x"), @import "x" and @import 'x'
CSS_IMPORT = re.compile(r"""@import\s+(?:url\(\s*(['"]?)(?P<u>[^'")]*?)\1\s*\)|(['"])(?P<q>.*?)\3)""", re.I)
SKIP_SCHEMES = ("data:", "javascript:", "mailto:", "tel:", "blob:", "about:")
MISSING_TEXT = re.compile(r"^\(?\s*spoken lines missing\s*\)?$", re.I)


def _css_refs(text):
    """(kind, url) pairs from CSS text: 'import' for @import, 'css' for url()."""
    refs, spans = [], []
    for m in CSS_IMPORT.finditer(text):
        url = (m.group("u") if m.group("u") is not None else m.group("q") or "").strip()
        spans.append((m.start(), m.end()))
        if url:
            refs.append(("import", url))
    for m in CSS_URL.finditer(text):
        if any(start <= m.start() < end for start, end in spans):
            continue
        if m.group(2).strip():
            refs.append(("css", m.group(2).strip()))
    return refs


def _srcset_urls(value):
    """URLs of a srcset, split by candidate as HTML does: a URL runs to the next whitespace
    (so a data: URL keeps its commas), then descriptors run to the next comma."""
    urls, i, n = [], 0, len(value)
    while i < n:
        while i < n and (value[i].isspace() or value[i] == ","):
            i += 1
        if i >= n:
            break
        j = i
        while j < n and not value[j].isspace():
            j += 1
        url = value[i:j]
        if url.endswith(","):
            urls.append(url.rstrip(","))
            i = j
            continue
        k, depth = j, 0
        while k < n:
            if value[k] == "(":
                depth += 1
            elif value[k] == ")":
                depth = max(0, depth - 1)
            elif value[k] == "," and depth == 0:
                break
            k += 1
        urls.append(url)
        i = k + 1
    return [u for u in urls if u]


class Deck(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.slides = []
        self.stack = []
        self.slide = None
        self.slide_depth = None
        self.notes_depth = None
        self.hidden_depth = None
        self.in_style = False
        self.refs = []  # (line, kind, url); kind: link-stylesheet, link-preconnect, link, import, css, anchor, resource

    def _ref(self, line, kind, value):
        value = (value or "").strip()
        if value and not value.startswith("#") and not value.lower().startswith(SKIP_SCHEMES):
            self.refs.append((line, kind, value))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if tag not in VOID:
            self.stack.append(tag)
        depth = len(self.stack)
        classes = (a.get("class") or "").split()
        if tag == "section" and "slide" in classes and self.slide is None:
            self.slide = {"line": line, "id": a.get("data-id"), "label": a.get("aria-label"), "steps": [], "bad_steps": [],
                          "notes": "", "text": [], "silent": "data-silent" in a and (a.get("data-silent") or "true").lower() != "false",
                          "missing": False}
            self.slides.append(self.slide)
            self.slide_depth = depth
        if self.slide is not None:
            if "data-step" in a:
                value = (a.get("data-step") or "").strip()
                if re.match(r"^\d+$", value):
                    self.slide["steps"].append(int(value))
                else:
                    self.slide["bad_steps"].append((line, value))
            if tag == "aside" and "notes" in classes and self.notes_depth is None:
                self.notes_depth = depth
                if "data-missing" in a:
                    self.slide["missing"] = True
        if tag in ("script", "style") and self.hidden_depth is None and tag not in VOID:
            self.hidden_depth = depth
            self.in_style = tag == "style"
        rel = (a.get("rel") or "").lower().split()
        for key in ("src", "href", "data-src", "poster", "xlink:href"):
            if key not in a:
                continue
            if tag == "a" and key in ("href", "xlink:href"):
                kind = "anchor"
            elif tag == "link":
                kind = "link-stylesheet" if "stylesheet" in rel else "link-preconnect" if ("preconnect" in rel or "dns-prefetch" in rel) else "link"
            else:
                kind = "resource"
            self._ref(line, kind, a.get(key))
        for key in ("srcset", "imagesrcset"):
            for url in _srcset_urls(a.get(key) or ""):
                self._ref(line, "resource", url)
        for kind, url in _css_refs(a.get("style") or ""):
            self._ref(line, kind, url)

    def handle_endtag(self, tag):
        if tag in VOID or tag not in self.stack:
            return
        while self.stack:
            depth = len(self.stack)
            closed = self.stack.pop()
            if self.notes_depth == depth:
                self.notes_depth = None
            if self.hidden_depth == depth:
                self.hidden_depth = None
                self.in_style = False
            if self.slide_depth == depth:
                self.slide, self.slide_depth = None, None
            if closed == tag:
                break

    def handle_data(self, data):
        if self.in_style:
            line = self.getpos()[0]
            for kind, url in _css_refs(data):
                self._ref(line, kind, url)
            return
        if self.slide is None or self.hidden_depth is not None or not data.strip():
            return
        if self.notes_depth is not None:
            self.slide["notes"] += data
        else:
            self.slide["text"].append((self.getpos()[0], data))


def _remote_allowed(kind, host):
    if host == FONT_CSS_HOST:
        return kind in ("link-stylesheet", "link-preconnect", "import")
    if host == FONT_FILE_HOST:
        return kind in ("css", "link-preconnect")
    return False


def _check_ref(root, line, kind, url, base=None, via=None):
    """Check one reference; a relative path resolves from ``base`` (the stylesheet's folder) or the deck's folder."""
    finding = _check_one(root, line, kind, url, base or root)
    if finding and via:
        finding = (finding[0], finding[1], "%s (in %s)" % (finding[2], via))
    return finding


def _local_file(root, url, base):
    """The local file a relative URL names inside the deck's folder, or None."""
    parts = urlsplit(url)
    if parts.scheme or url.startswith("//"):
        return None
    path = unquote(parts.path)
    if not path or path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", path):
        return None
    target = (base / path).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return None
    return target if target.is_file() else None


def _stylesheet_refs(root, start, line, limit=500):
    """(line, kind, url, base, via) for the url() and @import references of a linked local stylesheet
    and of the local stylesheets it imports, each resolved from its own folder."""
    found, queue, seen = [], [start], set()
    while queue and len(seen) < limit:
        sheet = queue.pop(0)
        if sheet in seen:
            continue
        seen.add(sheet)
        try:
            text = sheet.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            found.append((line, "unreadable", "", sheet.parent, sheet.relative_to(root).as_posix()))
            continue
        via = sheet.relative_to(root).as_posix()
        for kind, url in _css_refs(text):
            if url.startswith("#") or url.lower().startswith(SKIP_SCHEMES):
                continue
            found.append((line, kind, url, sheet.parent, via))
            if kind == "import":
                child = _local_file(root, url, sheet.parent)
                if child is not None:
                    queue.append(child)
    left = sorted({s.relative_to(root).as_posix() for s in queue if s not in seen})
    if left:
        found.append((line, "unchecked", "%d stylesheets (%s, ...)" % (len(left), left[0]), start.parent,
                      start.relative_to(root).as_posix()))
    return found


def _check_one(root, line, kind, url, base):
    parts = urlsplit(url)
    if parts.scheme or url.startswith("//"):
        if kind == "anchor" and parts.scheme in ("http", "https"):
            return None
        host = (parts.hostname or "").lower()
        if parts.scheme in ("http", "https", "") and _remote_allowed(kind, host):
            return None
        return (line, "external", "loads %s; keep everything inline or next to the deck" % url)
    path = unquote(parts.path)
    if not path:
        return None
    if path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", path):
        return (line, "outside", "%s is an absolute path; use a path relative to the deck" % url)
    target = (base / path).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return (line, "outside", "%s points outside the deck's folder; the delivered folder will not have it" % url)
    if not target.is_file():
        return (line, "missing-file", "%s is not a file in the deck's folder" % url)
    return None


def check(path, notes_required=False):
    path = Path(path)
    deck = Deck()
    deck.feed(path.read_text(encoding="utf-8"))
    deck.close()
    findings = []
    if not deck.slides:
        return [(1, "slides", "no section.slide elements")]
    for number, slide in enumerate(deck.slides, 1):
        name = slide["id"] or "slide %d" % number
        if not slide["label"]:
            findings.append((slide["line"], "label", "%s has no aria-label" % name))
        if notes_required and not slide["silent"]:
            notes = " ".join(slide["notes"].split())
            if slide["missing"] or MISSING_TEXT.match(notes):
                findings.append((slide["line"], "notes", "%s: spoken lines missing; write them or mark the slide data-silent" % name))
            elif not notes:
                findings.append((slide["line"], "notes", "%s has no speaker notes" % name))
        for line, value in slide["bad_steps"]:
            findings.append((line, "steps", "%s: data-step %r is not a whole number" % (name, value)))
        steps = sorted(set(slide["steps"]))
        if steps and steps != list(range(1, steps[-1] + 1)):
            findings.append((slide["line"], "steps", "%s: data-step values %s are not 1..n without gaps" % (name, steps)))
        for line, text in slide["text"]:
            for pattern, rule in ((BANNED_SCREEN, "screen-meta"), (MODEL_NAMES, "model-name")):
                match = pattern.search(text)
                if match:
                    findings.append((line, rule, "%s shows %r on screen; move it to the notes" % (name, match.group(0))))
    root = path.parent.resolve()
    for line, kind, url in deck.refs:
        finding = _check_ref(root, line, kind, url)
        if finding:
            findings.append(finding)
        if kind in ("link-stylesheet", "import"):
            sheet = _local_file(root, url, root)
            if sheet is not None:
                for sheet_line, sheet_kind, sheet_url, base, via in _stylesheet_refs(root, sheet, line):
                    if sheet_kind == "unreadable":
                        findings.append((sheet_line, "unreadable", "%s is not readable as UTF-8 CSS" % via))
                        continue
                    if sheet_kind == "unchecked":
                        findings.append((sheet_line, "unchecked", "stopped after 500 stylesheets; %s from %s not checked" % (sheet_url, via)))
                        continue
                    finding = _check_ref(root, sheet_line, sheet_kind, sheet_url, base, via)
                    if finding:
                        findings.append(finding)
    return sorted(set(findings))


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Static checks of an HTML deck.")
    parser.add_argument("deck")
    parser.add_argument("--notes-required", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        findings = check(args.deck, args.notes_required)
    except OSError as error:
        print("deck_check: %s" % error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([{"line": l, "rule": r, "message": m} for l, r, m in findings], ensure_ascii=False, indent=2))
    else:
        for line, rule, message in findings:
            print("%s:%d: %s: %s" % (args.deck, line, rule, message))
        print("%d finding(s)" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
