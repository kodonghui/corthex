#!/usr/bin/env python3
"""Make a PowerPoint copy of a deck from its final-state captures.

    export_pptx.py SHOTS_FOLDER --out deck.pptx (--notes notes.json | --notes-from-deck index.html | --no-notes)

Each PNG or JPEG in SHOTS_FOLDER, in name order, becomes one 16:9 slide with the
image fitted to the slide, and the speaker notes of the same position. Notes
come from a JSON list, a JSON object keyed in one scheme only (every key a
1-based slide position, or every key a capture's file name or name without
extension; a key of digits only is always a position, so numbered captures
such as ``01.png`` are keyed by their full file name), or the deck's ``<aside class="notes">`` elements in slide order;
``--no-notes`` makes a copy without notes on purpose. When notes are given,
each capture needs exactly one note of its own, or nothing is written: a key
used for two captures, a capture matched by two keys, a missing key, an extra
key and an empty note are errors. A slide without spoken lines is given on
purpose: ``null`` in JSON, or ``data-silent`` on the deck's section. Notes marked
``data-missing`` or reading "(spoken lines missing)" are not notes: those slides
are errors until their lines are written. The result is a
picture copy: the text is not editable. Refuses to overwrite. Python 3.8+,
standard library only.

Exit codes: 0 written, 2 error (nothing written).
"""

import argparse
import json
import re
import struct
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape

SLIDE_W, SLIDE_H = 12192000, 6858000
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT = "application/vnd.openxmlformats-officedocument.presentationml"
EMPTY_TREE = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
              '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')
CLR_MAP = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
           'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')


class ExportError(ValueError):
    pass


def image_size(path):
    data = Path(path).read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        index = 2
        while index + 9 < len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            marker = data[index + 1]
            length = struct.unpack(">H", data[index + 2:index + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2):
                height, width = struct.unpack(">HH", data[index + 5:index + 9])
                return width, height
            index += 2 + length
    raise ExportError("%s is not a PNG or JPEG" % path)


def fit(width, height):
    scale = min(SLIDE_W / width, SLIDE_H / height)
    cx, cy = int(width * scale), int(height * scale)
    return (SLIDE_W - cx) // 2, (SLIDE_H - cy) // 2, cx, cy


def theme(name):
    colours = [("dk1", "000000"), ("lt1", "FFFFFF"), ("dk2", "0B1626"), ("lt2", "F5F7FA"), ("accent1", "4FD1E8"),
               ("accent2", "F5A524"), ("accent3", "60A5FA"), ("accent4", "34D399"), ("accent5", "9AA8B8"),
               ("accent6", "F87171"), ("hlink", "4FD1E8"), ("folHlink", "9AA8B8")]
    scheme = "".join('<a:%s><a:srgbClr val="%s"/></a:%s>' % (n, v, n) for n, v in colours)
    fill = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    line = '<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="%s"><a:themeElements>'
            '<a:clrScheme name="Deck">%s</a:clrScheme>'
            '<a:fontScheme name="Deck"><a:majorFont><a:latin typeface="Malgun Gothic"/><a:ea typeface="Malgun Gothic"/><a:cs typeface=""/></a:majorFont>'
            '<a:minorFont><a:latin typeface="Malgun Gothic"/><a:ea typeface="Malgun Gothic"/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            '<a:fmtScheme name="Deck"><a:fillStyleLst>%s%s%s</a:fillStyleLst><a:lnStyleLst>%s%s%s</a:lnStyleLst>'
            '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
            '<a:bgFillStyleLst>%s%s%s</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'
            % (name, scheme, fill, fill, fill, line, line, line, fill, fill, fill))


def rels(items):
    body = "".join('<Relationship Id="%s" Type="%s/%s" Target="%s"/>' % (i, REL, t, target) for i, t, target in items)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % body)


def notes_paragraphs(text):
    lines = [l for l in (text or "").splitlines()] or [""]
    return "".join('<a:p><a:r><a:rPr lang="ko-KR" dirty="0"/><a:t>%s</a:t></a:r></a:p>' % escape(l) for l in lines)


def build(images, notes, out):
    """Write the PPTX. ``notes`` is one text per image, or None for a copy without notes."""
    out = Path(out)
    if out.exists():
        raise ExportError("%s exists; choose a new file" % out)
    if not images:
        raise ExportError("no PNG or JPEG captures")
    count = len(images)
    if notes is not None and len(notes) != count:
        raise ExportError("notes for %d slides, captures for %d; give one entry per capture" % (len(notes), count))
    notes = notes if notes is not None else [""] * count
    files = {}
    overrides = [
        ("/ppt/presentation.xml", CT + ".presentation.main+xml"),
        ("/ppt/slideMasters/slideMaster1.xml", CT + ".slideMaster+xml"),
        ("/ppt/slideLayouts/slideLayout1.xml", CT + ".slideLayout+xml"),
        ("/ppt/notesMasters/notesMaster1.xml", CT + ".notesMaster+xml"),
        ("/ppt/theme/theme1.xml", "application/vnd.openxmlformats-officedocument.theme+xml"),
        ("/ppt/theme/theme2.xml", "application/vnd.openxmlformats-officedocument.theme+xml"),
        ("/docProps/core.xml", "application/vnd.openxmlformats-package.core-properties+xml"),
        ("/docProps/app.xml", "application/vnd.openxmlformats-officedocument.extended-properties+xml"),
    ]
    files["_rels/.rels"] = rels([
        ("rId1", "officeDocument", "ppt/presentation.xml"),
        ("rId2", "metadata/core-properties", "docProps/core.xml"),
        ("rId3", "extended-properties", "docProps/app.xml"),
    ]).replace(REL + "/metadata/core-properties", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties")
    files["docProps/core.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                                  '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                                  'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>%s</dc:title></cp:coreProperties>' % escape(out.stem))
    files["docProps/app.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                                 '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                                 '<Application>export_pptx.py</Application><Slides>%d</Slides></Properties>' % count)
    slide_ids = "".join('<p:sldId id="%d" r:id="rId%d"/>' % (256 + i, 10 + i) for i in range(count))
    files["ppt/presentation.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation %s saveSubsetFonts="1">'
                                     '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                                     '<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst>'
                                     '<p:sldIdLst>%s</p:sldIdLst><p:sldSz cx="%d" cy="%d"/><p:notesSz cx="6858000" cy="9144000"/>'
                                     '<p:defaultTextStyle/></p:presentation>' % (NS, slide_ids, SLIDE_W, SLIDE_H))
    files["ppt/_rels/presentation.xml.rels"] = rels(
        [("rId1", "slideMaster", "slideMasters/slideMaster1.xml"), ("rId2", "notesMaster", "notesMasters/notesMaster1.xml"),
         ("rId3", "theme", "theme/theme1.xml")]
        + [("rId%d" % (10 + i), "slide", "slides/slide%d.xml" % (i + 1)) for i in range(count)])
    files["ppt/slideMasters/slideMaster1.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster %s>'
                                                  '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="0B1626"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                                                  '<p:spTree>%s</p:spTree></p:cSld>%s'
                                                  '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>'
                                                  % (NS, EMPTY_TREE, CLR_MAP))
    files["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", "theme", "../theme/theme1.xml")])
    files["ppt/slideLayouts/slideLayout1.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout %s type="blank" preserve="1">'
                                                  '<p:cSld name="Blank"><p:spTree>%s</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
                                                  % (NS, EMPTY_TREE))
    files["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")])
    files["ppt/notesMasters/notesMaster1.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:notesMaster %s>'
                                                  '<p:cSld><p:spTree>%s</p:spTree></p:cSld>%s</p:notesMaster>' % (NS, EMPTY_TREE, CLR_MAP))
    files["ppt/notesMasters/_rels/notesMaster1.xml.rels"] = rels([("rId1", "theme", "../theme/theme2.xml")])
    files["ppt/theme/theme1.xml"] = theme("Deck")
    files["ppt/theme/theme2.xml"] = theme("Notes")

    media = {}
    for index, image in enumerate(images, 1):
        width, height = image_size(image)
        x, y, cx, cy = fit(width, height)
        suffix = "png" if Path(image).suffix.lower() == ".png" else "jpeg"
        name = "image%d.%s" % (index, suffix)
        media["ppt/media/" + name] = Path(image).read_bytes()
        files["ppt/slides/slide%d.xml" % index] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld %s><p:cSld><p:spTree>%s'
            '<p:pic><p:nvPicPr><p:cNvPr id="2" name="%s" descr="%s"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            '<p:blipFill><a:blip r:embed="rId2"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
            % (NS, EMPTY_TREE, escape(Path(image).stem, {'"': "&quot;"}), escape(Path(image).name, {'"': "&quot;"}), x, y, cx, cy))
        files["ppt/slides/_rels/slide%d.xml.rels" % index] = rels([
            ("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
            ("rId2", "image", "../media/" + name),
            ("rId3", "notesSlide", "../notesSlides/notesSlide%d.xml" % index),
        ])
        files["ppt/notesSlides/notesSlide%d.xml" % index] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:notes %s><p:cSld><p:spTree>%s'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="685800" y="4400550"/><a:ext cx="5486400" cy="3600450"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            '<p:txBody><a:bodyPr/><a:lstStyle/>%s</p:txBody></p:sp></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'
            % (NS, EMPTY_TREE, notes_paragraphs(notes[index - 1])))
        files["ppt/notesSlides/_rels/notesSlide%d.xml.rels" % index] = rels([
            ("rId1", "notesMaster", "../notesMasters/notesMaster1.xml"),
            ("rId2", "slide", "../slides/slide%d.xml" % index),
        ])
        overrides.append(("/ppt/slides/slide%d.xml" % index, CT + ".slide+xml"))
        overrides.append(("/ppt/notesSlides/notesSlide%d.xml" % index, CT + ".notesSlide+xml"))

    types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="xml" ContentType="application/xml"/>'
             '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/>%s</Types>'
             % "".join('<Override PartName="%s" ContentType="%s"/>' % o for o in overrides))
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", types)
        for name, content in files.items():
            archive.writestr(name, content)
        for name, data in media.items():
            archive.writestr(name, data, compress_type=zipfile.ZIP_STORED)
    return count


def _note(value, where):
    """A note's text; None marks a slide without spoken lines on purpose; empty text is an error."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ExportError("the note for %s is not text" % where)
    if not value.strip():
        raise ExportError("the note for %s is empty; give its lines, or null for a slide without spoken lines" % where)
    return value


def notes_from_json(path, images):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    names = [Path(image).name for image in images]
    if isinstance(data, list):
        if len(data) != len(images):
            raise ExportError("notes for %d slides, captures for %d; give one entry per capture" % (len(data), len(images)))
        return [_note(value, names[index]) for index, value in enumerate(data)]
    if not isinstance(data, dict):
        raise ExportError("notes JSON must be a list or an object")
    if not data:
        raise ExportError("the notes JSON object is empty")
    if all(key.strip().isdigit() for key in data):
        # Positions: exactly 1..N, one per capture in name order.
        wanted = {str(index) for index in range(1, len(images) + 1)}
        got = {key.strip() for key in data}
        if len(got) != len(data) or got != wanted:
            raise ExportError("number keys are slide positions and must be exactly 1 to %d; missing %s, extra %s" % (
                len(images), ", ".join(sorted(wanted - got, key=int)) or "none", ", ".join(sorted(got - wanted)) or "none"))
        by_number = {key.strip(): value for key, value in data.items()}
        return [_note(by_number[str(index)], names[index - 1]) for index in range(1, len(images) + 1)]
    if any(key.strip().isdigit() for key in data):
        raise ExportError("use one key scheme: all slide positions, or all capture names")
    # Names: each key names exactly one capture (file name or name without extension), and each capture has one key.
    owners = {}
    for image in images:
        for key in {Path(image).name, Path(image).stem}:
            owners.setdefault(key, set()).add(Path(image).name)
    result, problems, used = [], [], set()
    for key in data:
        captures = owners.get(key, set())
        if not captures:
            problems.append("key %r names no capture" % key)
        elif len(captures) > 1:
            problems.append("key %r matches %s" % (key, " and ".join(sorted(captures))))
    for image in images:
        keys = [k for k in (Path(image).name, Path(image).stem) if k in data and owners.get(k) == {Path(image).name}]
        keys = sorted(set(keys))
        if not keys:
            problems.append("no note for %s" % Path(image).name)
        elif len(keys) > 1:
            problems.append("%s is matched by both %s" % (Path(image).name, " and ".join(keys)))
        else:
            used.add(keys[0])
            result.append(_note(data[keys[0]], Path(image).name))
    if problems:
        raise ExportError("notes JSON does not match the captures: %s" % "; ".join(problems))
    return result


# Same placeholder as deck_check: spec_to_deck writes it where spoken lines are missing.
MISSING_TEXT = re.compile(r"^\(?\s*spoken lines missing\s*\)?$", re.I)


class _DeckNotes(HTMLParser):
    """Speaker notes per ``section.slide``, read with a real HTML parser (any attribute quoting)."""
    BLOCK = {"p", "div", "li", "br", "tr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.notes = []
        self.silent = []
        self.missing = []
        self.stack = []
        self.slide_depth = None
        self.notes_depth = None

    def handle_starttag(self, tag, attrs):
        classes = (dict(attrs).get("class") or "").split()
        if tag == "br":
            if self.notes_depth is not None:
                self.notes[-1] += "\n"
            return
        if tag in ("img", "input", "meta", "link", "source", "hr", "wbr", "track", "area", "base", "col", "embed"):
            return
        self.stack.append(tag)
        depth = len(self.stack)
        if tag == "section" and "slide" in classes and self.slide_depth is None:
            self.slide_depth = depth
            self.notes.append("")
            values = dict(attrs)
            # Same reading as deck_check and split_script: data-silent="false" is not silent.
            self.silent.append("data-silent" in values and (values.get("data-silent") or "true").lower() != "false")
            self.missing.append(False)
        elif self.slide_depth is not None and tag == "aside" and "notes" in classes and self.notes_depth is None:
            self.notes_depth = depth
            # spec_to_deck marks a slide whose lines are not written yet; it is not a note.
            if "data-missing" in dict(attrs):
                self.missing[-1] = True
        elif self.notes_depth is not None and tag in self.BLOCK:
            self.notes[-1] += "\n"

    def handle_endtag(self, tag):
        if tag not in self.stack:
            return
        while self.stack:
            depth = len(self.stack)
            closed = self.stack.pop()
            if self.notes_depth == depth:
                self.notes_depth = None
            if self.slide_depth == depth:
                self.slide_depth = None
            if self.notes_depth is not None and closed in self.BLOCK:
                self.notes[-1] += "\n"
            if closed == tag:
                break

    def handle_data(self, data):
        if self.notes_depth is not None:
            self.notes[-1] += data


def notes_from_deck(path):
    parser = _DeckNotes()
    parser.feed(Path(path).read_text(encoding="utf-8"))
    parser.close()
    if not parser.notes:
        raise ExportError("%s has no section.slide elements" % path)
    result, empty, missing = [], [], []
    for number, (note, silent, marked) in enumerate(zip(parser.notes, parser.silent, parser.missing), 1):
        text = "\n".join(line.strip() for line in note.splitlines() if line.strip())
        if silent:
            result.append(text or None)
        elif marked or any(MISSING_TEXT.match(line) for line in text.splitlines()):
            missing.append(str(number))
        elif not text:
            empty.append(str(number))
        else:
            result.append(text)
    if missing:
        raise ExportError("slides %s say their spoken lines are missing; write them or mark the slide data-silent"
                          % ", ".join(missing))
    if empty:
        raise ExportError("slides %s have no notes and are not marked data-silent" % ", ".join(empty))
    return result


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Make a picture PowerPoint copy of a deck with its notes.")
    parser.add_argument("shots")
    parser.add_argument("--out", required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--notes", help="JSON list, or object keyed by slide number or capture name")
    group.add_argument("--notes-from-deck", help="the deck's index.html; its section.slide notes in order")
    group.add_argument("--no-notes", action="store_true", help="a copy without speaker notes, on purpose")
    args = parser.parse_args(argv)
    try:
        images = sorted(p for p in Path(args.shots).iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
        if args.notes:
            notes = notes_from_json(args.notes, images)
        elif args.notes_from_deck:
            notes = notes_from_deck(args.notes_from_deck)
        else:
            notes = None
        count = build(images, notes, args.out)
    except (ExportError, OSError, json.JSONDecodeError) as error:
        print("export_pptx: %s" % error, file=sys.stderr)
        return 2
    print("wrote %s: %d slides%s" % (args.out, count, "" if notes is not None else ", no speaker notes"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
