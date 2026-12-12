#!/usr/bin/env python3
"""Make and check virtual demo data for an AX engagement.

    seed_virtual_data.py CASE.json --out FOLDER [--seed N]
    seed_virtual_data.py --check FOLDER [--deny-list FILE] [--json]

Make: reads a case description (customer, supplier, people by role, items with
quantity and supply unit price in won, dates, margin percent) and writes, under
FOLDER, the shared case file and an unpriced item list to ``공용/`` and the priced
sales case and item list to ``원가_영업전용/``. People without a name get a virtual
one picked with ``--seed``; every address is made under the reserved ``.invalid``
domain. Refuses to write into an existing folder.

Check: reads every text, JSON, CSV, HTML, Markdown, EML (headers and decoded text
parts, attachment names), XLSX, DOCX and PPTX file under FOLDER and reports mail addresses
outside ``.invalid``, phone numbers outside the ``010-0000-xxxx`` pattern (with
hyphens, dots, spaces, brackets or none, and ``+82``), and any word from the deny
list (one per line: the real client's names, staff and products). An Office
file is read part by part: every XML part, including the file properties
(author, last editor, company), sheet names, comments, charts and notes, a
paragraph or cell at a time, plus names and titles kept in attributes and the
link targets in its relationship parts; an Office file embedded in it is read
the same way. A file it cannot read or does not know is a finding too, and so is
any other embedded object, so a clean result means every file was read. Pictures,
video and sound inside Office files are not text and are not read; look at and
listen to them in the recording. Findings name the rule, the file and the line, never the matched
text, so the check does not repeat what it guards. Reads only; nothing is sent
anywhere.

Python 3.8+, standard library only. Exit codes: 0 clean, 1 findings, 2 error.
"""

import argparse
import csv
import email
import email.policy
import io
import json
import random
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

SURNAMES = "김 이 박 최 정 강 조 윤 장 임 한 오 서 신 권 황 안 송 류 홍".split()
GIVEN = "도윤 서연 하준 지우 민서 지호 수아 예준 하은 시우 지민 유준 서윤 은우 채원 현우 다은 준서 소율 건우".split()

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Korean phone numbers as people write them: 010-1234-5678, 010.1234.5678, 010 1234 5678,
# 01012345678, (02) 123-4567, +82-10-1234-5678, +82 2 123 4567.
PHONE = re.compile(r"(?<![\d+])(?:\+82[-. ]?\(?0?|\(?0)(\d{1,2})\)?[-. ]?(\d{3,4})[-. ]?(\d{4})(?!\d)")
FAKE_PHONE_PARTS = ("10", "0000")
TEXT_SUFFIXES = {".json", ".csv", ".txt", ".md", ".html", ".htm", ".xml", ".yaml", ".yml", ".svg"}
ZIP_SUFFIXES = (".xlsx", ".docx", ".pptx")
OFFICE_BLOCKS = {"p", "si", "c", "row", "tc"}
# Attributes that hold words people wrote: sheet and range names, picture titles and
# descriptions, comment authors and link targets (mailto addresses among them).
OFFICE_TEXT_ATTRIBUTES = {"name", "title", "descr", "author", "displayname", "userid", "providerid", "initials",
                          "tooltip", "target", "location"}
# Parts that are not text: pictures, video, sound, fonts and printer settings. Any other non-XML part,
# such as an OLE object or macros, is an embedded object.
OFFICE_MEDIA = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".emf", ".wmf", ".svg", ".wdp", ".jfif",
                ".odttf", ".fntdata", ".ttf", ".mp4", ".m4v", ".mov", ".wmv", ".avi", ".mp3", ".m4a", ".wav", ".wma")


class SeedError(ValueError):
    pass


def _slug(text, fallback):
    slug = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return slug or fallback


def _won(value, name):
    if isinstance(value, bool) or value is None:
        raise SeedError("%s is not a number: %r" % (name, value))
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise SeedError("%s is not a number: %r" % (name, value)) from None
    if not number.is_finite():
        raise SeedError("%s must be a finite number: %r" % (name, value))
    if number < 0:
        raise SeedError("%s must not be negative" % name)
    return number


def _text(value, name):
    if value is None or isinstance(value, (dict, list, bool)):
        raise SeedError("%s must be text or a number: %r" % (name, value))
    return str(value)


def build(spec, seed=0):
    """Return {relative path: content} for a case description."""
    if not isinstance(spec, dict):
        raise SeedError("the case description must be a JSON object")
    for key in ("case_id", "customer", "supplier", "items"):
        if not spec.get(key):
            raise SeedError("the case description needs %s" % key)
    rng = random.Random(seed)
    used = set()

    def virtual_name():
        for _ in range(500):
            name = rng.choice(SURNAMES) + rng.choice(GIVEN)
            if name not in used:
                used.add(name)
                return name
        raise SeedError("ran out of virtual names")

    customer_domain = spec.get("customer_domain") or _slug(spec.get("customer_slug", ""), "customer") + ".invalid"
    supplier_domain = spec.get("supplier_domain") or _slug(spec.get("supplier_slug", ""), "supplier") + "-demo.invalid"
    our_domain = spec.get("our_domain") or "our-company-demo.invalid"
    for domain in (customer_domain, supplier_domain, our_domain):
        if not domain.endswith(".invalid"):
            raise SeedError("addresses must use the .invalid domain: %s" % domain)

    people = []
    for index, person in enumerate(spec.get("people", []), 1):
        if not isinstance(person, dict):
            raise SeedError("person %d must be an object" % index)
        side = person.get("side", "ours")
        domain = {"customer": customer_domain, "supplier": supplier_domain}.get(side, our_domain)
        role = _text(person.get("role") or "role-%d" % index, "role of person %d" % index)
        name = _text(person.get("name") or virtual_name(), "name of person %d" % index)
        local = person.get("mailbox") or _slug(person.get("role_slug", ""), "contact%d" % index)
        people.append({
            "role": role,
            "name": name,
            "side": side,
            "email": "%s@%s" % (local, domain),
            "phone": "010-0000-%04d" % (1000 + index),
        })

    margin = _won(spec.get("margin_percent", 0), "margin_percent")
    factor = Decimal(1) + margin / Decimal(100)
    priced, public, seen_ids = [], [], set()
    supply_total = sales_total = Decimal(0)
    for index, item in enumerate(spec["items"], 1):
        if not isinstance(item, dict):
            raise SeedError("item %d must be an object" % index)
        item_id = _text(item.get("id") or "IT-%02d" % index, "id of item %d" % index)
        if item_id in seen_ids:
            raise SeedError("two items have the id %s" % item_id)
        seen_ids.add(item_id)
        qty = _won(item.get("qty", 1), "qty of %s" % item_id)
        unit = _won(item.get("unit_price"), "unit_price of %s" % item_id)
        name = _text(item.get("name", item_id), "name of %s" % item_id)
        unit_label = _text(item.get("unit", "EA"), "unit of %s" % item_id)
        sales_unit = (unit * factor).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        supply_total += unit * qty
        sales_total += sales_unit * qty
        priced.append([item_id, name, str(qty), unit_label, str(unit), str(sales_unit), str(unit * qty), str(sales_unit * qty)])
        public.append([item_id, name, str(qty), unit_label])

    case = {
        "schema": "ax-demo-case-v1",
        "case_id": spec["case_id"],
        "customer": spec["customer"],
        "project": spec.get("project", ""),
        "company": spec.get("company", "우리 회사"),
        "dates": spec.get("dates", {}),
        "contacts": [{k: p[k] for k in ("role", "name", "side", "email")} for p in people],
        "blanks_to_ask": spec.get("blanks_to_ask", []),
        "stage": "INITIAL",
    }
    sales = {
        "schema": "ax-demo-sales-v1",
        "case_id": spec["case_id"],
        "supplier": spec["supplier"],
        "margin_percent": str(margin),
        "rounding": "half-up to the won",
        "supply_total": str(supply_total),
        "sales_total": str(sales_total),
        "vat_rate": "0.10",
    }

    def as_csv(header, rows):
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
        return buffer.getvalue()

    return {
        "공용/건초기정보.json": json.dumps(case, ensure_ascii=False, indent=2) + "\n",
        "공용/items_public.csv": as_csv(["item_id", "name", "qty", "unit"], public),
        "원가_영업전용/영업건정보.json": json.dumps(sales, ensure_ascii=False, indent=2) + "\n",
        "원가_영업전용/items.csv": as_csv(["item_id", "name", "qty", "unit", "supply_unit", "sales_unit", "supply_total", "sales_total"], priced),
        "contacts.csv": as_csv(["role", "name", "side", "email", "phone"], [[p[k] for k in ("role", "name", "side", "email", "phone")] for p in people]),
    }


def write(files, out):
    root = Path(out)
    if root.exists() and any(root.iterdir()):
        raise SeedError("%s is not empty; choose a new folder" % root)
    for relative, content in files.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "x", encoding="utf-8", newline="") as handle:
            handle.write(content)
    return sorted(files)


class Unreadable(Exception):
    pass


def _office_text(data):
    """Text of one Office XML part, one line per paragraph, cell or shared string."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        raise Unreadable("XML does not parse (%s)" % error) from None
    lines, current = [], []

    def walk(node):
        tag = node.tag.rsplit("}", 1)[-1]
        for key, value in node.attrib.items():
            if key.rsplit("}", 1)[-1].lower() in OFFICE_TEXT_ATTRIBUTES and value.strip():
                lines.append(value)
        if tag in ("t", "v") and node.text:
            current.append(node.text)
        elif node.text and node.text.strip():
            # Text outside runs, such as dc:creator or Company in the file properties.
            lines.append(node.text.strip())
        for child in node:
            walk(child)
        if tag in OFFICE_BLOCKS and current:
            lines.append("".join(current))
            del current[:]
    walk(root)
    if current:
        lines.append("".join(current))
    return "\n".join(lines)


def _zip_texts(data, suffix, depth=0):
    """Texts of every XML part of an Office file, given its bytes; embedded Office files too."""
    texts = []
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = [m for m in archive.namelist() if not m.endswith("/")]
            if not any(m.endswith(".xml") for m in members):
                raise Unreadable("no document text inside")
            for member in members:
                lower = member.lower()
                if lower.endswith((".xml", ".rels")):
                    texts.append(_office_text(archive.read(member)))
                elif lower.endswith(".vml"):
                    # VML drawings are often not well-formed XML; read their text between tags.
                    raw = archive.read(member).decode("utf-8", "replace")
                    texts.append("\n".join(t.strip() for t in re.split(r"<[^>]*>", raw) if t.strip()))
                elif lower.endswith(ZIP_SUFFIXES) and depth < 3:
                    texts.extend(_zip_texts(archive.read(member), Path(lower).suffix, depth + 1))
                elif not lower.endswith(OFFICE_MEDIA) and "/printersettings/" not in lower:
                    raise Unreadable("an embedded object (%s) is not text; check it by hand"
                                     % (Path(lower).suffix or "no suffix"))
    except (zipfile.BadZipFile, OSError) as error:
        raise Unreadable("not a readable %s file (%s)" % (suffix, type(error).__name__)) from None
    return texts


def _eml_text(data):
    message = email.message_from_bytes(data, policy=email.policy.default)
    if message.defects and not message.keys():
        raise Unreadable("not a mail message")
    parts = ["%s: %s" % (key, value) for key, value in message.items()]
    for part in message.walk():
        if part.is_multipart():
            continue
        filename = part.get_filename()
        if filename:
            parts.append("attachment: %s" % filename)
            suffix = Path(filename).suffix.lower()
            if suffix in ZIP_SUFFIXES:
                parts.extend(_zip_texts(part.get_payload(decode=True) or b"", suffix))
                continue
            if part.get_content_maintype() != "text" and suffix not in TEXT_SUFFIXES:
                raise Unreadable("an attachment (%s) is not text or Office; check it by hand" % (suffix or "no suffix"))
        if part.get_content_maintype() == "text":
            try:
                parts.append(part.get_content())
            except (LookupError, UnicodeError, AssertionError):
                raise Unreadable("a text part cannot be decoded") from None
    return "\n".join(parts)


def _texts(path):
    """Yield the readable text of a file; raise Unreadable when it cannot be read as its kind."""
    suffix = path.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        try:
            yield path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise Unreadable("not UTF-8 text") from None
    elif suffix == ".eml":
        yield _eml_text(path.read_bytes())
    elif suffix in ZIP_SUFFIXES:
        for text in _zip_texts(path.read_bytes(), suffix):
            yield text
    else:
        raise Unreadable("unsupported kind of file; check it by hand or convert it")


def _real_phone(match):
    return (match.group(1), match.group(2)) != FAKE_PHONE_PARTS


def check(folder, deny=()):
    root = Path(folder)
    if not root.is_dir():
        raise SeedError("not a folder: %s" % root)
    deny = [w.strip() for w in deny if w.strip() and not w.lstrip().startswith("#")]
    findings = []
    for index, path in enumerate(sorted(p for p in root.rglob("*") if p.is_file()), 1):
        rel = path.relative_to(root).as_posix()
        # The file name itself may be what the deny list guards; name the file by number then.
        shown = rel
        if EMAIL.search(rel) or any(_real_phone(m) for m in PHONE.finditer(rel)):
            shown = "file #%d" % index
        for word in deny:
            if word.lower() in rel.lower():
                shown = "file #%d" % index
                findings.append({"file": shown, "line": 0, "rule": "deny-list"})
                break
        try:
            texts = list(_texts(path))
        except Unreadable as error:
            findings.append({"file": shown, "line": 0, "rule": "unreadable", "reason": str(error)})
            continue
        except OSError as error:
            findings.append({"file": shown, "line": 0, "rule": "unreadable", "reason": type(error).__name__})
            continue
        for text in texts:
            for number, line in enumerate(text.splitlines(), 1):
                for address in EMAIL.findall(line):
                    if not address.lower().rstrip(".").endswith(".invalid"):
                        findings.append({"file": shown, "line": number, "rule": "address"})
                for match in PHONE.finditer(line):
                    if _real_phone(match):
                        findings.append({"file": shown, "line": number, "rule": "phone"})
                lowered = line.lower()
                for word_number, word in enumerate(deny, 1):
                    if word.lower() in lowered:
                        findings.append({"file": shown, "line": number, "rule": "deny-list", "entry": word_number})
    return findings


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Make and check virtual demo data.")
    parser.add_argument("case", nargs="?", help="case description JSON")
    parser.add_argument("--out")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--check", metavar="FOLDER")
    parser.add_argument("--deny-list", metavar="FILE")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.check:
            deny = Path(args.deny_list).read_text(encoding="utf-8").splitlines() if args.deny_list else []
            findings = check(args.check, deny)
            if args.json:
                print(json.dumps(findings, ensure_ascii=False, indent=2))
            else:
                for f in findings:
                    detail = f.get("reason") or ("deny-list line %d" % f["entry"] if "entry" in f else "")
                    print("%s:%d: %s%s" % (f["file"], f["line"], f["rule"], ": " + detail if detail else ""))
                print("%d finding(s)" % len(findings))
            return 1 if findings else 0
        if not args.case or not args.out:
            raise SeedError("give a case description and --out, or --check FOLDER")
        spec = json.loads(Path(args.case).read_text(encoding="utf-8"))
        written = write(build(spec, args.seed), args.out)
    except (SeedError, OSError, json.JSONDecodeError) as error:
        print("seed_virtual_data: %s" % error, file=sys.stderr)
        return 2
    for relative in written:
        print("wrote %s" % relative)
    return 0


if __name__ == "__main__":
    sys.exit(main())
