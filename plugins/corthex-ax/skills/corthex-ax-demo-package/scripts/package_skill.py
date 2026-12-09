#!/usr/bin/env python3
"""Package demo skills as zips for upload, and write a package manifest.

    package_skill.py SKILL_FOLDER [SKILL_FOLDER ...] --out ZIPS [--max-description 200]
    package_skill.py --manifest PACKAGE_FOLDER

Zips: for each skill folder, checks the SKILL.md frontmatter (name equal to the
folder, lowercase and at most 64 characters, a description within the limit) and
that every Python script parses. The frontmatter is read as one-line YAML values:
plain, 'single-quoted' or "double-quoted"; a block or folded value (``|``, ``>``)
or a value continued on the next line is refused, and the limits apply to the
value as YAML reads it. Writes ZIPS/<name>.zip with the folder as the only
top-level entry, leaving out caches, hidden files, tests, test answers and
expected results: any path part named tests, reference-results or evidence, any
part containing ``for_test_only``/``for-test-only``, and files named
``expected-results*`` or ``expected_results*`` in any case. A linked file or
folder stops the packaging. Reads the zip back and compares every entry's SHA-256
with its source; the zip gets its name only after that check passes. Never
overwrites a zip.

Manifest: writes PACKAGE_FOLDER/MANIFEST.sha256 with one line per file
(``<sha256>  <relative path>``), leaving out zips under ``zips/``. Never
overwrites a manifest.

Python 3.8+, standard library only. Exit codes: 0 done, 1 a check failed, 2 usage.
"""

import argparse
import ast
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
EXCLUDED_PARTS = {"__pycache__", "tests", "reference-results", "evidence"}
EXCLUDED_MARKERS = ("for_test_only", "for-test-only")
EXPECTED_RESULTS = re.compile(r"^expected[-_]results", re.I)
PLAIN_FORBIDDEN_START = tuple("[]{}&*!|>%@`\"'#,")


class PackageError(ValueError):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def yaml_scalar(raw, key):
    """Interpret one-line YAML scalar text; refuse forms this check does not read."""
    value = raw.strip()
    if not value:
        return ""
    if value[0] in "|>":
        raise PackageError("%s: block or folded values are not supported; write it on one line" % key)
    if value[0] == '"':
        if len(value) < 2 or not value.endswith('"'):
            raise PackageError("%s: the double-quoted value is not closed on its line" % key)
        try:
            return json.loads(value)
        except ValueError:
            raise PackageError("%s: the double-quoted value has an escape this check does not read" % key) from None
    if value[0] == "'":
        if len(value) < 2 or not value.endswith("'") or "'" in value[1:-1].replace("''", ""):
            raise PackageError("%s: the single-quoted value is not closed on its line" % key)
        return value[1:-1].replace("''", "'")
    if value.startswith(PLAIN_FORBIDDEN_START) or value.startswith(("- ", "? ", ": ")) or ": " in value \
            or value.endswith(":") or " #" in value:
        raise PackageError("%s: quote this value; YAML does not read it as written" % key)
    # YAML reads these plain values as booleans, null or numbers, not as text.
    if re.match(r"(?i)^(?:true|false|yes|no|on|off|null|~|[-+]?(?:\d[\d_]*(?:\.\d*)?|\.\d+)(?:e[-+]?\d+)?|[-+]?\.inf|\.nan|[-+]?0x[0-9a-f_]+|[-+]?0o[0-7_]+|[-+]?0b[01_]+|[-+]?\d[\d_]*(?::[0-5]?\d)+(?:\.[\d_]*)?)$", value):
        raise PackageError("%s: YAML reads %r as a boolean, null or number; quote it to make it text" % (key, value))
    return value


def frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise PackageError("SKILL.md has no frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise PackageError("SKILL.md frontmatter is not closed") from None
    fields = {}
    parent = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indented = line.startswith((" ", "\t"))
        match = re.match(r"^\s*([A-Za-z_-]+):(?:\s+(.*))?$", line)
        if not match:
            raise PackageError("SKILL.md frontmatter line is not 'key: value': %r" % line.strip()[:60])
        key, raw = match.group(1), match.group(2) or ""
        if indented:
            if parent is None:
                raise PackageError("%s: a value continued on the next line is not supported" % key)
            continue  # one level of nested keys, such as metadata
        if key in fields:
            raise PackageError("duplicate frontmatter key: %s" % key)
        if raw.strip():
            fields[key] = yaml_scalar(raw, key)
            parent = None
        else:
            fields[key] = ""
            parent = key
    return fields


def skipped(relative):
    parts = relative.parts
    if any(p.lower() in EXCLUDED_PARTS for p in parts[1:]):
        return True
    if any(p.startswith(".") for p in parts):
        return True
    if relative.suffix == ".pyc":
        return True
    if any(marker in p.lower() for p in parts[1:] for marker in EXCLUDED_MARKERS):
        return True
    return bool(EXPECTED_RESULTS.match(relative.name))


def check_skill(folder, max_description):
    folder = Path(folder)
    if folder.is_symlink():
        raise PackageError("%s is a link; give the skill folder itself" % folder)
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        raise PackageError("%s has no SKILL.md" % folder)
    fields = frontmatter(skill_md.read_text(encoding="utf-8"))
    name = fields.get("name", "")
    if name != folder.name:
        raise PackageError("name %r differs from the folder %r" % (name, folder.name))
    if not NAME.match(name) or len(name) > 64:
        raise PackageError("name %r: lowercase letters, digits and single hyphens, at most 64" % name)
    description = fields.get("description", "")
    if not description:
        raise PackageError("%s: empty description" % name)
    if max_description and len(description) > max_description:
        raise PackageError("%s: description has %d characters, limit %d" % (name, len(description), max_description))
    for script in folder.rglob("*.py"):
        try:
            ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
        except SyntaxError as error:
            raise PackageError("%s does not parse: %s" % (script, error)) from None
    return name


def package(folder, out, max_description=200):
    if Path(folder).is_symlink():
        raise PackageError("%s is a link; give the skill folder itself" % folder)
    folder = Path(folder).resolve()
    name = check_skill(folder, max_description)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / (name + ".zip")
    if os.path.lexists(str(target)):
        raise PackageError("%s exists; build into a new folder" % target)
    entries = []
    for path in sorted(folder.rglob("*")):
        relative = Path(name) / path.relative_to(folder)
        if skipped(relative):
            continue
        if path.is_symlink():
            raise PackageError("%s is a link; copy the file into the skill instead" % path)
        entries.append((path, relative.as_posix()))
    # Written and checked under a temporary name, so a failed build leaves no zip that looks finished.
    temp = out / (".%s.zip.partial-%d" % (name, os.getpid()))
    try:
        with open(temp, "xb") as handle, \
                zipfile.ZipFile(handle, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path, arcname in entries:
                if path.is_file():
                    archive.write(path, arcname)
                elif path.is_dir() and not any(path.iterdir()):
                    archive.writestr(arcname + "/", b"")
        with zipfile.ZipFile(temp) as archive:
            if archive.testzip() is not None:
                raise PackageError("%s failed its CRC check" % target)
            names = archive.namelist()
            if {n.split("/")[0] for n in names} != {name} or name + "/SKILL.md" not in names:
                raise PackageError("%s: the only top-level entry must be %s/ with SKILL.md in it" % (target, name))
            for path, arcname in entries:
                if path.is_file() and sha256(archive.read(arcname)) != sha256(path.read_bytes()):
                    raise PackageError("%s: %s differs from its source" % (target, arcname))
        _publish(temp, target, PackageError)
    except BaseException:
        _remove(temp)
        raise
    files = sum(1 for p, _ in entries if p.is_file())
    return {"skill": name, "zip": str(target), "files": files, "bytes": target.stat().st_size, "sha256": sha256(target.read_bytes())}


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


def manifest(folder):
    folder = Path(folder)
    target = folder / "MANIFEST.sha256"
    if target.exists():
        raise PackageError("%s exists; it is not overwritten" % target)
    lines = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        relative = path.relative_to(folder)
        if relative.parts[0] == "zips" or any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            continue
        lines.append("%s  %s\n" % (sha256(path.read_bytes()), relative.as_posix()))
    target.write_text("".join(lines), encoding="utf-8")
    return target, len(lines)


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Package demo skills and write a manifest.")
    parser.add_argument("skills", nargs="*")
    parser.add_argument("--out")
    parser.add_argument("--max-description", type=int, default=200)
    parser.add_argument("--manifest", metavar="PACKAGE_FOLDER")
    args = parser.parse_args(argv)
    try:
        if args.manifest:
            target, count = manifest(args.manifest)
            print("wrote %s (%d files)" % (target, count))
            return 0
        if not args.skills or not args.out:
            print("package_skill: give skill folders and --out, or --manifest FOLDER", file=sys.stderr)
            return 2
        for folder in args.skills:
            result = package(folder, args.out, args.max_description)
            print("PASS %(skill)s.zip: %(files)d files, %(bytes)d bytes, sha256 %(sha256)s" % result)
    except PackageError as error:
        print("package_skill: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
