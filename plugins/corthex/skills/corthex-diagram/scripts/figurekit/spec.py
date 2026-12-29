"""Shared JSON validation and local SVG output for fixed figure generators."""
import base64
import hashlib
from datetime import date
import ipaddress
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

from .icons import ICONS


SECRET_RULES = {
    "ip": re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"),
    "url": re.compile(r"\b[A-Za-z][A-Za-z0-9+.-]*://[^\s\"')]+"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "home": re.compile(r"(?:/home/|/Users/|[A-Z]:[\\/]Users[\\/])[^\s\"']+", re.I),
    "token": re.compile(r"\b[A-Za-z0-9_-]{32,}\b"),
    "host": re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:net|com|io|dev|app)\b", re.I),
}


class LayoutError(ValueError):
    """A valid spec that the layout cannot fit within its limits."""


class WidthError(LayoutError):
    """Text that cannot fit without clipping or truncation."""


class TextBoundsError(LayoutError):
    """A measured text box goes outside the canvas or overlaps other text."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class DuplicateFieldError(ValueError):
    """A duplicate JSON key can hide text from the spec checks."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateFieldError
        result[key] = value
    return result


def error(findings, code, where, message, level="error"):
    findings.append((code, level, "{}: {}".format(where, message)))


def rule(expected, test):
    """Name what a check accepts, so that a finding can say what to write instead."""
    def check(value):
        return test(value)
    check.expected = expected
    return check


def accepts(expected):
    return lambda test: rule(expected, test)


# Schema checks do not echo user-supplied values: even an invalid identifier
# could contain private material. field_name decides which names are safe.
@accepts("text on one line")
def string(value):
    return xml_text(value) and bool(value.strip()) and not any(ch in "\t\r\n" for ch in value)


def xml_text(value):
    return isinstance(value, str) and all(
        ch in "\t\r\n" or 32 <= ord(ch) <= 0xD7FF or 0xE000 <= ord(ch) <= 0xFFFD
        or 0x10000 <= ord(ch) <= 0x10FFFF for ch in value)


@accepts("an ID made of letters, digits, _ or -")
def identifier(value):
    return string(value) and re.fullmatch(r"[A-Za-z0-9_-]+", value) is not None


@accepts("a card ID or card.row")
def endpoint(value):
    return isinstance(value, str) and 1 <= len(value.split(".")) <= 2 and all(
        identifier(part) for part in value.split("."))


@accepts("[columns, rows] with whole numbers from 1 to 15")
def span(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and 1 <= n <= 15 for n in value)


def localized(data, en, ko):
    return ko if data.get("lang") == "ko" else en


def wire_kind(item):
    kind = item.get("kind", "pass")
    return "key" if item.get("key") or (kind == "pass" and item.get("path") == "key") else kind


def example_label(value, marked, lang):
    suffix = " (예시)" if lang == "ko" else " (example)"
    return value+suffix if marked is True and not value.rstrip().endswith(suffix) else value


def choice(*values):
    return rule("one of: "+", ".join(values) if len(values) > 1 else '"{}"'.format(values[0]),
                lambda v: isinstance(v, str) and v in values)


@accepts("a whole number of 0 or more")
def integer(value):
    return type(value) is int and value >= 0


def whole(low, high=None):
    """Accept a whole number in an inclusive range."""
    return rule("a whole number from {} to {}".format(low, high) if high else "a whole number of {} or more".format(low),
                lambda value: integer(value) and low <= value <= (value if high is None else high))


@accepts("true or false")
def boolean(value):
    return type(value) is bool


@accepts("an object")
def mapping(value):
    return isinstance(value, dict)


def array(test, minimum=0):
    items = getattr(test, "expected", "")
    return rule("a list"+(" of {} or more items".format(minimum) if minimum else "")+(", each "+items if items else ""),
                lambda v: isinstance(v, list) and len(v) >= minimum and all(test(i) for i in v))


ICON_HELP = "choose an icon name from scripts/figurekit/icons.py"


def invalid_field(key, test, present):
    if key == "icon":
        return ICON_HELP
    expected = getattr(test, "expected", "")
    return ("invalid field" if present else "missing field")+("; use "+expected if expected else "")


def field_name(key, i):
    """Name an unknown field spelled like ours, letters and underscores; any other name could hold private text."""
    return key if re.fullmatch(r"[A-Za-z_]{1,31}", key) else "field[{}]".format(i)


def known_fields(names):
    return "known fields: "+", ".join(names)


def record(value, where, findings, required, optional=None):
    optional = optional or {}
    if not isinstance(value, dict):
        error(findings, "T1", where, "use an object")
        return
    for key, test in required.items():
        if key not in value or not test(value[key]):
            error(findings, "T1", where + "." + key, invalid_field(key, test, key in value))
    for key, test in optional.items():
        if key in value and not test(value[key]):
            error(findings, "T1", where + "." + key, invalid_field(key, test, True))
    for i, key in enumerate(value):
        if key not in required and key not in optional:
            error(findings, "T1", "{}.{}".format(where, field_name(key, i)),
                  "unknown field; remove or correct it; "+known_fields([*required, *optional]), "warn")


def privacy(data, findings):
    """Report only structurally safe positions, including unknown JSON keys."""
    public = data.get("public_names", []) if isinstance(data, dict) else []
    public = {v for v in public if isinstance(v, str)} if isinstance(public, list) else set()

    def scan(value, where):
        if isinstance(value, str):
            # Diagnostic categories are fixed public labels. The matching
            # table and match objects only decide whether to report one.
            for name in ("ip", "url", "email", "home", "token", "host"):
                pattern = SECRET_RULES[name]
                if name == "host" and value in public and pattern.fullmatch(value):
                    continue
                if pattern.search(value):
                    error(findings, "T7", where, "possible {}; replace private text before sharing".format(name))
            # A colon alone (a time or a title) is not an IPv6 address.
            for word in re.findall(r"(?<![\w:])[0-9A-Fa-f:]+:[0-9A-Fa-f:.]+(?![\w:])", value):
                try:
                    address = ipaddress.ip_address(word)
                except ValueError:
                    continue
                if address.version == 6:
                    error(findings, "T7", where, "possible ip; replace private text before sharing")
                    break
        elif isinstance(value, dict):
            # Known field names make diagnostics useful. Unknown fields are
            # identified by their index, never by their possibly private key.
            fields = {
                "id", "label", "sub", "kind", "key", "gap", "outside", "verified", "example", "alternative",
                "form", "title", "caption", "asof", "public_names", "stations", "lines",
                "from", "to", "layers", "nodes", "layer", "role", "chips", "links",
                "n", "gate", "note", "counts", "groups", "rows", "writers", "item", "readers",
                "system", "actors", "side", "row", "flows", "actor", "direction", "async",
                "steps", "step", "lang", "actor_role", "summary", "tag", "badge", "icon", "source",
                "tables", "columns", "tone", "col", "span", "type", "keys", "values", "hot",
                "path", "relations", "cardinality", "legend",
            }
            for i, (key, item) in enumerate(value.items()):
                # Take a recognised name from our schema vocabulary, not
                # from the input key, even when the strings compare equal.
                field = next((known for known in fields if known == key), None)
                pos = where + ("." + field if field is not None else ".field[{}]".format(i))
                scan(key, pos + " (field name)")
                scan(item, pos)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                scan(item, "{}[{}]".format(where, i))

    scan(data, "spec")


@accepts("a date such as 2026-01-31")
def valid_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def unique(values, findings, where):
    if len(set(values)) != len(values):
        error(findings, "T2", where, "duplicate IDs or names; make each unique")


def unique_legend_kinds(entries, findings):
    seen = set()
    for i, item in enumerate(entries):
        kind = item["kind"]
        if kind in seen:
            error(findings, "T2", "legend[{}].kind".format(i),
                  "duplicate kind '{}'. List each connector kind once".format(kind))
        seen.add(kind)


class OutputPathError(OSError):
    """A symbolic link or reparse point is not a writable SVG destination."""


def checked_output(path):
    # Do not resolve links: inspect each existing component, including the leaf.
    target = Path(path).absolute()
    for part in reversed((target, *target.parents)):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
            raise OutputPathError("symbolic link or reparse point in SVG output path")
    return target


def write_svg(path, svg):
    target = checked_output(path)
    # Exclusive temporary sibling; replace the directory entry, never open the
    # existing destination for writing. A late leaf symlink is not followed.
    fd, tmp = tempfile.mkstemp(prefix=".corthex-svg-", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(svg)
        checked_output(target)
        os.replace(tmp, target)
    finally:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass


class SpecReadError(ValueError):
    """The requested JSON spec cannot be read or parsed."""


def read_json(path, *, stdin=False, reject_duplicates=True):
    try:
        hook = unique_object if reject_duplicates else None
        if stdin and path == "-":
            stream = getattr(sys.stdin, "buffer", None)
            text = stream.read().decode("utf-8-sig") if stream else sys.stdin.read().lstrip("\ufeff")
            return json.loads(text, object_pairs_hook=hook)
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle, object_pairs_hook=hook)
    except DuplicateFieldError:
        raise
    except (OSError, ValueError, RecursionError) as exc:
        raise SpecReadError("Cannot read the JSON spec; check the path and JSON syntax.") from exc


COMMON_REQUIRED = {"title": string, "summary": string, "caption": string}
COMMON_OPTIONAL = {"tag": string, "badge": string, "icon": choice(*ICONS), "source": string,
                   "lang": choice("en", "ko"), "asof": valid_date, "public_names": array(string)}
OBJECTS = array(mapping, 1)


def failed(findings):
    return any(level == "error" for _, level, _ in findings)


def form_fields(data, findings, required, optional=None, *, legend_kinds=()):
    optional = {**COMMON_OPTIONAL, **(optional or {})}
    if legend_kinds:
        optional["legend"] = array(mapping)
    record(data, "spec", findings, {"form": identifier, **COMMON_REQUIRED, **required},
           optional)
    if legend_kinds and not failed(findings):
        entries = data.get("legend", ())
        for i, item in enumerate(entries):
            record(item, "legend[{}]".format(i), findings, {"kind": choice(*legend_kinds), "label": string})
        if not failed(findings):
            unique_legend_kinds(entries, findings)


def check_key_budget(items, findings, where):
    marked = {"key" if item.get("path") == "key" else i
              for i, item in enumerate(items) if item.get("key") or item.get("path") == "key"}
    if len(marked) > 3:
        error(findings, "T4", where, "use at most three highlights; one connected key path counts once")


class EmbeddedFont(str):
    """An SVG font rule with the identity of the font used for the width table."""


def font_style(path):
    """Return a font-face rule using only the specified local WOFF2 bytes."""
    limit = 16 * 1024 * 1024
    try:
        with open(path, "rb") as handle:
            data = handle.read(limit + 1)
    except OSError as exc:
        raise SpecReadError("Cannot read --font; provide a readable local WOFF2 file.") from exc
    if (len(data) < 48 or len(data) > limit or data[:4] != b"wOF2" or
            int.from_bytes(data[8:12], "big") != len(data)):
        raise SpecReadError("Invalid --font; use a WOFF2 file up to 16 MiB.")
    encoded = base64.b64encode(data).decode("ascii")
    style = EmbeddedFont('<style type="text/css">@font-face{font-family:Pretendard;'
                         'src:url(data:font/woff2;base64,'+encoded+') format("woff2");font-weight:100 900}</style>')
    style.has_measured_advances = hashlib.sha256(data).hexdigest() == (
        "9599f12fd42fc0bce1cd50b47a0c022e108d7aa64dd0d1bb0ed44f3282d900b4")
    return style
