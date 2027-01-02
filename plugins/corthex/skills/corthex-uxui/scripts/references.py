#!/usr/bin/env python3
"""Make and check local records for a screen's visual references (Python 3.8+)."""

import argparse
import base64
import csv
import hashlib
import html
import json
import math
import re
import runpy
import struct
import sys
import tempfile
import time
import uuid
import zlib
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit


SITE_TABLE = Path(__file__).resolve().parents[1] / "references" / "reference-sites.csv"
INTERACTION = Path(__file__).resolve().with_name("interaction-check.py")
BOARD_WIDTH, PER_PAGE = 640, 4
BOARD_SCALE = 2
# Startup flags that preserve the driver's network, profile and loopback settings.
BOARD_CHROME_ARGS = ("--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu")
SITE_COLUMNS = (
    "site_id", "name", "url", "ranks", "look_for", "sort_by", "access", "cost",
    "terms", "terms_url", "checked_at", "start_pages",
)
KINDS = (
    "mobile", "webapp", "landing-b2b", "landing-consumer", "commerce", "community",
    "ai", "public-korea", "graphic", "system", "motion",
)
BRIEF_FIELDS = (
    "actor_task", "first_read", "emphasis", "primary_action", "data", "states", "mood",
    "assets", "widths",
)
FIT_FIELDS = ("data", "assets", "states", "width")
ORIGINAL_MODES = ("pick", "named", "delegated")
LIMITS = "This tool cannot verify that you saw the image, usage rights, taste or approval."
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
SLUG = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}\Z")
WINDOWS_RESERVED = re.compile(r"(?:AUX|CON|NUL|PRN|COM[0-9]|LPT[0-9])\Z", re.I)


class BoardRenderError(RuntimeError):
    """Chromium could not produce a board image."""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def require_fields(row, fields, label):
    for field in fields:
        require(has_text(row.get(field)), f"{label} needs {field}.")


def objects(value, label):
    require(isinstance(value, list) and all(isinstance(item, dict) for item in value),
            f"{label} must be a list of objects.")
    return value


def object_field(row, key):
    value = row.get(key)
    require(isinstance(value, dict), f"{key} must be an object.")
    return value


def by_id(rows, label):
    result = {}
    for row in rows:
        ident = row.get("id")
        require(has_text(ident) and ident not in result, f"{label} need distinct IDs.")
        result[ident] = row
    return result


def is_http_url(value):
    if not has_text(value):
        return False
    parts = urlsplit(value)
    return parts.scheme in ("http", "https") and bool(parts.hostname) and parts.username is None


def timestamp(value, label):
    require(has_text(value), f"{label} needs a timestamp with a timezone.")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except ValueError:
        raise ValueError(f"{label} needs an ISO timestamp with a timezone.") from None
    require(parsed.tzinfo is not None, f"{label} needs a timestamp with a timezone.")
    return parsed


def slug_valid(value):
    return has_text(value) and SLUG.fullmatch(value) and not WINDOWS_RESERVED.fullmatch(value)


def slug_argument(value):
    if not slug_valid(value):
        raise argparse.ArgumentTypeError("use a portable name with letters, numbers, hyphens or underscores")
    return value


def load_sites(path):
    sites = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        require(tuple(reader.fieldnames or ()) == SITE_COLUMNS, "Unexpected site table columns.")
        for row in reader:
            line = f"Site table row {reader.line_num}"
            require(None not in row and all(value is not None for value in row.values()),
                    f"{line} has the wrong number of columns.")
            require_fields(row, ("site_id", "name", "url", "ranks", "access"), line)
            ident = row["site_id"]
            require(slug_valid(ident) and ident not in sites, f"{line} has an invalid or duplicate site ID.")
            require(row["access"] in ("http", "browser", "person"), f"{line} has invalid access.")
            require(is_http_url(row["url"]), f"{line} has an invalid URL.")
            if row["terms_url"]:
                require(is_http_url(row["terms_url"]), f"{line} has an invalid terms URL.")
            if row["checked_at"]:
                try:
                    date.fromisoformat(row["checked_at"])
                    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["checked_at"]), "")
                except ValueError:
                    raise ValueError(f"{line} needs a YYYY-MM-DD check date.") from None
            ranks = {}
            for entry in row["ranks"].split():
                kind, _, number = entry.partition("=")
                require(kind in KINDS and kind not in ranks and re.fullmatch(r"[1-9][0-9]*", number),
                        f"{line} has an invalid or duplicate rank.")
                ranks[kind] = int(number)
            row["ranks"] = ranks
            start_pages = {}
            for entry in row["start_pages"].split():
                kind, _, url = entry.partition("=")
                require(kind in ranks and kind not in start_pages and is_http_url(url),
                        f"{line} has an invalid or duplicate start page.")
                start_pages[kind] = url
            row["start_pages"] = start_pages
            sites[ident] = row
    return sites


def show_sites(kind, include_person):
    sites = load_sites(SITE_TABLE)
    ranked = sorted((row for row in sites.values()
                     if kind in row["ranks"] and (include_person or row["access"] != "person")),
                    key=lambda row: (row["ranks"][kind], row["site_id"]))
    if not ranked:
        print(f"No sites for {kind} with this access filter.")
        return
    if kind in ranked[0]["start_pages"]:
        print(f"Start here: {ranked[0]['start_pages'][kind]}")
    today = date.today()
    for row in ranked:
        url = row["start_pages"].get(kind, row["url"])
        print(f"{row['ranks'][kind]}. {row['name']} ({row['access']}) — {url}")
        for label, field in (("Look for", "look_for"), ("Sort", "sort_by"), ("Cost", "cost"),
                             ("Terms", "terms"), ("Terms URL", "terms_url")):
            if row[field]:
                print(f"   {label}: {row[field]}")
        if row["checked_at"]:
            days = (today - date.fromisoformat(row["checked_at"])).days
            note = " (stale)" if days > 90 else ""
            print(f"   Checked: {row['checked_at']}{note}")


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def create_record(project, screen, requested):
    record_id = uuid.uuid4().hex
    storage = Path.home() / ".corthex"
    if requested is None:
        preferred = (storage / "references" / project / screen).resolve()
        try:
            preferred.relative_to(storage.resolve())
        except ValueError:
            raise ValueError("The default record path must stay under .corthex.") from None
    else:
        preferred = requested.resolve()
    directory = preferred
    try:
        directory.mkdir(parents=True)
    except FileExistsError:
        require(directory.is_dir(), "The record destination must be a directory.")
        directory = Path(tempfile.mkdtemp(prefix=f"{screen}-", dir=preferred))
    record = {
        "schema_version": 1,
        "record_id": record_id,
        "project": project,
        "screen": screen,
        "mode": "pick",
        "stage0": False,
        "brief": dict.fromkeys((*BRIEF_FIELDS, "enjoy"), ""),
        "sources": [],
        "shortlist_reason": "",
        "one_place_reason": "",
        "retry": {"queries": [], "reason": "", "unavailable": ""},
        "boards": [],
        "pick": {},
        "candidates": [],
    }
    with (directory / ".gitignore").open("x", encoding="utf-8") as stream:
        stream.write("*\n")
    (directory / "images").mkdir()
    with (directory / "references.json").open("x", encoding="utf-8") as stream:
        stream.write(json_text(record))
    print(f"Record {record_id}: {directory}")


def read_record(directory):
    path = directory / "references.json"
    require(not path.is_symlink(), "references.json must be a local record file.")
    raw = path.read_text(encoding="utf-8")
    try:
        record = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid references.json at line {exc.lineno}, column {exc.colno}.") from None
    require(isinstance(record, dict) and type(record.get("schema_version")) is int
            and record["schema_version"] == 1, "Expected a reference record with schema_version 1.")
    require_fields(record, ("record_id", "project", "screen"), "Record")
    require(record.get("mode") in (*ORIGINAL_MODES, "inherit", "none"), "Unknown reference mode.")
    return raw, record


def png_dimensions(data):
    require(len(data) >= 33 and data[8:16] == b"\x00\x00\x00\rIHDR", "Invalid PNG header.")
    crc = struct.unpack_from(">I", data, 29)[0]
    require(crc == zlib.crc32(data[12:29]), "Invalid PNG header checksum.")
    width, height, depth, colour, compression, filtering, interlace = struct.unpack_from(">IIBBBBB", data, 16)
    depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}
    require(depth in depths.get(colour, ()) and compression == filtering == 0
            and interlace in (0, 1) and max(width, height) < 2**31, "Invalid PNG header.")
    return width, height


def jpeg_dimensions(data):
    offset = 2
    while offset < len(data) and data[offset] == 0xFF:
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        require(offset < len(data), "Truncated JPEG header.")
        marker = data[offset]
        offset += 1
        if marker == 0x01:  # JPEG's standalone TEM marker has no segment length.
            continue
        require(marker not in (0x00, 0xD8, 0xD9, 0xDA), "JPEG has no frame header before image data.")
        require(offset + 2 <= len(data), "Truncated JPEG segment length.")
        length = struct.unpack_from(">H", data, offset)[0]
        require(length >= 2 and offset + length <= len(data), "Invalid JPEG segment length.")
        if marker in JPEG_SOF:
            require(length >= 8, "Invalid JPEG frame header.")
            precision, height, width, components = struct.unpack_from(">BHHB", data, offset + 2)
            require(precision in (8, 12, 16) and components > 0 and length == 8 + 3 * components,
                    "Invalid JPEG frame header.")
            return width, height
        offset += length
    raise ValueError("JPEG has no frame header.")


def webp_dimensions(data):
    require(len(data) >= 20 and data[8:12] == b"WEBP", "Invalid WebP header.")
    size = struct.unpack_from("<I", data, 4)[0]
    chunk, length = struct.unpack_from("<4sI", data, 12)
    require(size + 8 == len(data) and 20 + length + length % 2 <= len(data), "Invalid WebP length.")
    if chunk == b"VP8X":
        require(length == 10 and data[20] & 0xC1 == 0 and data[21:24] == b"\x00" * 3,
                "Invalid extended WebP header.")
        return (1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little"))
    if chunk == b"VP8L":
        require(length >= 5 and data[20] == 0x2F, "Invalid lossless WebP header.")
        packed = struct.unpack_from("<I", data, 21)[0]
        require(packed >> 29 == 0, "Invalid lossless WebP version.")
        return 1 + (packed & 0x3FFF), 1 + ((packed >> 14) & 0x3FFF)
    require(chunk == b"VP8 " and length >= 10 and data[20] & 1 == 0
            and data[23:26] == b"\x9d\x01\x2a", "Invalid lossy WebP header.")
    width, height = struct.unpack_from("<HH", data, 26)
    return width & 0x3FFF, height & 0x3FFF


def read_image(directory, name, label, minimum=1):
    require(has_text(name), f"{label} needs an image file.")
    path = Path(name)
    require(not path.anchor, f"{label} needs a path relative to the record.")
    try:
        path = (directory / path).resolve(strict=True)
        path.relative_to(directory)
        require(path.is_file(), "Image path is not a file.")
        data = path.read_bytes()
        if data.startswith(PNG_SIGNATURE):
            mime, dimensions = "image/png", png_dimensions(data)
        elif data.startswith(b"\xff\xd8"):
            mime, dimensions = "image/jpeg", jpeg_dimensions(data)
        elif data.startswith(b"RIFF"):
            mime, dimensions = "image/webp", webp_dimensions(data)
        else:
            raise ValueError("Expected a PNG, JPEG or WebP header.")
        require(min(dimensions) >= minimum, f"The shorter side must be at least {minimum} px.")
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError(f"{label}: {exc}") from None
    return mime, data, hashlib.sha256(data).hexdigest(), dimensions


def selected_ids(pick):
    ids = pick.get("source_ids")
    require(isinstance(ids, list) and 1 <= len(ids) <= 3 and all(has_text(ident) for ident in ids)
            and len(set(ids)) == len(ids), "Choose one to three distinct original IDs.")
    return ids


def check_brief(record):
    brief = object_field(record, "brief")
    require(has_text(brief.get("enjoy")), "Brief needs enjoy: write who enjoys what and when on this screen.")
    if record.get("stage0") is True:
        require_fields(brief, ("actor_task",), "Brief")
    elif record["mode"] in ORIGINAL_MODES:
        require_fields(brief, BRIEF_FIELDS, "Brief")


def check_show(directory, record):
    mode = record["mode"]
    if mode == "inherit":
        return {}
    if mode == "none":
        retry = object_field(record, "retry")
        if not has_text(retry.get("unavailable")):
            require_fields(retry, ("reason",), "Second search")
            queries = retry.get("queries")
            require(isinstance(queries, list) and queries and all(has_text(query) for query in queries),
                    "Record the second search queries or what was unavailable and why.")
        return {}
    check_brief(record)
    sources = by_id(objects(record.get("sources"), "sources"), "Sources")
    if mode == "named":
        ids = selected_ids(object_field(record, "pick"))
        require(all(ident in sources for ident in ids), "Named originals need matching source entries.")
        shown = [sources[ident] for ident in ids]
    else:
        shown = [row for row in sources.values() if row.get("show") is True]
        require(shown, "Mark at least one original to show.")
        if len(shown) < 8:
            require_fields(record, ("shortlist_reason",), "A board with fewer than eight originals")
    images = {}
    origins, hashes = set(), set()
    for row in shown:
        label = f"Original {row['id']}"
        require_fields(row, ("name", "observed", "where"), label)
        require(row.get("seen") == "image", f"{label} needs image viewing evidence.")
        if mode != "named" or row.get("url"):
            require(is_http_url(row.get("url")), f"{label} needs an HTTP or HTTPS address.")
        if mode != "named":
            require_fields(row, ("found_via",), label)
            origins.add(row["found_via"].strip().casefold())
        require_fields(object_field(row, "fit"), FIT_FIELDS, label)
        image = read_image(directory, row.get("file"), label, minimum=320)
        require(image[2] not in hashes, f"{label} has the same capture as another original.")
        hashes.add(image[2])
        images[row["id"]] = image
    if mode != "named" and len(origins) < 2:
        require_fields(record, ("one_place_reason",), "A board sourced from one place")
    return images


def latest_board(record):
    boards = objects(record.get("boards"), "boards")
    for number, board in enumerate(boards, 1):
        require(type(board.get("round")) is int and board["round"] == number,
                "Board rounds must start at one and stay in order.")
    return boards[-1] if boards else None


def check_board(board, images):
    items = objects(board.get("items"), "Board items")
    recorded = [(item.get("number"), item.get("source_id"), item.get("sha256")) for item in items]
    expected = [(number, ident, image[2]) for number, (ident, image) in enumerate(images.items(), 1)]
    require(all(type(number) is int for number, _, _ in recorded) and recorded == expected,
            "The board order, original IDs or captures have changed since the board was made.")
    return items


def board_png_name(round_number, page_number):
    suffix = f"-{page_number}" if page_number > 1 else ""
    return f"board-{round_number}{suffix}.png"


def board_page_heading(page_number, original_count):
    page_count = (original_count + PER_PAGE - 1) // PER_PAGE
    return f"{page_number} / {page_count}"


def check_board_visuals(directory, record, images):
    mode = record["mode"]
    if mode not in ("pick", "delegated"):
        return None
    board = latest_board(record)
    if board is None:
        require(mode != "pick", "Make a numbered board before the show check.")
        return None
    items = check_board(board, images)
    attachments = objects(board.get("visuals"), "Board images")
    visual_type = board.get("visual_type")
    require(visual_type in ("png", "copies"), "The board needs PNG pages or numbered copies.")
    covered, hashes = [], set()
    for page, row in enumerate(attachments, 1):
        numbers = row.get("numbers")
        require(isinstance(numbers, list) and numbers
                and all(type(n) is int and 1 <= n <= len(items) for n in numbers),
                "Each board image needs valid numbers from this round.")
        name = row.get("file")
        require(has_text(name), "Each board image needs a local file.")
        image = read_image(directory, name, f"Board image {page}")
        require(row.get("sha256") == image[2], f"Board image {page} has changed.")
        require(image[2] not in hashes, "Board attachments must be distinct.")
        hashes.add(image[2])
        if visual_type == "png":
            require(name == board_png_name(board["round"], page) and image[0] == "image/png"
                    and image[3][0] >= BOARD_WIDTH,
                    "Board PNG pages need their original names and enough room for each number.")
            first = (page - 1) * PER_PAGE + 1
            require(numbers == list(range(first, min(page * PER_PAGE, len(items)) + 1)),
                    "Each board PNG page needs the numbers in its original layout.")
        else:
            number = numbers[0]
            file = Path(name)
            require(len(numbers) == 1 and file.parent == Path(f"board-{board['round']}-images")
                    and file.name.startswith(f"{number}-") and image[2] == items[number - 1]["sha256"],
                    "Each numbered copy must have its original number and capture.")
        covered.extend(numbers)
    require(covered == list(range(1, len(items) + 1)),
            "Board images must cover every number exactly once and in order.")
    return board


def check_build(record, images, board):
    mode = record["mode"]
    if mode not in ORIGINAL_MODES:
        check_brief(record)
    pick = object_field(record, "pick")
    if mode == "inherit":
        require_fields(pick, ("decision_link",), "Inherited direction")
        return {}
    require_fields(pick, ("words", "place"), "Selection")
    picked_at = timestamp(pick.get("at"), "Selection")
    require(pick.get("by") == ("agent" if mode == "delegated" else "user"),
            f"Selection has the wrong decision maker for {mode} mode.")
    if mode == "none":
        return {}
    ids = selected_ids(pick)
    require(all(ident in images for ident in ids), "Every chosen original needs a checked capture.")
    if mode == "pick":
        require(board is not None and type(pick.get("round")) is int and board["round"] == pick["round"],
                "The reply must identify the latest board round.")
        require_fields(board, ("message",), "Board")
        require(pick.get("reply_to") == board["message"], "The reply must identify the message that sent this board.")
        require(picked_at > timestamp(board.get("made_at"), "Board"), "The reply must follow the board.")
        items = board["items"]
        numbers = pick.get("numbers")
        require(isinstance(numbers, list) and len(numbers) == len(ids)
                and all(type(n) is int and 1 <= n <= len(items) for n in numbers)
                and len(set(numbers)) == len(numbers), "Pick one to three distinct numbers on this board.")
        require([items[n - 1]["source_id"] for n in numbers] == ids,
                "The numbers must match the listed original IDs in order.")
    if mode == "delegated":
        require_fields(pick, ("reason",), "Delegated selection")
    candidates = by_id(objects(record.get("candidates"), "candidates"), "Candidates")
    sources = by_id(objects(record.get("sources"), "sources"), "Sources")
    for ident, candidate in candidates.items():
        require(slug_valid(ident), "Candidate IDs must be portable names.")
        require_fields(candidate, ("look_source",), f"Candidate {ident}")
        helper = candidate.get("helper_source", "")
        require(helper == "" or (has_text(helper) and helper != candidate["look_source"]
                                  and helper in sources),
                f"Candidate {ident} may name one other recorded source as a helper.")
    require(len(candidates) == len(ids) and {row["look_source"] for row in candidates.values()} == set(ids),
            "Each chosen original must be the main original of exactly one candidate.")
    return candidates


def is_value(value):
    return (has_text(value) or type(value) is int
            or (type(value) is float and math.isfinite(value)))


def final_comparison(candidate):
    comparisons = objects(candidate.get("compares"), "compares")
    require(1 <= len(comparisons) <= 3, f"Candidate {candidate['id']} needs one to three comparisons.")
    current = candidate.get("version")
    require((has_text(current) or type(current) is int) and type(comparisons[-1].get("version")) is type(current)
            and comparisons[-1]["version"] == current,
            f"Candidate {candidate['id']} needs a capture for its current version.")
    return comparisons


def check_done(directory, record, images, candidates):
    rows = objects(record.get("candidates", []), "candidates")
    require(rows, "Record a candidate with enjoy_seen: name the location and state of the moment on the actual render.")
    mode = record["mode"]
    if mode not in ORIGINAL_MODES:
        require(all(row.get("look_source") in (None, "") for row in rows),
                "Record current candidates without look_source for inherit or none.")
        require(mode != "none" or len(rows) == 1, "Record one current candidate for none.")
        by_id(rows, "Candidates")
    for number, candidate in enumerate(rows, 1):
        require(has_text(candidate.get("enjoy_seen")),
                f"Candidate {number} needs enjoy_seen: name the location and state of the moment on the actual render.")
        version = candidate.get("version")
        seen_version = candidate.get("enjoy_seen_version")
        require((has_text(version) or type(version) is int)
                and type(seen_version) is type(version) and seen_version == version,
                f"Candidate {number} needs matching version and enjoy_seen_version for the checked render.")
    carried_fields = ("what",) if record.get("stage0") is True else ("what", "token")
    for ident, candidate in candidates.items():
        carried = objects(candidate.get("carried"), "carried")
        require(carried, f"Candidate {ident} needs a table of carried values.")
        for row in carried:
            require_fields(row, carried_fields, f"Carried value on {ident}")
            require(row.get("kind") in ("measured", "estimated")
                    and is_value(row.get("from")) and is_value(row.get("to")),
                    f"Carried values on {ident} need original and applied values and a measurement kind.")
            if row["from"] != row["to"]:
                require_fields(row, ("why",), f"Changed value on {ident}")
        for number, compare in enumerate(final_comparison(candidate), 1):
            label = f"Comparison {number} for {ident}"
            values = ("source_width", "our_width", "source_state", "our_state")
            for field in values[:2]:
                width = compare.get(field)
                require(width == "unknown" or (type(width) in (int, float) and is_value(width) and width > 0),
                        f"{label} needs {field} in CSS pixels or unknown.")
            require_fields(compare, values[2:], label)
            for field in ("width", "state"):
                original, ours = compare["source_" + field], compare["our_" + field]
                require("unknown" in (original, ours) or original == ours,
                        f"{label} needs matching {field} values when both are known.")
            differences = compare.get("differences")
            require(has_text(differences) or (isinstance(differences, list) and all(map(has_text, differences))),
                    f"{label} needs remaining differences, or an empty list.")
            image = read_image(directory, compare.get("file"), label)
            require(image[2] == compare.get("sha256"), f"{label} capture hash does not match.")
            require(image[1] != images[candidate["look_source"]][1],
                    f"{label} capture is identical to the chosen original.")
            unknown = [field for field in values if compare[field] == "unknown"]
            if unknown:
                print(f"Warning: {label} records unknown {', '.join(unknown)}.")
        answer = candidate.get("answer")
        if (not isinstance(answer, dict) or answer.get("version") != candidate["version"]
                or answer.get("value") not in ("accept", "revise", "reject")):
            print(f"Candidate {ident}: user response pending.")


def document(title, content, style=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>{html.escape(title)}</title>
<style>
body {{ max-width: 90rem; margin: auto; padding: .75rem; font: 1rem/1.5 system-ui, sans-serif; }}
img {{ display: block; width: 100%; height: auto; }}
article {{ margin-block: 2rem; border-block-end: 1px solid; padding-block-end: 1rem; }}
figure {{ margin: 0; min-width: 0; }}
.grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .75rem; }}
p {{ overflow-wrap: anywhere; }}
{style}
</style>
</head>
<body><h1>{html.escape(title)}</h1>
{content}
</body></html>
"""


def image_tag(image, alt):
    mime, data, _, _ = image
    encoded = base64.b64encode(data).decode("ascii")
    return f'<img src="data:{mime};base64,{encoded}" alt="{html.escape(alt)}">'


def atomic_write(path, content, expected=None):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            if expected is not None:
                require(not path.is_symlink() and path.read_text(encoding="utf-8") == expected,
                        "The record changed while the board was being made. Try again.")
            temp.replace(path)
        finally:
            if temp.exists():
                temp.unlink()


def load_browser_driver():
    # Read the bundled driver without writing bytecode to the installed skill.
    return runpy.run_path(str(INTERACTION))


def render_board_pages(browser, directory, round_number, sources, images):
    style = """
body { box-sizing: border-box; width: 640px; padding: 16px; color: #17212a; background: #eef2f6; }
h1 { margin: 0 0 12px; font-size: 24px; line-height: 30px; }
.grid { gap: 12px; }
article { box-sizing: border-box; min-width: 0; margin: 0; padding: 10px; border: 0; background: white; }
article:only-child { grid-column: 1 / -1; }
article h2 { display: flex; align-items: center; gap: 12px; height: 65px; margin: 0; font-size: 20px; }
article strong { font-size: 56px; font-variant-numeric: tabular-nums; }
article h2 span { overflow: hidden; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
.preview { position: relative; max-height: 265px; overflow: hidden; }
.preview img { max-height: 265px; object-fit: contain; object-position: top center; }
.preview.cropped img { max-height: none; }
.preview figcaption { position: absolute; right: 0; bottom: 0; padding: 3px 8px; background: white; }
"""
    ids = list(images)
    pages = []
    for page, start in enumerate(range(0, len(ids), PER_PAGE), 1):
        cards, numbers = [], []
        for index, ident in enumerate(ids[start:start + PER_PAGE], start + 1):
            row = sources[ident]
            name = html.escape(row["name"])
            image = images[ident]
            source_width, source_height = image[3]
            # Shorten captures that would fit at less than about 112 px wide in the 265 px preview.
            tall = source_height > 2.35 * source_width
            preview_class = "preview cropped" if tall else "preview"
            caption = "<figcaption>Top of capture</figcaption>" if tall else ""
            cards.append(f'<article data-number="{index}"><h2><strong>{index}</strong>'
                         f'<span>{name}</span></h2><figure class="{preview_class}">'
                         f"{image_tag(image, row['name'])}{caption}</figure></article>")
            numbers.append(index)
        title = board_page_heading(page, len(ids))
        file = directory / f"render-{page}.html"
        address = file.as_uri()
        file.write_text(document(title, '<div class="grid">' + "\n".join(cards) + "</div>", style), encoding="utf-8")
        viewport_height = 800
        browser.call("Emulation.setDeviceMetricsOverride",
                     {"width": BOARD_WIDTH, "height": viewport_height,
                      "deviceScaleFactor": BOARD_SCALE, "mobile": False})
        browser.take("Page.loadEventFired")
        navigation = browser.call("Page.navigate", {"url": address})
        if navigation.get("errorText"):
            raise BoardRenderError("The browser could not open the local board.")
        deadline = time.monotonic() + 15
        while not browser.take("Page.loadEventFired"):
            if time.monotonic() >= deadline:
                raise BoardRenderError("The local board did not load.")
            browser.pump(0.1)
        layout = browser.evaluate("""
({
    numbers: Array.from(document.querySelectorAll('article[data-number]'))
        .filter(article => article.querySelector('img').naturalWidth > 0)
        .map(article => Number(article.dataset.number)),
    height: Math.ceil(document.body.getBoundingClientRect().height)
})
""")
        require(layout.get("numbers") == numbers, "The local board has missing images or numbers.")
        height = layout.get("height")
        if type(height) is not int or not 0 < height <= viewport_height:
            raise BoardRenderError("The local board did not fit its viewport.")
        clip = {"x": 0, "y": 0, "width": BOARD_WIDTH, "height": height, "scale": 1}
        screenshot = browser.call("Page.captureScreenshot", {"format": "png", "clip": clip}).get("data")
        try:
            require(has_text(screenshot), "The browser returned no board image.")
            data = base64.b64decode(screenshot, validate=True)
            require(data.startswith(PNG_SIGNATURE)
                    and png_dimensions(data) == (BOARD_WIDTH * BOARD_SCALE, height * BOARD_SCALE),
                    "The browser returned an invalid board image size.")
        except ValueError as exc:
            raise BoardRenderError(str(exc)) from None
        pages.append((board_png_name(round_number, page), data, numbers))
    return pages


def board_attachments(directory, round_number, sources, images, chrome, chrome_args):
    driver = load_browser_driver()
    program = driver["find_browser"](chrome)
    if program:
        try:
            if urlsplit(directory.as_uri()).netloc:
                raise BoardRenderError("Browser rendering needs a local record directory.")
            with tempfile.TemporaryDirectory(prefix=".board-render-", dir=directory) as tmp:
                # An empty host list gives the bundled driver no page network destinations.
                browser = driver["Browser"](program, (), chrome_args, 15, temp_base=tmp)
                try:
                    return "png", render_board_pages(browser, Path(tmp), round_number, sources, images)
                finally:
                    browser.close()
        except (OSError, driver["MeasureError"], BoardRenderError) as exc:
            print(f"Chromium could not render the board ({exc}). Using numbered copies.")
            if isinstance(exc, driver["MeasureError"]):
                print("If Chromium needs a startup flag in a container, pass --chrome-arg=--no-sandbox.")
    else:
        print("Chromium is unavailable. Use --chrome or set CHROME_PATH. Using numbered copies.")
    suffixes = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}
    copies = []
    for number, (ident, (mime, data, _, _)) in enumerate(images.items(), 1):
        name = re.sub(r"[^\w-]+", "-", sources[ident]["name"]).strip("-_")[:60] or "original"
        file = f"board-{round_number}-images/{number}-{name}{suffixes[mime]}"
        copies.append((file, data, [number]))
    return "copies", copies


def make_board(directory, raw, record, images, chrome, chrome_args):
    require(record["mode"] in ("pick", "delegated"), "This mode does not use a board.")
    previous = latest_board(record)
    round_number = 1 if previous is None else previous["round"] + 1
    items, cards = [], []
    sources = by_id(record["sources"], "Sources")
    for number, (ident, image) in enumerate(images.items(), 1):
        row = sources[ident]
        name = html.escape(row["name"])
        fit = "".join(f"<li>{html.escape(row['fit'][field])}</li>" for field in FIT_FIELDS)
        reason = row.get("reason")
        gaps = f"<p>{html.escape(reason)}</p>" if has_text(reason) else ""
        observed = html.escape(f"{row['observed']} ({row['where']})")
        cards.append(f"<article><h2>{number}. {name}</h2>{image_tag(image, row['name'])}"
                     f"<p>{observed}</p><ul>{fit}</ul>{gaps}"
                     f"<p>{html.escape(row['url'])}</p></article>")
        items.append({"number": number, "source_id": ident, "sha256": image[2]})
    html_name = f"board-{round_number}.html"
    sections = []
    for page, start in enumerate(range(0, len(cards), PER_PAGE), 1):
        heading = f"<h2>{board_page_heading(page, len(cards))}</h2>" if page > 1 else ""
        sections.append(f"<section>{heading}\n" + "\n".join(cards[start:start + PER_PAGE]) + "\n</section>")
    content = document(board_page_heading(1, len(cards)), "\n".join(sections))
    visual_type, attachments = board_attachments(directory, round_number, sources, images, chrome, chrome_args)
    visuals = [{"file": name, "sha256": hashlib.sha256(data).hexdigest(), "numbers": numbers}
               for name, data, numbers in attachments]
    copies = None
    written = []
    try:
        if visual_type == "copies":
            folder = directory / f"board-{round_number}-images"
            folder.mkdir()
            copies = folder
        for file, data, _ in [(html_name, content.encode("utf-8"), []), *attachments]:
            path = directory / file
            with path.open("xb") as stream:
                written.append(path)
                stream.write(data)
        record["boards"].append({"round": round_number, "made_at": datetime.now(timezone.utc).isoformat(),
                                 "message": "", "items": items, "visual_type": visual_type, "visuals": visuals})
        atomic_write(directory / "references.json", json_text(record), expected=raw)
    except (OSError, ValueError):
        for path in reversed(written):
            path.unlink()
        if copies is not None:
            copies.rmdir()
        raise
    print(f"Record {record['record_id']}, round {round_number}. HTML for detail: {directory / html_name}")
    print("Attach these images in order:")
    for row in visuals:
        labels = ", ".join(map(str, row["numbers"]))
        print(f"  {labels}: {directory / row['file']}")


def make_comparison(directory, record, images, candidates, ident):
    candidate = candidates.get(ident)
    require(candidate is not None, "No such candidate for comparison.")
    comparisons = final_comparison(candidate)
    entry = comparisons[-1]
    ours = read_image(directory, entry.get("file"), f"Candidate {ident}")
    if entry.get("sha256"):
        require(ours[2] == entry["sha256"], "Candidate capture hash does not match.")
    original = images[candidate["look_source"]]
    require(ours[1] != original[1], "Candidate capture is identical to the chosen original.")
    content = ('<div class="grid">'
               f'<figure><figcaption>Original</figcaption>{image_tag(original, "Original")}</figure>'
               f'<figure><figcaption>Candidate</figcaption>{image_tag(ours, "Candidate")}</figure></div>')
    identity = json.dumps([candidate["version"], original[2], ours[2]])
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16]
    path = directory / f"compare-{ident}-{digest}.html"
    atomic_write(path, document(f"Comparison — {ident} {candidate['version']}", content))
    print(f"Record {record['record_id']}: {path}")
    print(f"Candidate capture SHA-256: {ours[2]}")


def main(argv=None):
    print(LIMITS, flush=True)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    sites = commands.add_parser("sites", help="List ranked reference sites")
    sites.add_argument("--kind", required=True, choices=KINDS)
    sites.add_argument("--all", action="store_true", help="Include person-only sites")
    new = commands.add_parser("new", help="Create a new reference record")
    new.add_argument("--project", required=True, type=slug_argument)
    new.add_argument("--screen", required=True, type=slug_argument)
    new.add_argument("--dir", type=Path)
    board = commands.add_parser("board", help="Make a new board round")
    board.add_argument("directory", type=Path)
    board.add_argument("--chrome", help="Chromium executable (else CHROME_PATH, else PATH)")
    board.add_argument("--chrome-arg", action="append", default=[], choices=BOARD_CHROME_ARGS,
                       help="Chromium startup flag, for example --chrome-arg=--no-sandbox (repeat it)")
    compare = commands.add_parser("compare", help="Make a page for the current comparison")
    compare.add_argument("directory", type=Path)
    compare.add_argument("--candidate", required=True, type=slug_argument)
    check = commands.add_parser("check", help="Read the record and check the selected step")
    check.add_argument("directory", type=Path)
    check.add_argument("--step", required=True, choices=("show", "build", "done"))
    args = parser.parse_args(argv)
    try:
        if args.command == "sites":
            show_sites(args.kind, args.all)
        elif args.command == "new":
            create_record(args.project, args.screen, args.dir)
        else:
            directory = args.directory.resolve(strict=True)
            raw, record = read_record(directory)
            images = check_show(directory, record)
            if args.command == "board":
                make_board(directory, raw, record, images, args.chrome, args.chrome_arg)
            else:
                board = check_board_visuals(directory, record, images)
                if args.command == "compare":
                    make_comparison(directory, record, images, check_build(record, images, board), args.candidate)
                else:
                    if args.step != "show":
                        candidates = check_build(record, images, board)
                        if args.step == "done":
                            check_done(directory, record, images, candidates)
                    print(f"Record {record['record_id']}: {args.step} check passed.")
    except (OSError, ValueError, RuntimeError, csv.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
