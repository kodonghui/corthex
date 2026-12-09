#!/usr/bin/env python3
"""Compare what was uploaded with what was meant to be uploaded, byte for byte.

    verify_upload.py EXPECTED DOWNLOADED [--json]

EXPECTED is a MANIFEST.sha256 (``<sha256>  <path>`` lines), a local folder, or a
zip; DOWNLOADED is the copy downloaded again from the drive: a folder or a zip.
Paths are compared relative to their top. When one side carries one extra top
folder that the other lacks (an unpacked archive, or a zip whose entries sit in
its name), that one wrapper is set aside; both sides lose their top folder only
when the two top folders have the same name, so a renamed folder is a difference.
When both are single files that are not manifests (and not both zips), the two
files are compared whole; two zips are compared entry by entry.

A top-level ``MANIFEST.sha256`` found on one side only is the archive's
bookkeeping (a manifest does not list itself) and is skipped; when both sides
have one, the two are compared like every other file, as are nested manifests.
Reports each file as matching, different, missing from the download, or extra,
and names duplicate entries in a zip or manifest. Reads only. Python 3.8+,
standard library only.

Exit codes: 0 everything matches, 1 differences, missing, extra or duplicate
entries, 2 usage error.
"""

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

LINE = re.compile(r"^([0-9a-f]{64})\s+\*?(.+)$")
BOOKKEEPING = "MANIFEST.sha256"


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def is_manifest(path):
    if not path.is_file() or zipfile.is_zipfile(path):
        return False
    try:
        lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    except UnicodeDecodeError:
        return False
    return bool(lines) and all(LINE.match(l) for l in lines)


def table(path, duplicates=None):
    """Return {relative path: sha256} for a manifest, folder or zip; duplicate names go to ``duplicates``."""
    path = Path(path)
    duplicates = duplicates if duplicates is not None else []
    if path.is_dir():
        return {p.relative_to(path).as_posix(): sha256_file(p) for p in sorted(path.rglob("*")) if p.is_file()}
    result = {}
    if is_manifest(path):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = LINE.match(line.strip())
            if match:
                name = match.group(2).strip()
                if name in result:
                    duplicates.append(name)
                result[name] = match.group(1)
        return result
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if info.filename.endswith("/"):
                    continue
                if info.filename in result:
                    duplicates.append(info.filename)
                result[info.filename] = sha256_bytes(archive.read(info))
        return result
    raise ValueError("%s is not a manifest, folder or zip" % path)


def single_top(paths):
    """The one top folder every path sits in, or None."""
    tops = {p.split("/", 1)[0] for p in paths}
    if len(tops) == 1 and paths and all("/" in p for p in paths):
        return tops.pop()
    return None


def strip_top(paths):
    top = single_top(paths)
    if top is None:
        return {p: p for p in paths}
    return {p[len(top) + 1:]: p for p in paths}


def _pairings(expected, downloaded):
    plain_e, plain_d = {p: p for p in expected}, {p: p for p in downloaded}
    pairings = [(plain_e, plain_d)]
    top_e, top_d = single_top(list(expected)), single_top(list(downloaded))
    if top_d is not None:
        pairings.append((plain_e, strip_top(list(downloaded))))
    if top_e is not None:
        pairings.append((strip_top(list(expected)), plain_d))
    if top_e is not None and top_e == top_d:
        pairings.append((strip_top(list(expected)), strip_top(list(downloaded))))
    return pairings


def _bookkeeping(key):
    return key == BOOKKEEPING


def compare(expected_path, downloaded_path):
    expected_path, downloaded_path = Path(expected_path), Path(downloaded_path)
    both_files = expected_path.is_file() and downloaded_path.is_file() and not is_manifest(expected_path)
    both_zips = both_files and zipfile.is_zipfile(expected_path) and zipfile.is_zipfile(downloaded_path)
    if both_files and not both_zips:
        a, b = sha256_file(expected_path), sha256_file(downloaded_path)
        same = a == b
        return {"matching": [expected_path.name] if same else [], "different": [] if same else [expected_path.name],
                "missing": [], "extra": [], "duplicates": [], "mode": "whole file",
                "expected_sha256": a, "downloaded_sha256": b}
    duplicates = []
    expected = table(expected_path, duplicates)
    downloaded = table(downloaded_path, duplicates)
    # Keep the pairing that lines up the most paths; on a tie the earlier (less stripping) one wins.
    expected_map, downloaded_map = max(_pairings(expected, downloaded),
                                       key=lambda pair: len(set(pair[0]) & set(pair[1])))
    result = {"matching": [], "different": [], "missing": [], "extra": [], "duplicates": sorted(set(duplicates)),
              "mode": "per file"}
    both_have = BOOKKEEPING in expected_map and BOOKKEEPING in downloaded_map
    skip = (lambda key: False) if both_have else _bookkeeping
    for key, original in sorted(expected_map.items()):
        if skip(key):
            continue
        if key not in downloaded_map:
            result["missing"].append(key)
        elif downloaded[downloaded_map[key]] == expected[original]:
            result["matching"].append(key)
        else:
            result["different"].append(key)
    result["extra"] = sorted(k for k in downloaded_map if k not in expected_map and not skip(k))
    return result


def failed(result):
    return bool(result["different"] or result["missing"] or result["extra"] or result.get("duplicates"))


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Compare an upload with what was meant to be uploaded.")
    parser.add_argument("expected")
    parser.add_argument("downloaded")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = compare(args.expected, args.downloaded)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print("verify_upload: %s" % error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("%d matching, %d different, %d missing, %d extra, %d duplicate (%s)" % (
            len(result["matching"]), len(result["different"]), len(result["missing"]), len(result["extra"]),
            len(result["duplicates"]), result["mode"]))
        for kind in ("different", "missing", "extra", "duplicates"):
            for name in result[kind]:
                print("  %s: %s" % (kind, name))
    return 1 if failed(result) else 0


if __name__ == "__main__":
    sys.exit(main())
