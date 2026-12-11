"""Offline, reversible migration of one checkout's stage layout.

This file is also shipped with the hub skill so either separately installed
skill can perform the *same* transaction. Tests keep the two copies equal.
"""
import base64
import copy
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import subprocess
import tempfile
from contextlib import contextmanager
from urllib.parse import unquote, urlsplit


OLD = {
    "01-domain": ("domain", "docs/01-domain/"),
    "02-prd": ("requirements", "docs/02-prd/requirements.md"),
    "03-user-flow": ("user-flow", "docs/03-user-flow/"),
    "04-functional-spec": ("functional-spec", "docs/04-functional-spec/spec.md"),
    "05-erd": ("erd", "db/schema.sql"),
    "06-api": ("api", "api/openapi.yaml"),
    "07-sitemap": ("wireframe", "docs/07-sitemap/sitemap.yaml"),
    "08-screen-states": ("wireframe", "docs/08-screens/"),
    "09-mockup": ("mockup", "design/base.tokens.json"),
    "10-wbs": ("wbs", "docs/10-wbs/wbs.md"),
    "11-development": ("development", None),
    "12-qa": ("qa", "docs/12-qa/"),
    "13-presentation": ("presentation", "docs/13-presentation/script.md"),
}
NEW = {value[0] for value in OLD.values()} | {"brief", "service-flow", "integration"}
NEW_PATHS = {
    "docs/brief/brief.md", "docs/domain/", "docs/requirements/requirements.md",
    "docs/requirements/policies.md", "docs/user-flow/", "docs/service-flow/",
    "docs/screens/sitemap.yaml", "docs/screens/", "docs/spec/spec.md",
    "docs/integration/integration.md", "docs/wbs/wbs.md", "docs/qa/", "docs/presentation/script.md",
    "db/schema.sql", "api/openapi.yaml", "design/base.tokens.json",
}
SETTINGS = ".corthex/project.json"
SCREEN = ("07-sitemap", "08-screen-states")
STATES = ("not_started", "in_progress", "done", "skipped")
BACKUP = re.compile(r"\.corthex/project\.json\.\d{8}T\d{12}Z\.bak")
PIN = re.compile(r"[0-9a-f]{40}")
NAME = re.compile(r"[a-z0-9][a-z0-9-]*")
LANGUAGE = re.compile(r"[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,8})*")


def configure(parser):
    parser.add_argument("project", help="registered project name or this checkout's name")
    parser.add_argument("--path", help="explicit project checkout (e.g. a review copy)")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true", help="write the reviewed plan, without committing")
    modes.add_argument("--rollback", metavar="BACKUP", help="restore a migration backup")
    parser.add_argument("--hub-pin", help="full commit SHA of the compatible published hub")
    parser.add_argument("--hub-checkout", help="local harness checkout holding that commit for offline verification")
    parser.add_argument("--move", nargs=2, action="append", default=[], metavar=("OLD", "NEW"),
                        help="optional tracked source relocation; default keeps old paths")
    parser.add_argument("--json", action="store_true", help="compact JSON output instead of the indented preview")


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def read_json(raw):
    try:
        data = json.loads(raw, object_pairs_hook=unique)
    except (ValueError, UnicodeError):
        raise ValueError("invalid JSON; repair the file before migration") from None
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    return data


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(root, *args, data=None):
    name = "git.exe" if os.name == "nt" else "git"
    program = next((str(Path(folder.strip('"')) / name)
                    for folder in os.environ.get("PATH", "").split(os.pathsep)
                    if os.path.isabs(folder.strip('"')) and
                    os.access(str(Path(folder.strip('"')) / name), os.X_OK) and
                    (Path(folder.strip('"')) / name).is_file()), None)
    if not program:
        raise ValueError("Git is required")
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_OPTIONAL_LOCKS="0",
               GIT_LITERAL_PATHSPECS="1", GIT_TERMINAL_PROMPT="0")
    if args[0] == "check-ignore":
        # check-ignore does not accept literal pathspec magic; its caller
        # supplies only the fixed-format repository backup name.
        env.pop("GIT_LITERAL_PATHSPECS")
    result = subprocess.run([program, "--no-replace-objects", "-c", "core.fsmonitor=false",
                             "-c", "core.hooksPath=" + os.devnull, "-C", str(root)] + list(args),
                            cwd=str(Path(program).parent), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                            **({"input": data} if data is not None else {"stdin": subprocess.DEVNULL}))
    if result.returncode:
        raise ValueError("Git %s failed; no raw repository output printed" % args[0])
    return result.stdout


def path_name(value):
    if not isinstance(value, str) or any(c in value for c in ("\\", ":", "\x00", "\n", "\r")):
        raise ValueError("expected a plain repository-relative path")
    value = value.rstrip("/")
    if not value or any(p in ("", ".", "..", ".git") for p in value.split("/")):
        raise ValueError("expected a plain repository-relative path")
    return value


def safe_path(root, rel):
    rel = path_name(rel)
    target = root
    for component in rel.split("/"):
        target = target / component
        if target.is_symlink() or (target.exists() and
                                   getattr(target.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("migration does not follow symbolic links or redirected folders")
    return target


def project_root(args, home):
    if not NAME.fullmatch(args.project):
        raise ValueError("invalid project name")
    if args.path:
        root = Path(args.path).expanduser().resolve()
    else:
        registry = home / ".corthex/projects.json"
        entries = read_json(registry.read_bytes()).get("projects", []) if registry.is_file() else []
        if not isinstance(entries, list):
            raise ValueError("invalid project registry")
        matches = [entry for entry in entries if isinstance(entry, dict) and entry.get("name") == args.project]
        if len(matches) > 1:
            raise ValueError("duplicate project registration")
        if matches and not isinstance(matches[0].get("path"), str):
            raise ValueError("project registration has no checkout path")
        root = Path(matches[0]["path"]).expanduser().resolve() if matches else Path.cwd()
    root = Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").strip())).resolve()
    if read_json(safe_path(root, SETTINGS).read_bytes()).get("name") != args.project:
        raise ValueError("checkout does not name the requested project")
    return root


def tracked(root):
    result = set()
    for entry in git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        # Do not operate on unmerged records or submodule contents.
        if meta.split()[-1] != b"0":
            raise ValueError("unmerged index; finish the merge first")
        if meta.startswith(b"160000 "):
            raise ValueError("submodules require a manual migration review")
        rel = os.fsdecode(name)
        if BACKUP.fullmatch(rel):
            raise ValueError("migration backup is tracked; remove the backup from the index before proceeding")
        result.add(rel)
    return result


def status(root):
    # Git status could execute a configured clean filter. Also refuse hidden
    # index entries rather than trusting a misleading clean status.
    for row in git(root, "ls-files", "-v", "-z").split(b"\0"):
        if row and row[:1] != b"H":
            raise ValueError("hidden or nonstandard index entry; review before migration")
    drivers = set()
    for entry in git(root, "config", "-z", "--list").split(b"\0"):
        key, _, value = entry.partition(b"\n")
        if key.startswith(b"filter.") and key.endswith((b".clean", b".process")) and value.strip():
            drivers.add(key[len(b"filter."):key.rindex(b".")])
    if drivers:
        attrs = git(root, "check-attr", "-z", "--stdin", "filter", data=git(root, "ls-files", "-z")).split(b"\0")
        if any(value in drivers for value in attrs[2::3]):
            raise ValueError("tracked files use an executable Git filter; review manually")
    tracked(root)
    out = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all").split(b"\0")
    paths = set()
    it = iter(out)
    for row in it:
        if not row:
            continue
        code, rel = row[:2], os.fsdecode(row[3:])
        if code == b"??" and BACKUP.fullmatch(rel):
            try:
                if load_backup(root, rel)["format"] == 1:
                    continue
            except (ValueError, OSError):
                pass
        paths.add(rel)
        if b"R" in code or b"C" in code:
            paths.add(os.fsdecode(next(it)))
    return paths


def layout(stages):
    if not isinstance(stages, dict) or not all(isinstance(value, dict) for value in stages.values()):
        raise ValueError("stages must be an object of stage entries")
    if set(stages) - set(OLD) - NEW:
        raise ValueError("unknown stage key; review before migrating")
    if set(stages) & set(OLD) and set(stages) & NEW:
        raise ValueError("mixed stage keys; resolve the partial migration first")
    return "old" if set(stages) & set(OLD) else "new" if set(stages) & NEW else None


def present(files, source):
    return source and any(rel == source.rstrip("/") or rel.startswith(source.rstrip("/") + "/") for rel in files)


def migrate_settings(data, files, questions, warnings, details):
    old = data.get("stages", {})
    result = {}
    entries = {}
    for key, (new, default) in OLD.items():
        if key in old:
            entries[key] = copy.deepcopy(old[key])
        elif present(files, default):
            entries[key] = {"source": default}
            if key == "12-qa":
                # The hub's legacy default QA scope is test-plan.md and bugs/,
                # unlike an explicitly configured QA directory.
                entries[key]["legacy_default"] = True
        else:
            continue
        entry = entries[key]
        if key not in SCREEN:
            entry["legacy"] = key
            result[new] = entry
    requirements = result.get("requirements", {})
    brief = requirements.pop("brief", None)
    if brief is None and present(files, "docs/02-prd/brief.md"):
        brief = "docs/02-prd/brief.md"
    if brief is not None:
        if not isinstance(brief, str) or not brief.strip():
            raise ValueError("the old brief path is invalid; preserve and clarify it")
        result["brief"] = {"source": brief}
        questions.append("brief: review the existing brief separately; no approval was transferred.")
    if "policies" not in requirements and present(files, "docs/02-prd/policies.md"):
        requirements["policies"] = "docs/02-prd/policies.md"
        requirements.setdefault("legacy", "02-prd")
        result["requirements"] = requirements
    if any(key in entries for key in SCREEN):
        left, right = (entries.get(key, {}) for key in SCREEN)
        merged = copy.deepcopy(left)
        if "source" in right:
            merged["screens"] = right["source"]
        conflict = (all(key in entries for key in SCREEN) and
                    left.get("truth", "source") != right.get("truth", "source"))
        if conflict:
            questions.append("wireframe: choose the conflicting truth setting; reconcile it before apply.")
        # The screen specification's human view is the normal merged view.
        # Preserve both original values, report the selected key rather than
        # printing potentially private links or notes.
        selected = {}
        for field in ("human", "link", "note"):
            chosen = next((key for key, entry in zip(reversed(SCREEN), (right, left))
                           if entry.get(field) not in (None, "")), None)
            if chosen is not None:
                merged[field] = copy.deepcopy(entries[chosen][field])
                selected[field] = chosen
                details.append({"file": SETTINGS, "stage": "wireframe", "field": field,
                                "chosen_from": chosen})
        if "skip" in left or "skip" in right:
            merged["skip"] = left.get("skip") is True and right.get("skip") is True
            details.append({"file": SETTINGS, "stage": "wireframe", "field": "skip",
                            "value": merged["skip"],
                            "chosen_from": [key for key, entry in zip(SCREEN, (left, right))
                                            if "skip" in entry and (entry.get("skip") is True) == merged["skip"]],
                            "default_from": [key for key, entry in zip(SCREEN, (left, right))
                                             if "skip" not in entry and not merged["skip"]]})
        if selected.get("human") and selected.get("link") and selected["human"] != selected["link"]:
            warnings.append("wireframe: human and link use different legacy settings; review the selected view and link.")
        if merged.get("skip") is not True and any(
                entry.get("skip") is True and ("source" in entry or key in selected.values())
                for key, entry in entries.items() if key in SCREEN):
            warnings.append("wireframe: selected settings include a skipped legacy scope; review the active view and retained sources.")
        # Keep both original scopes and settings verbatim, even when one side had no entry.
        merged["legacy"] = {key: copy.deepcopy(old[key]) for key in SCREEN if key in old}
        if "truth" not in left and "truth" in right:
            merged["truth"] = right["truth"]
        result["wireframe"] = merged
        if conflict:
            return result, True
    return result, False


def validate_record(data, name, part):
    if (type(data.get("format")) is not int or data["format"] != 1 or data.get("project") != name or
            data.get("part", "") != part):
        raise ValueError("record identity or format is invalid")
    stages = data.get("stages")
    hint = layout(stages)
    for entry in stages.values():
        if (entry.get("state") not in STATES or not isinstance(entry.get("next"), str) or
                not isinstance(entry.get("updated"), str) or not isinstance(entry.get("checkpoints"), list)):
            raise ValueError("invalid stage record; repair it before migration")
        try:
            if datetime.datetime.fromisoformat(entry["updated"].replace("Z", "+00:00")).tzinfo is None:
                raise ValueError()
        except ValueError:
            raise ValueError("invalid record timestamp") from None
        for cp in entry["checkpoints"]:
            if not isinstance(cp, dict) or not all(isinstance(cp.get(k), str) and cp[k].strip()
                                                     for k in ("approved", "by", "date")):
                raise ValueError("invalid checkpoint; preserve and repair it before migration")
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cp["date"]):
                    raise ValueError()
                datetime.date.fromisoformat(cp["date"])
            except ValueError:
                raise ValueError("invalid checkpoint date") from None
        if "checks" in entry and not isinstance(entry["checks"], list):
            raise ValueError("invalid review findings")
        if entry["state"] == "done" and not entry["checkpoints"]:
            raise ValueError("a done stage lacks its approval evidence; preserve and clarify it before migration")
    return hint


def migrated_entry(key, entry):
    entry = copy.deepcopy(entry)
    entry["legacy"] = key
    for checkpoint in entry["checkpoints"]:
        if "legacy" in checkpoint and checkpoint["legacy"] != key:
            raise ValueError("checkpoint already has conflicting legacy provenance")
        checkpoint["legacy"] = key
    return entry


def feature_prefix(text):
    match = re.match(r"([a-z0-9][a-z0-9-]*):", text)
    return match.group(1) if match else None


def migrate_records(data, questions, label, feature):
    old = data["stages"]
    result = {OLD[key][0]: migrated_entry(key, entry) for key, entry in old.items() if key not in SCREEN}
    sides = {key: migrated_entry(key, old[key]) for key in SCREEN if key in old}
    if sides:
        left, right = (sides.get(key) for key in SCREEN)
        state = [entry["state"] if entry else "not_started" for entry in (left, right)]
        both_passed = all(entry and entry["state"] == "done" and entry["checkpoints"] for entry in (left, right))
        if both_passed and feature:
            # A pass for one feature cannot approve a different feature's scope.
            prefixes = [feature_prefix(entry["checkpoints"][-1]["approved"]) for entry in (left, right)]
            next_features = [feature_prefix(entry["next"]) for entry in (left, right)]
            both_passed = bool(prefixes[0] and prefixes[0] == prefixes[1] and
                               all(not value or value == prefixes[0] for value in next_features))
        if both_passed:
            merged_state = "done"
        elif state == ["skipped", "skipped"]:
            merged_state = "skipped"
        elif "not_started" in state:
            # Keep the less advanced required scope, including skipped +
            # not_started. Its original counterpart remains under legacy.
            merged_state = "not_started"
        else:
            merged_state = "in_progress"
        if not both_passed and (state[0] != state[1] or "done" in state or "skipped" in state):
            questions.append(label + ": wireframe has unequal, incomplete or feature-ambiguous passes; confirm the remaining scope.")
        primary = min(sides.values(), key=lambda e: STATES.index(e["state"]))
        merged = copy.deepcopy(primary)
        merged.update(state=merged_state, legacy={key: copy.deepcopy(old[key]) for key in sides})
        if not both_passed:
            # Historical legacy passes can be shown but cannot be combined
            # into a new approval by a later status-only write.
            merged["legacy_scope_unconfirmed"] = True
        merged["checkpoints"] = sorted([cp for entry in sides.values() for cp in entry["checkpoints"]],
                                       key=lambda cp: cp["date"])
        merged["updated"] = max((entry["updated"] for entry in sides.values()),
                                key=lambda text: datetime.datetime.fromisoformat(text.replace("Z", "+00:00")))
        if any("checks" in entry for entry in sides.values()):
            merged["checks"] = [check for entry in sides.values() for check in entry.get("checks", [])]
        result["wireframe"] = merged
    return dict(data, stages=result)


def records_in(root, files, data):
    parts = data.get("parts", [])
    if not isinstance(parts, list) or any(not isinstance(p, str) or not NAME.fullmatch(p) for p in parts) or len(set(parts)) != len(parts):
        raise ValueError("invalid project parts")
    expected = {".corthex/stages/" + part + ".json": part for part in parts} if parts else {".corthex/stages.json": ""}
    candidates = {rel for rel in files if rel == ".corthex/stages.json" or
                  re.fullmatch(r"\.corthex/stages/[^/]+\.json", rel)}
    if candidates - set(expected):
        raise ValueError("global or part record does not match declared parts; reconcile it first")
    return {rel: read_json(safe_path(root, rel).read_bytes()) for rel in sorted(candidates)}


def describe_path(rel):
    # File names are required for the review; never print text, URLs or secrets.
    return rel


def move_map(root, files, pairs, questions):
    result = {}
    for old, new in pairs:
        old, new = path_name(old), path_name(new)
        if old == new:
            continue
        if any(p.startswith(".corthex/") or p.startswith(".github/") for p in (old, new)):
            raise ValueError("optional moves are for source files, not settings, records or workflows")
        matched = sorted(rel for rel in files if rel == old or rel.startswith(old + "/"))
        if not matched:
            if present(files, new):
                continue  # already relocated on a clean, migrated checkout
            questions.append("Move source missing: " + describe_path(old))
            continue
        for rel in matched:
            target = new + rel[len(old):]
            target_path = safe_path(root, target)
            if (rel in result or target in result.values() or target in files or target_path.exists() or
                    any(parent.is_file() for parent in target_path.parents if parent != root) or
                    any(t.startswith(target + "/") or target.startswith(t + "/") for t in result.values())):
                questions.append("File destination collision: " + describe_path(target))
                continue
            safe_path(root, rel)
            result[rel] = target
    for rel in sorted(files):
        path = PurePosixPath(rel)
        stem, dot, tag = path.stem.rpartition(".")
        original = path.with_name(stem + path.suffix).as_posix() if dot and stem and LANGUAGE.fullmatch(tag) else None
        if original not in files or (rel not in result and original not in result):
            continue
        target = PurePosixPath(result.get(original, original))
        expected = target.with_name(target.stem + "." + tag + target.suffix).as_posix()
        if result.get(rel, rel) != expected:
            questions.append("Translation and original must move together: " + describe_path(rel))
    return result


def relocate(value, pairs):
    if not isinstance(value, str) or ":" in value:
        return value
    for old, new in pairs:
        old, new = old.rstrip("/"), new.rstrip("/")
        if value.rstrip("/") == old or value.startswith(old + "/"):
            return new + value[len(old):]
    return value


# Inline Markdown destinations (including angle-wrapped paths with spaces),
# reference definitions and actual HTML tag href/src attributes.
DEST = r"(?:<([^>\n]+)>|((?:\\.|[^\s()<>]|\([^()\n]*\))+))"
LINK = re.compile(r"(?<=\]\()\s*" + DEST + r"|^ {0,3}\[[^\]]+\]:\s*" + DEST)
HTML = re.compile(r"<[A-Za-z][^<>]*>")
ATTRIBUTE = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).*?\1(?!`)")


def link_spans(line, markdown):
    excluded = [match.span() for match in CODE_SPAN.finditer(line)] if markdown else []
    def visible(start):
        return not any(lo <= start < hi for lo, hi in excluded)
    if markdown:
        for match in LINK.finditer(line):
            group = next(i for i in (1, 2, 3, 4) if match.group(i) is not None)
            start, end = match.span(group)
            if visible(start):
                yield start, end, match.group(group)
    for tag in HTML.finditer(line):
        for match in ATTRIBUTE.finditer(tag.group()):
            start, end = match.span(1)
            start, end = start + tag.start(), end + tag.start()
            if visible(start):
                yield start, end, match.group(1)


def links(root, files, moves, changes, blockers, warnings, details):
    final = (files - set(moves)) | set(moves.values())
    for rel in sorted(files):
        if PurePosixPath(rel).suffix.lower() not in (".md", ".markdown", ".html", ".htm"):
            continue
        path = safe_path(root, rel)
        if not path.is_file():
            continue
        try:
            raw = path.read_bytes()
            text = raw.decode("utf-8")
        except UnicodeError:
            warnings.append("Cannot check links in non-UTF-8 document: " + describe_path(rel))
            if moves:
                warnings.append("Relocation needs manual link review in unreadable document: " + describe_path(rel))
            continue
        new_rel = moves.get(rel, rel)
        edits = []
        fence = None
        commented = False
        list_context = False
        markdown = PurePosixPath(rel).suffix.lower() in (".md", ".markdown")
        offset = 0
        for number, line in enumerate(text.splitlines(keepends=True), 1):
            marker = re.match(r"^\s*(`{3,}|~{3,})", line) if markdown and not commented else None
            if marker and (not fence or marker.group(1)[0] == fence[0]):
                token = marker.group(1)
                if fence is None:
                    fence = token
                elif len(token) >= len(fence) and token[0] == fence[0]:
                    fence = None
            elif not fence:
                # Mask HTML comments (including across lines), retaining
                # positions for the actual source edits.
                visible = list(line)
                cursor = 0
                while cursor < len(line):
                    if commented:
                        end = line.find("-->", cursor)
                        stop = len(line) if end == -1 else end + 3
                        visible[cursor:stop] = " " * (stop - cursor)
                        commented = end == -1
                        cursor = stop
                    else:
                        start = line.find("<!--", cursor)
                        if start == -1:
                            break
                        commented, cursor = True, start
                visible = "".join(visible)
                if markdown:
                    if re.match(r"^ {0,3}(?:[-+*]|\d+[.)])\s+", visible):
                        list_context = True
                    elif visible.strip() and not visible.startswith((" ", "\t")):
                        list_context = False
                indented_code = markdown and not list_context and line.startswith(("    ", "\t"))
                for start, end, value in (() if indented_code else link_spans(visible, markdown)):
                    if value.startswith(("#", "/", "//", "<", "{{", "${")):
                        continue
                    value = re.sub(r"\\([ ()])", r"\1", value)
                    try:
                        url = urlsplit(value)
                    except ValueError:
                        continue
                    if url.scheme or url.netloc or not url.path:
                        continue
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), unquote(url.path)))
                    dest = moves.get(target, target)
                    if target != "." and target not in files and not present(files, target):
                        warnings.append("Pre-existing broken local link: %s:%s" % (describe_path(rel), number))
                        continue
                    if dest != "." and not present(final, dest):
                        # Directory links follow a directory move only when every child moved together.
                        children = [p for p in files if p.startswith(target + "/")]
                        mapped = {moves[p][:-len(p[len(target):])] for p in children if p in moves}
                        if children and all(p in moves for p in children) and len(mapped) == 1:
                            dest = mapped.pop()
                        else:
                            blockers.append("Broken local link after move: %s:%s" % (describe_path(rel), number))
                            continue
                    if dest != target or new_rel != rel:
                        relative = posixpath.relpath(dest, posixpath.dirname(new_rel) or ".")
                        if url.path.endswith("/"):
                            relative += "/"
                        from urllib.parse import quote
                        relative = quote(relative, safe="/-._~")
                        value_new = relative + ("?" + url.query if url.query else "") + ("#" + url.fragment if url.fragment else "")
                        edits.append((offset + start, offset + end, value_new))
                        details.append({"file": rel, "line": number, "old_target": target, "new_target": dest,
                                        "new_file": new_rel})
            offset += len(line)
        if edits:
            for start, end, replacement in reversed(edits):
                text = text[:start] + replacement + text[end:]
            changes[new_rel] = text.encode("utf-8")


def verified_pin(args):
    if not args.hub_pin:
        return False
    checkout = Path(args.hub_checkout).expanduser().resolve() if args.hub_checkout else Path(__file__).resolve().parent
    try:
        raw = git(checkout, "show", args.hub_pin + ":plugins/corthex-nexus/skills/corthex-hub/scripts/hub.py")
    except ValueError:
        return False
    return bool(re.search(rb'(?m)^SCHEMA = "corthex-hub/0\.4"$', raw))


def workflows(root, files, args, changes, questions, blockers, details):
    pin = args.hub_pin
    for rel in sorted(files):
        if not rel.startswith(".github/workflows/") or not rel.endswith((".yml", ".yaml")):
            continue
        raw = safe_path(root, rel).read_bytes()
        if b"corthex-hub/scripts/hub.py" not in raw or b"push" not in raw:
            continue
        match = list(re.finditer(rb"(?m)^( +ref: *)([0-9a-f]{40})([ \t]*(?:#.*)?\r?)$", raw))
        if len(match) != 1:
            blockers.append("Cannot identify one immutable hub pin: " + describe_path(rel))
        elif not pin:
            blockers.append("Supply the new compatible hub commit for " + describe_path(rel) + " (same migration commit).")
        else:
            start, end = match[0].span(2)
            old_pin = match[0].group(2).decode()
            if old_pin != pin:
                changes[rel] = raw[:start] + pin.encode("ascii") + raw[end:]
            details.append({"file": rel, "old_pin": old_pin, "new_pin": pin, "unchanged": old_pin == pin})
            if not verified_pin(args):
                blockers.append("Cannot verify the new pin's 0.4 schema offline; supply --hub-checkout containing that commit.")


def local_source_problem(value, files):
    if not isinstance(value, str) or not value or ":" in value:
        return None
    try:
        rel = path_name(value)
    except ValueError:
        return "not a plain repository path."
    return None if present(files, rel) else "local target is missing."


def check_sources(before, before_files, stages, files, questions, blockers, warnings):
    for key, entry in stages.items():
        if entry.get("skip") is True:
            continue
        for field in ("source", "screens", "page", "policies", "link"):
            value = entry.get(field)
            if not isinstance(value, str) or not value:
                continue
            if ":" in value:
                if field != "link" and "://" not in value:
                    questions.append(key + "." + field + ": verify the source in its other repository; it was not moved.")
                continue
            problem = local_source_problem(value, files)
            if problem:
                prior = local_source_problem(before.get(key, {}).get(field), before_files)
                if prior:
                    warnings.append(key + "." + field + ": pre-existing " + problem)
                else:
                    blockers.append(key + "." + field + ": after move, " + problem)


def plan(root, args, home):
    if status(root):
        raise ValueError("checkout has uncommitted changes; commit or set them aside before migration")
    files = tracked(root)
    if SETTINGS not in files:
        raise ValueError("project settings must be tracked")
    data = read_json(safe_path(root, SETTINGS).read_bytes())
    records = records_in(root, files, data)
    hints = {layout(data.get("stages", {}))}
    for rel, record in records.items():
        hints.add(validate_record(record, args.project, PurePosixPath(rel).stem if "/stages/" in rel else ""))
    if "new" in hints and "old" in hints:
        raise ValueError("settings and records have mixed layouts; reconcile first")
    questions, blockers, warnings, changes, mapping, details = [], [], [], {}, {}, []
    if not records:
        device = home / ".corthex/hub/status" / (args.project + ".json")
        if device.is_file() and layout(read_json(device.read_bytes()).get("stages", {})) == "old":
            blockers.append("Legacy device-only status exists; preserve its evidence in repository records before migrating.")
    if "new" in hints:
        return changes, {}, questions, blockers, warnings, mapping, details
    old_paths = {row[1] for row in OLD.values() if row[1]}
    old_only = any(present(files, path) for path in old_paths - NEW_PATHS)
    new_only = any(present(files, path) for path in NEW_PATHS - old_paths)
    if "old" not in hints and new_only and not old_only:
        return changes, {}, questions, blockers, warnings, mapping, details
    if old_only and new_only:
        questions.append("Both old and new default source locations exist; confirm which is authoritative.")
        blockers.append("Resolve old/new default path coexistence before migration.")
    moves = move_map(root, files, args.move, blockers)
    stages, conflict = migrate_settings(data, files, questions, warnings, details)
    if conflict:
        blockers.append("Resolve wireframe truth conflict before applying; both original settings remain in legacy.")
    if stages or "old" in hints:
        # Record-only stages without a legacy source still need an explicit
        # entry; otherwise a new default could become their approved source.
        for record in records.values():
            for key in record["stages"]:
                canonical = OLD[key][0]
                stages.setdefault(canonical, {"legacy": {} if key in SCREEN else key})
        before = copy.deepcopy(stages)
        for entry in stages.values():
            for field in ("source", "screens", "policies", "page", "link"):
                if field in entry:
                    entry[field] = relocate(entry[field], args.move)
        changes[SETTINGS] = encoded(dict(data, stages=stages))
        mapping[SETTINGS] = {key: OLD[key][0] for key in data.get("stages", {})}
        check_sources(before, files, stages, (files - set(moves)) | set(moves.values()), questions, blockers, warnings)
        for key, entry in stages.items():
            for field in ("source", "screens", "policies", "page"):
                if field in entry:
                    value = entry[field]
                    details.append({"file": SETTINGS, "stage": key, "field": field,
                                    "path": value if isinstance(value, str) and ":" not in value else "<external or unset>"})
        questions.append("brief, service-flow and integration: review their new scope; no old pass approves them.")
        for rel, record in records.items():
            if layout(record["stages"]) == "old":
                migrated = migrate_records(record, questions, rel, data.get("cycle") == "feature")
                changes[rel] = encoded(migrated)
                mapping[rel] = {key: OLD[key][0] for key in record["stages"]}
                for key, entry in migrated["stages"].items():
                    details.append({"file": rel, "stage": key, "state": entry["state"],
                                    "checkpoint_count": len(entry["checkpoints"])})
        if any(r["stages"].get("11-development", {}).get("state") in ("done", "in_progress") for r in records.values()):
            questions.append("integration: development already started in the old layout; consider an explicit skip with its reason, not an approval.")
        workflows(root, files, args, changes, questions, blockers, details)
    if moves and SETTINGS not in changes:
        blockers.append("No old stage settings or records were identified; use an ordinary source-only change instead.")
    if changes or moves:
        links(root, files, moves, changes, blockers, warnings, details)
    return changes, moves, questions, blockers, warnings, mapping, details


def atomic(path, raw, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".migration-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp, mode)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def payload(root, changes, moves, project):
    paths = set(changes) | set(moves) | set(moves.values())
    before, after = {}, {}
    for rel in sorted(paths):
        path = safe_path(root, rel)
        if path.exists():
            if not path.is_file():
                raise ValueError("migration target is not a file")
            raw = path.read_bytes()
            before[rel] = {"bytes": base64.b64encode(raw).decode("ascii"), "mode": stat.S_IMODE(path.stat().st_mode)}
        else:
            before[rel] = None
    for rel in paths:
        source = next((old for old, new in moves.items() if new == rel), rel)
        if rel in moves:
            after[rel] = None
        else:
            original = before[source]
            raw = changes[rel] if rel in changes else base64.b64decode(original["bytes"])
            after[rel] = sha(raw)
    return {"format": 1, "project": project, "head": git(root, "rev-parse", "HEAD").decode().strip(),
            "before": before, "after": after, "moves": moves}


def load_backup(root, rel):
    if not BACKUP.fullmatch(rel):
        raise ValueError("backup must be a migration archive beside project.json")
    data = read_json(safe_path(root, rel).read_bytes())
    if (type(data.get("format")) is not int or data["format"] != 1 or not isinstance(data.get("before"), dict) or not isinstance(data.get("after"), dict)
            or not isinstance(data.get("project"), str) or not NAME.fullmatch(data["project"])
            or not isinstance(data.get("head"), str) or not PIN.fullmatch(data["head"])):
        raise ValueError("invalid migration backup")
    if set(data["before"]) != set(data["after"]) or not isinstance(data.get("moves"), dict):
        raise ValueError("invalid backup paths")
    for path, entry in data["before"].items():
        safe_path(root, path)
        if entry is not None:
            if (not isinstance(entry, dict) or type(entry.get("mode")) is not int or not 0 <= entry["mode"] <= 0o777
                    or not isinstance(entry.get("bytes"), str)):
                raise ValueError("invalid backup file mode")
            base64.b64decode(entry["bytes"], validate=True)
        digest = data["after"][path]
        if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise ValueError("invalid backup digest")
    for old, new in data["moves"].items():
        if (not isinstance(new, str) or old not in data["before"] or new not in data["before"]
                or data["before"][old] is None or data["before"][new] is not None):
            raise ValueError("invalid backup move")
    if not data["before"].get(SETTINGS):
        raise ValueError("backup must contain original project settings")
    if read_json(base64.b64decode(data["before"][SETTINGS]["bytes"])).get("name") != data["project"]:
        raise ValueError("backup project identity differs from its settings")
    return data


def before_matches(root, archive):
    for rel, value in archive["before"].items():
        path = safe_path(root, rel)
        if value is None:
            if path.exists():
                return False
        elif not path.is_file() or path.read_bytes() != base64.b64decode(value["bytes"]):
            return False
    return True


def after_matches(root, archive):
    for rel, digest in archive["after"].items():
        path = safe_path(root, rel)
        if digest is None:
            if path.exists():
                return False
        elif not path.is_file() or sha(path.read_bytes()) != digest:
            return False
    return True


def recoverable(root, archive):
    """Do not erase a writer's edit while reverting a partially applied plan."""
    moved_from = {new: old for old, new in archive["moves"].items()}
    for rel, before in archive["before"].items():
        path = safe_path(root, rel)
        if not path.exists():
            if before is not None and archive["after"][rel] is not None:
                return False
            continue
        if not path.is_file():
            return False
        digest = sha(path.read_bytes())
        candidates = {archive["after"][rel]}
        if before is not None:
            candidates.add(sha(base64.b64decode(before["bytes"])))
        if rel in moved_from:
            candidates.add(sha(base64.b64decode(archive["before"][moved_from[rel]]["bytes"])))
        if digest not in candidates:
            return False
    return True


def restore(root, archive):
    for rel, value in archive["before"].items():
        path = safe_path(root, rel)
        if value is not None:
            raw = base64.b64decode(value["bytes"])
            if not path.is_file() or path.read_bytes() != raw:
                atomic(path, raw, value["mode"])
        elif path.is_file():
            path.unlink()
    # Restore the index to HEAD, without resetting unrelated files.
    git(root, "reset", "-q", "HEAD", "--", *archive["before"])


def only_migration_index_changes(root, archive):
    staged = {os.fsdecode(raw) for raw in git(root, "diff", "--cached", "--name-only", "--no-renames", "-z").split(b"\0") if raw}
    # Only git mv stages files. Other index changes must first be reviewed and
    # unstaged, so rollback cannot erase an unrelated staged version of a file.
    pairs = archive["moves"]
    if staged - (set(pairs) | set(pairs.values())):
        return False
    for old, new in pairs.items():
        if old not in staged and new not in staged:
            continue
        if old not in staged or new not in staged:
            return False
        if git(root, "ls-files", "--", old):
            return False
        original = base64.b64decode(archive["before"][old]["bytes"])
        if git(root, "show", ":" + new) not in (original, original.replace(b"\r\n", b"\n")):
            return False
    return True


BACKUP_IGNORE = b"/.corthex/project.json.*.bak"


def ignored(root, rel):
    try:
        git(root, "check-ignore", "--no-index", "-q", "--", rel)
        return True
    except ValueError:
        return False


def protect_backup(root, rel):
    """Prevent an ordinary git add -A from publishing the private archive."""
    if ignored(root, rel):
        return None
    path = Path(os.fsdecode(git(root, "rev-parse", "--git-path", "info/exclude").strip()))
    if not path.is_absolute():
        path = root / path
    if path.is_symlink() or path.parent.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("cannot safely protect migration backups with Git's local exclude")
    before = path.read_bytes() if path.exists() else None
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o600
    after = (before or b"") + (b"\n" if before and not before.endswith(b"\n") else b"") + BACKUP_IGNORE + b"\n"
    atomic(path, after, mode)
    change = (path, before, after, mode)
    if not ignored(root, rel):
        unprotect_backup(change)
        raise ValueError("Git ignore rules still expose the backup; fix the ignore rules before apply")
    return change


def unprotect_backup(change):
    if change is None:
        return
    path, before, after, mode = change
    if path.is_file() and path.read_bytes() == after:
        if before is None:
            path.unlink()
        else:
            atomic(path, before, mode)


def apply(root, changes, moves, archive):
    if not changes and not moves:
        return None
    if status(root) or not before_matches(root, archive):
        raise ValueError("checkout changed since planning; retry from a clean copy")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    rel = ".corthex/project.json." + stamp + ".bak"
    path = safe_path(root, rel)
    exclusion = protect_backup(root, rel)
    created = False
    try:
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded(archive))
            handle.flush()
            os.fsync(handle.fileno())
    except OSError:
        if created:
            path.unlink()
        unprotect_backup(exclusion)
        raise
    try:
        for old, new in moves.items():
            if (safe_path(root, old).read_bytes() != base64.b64decode(archive["before"][old]["bytes"]) or
                    safe_path(root, new).exists()):
                raise ValueError("source or destination changed during migration")
            safe_path(root, new).parent.mkdir(parents=True, exist_ok=True)
            git(root, "mv", "--", old, new)
        moved_from = {new: old for old, new in moves.items()}
        for rel, raw in changes.items():
            target = safe_path(root, rel)
            original = archive["before"][moved_from.get(rel, rel)]
            if target.read_bytes() != base64.b64decode(original["bytes"]):
                raise ValueError("file changed during migration")
            mode = stat.S_IMODE(target.stat().st_mode)
            atomic(target, raw, mode)
        if not after_matches(root, archive):
            raise ValueError("migration result differs from preview")
    except (OSError, ValueError, subprocess.SubprocessError):
        try:
            if not recoverable(root, archive):
                raise ValueError("a concurrent edit prevents automatic recovery")
            restore(root, archive)
        except (OSError, ValueError, subprocess.SubprocessError):
            raise ValueError("migration recovery failed; original bytes are in the backup " + path.name) from None
        path.unlink()
        unprotect_backup(exclusion)
        raise ValueError("migration failed; original files and index restored") from None
    return path.name


def rollback(root, backup, project):
    path = Path(backup)
    if not path.is_absolute() and len(path.parts) == 1:
        path = root / ".corthex" / path
    elif not path.is_absolute():
        path = root / path
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        raise ValueError("backup must belong to this checkout") from None
    archive = load_backup(root, rel)
    if archive.get("project") != project:
        raise ValueError("backup belongs to another project")
    dirty = status(root)
    if dirty - set(archive["before"]):
        raise ValueError("unrelated uncommitted changes; do not roll back")
    same_head = git(root, "rev-parse", "HEAD").decode().strip() == archive["head"]
    if dirty and not only_migration_index_changes(root, archive):
        raise ValueError("unexpected staged changes; review and unstage them before rollback")
    if before_matches(root, archive):
        if dirty and same_head:
            git(root, "reset", "-q", "HEAD", "--", *archive["before"])
        return "already restored"
    if (dirty and not same_head) or (not after_matches(root, archive) and
                                    (not same_head or not recoverable(root, archive))):
        raise ValueError("migration files changed since apply; do not overwrite them")
    # A rollback can itself fail; keep the exact current bytes for recovery.
    current = payload(root, {p: safe_path(root, p).read_bytes() for p in archive["after"]
                             if safe_path(root, p).is_file()}, {}, project)
    for p in archive["before"]:
        current["before"].setdefault(p, None)
    try:
        restore(root, archive)
        if not before_matches(root, archive):
            raise ValueError("rollback verification failed")
    except (OSError, ValueError, subprocess.SubprocessError):
        if not recoverable(root, archive):
            raise ValueError("concurrent edit during rollback; preserve the backup and review the files") from None
        restore(root, current)
        raise ValueError("rollback did not complete; migration bytes restored") from None
    return "restored"


@contextmanager
def transaction(root):
    # Separate migration processes must never operate on the same checkout.
    folder = Path(os.fsdecode(git(root, "rev-parse", "--absolute-git-dir").strip()))
    lock = folder / "corthex-stage-migration.lock"
    try:
        fd = os.open(str(lock), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise ValueError("another migration is running; review the recovery backup before removing a stale lock") from None
    os.close(fd)
    try:
        yield
    finally:
        lock.unlink()


def main(args, home):
    try:
        root = project_root(args, home)
        if args.rollback:
            if args.move or args.hub_pin or args.hub_checkout:
                raise ValueError("rollback takes only a backup, not move or pin options")
            with transaction(root):
                report = {"state": rollback(root, args.rollback, args.project)}
        else:
            if args.hub_pin and not PIN.fullmatch(args.hub_pin):
                raise ValueError("--hub-pin must be a full lowercase commit SHA")
            changes, moves, questions, blockers, warnings, mapping, details = plan(root, args, home)
            report = {"state": "preview", "files": sorted(set(changes) | set(moves) | set(moves.values())),
                      "keys": mapping, "git_mv": moves, "changes": details, "questions": questions, "blockers": blockers,
                      "warnings": warnings,
                      "next": "Commit all migration changes and the hub pin together; verify hub snapshot --format corthex-hub/0.4 after the default branch includes the commit."}
            if changes:
                report["git_metadata"] = ("backup already ignored" if ignored(root, ".corthex/project.json.20000101T000000000000Z.bak")
                                          else "add /.corthex/project.json.*.bak to Git local info/exclude to protect the backup")
            if args.apply and not blockers:
                with transaction(root):
                    # Replan under the lock before writing, including all link and pin checks.
                    actual = plan(root, args, home)
                    if actual != (changes, moves, questions, blockers, warnings, mapping, details):
                        raise ValueError("checkout or plan changed during review; preview again")
                    backup = apply(root, changes, moves, payload(root, changes, moves, args.project)) if changes or moves else None
                report.update(state="applied" if backup else "unchanged", backup=backup)
            elif args.apply:
                report["state"] = "refused"
        print(json.dumps(report, ensure_ascii=True, indent=None if args.json or args.apply or args.rollback else 2))
        return 1 if report.get("state") == "refused" else 0
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        # OSError may contain an absolute checkout or credential-bearing path.
        print(json.dumps({"state": "refused", "error": str(error) if isinstance(error, ValueError)
                          else "local file or Git operation failed"}, ensure_ascii=True))
        return 1
