#!/usr/bin/env python3
"""Build the deliverables archive of an AX engagement.

    build_delivery_zip.py DELIVERABLES.json --out FOLDER [--name NAME] [--max-mb 25]

DELIVERABLES.json:

    {"name": "261214_client_AX_stage1",
     "exclude": ["*.bak*", "raw/*", "*/raw/*"],
     "items": [{"promised": "Interactive HTML deck", "folder": "01_발표 덱", "paths": ["deck/index.html", "deck/video"]},
               ...]}

Paths are relative to the JSON file, and every listed path is required: a missing
one, or a folder left empty after the exclusions, is reported as
``<promised>: <path>`` and nothing is written. Inside an item
the files keep their layout relative to the common folder of its paths, so
``deck/index.html`` and ``deck/video`` become ``<folder>/index.html`` and
``<folder>/video/...``, and the deck still finds its videos after unpacking. A
single folder puts its contents directly under the item folder; a single file goes
directly in. Folders are taken whole, minus the exclude patterns (matched against
the path inside the item, also with a leading ``./`` so ``*/raw/*`` covers a
``raw/`` folder at the top, and against the file name), hidden files and caches.
Linked files and folders are refused. The archive name and item folders must be
portable relative names (no drive, no ``..``, no reserved Windows names).

The zip holds NAME/<folder>/<file> and NAME/MANIFEST.sha256; the same manifest is
written next to the zip for verify_upload.py. The zip is read back and every
entry compared with its source, under a temporary name that becomes the
archive's name only after the check passes. Never overwrites. Python 3.8+, standard library.

Exit codes: 0 built, 1 promised items missing or a check failed, 2 usage error.
"""

import argparse
import fnmatch
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

RESERVED = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?$", re.I)
BAD_CHARS = re.compile(r'[<>:"|?*\x00-\x1f\\/]')


class DeliveryError(ValueError):
    pass


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def portable_part(part, what):
    """Refuse a path component that is not a portable relative name on Windows, macOS and Linux."""
    if not part or part in (".", "..") or BAD_CHARS.search(part) or RESERVED.match(part) or part != part.rstrip(" ."):
        raise DeliveryError("%s %r is not a portable name (no drive, slash, .., reserved name or trailing dot)" % (what, part))
    return part


def portable_folder(folder, what):
    text = str(folder).strip()
    if not text or text.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", text):
        raise DeliveryError("%s %r must be a relative folder" % (what, folder))
    parts = [p for p in text.split("/") if p != ""]
    return "/".join(portable_part(p, what) for p in parts)


def _excluded(relative, patterns):
    text = relative.as_posix()
    if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
        return True
    for pattern in patterns:
        if fnmatch.fnmatch(text, pattern) or fnmatch.fnmatch("./" + text, pattern) or fnmatch.fnmatch(relative.name, pattern):
            return True
    return False


def _no_links(base, raw):
    """Refuse a symbolic link in any component of the listed path ``raw`` below ``base``."""
    current = base
    for part in Path(raw).parts:
        current = current / part
        if part not in (".", "..") and current.is_symlink():
            raise DeliveryError("%s is a link; copy the file in instead" % current)


def collect(spec, base):
    items = spec.get("items")
    if not isinstance(items, list) or not items:
        raise DeliveryError("items must be a non-empty list")
    patterns = spec.get("exclude", [])
    base = Path(base).absolute()
    entries, missing, seen = [], [], set()
    for index, item in enumerate(items, 1):
        folder = portable_folder(item.get("folder", ""), "item %d folder" % index)
        promised = item.get("promised") or folder
        raw_paths = item.get("paths") or []
        if not raw_paths:
            raise DeliveryError("item %d (%s) lists no paths" % (index, promised))
        sources = []
        for raw in raw_paths:
            source = Path(os.path.normpath(str(base / raw)))
            if not source.exists() and not source.is_symlink():
                missing.append("%s: %s" % (promised, raw))
                continue
            _no_links(base, raw)
            sources.append(source)
        if len(sources) != len(raw_paths):
            continue
        if len(sources) == 1:
            root = sources[0] if sources[0].is_dir() else sources[0].parent
        else:
            try:
                root = Path(os.path.commonpath([str(s) for s in sources]))
            except ValueError:
                raise DeliveryError("item %d (%s): its paths share no folder" % (index, promised)) from None
            if root.is_file():
                root = root.parent
        for raw, source in zip(raw_paths, sources):
            kept = 0
            if source.is_file():
                files = [source]
            else:
                files = []
                for path in sorted(source.rglob("*")):
                    if path.is_symlink():
                        raise DeliveryError("%s is a link; copy the file in instead" % path)
                    if path.is_file():
                        files.append(path)
            for path in files:
                relative = path.relative_to(root)
                if _excluded(relative, patterns):
                    continue
                for part in relative.parts:
                    portable_part(part, "file name")
                arcname = PurePosixPath(folder, *relative.parts).as_posix()
                key = arcname.lower()
                if key in seen:
                    raise DeliveryError("two files would be %s" % arcname)
                seen.add(key)
                entries.append((path, arcname))
                kept += 1
            if not kept:
                missing.append("%s: %s (empty, or every file excluded)" % (promised, raw))
    return entries, missing


def build(spec_path, out, name=None, max_mb=None):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    name = portable_part(str(name or spec.get("name") or "").strip(), "archive name")
    entries, missing = collect(spec, spec_path.parent)
    if missing:
        return None, missing
    if not entries:
        raise DeliveryError("every file was excluded; nothing to deliver")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / (name + ".zip")
    if target.resolve().parent != out.resolve():
        raise DeliveryError("the archive must go straight into %s" % out)
    manifest_path = out / "MANIFEST.sha256"
    if manifest_path.exists():
        raise DeliveryError("%s exists; choose a new folder" % manifest_path)
    if os.path.lexists(str(target)):
        raise DeliveryError("%s exists; choose a new folder" % target)
    lines = ["%s  %s\n" % (sha256_file(path), arcname) for path, arcname in entries]
    manifest = "".join(lines)
    # Written and checked under a temporary name, so a failed build leaves no zip that looks finished.
    temp = out / (".%s.zip.partial-%d" % (name, os.getpid()))
    try:
        with open(temp, "xb") as handle, zipfile.ZipFile(handle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, arcname in entries:
                archive.write(path, "%s/%s" % (name, arcname))
            archive.writestr("%s/MANIFEST.sha256" % name, manifest)
        with zipfile.ZipFile(temp) as archive:
            if archive.testzip() is not None:
                raise DeliveryError("%s failed its CRC check" % target)
            for line in lines:
                digest, arcname = line.rstrip("\n").split("  ", 1)
                if hashlib.sha256(archive.read("%s/%s" % (name, arcname))).hexdigest() != digest:
                    raise DeliveryError("%s differs from its source in the zip" % arcname)
        _publish(temp, target, DeliveryError)
    except BaseException:
        _remove(temp)
        raise
    try:
        with open(manifest_path, "x", encoding="utf-8", newline="\n") as handle:
            handle.write(manifest)
    except BaseException:
        # Without its manifest the zip is not a finished delivery; take back the zip this run made.
        _remove(target)
        _remove(manifest_path)
        raise
    size_mb = target.stat().st_size / 1e6
    return {"zip": str(target), "files": len(entries), "mb": round(size_mb, 2),
            "sha256": sha256_file(target), "too_large": bool(max_mb and size_mb > max_mb)}, []


def _publish(temp, target, error):
    """Give a checked file its final name; never replace a file that appeared meanwhile."""
    try:
        os.link(str(temp), str(target))
    except FileExistsError:
        raise error("%s exists; choose a new folder" % target) from None
    except (OSError, AttributeError, NotImplementedError):
        # No hard links here (some file systems): a plain rename after checking.
        if os.path.lexists(str(target)):
            raise error("%s exists; choose a new folder" % target) from None
        os.replace(str(temp), str(target))
        return
    os.unlink(str(temp))


def _remove(path):
    try:
        os.unlink(str(path))
    except OSError:
        pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Build the deliverables archive.")
    parser.add_argument("deliverables")
    parser.add_argument("--out", required=True)
    parser.add_argument("--name")
    parser.add_argument("--max-mb", type=float, help="warn when the zip is larger than the upload path can carry")
    args = parser.parse_args(argv)
    try:
        result, missing = build(args.deliverables, args.out, args.name, args.max_mb)
    except (DeliveryError, OSError, json.JSONDecodeError) as error:
        print("build_delivery_zip: %s" % error, file=sys.stderr)
        return 2
    if missing:
        print("not built; promised but no file found:")
        for item in missing:
            print("  - %s" % item)
        return 1
    print("built %(zip)s: %(files)d files, %(mb).2f MB, sha256 %(sha256)s" % result)
    if result["too_large"]:
        print("larger than %g MB: upload it in parts or by another path" % args.max_mb)
    return 0


if __name__ == "__main__":
    sys.exit(main())
