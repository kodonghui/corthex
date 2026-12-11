"""The NEXUS 0.2 hub command surface and machine-readable outcomes."""
import argparse
import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from urllib.parse import unquote, urlsplit

NETWORK = {"push", "remove", "todo", "comment", "reply", "answered", "decide", "propose", "withdraw", "reflect", "record", "show", "claim", "release", "outbox"}
# 0.4.0: can-send says whether a session can send, and never contacts the server (API-179).
ANSWERED = NETWORK | {"can-send"}
TOKEN = ("CORTHEX_NEXUS_CLIENT_ID", "CORTHEX_NEXUS_CLIENT_SECRET")
REMARKS = {"push-variable-ignored": "CORTHEX_NEXUS_PUSH is ignored, since this device has a profile or a list of projects",
           "server-older": "the server is of before the design revision, so the hub did what it could in the older form",
           "sent-as-reply": "the stage had an open checkpoint request, so the request went as a reply on it"}
WRITES = {"comment", "reply", "answered", "decide", "propose", "withdraw", "reflect", "record"}
SESSION_REQUIRED = WRITES | {"claim", "release"}
PICTURE_STAGES = ("domain", "erd", "wireframe")
LEGACY_PICTURE_STAGES = ("01-domain", "05-erd", "07-sitemap")
# Keep legacy command-line keys readable during the migration.
LEGACY_STAGE_KEYS = ("01-domain", "02-prd", "03-user-flow", "04-functional-spec", "05-erd", "06-api", "07-sitemap",
              "08-screen-states", "09-mockup", "10-wbs", "11-development", "12-qa", "13-presentation")
STAGE_KEYS = ("brief", "domain", "requirements", "user-flow", "service-flow", "wireframe", "functional-spec", "erd", "api", "integration", "wbs", "mockup", "development", "qa", "presentation")
ALL_STAGE_KEYS = STAGE_KEYS + LEGACY_STAGE_KEYS
ASKS = ("answer", "recommended", "checkpoint")
TRACE = re.compile(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]{1,6}\Z")
COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
ENTRY = re.compile(r"n([cpdek])_[0-9a-hjkmnp-tv-z]{12}\Z")
SESSION = re.compile(r"[A-Za-z0-9._:-]{1,100}\Z")
PART = re.compile(r"(?:[a-z0-9]+(?:-[a-z0-9]+)*)?\Z")
# 0.4.0: the session reads file (TBL-125) keeps each session's last read of the agent to-do, by the
# server's time, so that todo --if-due reads again only once a day has passed (SPEC-191).
TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}Z\Z")
HOUR, DAY, WEEK = 60 * 60, 24 * 60 * 60, 7 * 24 * 60 * 60
# Each list's time of the unread rule: a withdrawn checkpoint counts from its withdrawal.
SINCE = (("comments", "last_at"), ("discrepancies", "opened_at"), ("reflections", "made_at"), ("checkpoints", "passed_at"))
# 0.4.0: a project's first push waits for the user's yes, which --first carries (SPEC-111, REQ-107).
FIRST_PUSH = "first push needs --first"
# 0.4.0: push --job is a repository's push job, which sends only a newer commit of a project that the server holds (SPEC-193).
JOB_DEVICE = "--job runs in a repository's push job, on a device with neither a profile nor a list of projects"
JOB_NEITHER = ("the server holds %s and the pushed commit is %s: neither follows the other, or the checkout does not have "
               "the held one, so nothing was sent or replaced")
# 0.4.0: remove sends no removal; only the user removes a project, in NEXUS (SPEC-115, SPEC-202).
REMOVE_HERE = "no removal was sent: the user removes the project at the address above, under their own sign-in"
REMOVE_OLDER = "no removal was sent: this server has no project's data yet, so the answer is its dry run of a removal"
NOTHING_TO_REMOVE = "nothing to remove: the server holds no such project"
# 0.4.0: a checkpoint request is taken only in form, and the hub reads the to-do before it (SPEC-197, SPEC-191).
READ_FIRST = "read the to-do first"
UNKNOWN_STAGE = "the comment's stage could not be read, so nothing was kept; send the request again"
NOTES = {READ_FIRST: "entries came in since the session's read before: answer those on the stage, or name them in the request as open, and send it again",
         FIRST_PUSH: "the first push of this project to this server waits for the user's yes: push it with --first only after the user agrees"}
# NEXUS v3 (API-256): source_text comes with source_path, the repository path of the file that it is the whole
# proposed text of, as the picture names its files. The hub checks the path before it sends or keeps anything.
SOURCE_PATH_CHARS = 300


class CommandLine(ValueError):
    pass


def outcome(command, project, value=None, stats=None, remarks=()):
    value = value or {"outcome": "done"}
    row = {"command": command, "project": project, "outcome": value["outcome"],
            "answer": value.get("answer"), "problem": value.get("problem"), "failure": value.get("failure"),
            "outbox": stats or {"sent": 0, "dropped": 0, "waiting": 0},
            "remarks": list(dict.fromkeys(list(remarks) + list(value.get("remarks") or ())))}
    if command == "todo":
        # API-138: whether the hub read the server, the session's read before, and what is new since.
        row.update(read=value.get("read", False), since=value.get("since"), new=value.get("new"))
    for key in ("new", "address"):
        if key in value and key not in row:
            row[key] = value[key]
    if value.get("recovery") is not None:
        row["recovery"] = value["recovery"]
    return row


def scrub(value, home, env, h):
    if isinstance(value, dict):
        cleaned = {}
        for key, item in value.items():
            safe = scrub(item, home, env, h)
            if key in ("where", "link", "url", "web") and isinstance(item, str) and item.startswith(("https://", "http://")):
                if safe != item or scrub(unquote(item), home, env, h) != unquote(item):
                    continue
            cleaned[scrub(key, home, env, h)] = safe
        return cleaned
    if isinstance(value, list):
        return [scrub(item, home, env, h) for item in value]
    if not isinstance(value, str):
        return value
    for key in (*TOKEN, "CORTHEX_NEXUS_PUBLISHER_TOKEN"):
        secret = env.get(key)
        if secret:
            value = value.replace(secret, "[redacted]")
    for folder in {str(Path(home)), str(Path.home())}:
        if folder not in ("", ".", "/", "\\"):
            pattern = r"[/\\]".join(re.escape(piece) for piece in re.split(r"[/\\]", folder))
            value = re.sub(pattern, "~", value, flags=re.I if os.name == "nt" else 0)
    return h.SECRET_TEXT.sub("[redacted]", value)


def link(value, home, env, h):
    if not isinstance(value, str) or len(value) > 2000 or any(ord(c) < 33 for c in value):
        return False
    try:
        parsed = urlsplit(value)
        return (parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password and
                scrub(unquote(value), home, env, h) == unquote(value))
    except ValueError:
        return False


def text_value(args, name, required=False):
    value, file = getattr(args, name, None), getattr(args, name + "_file", None)
    if file is not None:
        try:
            value = sys.stdin.buffer.read().decode("utf8") if file == "-" else (Path(file).read_bytes().decode("utf8") if name == "evidence_text" else Path(file).read_text(encoding="utf8"))
        except (UnicodeError, OSError):
            raise CommandLine("--" + name.replace("_", "-") + "-file must be readable UTF-8")
    if required and (not isinstance(value, str) or not value.strip()):
        raise CommandLine("--" + name.replace("_", "-") + " needs text")
    return value


def validate(args, env, h):
    session = (getattr(args, "session", None) or env.get("CORTHEX_NEXUS_SESSION")) if args.command in SESSION_REQUIRED | {"todo"} else None
    if args.command in SESSION_REQUIRED and not session:
        raise CommandLine("provide --session <session-name> or set CORTHEX_NEXUS_SESSION to the session name")
    if session is not None and (not isinstance(session, str) or not SESSION.fullmatch(session)):
        raise CommandLine("a session label uses 1 to 100 ASCII letters, digits, dot, underscore, colon or hyphen")
    for field in ("commit",):
        value = getattr(args, field, None)
        if value is not None and not COMMIT.fullmatch(value):
            raise CommandLine("--commit needs a full Git commit ID")
    ident = getattr(args, "entry", None)
    if ident:
        match = ENTRY.fullmatch(ident)
        allowed = {"reply": "c", "answered": "c", "decide": "c", "withdraw": "p", "reflect": "e", "record": "k", "show": "cpek", "claim": "cdek", "release": "cdek"}[args.command]
        if not match or match.group(1) not in allowed:
            raise CommandLine("the entry ID has the wrong form for this command")
    for field, prefix in (("comment", "c"), ("discrepancy", "d")):
        value = getattr(args, field, None)
        if value and not re.fullmatch("n" + prefix + r"_[0-9a-hjkmnp-tv-z]{12}", value):
            raise CommandLine("--" + field + " has the wrong ID form")
    items = getattr(args, "item", None)
    if isinstance(items, str):
        items = [items]
    for ident in (items or []) + (getattr(args, "adds", None) or []):
        if not TRACE.fullmatch(ident):
            raise CommandLine("an item needs a trace ID")
    if args.command == "propose" and (len(set(items)) != len(items) or len(items) > 50):
        raise CommandLine("--item needs up to 50 different trace IDs")
    adds = getattr(args, "adds", None) or []
    if len(adds) > 50 or len(set(adds)) != len(adds):
        raise CommandLine("--adds needs up to 50 different trace IDs")
    part = getattr(args, "part", "")
    if part and (len(part) > 100 or not h.NAME.fullmatch(part)):
        raise CommandLine("--part needs a lowercase project part name")
    if getattr(args, "job", False):
        if args.project:
            raise CommandLine("--job takes no project name: it pushes the checkout's own project")
        if args.first or args.replace_held:
            raise CommandLine("--job takes neither --first nor --replace-held: a push job sends only a newer commit of a project that the server holds")
    if getattr(args, "first", False) and len(args.project) != 1:
        raise CommandLine("--first takes exactly one project, the one that the user agreed to push for the first time")
    return session


def look_first(args, project, home, env, h, url):
    """SPEC-197: the thing to look at first, a trace ID, an https address or the stage's page; None for a reply's stage."""
    value = args.look_first
    if TRACE.fullmatch(value) and len(value) <= 30:
        return value
    if value == "stage":
        if args.command == "reply":
            return "stage"
        try:
            base = h.companion("transport").Client(url, {}, version=h.VERSION).base if isinstance(url, str) and url else None
        except ValueError:
            base = None
        if base is None:
            raise CommandLine("--look-first stage needs the NEXUS address: name an item's trace ID or an https address instead")
        return base + "/p/" + project + "/" + (args.part or "_") + "/" + args.stage
    if link(value, home, env, h):
        return value
    raise CommandLine("--look-first needs an item's trace ID, an https address without secrets or email addresses, or the word stage")


def checkout_path(file, root):
    """The repository path, with / on every platform, of a resolved file in the resolved checkout root; None outside it."""
    try:
        parts = file.relative_to(root).parts
    except ValueError:
        return None
    return "/".join(parts) or None


def repository_path(value):
    """--source-path as a repository path: / for \\ on every platform, relative, plain and 1 to 300 characters."""
    path = value.replace("\\", "/")
    if not path or len(path) > SOURCE_PATH_CHARS:
        raise CommandLine("--source-path needs a repository path of 1 to 300 characters")
    if any(ord(c) < 32 or ord(c) == 127 for c in path):
        raise CommandLine("--source-path must not hold control characters")
    if path.startswith("/") or re.match(r"[A-Za-z]:", path):
        raise CommandLine("--source-path is relative to the repository's root, with no leading / and no drive letter")
    if any(piece in ("", ".", "..") for piece in path.split("/")):
        raise CommandLine("--source-path must not hold empty, . or .. segments")
    return path


class Beside:
    """The files that a stage's source selects, as snapshot02's source_files reads them, for the translation rule."""

    def __init__(self, root, base, extensions, h):
        self.root, self.base, self.extensions, self.h = root, base, extensions, h

    def __contains__(self, rel):
        rel = PurePosixPath(rel)
        name = rel.as_posix()
        if self.base and name != self.base and not name.startswith(self.base + "/") or rel.suffix.lower() not in self.extensions:
            return False
        path = self.root.joinpath(*rel.parts)
        return path.is_file() and not self.h.secret_path(path, self.root)


def route_stage(stage, command, checkout, home, h):
    """Use the snapshot's layout when a checkout is known; otherwise keep the explicit key."""
    if checkout is None:
        return stage
    tree, _ = h.companion("snapshot02").default_tree(checkout, {"repos": {}}, h)
    layout = h.snapshot_layout(checkout, h.load_status(home, checkout.name), tree)
    if layout is h.CURRENT_LAYOUT:
        return h.canonical_stage(stage)
    if layout is h.LEGACY_LAYOUT and stage in h.STAGE_KEYS:
        old = [key for key, current in h.STAGE_ALIASES.items() if current == stage]
        if command == "propose":
            old = [key for key in old if key in LEGACY_PICTURE_STAGES]
        if len(old) != 1:
            raise CommandLine("this stage has no single equivalent in the old project; use its exact old key or migrate first")
        return old[0]
    return stage


def source_path(args, project, h):
    """API-256's source_path for --source-file, checked as the stage's picture reads its files (snapshot02).

    The path is --source-file's in the project's checkout, or --source-path for a file outside it. It must be under
    the stage's source in the project's settings, belong to the command's part, end in an extension that the
    stage reads and not be a translation beside its original. A failure is a wrong command line: nothing is sent or kept.
    """
    if project is None:
        raise CommandLine("--source-file needs the project's checkout on this device, to check the file's path")
    given = repository_path(args.source_path) if args.source_path is not None else None
    root = h.plain_path(Path(project.root).resolve())
    found = None if args.source_file == "-" else checkout_path(h.plain_path(Path(args.source_file).resolve()), root)
    if found is not None and given is not None and found != given:
        raise CommandLine("--source-path names %s, but --source-file is %s in the project's checkout: leave out --source-path, "
                          "or name the same path" % (given, found))
    path = found or given
    if path is None:
        raise CommandLine("--source-file is outside the project's checkout: add --source-path with the file's path in the "
                          "repository, such as db/schema.sql")
    if len(path) > SOURCE_PATH_CHARS:
        raise CommandLine("the file's repository path has more than 300 characters, more than NEXUS takes")
    stage, pictures = args.stage, h.companion("snapshot02")
    stages = project.settings.get("stages")
    entry = stages.get(stage) if isinstance(stages, dict) else None
    stage_rows = h.LEGACY_STAGES if stage in h.LEGACY_STAGE_KEYS else h.STAGES
    source = entry.get("source") if isinstance(entry, dict) else next(row[2] for row in stage_rows if row[0] == stage)
    extensions = pictures.EXTENSIONS[stage]
    suffix = PurePosixPath(path).suffix.lower()
    if stage == "wireframe":
        pages = h.companion("snapshot03").PAGES
        if suffix in h.MARKDOWN or suffix in pages:
            source = entry.get("screens") if isinstance(entry, dict) else h.SCREEN_SOURCE
            extensions = h.MARKDOWN if suffix in h.MARKDOWN else pages
    if isinstance(entry, dict) and entry.get("skip") is True:
        raise CommandLine("%s is skipped in the project's settings, so NEXUS has no picture of it" % stage)
    if not isinstance(source, str) or not source:
        raise CommandLine("%s has no source in the project's settings, so NEXUS has no picture of it" % stage)
    alias, folder = h.split_source(source)
    if alias != ".":
        raise CommandLine("%s's source is in another repository, which the hub does not send, so NEXUS has no picture of it" % stage)
    if h.is_absolute(folder) or "\\" in folder or ".." in PurePosixPath(folder).parts:
        raise CommandLine("%s's source in the project's settings is not a path in the repository" % stage)
    base = folder.rstrip("/")
    base = "" if base == "." else base
    if base and path != base and not path.startswith(base + "/"):
        raise CommandLine("%s is not under %s's source in the project's settings, %s" % (path, stage, source))
    if suffix not in extensions:
        raise CommandLine("%s is not a file that %s's picture reads, which ends in %s" %
                          (path, stage, " or ".join(sorted(extensions))))
    if h.secret_path(root.joinpath(*PurePosixPath(path).parts), root):
        raise CommandLine("%s has a name that looks like a secret's, so the picture never reads it and the hub does not send it" % path)
    original = h.original_of(PurePosixPath(path), Beside(root, base, extensions, h))
    if original is not None:
        raise CommandLine("%s is a translation of %s, which the picture reads instead: propose on the original" %
                          (path, original.as_posix()))
    part, wanted = pictures.part_of(path, folder, pictures.parts_of(project.settings, [], h)), args.part or ""
    if part != wanted:
        raise CommandLine("%s belongs to %s, not to %s" % (path, "the part " + part if part else "no part",
                                                           "--part " + wanted if wanted else "the project as a whole: add --part " + part))
    return path


def checkpoint_form(args, body, home, env, h):
    """SPEC-197: a checkpoint request has no --item, at most 10 lines and 1,200 characters after redaction, and --look-first."""
    wrong = []
    if args.command == "comment" and args.item:
        wrong.append("leave out --item, since a checkpoint request is on the stage as a whole")
    text = scrub(body["text"], home, env, h)
    lines = text.count("\n") + 1
    if lines > 10 or len(text) > 1200:
        wrong.append("the text has %d line%s and %d characters after redaction; shorten it to at most 10 lines and 1,200 characters" %
                     (lines, "" if lines == 1 else "s", len(text)))
    if args.look_first is None:
        wrong.append("add --look-first with an item's trace ID, an https address or the word stage")
    if wrong:
        raise CommandLine("a checkpoint request is out of form: " + "; ".join(wrong))


def write_request(args, project, home, env, h, url=None, checkout=None):
    base = "/api/spaces/" + project
    command = args.command
    body = {}
    if command in ("comment", "propose"):
        body = {"part": args.part, "stage": args.stage}
        if args.commit:
            body["commit"] = args.commit
        if args.discrepancy:
            body["discrepancy"] = args.discrepancy
    if command == "comment":
        body.update(item=args.item or "", text=text_value(args, "text", True))
        if args.quote is not None:
            body["quote"] = args.quote
        if args.asks:
            body["asks"] = args.asks
        name, path = "comment", base + "/comments"
    elif command == "reply":
        body["text"] = text_value(args, "text", True)
        if args.asks:
            body["asks"] = args.asks
        name, path = "reply", base + "/comments/" + args.entry + "/replies"
    elif command == "answered":
        name, path = "answered", base + "/comments/" + args.entry + "/answered"
    elif command == "decide":
        if not link(args.link, home, env, h):
            raise CommandLine("--link needs an HTTPS address without secrets or email addresses")
        body["link"] = args.link
        if args.text_file == "-" and args.evidence_text_file == "-":
            raise CommandLine("stdin can supply only one text file")
        text = text_value(args, "text")
        if text is not None:
            body["text"] = text
        evidence = {"source_kind": args.evidence_source_kind, "location": args.evidence_location,
                    "text": text_value(args, "evidence_text"), "at": args.evidence_at}
        if any(value is not None for value in evidence.values()):
            if any(not isinstance(value, str) or not value.strip() for value in evidence.values()):
                raise CommandLine("external evidence needs source kind, location, text and at together")
            for field, limit in (("source_kind", 100), ("location", 2000), ("text", 4000)):
                value = evidence[field]
                if len(value) > limit or any((unicodedata.category(c) in ("Cc", "Cs") and c not in "\t\n\r") or
                                             c in "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\ufeff" for c in value):
                    raise CommandLine("external evidence " + field + " has invalid characters or exceeds its limit")
            if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", evidence["at"]):
                evidence["at"] = evidence["at"][:-1] + ".000Z"
            try:
                if not TIME.fullmatch(evidence["at"]) or datetime.strptime(evidence["at"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc) > datetime.now(timezone.utc):
                    raise ValueError()
            except ValueError:
                raise CommandLine("external evidence at needs a non-future UTC time with seconds or milliseconds")
            if scrub(evidence, home, env, h) != evidence:
                raise CommandLine("external evidence contains material that would be redacted; cannot send it verbatim")
            body["external_evidence"] = evidence
        name, path = "decision", base + "/comments/" + args.entry + "/decisions"
    elif command == "propose":
        body.update(items=args.item, reason=text_value(args, "reason", True), change=text_value(args, "change", True))
        if args.adds:
            body["adds"] = args.adds
        if args.source_file:
            body["source_text"] = text_value(SimpleNamespace(source=None, source_file=args.source_file), "source", True)
            body["source_path"] = source_path(args, checkout, h)
        elif args.source_path is not None:
            raise CommandLine("--source-path goes only with --source-file")
        if args.comment:
            body["comment"] = args.comment
        name, path = "proposal", base + "/proposals"
    elif command == "withdraw":
        name, path = "withdraw-proposal", base + "/proposals/" + args.entry + "/withdraw"
    else:
        body["event"] = args.event
        if getattr(args, "pr", None):
            if not link(args.pr, home, env, h):
                raise CommandLine("--pr needs an HTTPS address without secrets or email addresses")
            body["pull_request"] = args.pr
        if getattr(args, "commit", None):
            body["commit"] = args.commit
        if args.event in ("opened", "merged", "closed") and "pull_request" not in body:
            raise CommandLine("this report needs --pr")
        if args.event == "reflected" and "commit" not in body:
            raise CommandLine("reflected needs --commit")
        name, path = ("report-edit", base + "/edits/" + args.entry + "/report") if command == "reflect" else ("report-checkpoint", base + "/checkpoints/" + args.entry + "/report")
    if command in ("comment", "reply"):
        if args.look_first is not None and args.asks != "checkpoint":
            raise CommandLine("--look-first goes only with --asks checkpoint")
        if args.asks == "checkpoint":
            checkpoint_form(args, body, home, env, h)
            body["look_first"] = look_first(args, project, home, env, h, url)
    return name, path, scrub(body, home, env, h)


def commit_replacement(snapshot, held, project, replace_held, h):
    current = held.get("default_commit")
    if current is None:
        return None
    if not isinstance(current, str) or not COMMIT.fullmatch(current):
        return "invalid held-commit answer"
    incoming = snapshot.get("repos", {}).get(".", {}).get("default", {}).get("commit")
    if not incoming:
        return "no default branch; fetch and run git remote set-head origin --auto"
    if current == incoming:
        return None
    if h.git(project.root, "cat-file", "-t", current) != "commit":
        return "the held commit is not in this checkout; fetch the default branch and push again"
    if h.run_git(project.root, ["merge-base", "--is-ancestor", current, incoming]) is not None:
        snapshot["replaces"] = current
        return None
    if h.run_git(project.root, ["merge-base", "--is-ancestor", incoming, current]) is not None:
        return "the checkout is behind the held commit; fetch the default branch and push again"
    if replace_held:
        snapshot["replaces"] = current
        return None
    return "default branch diverged: held " + current + ", incoming " + incoming + "; use --replace-held only after the user agrees"


def transport_env(home, url, env, h):
    """Resolve explicit settings before the offline per-address server record."""
    profile = h.profile_of(home)
    settings = profile.get("nexus") if isinstance(profile.get("nexus"), dict) else {}
    known = h.companion("records").known_server(home, url, h)
    mode = h.companion("transport").auth_headers(env, settings.get("auth_headers"), known)
    return dict(env, CORTHEX_NEXUS_AUTH_HEADERS=mode)


def note_server_formats(home, url, offered, h):
    formats = offered.get("formats") if isinstance(offered, dict) else None
    v3 = isinstance(formats, list) and any(name in formats for name in ("corthex-hub/0.3", "corthex-hub/0.4"))
    h.companion("records").remember_server(home, url, v3, h)


def push_job(args, home, env, h, client_factory=None):
    """API-136 push --job: the push of a repository's push job, by the contract guide's table (SPEC-193).

    It pushes the checkout's own project from the session's environment, sends no outbox, reads no agent to-do
    and never makes a first push or replaces a held commit, so the job passes on 0 and fails on 1.
    """
    transport = h.companion("transport")
    if not h.environment_mode(home):
        return outcome("push", "", {"outcome": "refused", "failure": JOB_DEVICE})
    own, project, _ = h.select_projects(home, [], None)[0]
    if project is None:
        return outcome("push", "", {"outcome": "refused", "failure": "no project in this checkout"})
    named = getattr(args, "url", None)
    url = named or env.get("CORTHEX_NEXUS_URL")
    missing, local = [], False
    if not isinstance(url, str) or not url.strip():
        missing.append("CORTHEX_NEXUS_URL")
    else:
        try:
            local = transport.Client(url, {}, version=h.VERSION).local
        except ValueError:
            return outcome("push", own, {"outcome": "refused", "failure": "the address in " + ("--url" if named else "CORTHEX_NEXUS_URL") + " is invalid"})
    if not local:
        missing += [key for key in TOKEN if not env.get(key)]
    if missing:
        # A secret that is not set, as in a fork: the job passes and names what is missing, never a value.
        return outcome("push", own, {"outcome": "done", "answer": {"sent": False, "why": "not-set", "missing": missing}})
    try:
        client_env = transport_env(home, url, env, h)
    except transport.AuthHeaderError:
        return outcome("push", own, {"outcome": "refused", "failure": "auth_headers must be cf-access or nexus-agent"})
    if args.dry_run:
        try:
            snapshot = h.make_snapshot(project, h.load_status(home, own), home=home)
        except ValueError as error:
            return outcome("push", own, {"outcome": "refused", "failure": str(error)})
        h.save_snapshot(home, snapshot)
        return outcome("push", own, {"outcome": "done", "answer": {
            "bytes": len(h.dump(snapshot, compact=True).encode("utf8")), "summary": snapshot["summary"],
            "pictures": [{"part": p["part"], "stage": p["stage"]} for p in snapshot["pictures"]], "left_out": snapshot["left_out"],
            "held_commit": "checked when sent", "first_push": "checked when sent"}})
    try:
        client = (client_factory or transport.Client)(url, client_env, version=h.VERSION)
    except transport.AuthHeaderError:
        return outcome("push", own, {"outcome": "refused", "failure": "auth_headers must be cf-access or nexus-agent"})
    except ValueError:
        return outcome("push", own, {"outcome": "refused", "failure": "the NEXUS address is invalid"})
    held = client.call("GET", "/api/snapshots/" + own + "/held")
    problem = held.get("problem") or {}
    if held["outcome"] != "done":
        if problem.get("code") == "project_not_found":
            # The first push waits for the user's yes in a session (SPEC-111).
            return outcome("push", own, {"outcome": "done", "answer": {"sent": False, "why": "first-push-waits"}})
        if not problem.get("code") and held.get("failure") == "HTTP 404":
            return outcome("push", own, {"outcome": "refused", "failure": "the server needs the 0.2 release"})
        return outcome("push", own, held)
    answer = held.get("answer") or {}
    # 0.6.0: the newest format that the server lists; a commit held in an older one goes again once (API-243).
    formats = h.companion("snapshot03")
    # NEXUS v3: status builds a checkpoint's link offline from this device's record of the server.
    note_server_formats(home, url, answer, h)
    try:
        snapshot = h.make_snapshot(project, h.load_status(home, own), home=home, offered=answer, negotiate=True)
    except ValueError as error:
        return outcome("push", own, {"outcome": "refused", "failure": str(error)})
    h.save_snapshot(home, snapshot)
    current = answer.get("default_commit")
    incoming = snapshot.get("repos", {}).get(".", {}).get("default", {}).get("commit")
    if (isinstance(current, str) and COMMIT.fullmatch(current) and isinstance(incoming, str) and
            (incoming == current and not formats.completes(answer, snapshot["schema"]) or
             incoming != current and h.git(project.root, "cat-file", "-t", current) == "commit" and
             h.run_git(project.root, ["merge-base", "--is-ancestor", incoming, current]) is not None)):
        # The agent's push, or a later commit's job, stored this commit or a newer one.
        return outcome("push", own, {"outcome": "done", "answer": {"sent": False, "why": "already-held"}})
    failure = commit_replacement(snapshot, answer, project, False, h)
    if failure:
        named_both = isinstance(current, str) and COMMIT.fullmatch(current) and isinstance(incoming, str)
        return outcome("push", own, {"outcome": "refused", "failure": JOB_NEITHER % (current, incoming) if named_both else failure})
    value = client.call("POST", "/api/snapshots", snapshot)
    if value["outcome"] == "done":
        value = {"outcome": "done", "answer": {"sent": True, "pushed": value.get("answer")}}
    elif value.get("failure") == "no service token":
        value = dict(value, outcome="refused", failure="no service token: set CORTHEX_NEXUS_CLIENT_ID and CORTHEX_NEXUS_CLIENT_SECRET")
    return outcome("push", own, value)


def where(args, home, env, h):
    """Where the address and the push list come from: the profile, or a session's environment (SPEC-192)."""
    url = getattr(args, "url", None)
    if h.environment_mode(home):
        listed = [x.strip() for x in (env.get("CORTHEX_NEXUS_PUSH") or "").split(",") if x.strip()]
        return SimpleNamespace(source="environment", allowed=listed, push="CORTHEX_NEXUS_PUSH", url=url or env.get("CORTHEX_NEXUS_URL"),
                               url_name="CORTHEX_NEXUS_URL", remarks=[], own=h.select_projects(home, [], None)[0])
    profile = h.profile_of(home)
    config = profile.get("nexus") if isinstance(profile.get("nexus"), dict) else {}
    allowed = config.get("push") if isinstance(config.get("push"), list) else []
    # A variable left in a shell never widens what a device with a profile sends.
    ignored = ["push-variable-ignored"] if (env.get("CORTHEX_NEXUS_PUSH") or "").strip() else []
    return SimpleNamespace(source="profile", allowed=allowed, push="nexus.push", url=url or env.get("CORTHEX_NEXUS_URL") or config.get("url"),
                           url_name="CORTHEX_NEXUS_URL" if not url and env.get("CORTHEX_NEXUS_URL") else "nexus.url", remarks=ignored, own=None)


def project_checkout(name, home, h, place):
    """(the project's checkout on this device or None, why not), from the list of projects or the current folder."""
    if place.source == "environment":
        own, project, _ = place.own
        if project is None or name != own:
            return None, "no project in this checkout" if project is None else "not this checkout's project: the checkout holds %s, not %s" % (own, name)
        return project, None
    _, project, failure = h.select_projects(home, [name])[0]
    if project is None:
        here = h.select_projects(home, [], None)[0]
        project = here[1] if here[0] == name else None
    return project, failure


def can_send(args, home, env, h, place):
    """API-179: whether the session can send for the project, by the names of what is missing (SPEC-190)."""
    name = args.project
    project, failure = project_checkout(name, home, h, place)
    if project is None:
        return outcome("can-send", name, {"outcome": "refused", "failure": failure})
    missing, local = [], False
    try:
        if not isinstance(place.url, str) or not place.url.strip():
            raise ValueError("no NEXUS address")
        local = h.companion("transport").Client(place.url, {}, version=h.VERSION).local
    except ValueError:
        missing.append(place.url_name)
    try:
        transport_env(home, place.url, env, h)
    except h.companion("transport").AuthHeaderError:
        missing.append("CORTHEX_NEXUS_AUTH_HEADERS or nexus.auth_headers")
    if name not in place.allowed:
        missing.append(place.push)
    if not local:
        missing += [key for key in TOKEN if not env.get(key)]
    answer = {"can_send": not missing, "missing": missing,
              "expected": project.settings.get("on_nexus") is True or name in place.allowed, "source": place.source}
    return outcome("can-send", name, {"outcome": "done", "answer": answer})


def reads_file(home, project):
    """TBL-125's file, reads/<project>.json under the hub's folder, or None where a link would lead elsewhere."""
    folder = Path(home) / ".corthex" / "hub" / "reads"
    path = folder / (project + ".json")
    return None if folder.is_symlink() or path.is_symlink() else path


def session_reads(home, project, boxes):
    """The session reads, the newest first, or None when the file is missing or not valid (the contract's SessionReads)."""
    path = reads_file(home, project)
    try:
        data = json.loads(path.read_text(encoding="utf8")) if path is not None else None
    except (OSError, ValueError):
        return None
    if not (isinstance(data, dict) and set(data) == {"format", "project", "reads"} and type(data["format"]) is int and
            data["format"] == 1 and data["project"] == project and isinstance(data["reads"], list)):
        return None
    for entry in data["reads"]:
        if not (isinstance(entry, dict) and "at" in entry and not set(entry) - {"session", "at"} and isinstance(entry["at"], str) and
                TIME.fullmatch(entry["at"]) and boxes.timestamp(entry["at"]) is not None and
                ("session" not in entry or isinstance(entry["session"], str) and SESSION.fullmatch(entry["session"]))):
            return None
    return data["reads"]


def last_read(reads, session):
    """The session's kept time; sessions without a label share the entry that names none."""
    return next((entry["at"] for entry in reads or () if entry.get("session") == session), None)


def read_due(reads, session, now, boxes):
    """SPEC-191: due when nothing is kept for the session, or its time is more than a day old or more than an hour ahead."""
    at = last_read(reads, session)
    if at is None:
        return True
    stamp = boxes.timestamp(at)
    return now - stamp > DAY or stamp - now > HOUR


def keep_read(home, project, session, at, boxes):
    """Keep an answered read's time for the session through a temporary file and a move, without a lock (TBL-125).

    An entry goes 7 days after its time. Of two hubs that write at once one entry may be lost, and that
    session then reads once more.
    """
    path, now = reads_file(home, project), time.time()
    if path is None or not (isinstance(at, str) and TIME.fullmatch(at) and boxes.timestamp(at) is not None):
        return
    others = [entry for entry in session_reads(home, project, boxes) or ()
              if entry.get("session") != session and now - boxes.timestamp(entry["at"]) <= WEEK]
    mine = {"at": at} if session is None else {"session": session, "at": at}
    try:
        boxes.atomic(path, {"format": 1, "project": project, "reads": sorted([mine] + others, key=lambda entry: entry["at"], reverse=True)})
    except OSError:
        pass


def new_entries(answer, since, boxes):
    """API-138: each list's IDs whose time is at or after since, all of them when since is null (SPEC-191)."""
    start = boxes.timestamp(since) if since is not None else None
    new = {}
    for key, field in SINCE:
        listed = answer.get(key) if isinstance(answer.get(key), dict) else {}
        new[key] = []
        for entry in listed.get("entries") if isinstance(listed.get("entries"), list) else ():
            if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
                continue
            when = entry.get("withdrawn_at") if key == "checkpoints" and entry.get("state") == "withdrawn" else entry.get(field)
            stamp = boxes.timestamp(when) if isinstance(when, str) else None
            # An entry whose time cannot be read is told rather than hidden.
            if start is None or stamp is None or stamp >= start:
                new[key].append(entry["id"])
    return new


def read_todo(client, home, project, session, kept, boxes):
    """Read the agent to-do, keep the answer's read_at for the session, and say what is new since its read before."""
    value = client.call("GET", "/api/spaces/" + project + "/todo", session=session)
    if (value.get("problem") or {}).get("code") == "space_not_found":
        return {"outcome": "done", "answer": {"comments": {"total": 0, "entries": []}, "discrepancies": {"total": 0, "entries": []}, "reflections": {"total": 0, "entries": []}, "checkpoints": {"total": 0, "entries": []}, "waiting_for_user": 0, "taken": 0},
                "read": True, "since": kept, "new": {key: [] for key, _ in SINCE}}
    if value["outcome"] != "done" or not isinstance(value.get("answer"), dict):
        return value
    answer = value["answer"]
    if "read_at" not in answer:
        # A server of before the design revision records no read, so nothing is kept (How versions meet).
        return dict(value, read=True, since=None, new=None, remarks=["server-older"])
    keep_read(home, project, session, answer["read_at"], boxes)
    return dict(value, read=True, since=kept, new=new_entries(answer, kept, boxes))


def comment_stage(client, lease, project, comment, read):
    """The part and stage of the comment that a reply asks again on, from the to-do or else from the server."""
    listed = ((read.get("answer") or {}).get("comments") or {}).get("entries")
    found = next((entry for entry in listed if isinstance(entry, dict) and entry.get("id") == comment), None) if isinstance(listed, list) else None
    if found is None:
        lease.renew()
        shown = client.call("GET", "/api/spaces/" + project + "/comments/" + comment)
        found = shown.get("answer") if shown["outcome"] == "done" else None
    if (not isinstance(found, dict) or found.get("stage") not in ALL_STAGE_KEYS or not isinstance(found.get("part"), str) or
            len(found["part"]) > 100 or not PART.fullmatch(found["part"])):
        return None
    return found["part"], found["stage"]


def keepable(pending):
    """A write that can wait in the outbox: a reply whose thing to look at first is its stage needs that stage first."""
    return None if pending is not None and pending["body"].get("look_first") == "stage" else pending


def old_form(body):
    """How versions meet: a checkpoint request for a server of before, whose text's last line is the thing to look at first."""
    body = dict(body)
    body["text"] = body["text"] + "\n" + body.pop("look_first")
    return body


class Forms:
    """The form in which the outbox sends a checkpoint request: the one that the server takes (How versions meet).

    A read of the agent to-do comes before every checkpoint request, and only a server of the revision names
    read_at in its answer. A request sent at once takes its form from the read before it (ask_checkpoint). One
    that waited in the outbox, in the new form, gets a read of its own at the next contact, once for the command,
    with the request's session; that read keeps nothing for the session, whose next read still says all that came
    in since its read before. A read without an answer leaves the request waiting, and a refusal is its answer.
    """

    def __init__(self, client, project):
        self.client, self.project, self.older = client, project, None

    def __call__(self, data, lease):
        body = data["body"]
        if body.get("asks") != "checkpoint" or "look_first" not in body:
            return body, None
        if self.older is None:
            read = self.client.call("GET", "/api/spaces/" + self.project + "/todo", session=data["session"])
            lease.renew()
            if read["outcome"] != "done":
                return None, read
            self.older = "read_at" not in read["answer"]
        return (old_form(body) if self.older else body), None


def said(form, replied):
    """The remarks of what the outbox did otherwise than the command line says: the old form, a reply in a request's place."""
    return (["server-older"] if form is not None and form.older else []) + (["sent-as-reply"] if replied else [])


def ask_checkpoint(box, client, lease, home, name, session, pending, kept, boxes, origin, form):
    """Send a checkpoint request after the outbox and a read of the to-do, or hold it back once (SPEC-191, SPEC-197).

    Returns the outcome, the outbox's counts and the remarks. When the read gets no answer the request waits
    in the outbox in the new form, as any write does; a reply that names its stage then cannot, and nothing is
    kept. The read tells form the form that this server takes, for the request and for any that waits.
    """
    stats, _ = box.drain(client, lease, form=form)
    replied = bool(box.replies)
    unresolved = keepable(pending) is None
    if stats["waiting"]:
        if unresolved:
            return {"outcome": "failed", "failure": UNKNOWN_STAGE}, stats, said(form, replied)
        box.save(pending, None, lease, count_attempt=False)
        stats["waiting"] = len(box.files())
        return {"outcome": "kept", "failure": "an earlier outbox write is waiting"}, stats, said(form, replied)
    lease.renew()
    read = read_todo(client, home, name, session, kept, boxes)
    if read["outcome"] != "done" and not read.get("retry"):
        # The server answered the read with a refusal: the request is not sent, and not kept.
        return {"outcome": read["outcome"], "problem": read.get("problem"), "failure": read.get("failure")}, stats, said(form, replied)
    if read["outcome"] != "done":
        if unresolved:
            return {"outcome": "failed", "failure": UNKNOWN_STAGE}, stats, said(form, replied)
        box.save(pending, read, lease, count_attempt=False)
        stats["waiting"] = len(box.files())
        return {"outcome": "kept", "failure": boxes.failure_of(read)}, stats, said(form, replied)
    form.older = "server-older" in (read.get("remarks") or ())
    if read.get("new") and any(read["new"].values()):
        return {"outcome": "refused", "failure": READ_FIRST, "new": read["new"]}, stats, said(form, replied)
    body = dict(pending["body"])
    if unresolved:
        where = comment_stage(client, lease, name, pending["path"].split("/")[-2], read)
        if where is None:
            return {"outcome": "failed", "failure": UNKNOWN_STAGE}, stats, said(form, replied)
        body["look_first"] = origin + "/p/" + name + "/" + (where[0] or "_") + "/" + where[1]
    pending = dict(pending, body=body)
    box.save(pending, None, lease, count_attempt=False)
    sent, _ = box.drain(client, lease, form=form)
    stats = {"sent": stats["sent"] + sent["sent"], "dropped": stats["dropped"] + sent["dropped"], "waiting": sent["waiting"],
             "notices": stats["notices"] + sent["notices"]}
    value = box.attempts.get(box.replies.get(pending["write"], pending["write"]))
    if value is None:
        value = {"outcome": "kept", "failure": "an earlier outbox write is waiting"}
    elif value.get("retry"):
        value = dict(value, outcome="kept")
    return value, stats, said(form, replied or bool(box.replies))


def execute(args, home, api, env=None, client_factory=None):
    h = SimpleNamespace(**api)
    env = os.environ if env is None else env
    session = validate(args, env, h)
    transport, boxes = h.companion("transport"), h.companion("outbox")
    command = args.command
    if command == "push" and getattr(args, "job", False):
        return scrub([push_job(args, home, env, h, client_factory)], home, env, h)
    place = where(args, home, env, h)
    if command == "can-send":
        return scrub([can_send(args, home, env, h, place)], home, env, h)
    allowed = place.allowed
    raw_names = args.project if isinstance(args.project, list) else [args.project]
    names = raw_names or allowed
    if place.source == "environment":
        own = place.own[0] if place.own[1] is not None else None
        if not raw_names and own is None:
            return [outcome(command, "", {"outcome": "refused", "failure": "no project in this checkout"})]
        names = raw_names or [own]
    elif command == "outbox" and not raw_names:
        root = Path(home) / ".corthex" / "hub" / "outbox"
        names = sorted(x.name for x in root.iterdir() if x.is_dir() and h.NAME.fullmatch(x.name)) if root.is_dir() else []
    if any(not isinstance(name, str) or len(name) > 100 or not h.NAME.fullmatch(name) for name in names):
        raise CommandLine("a project name uses lowercase letters, digits and hyphens")
    if not names and command == "push":
        return [outcome(command, "", {"outcome": "refused", "failure": "no project is listed in nexus.push"})]
    # NEXUS v3: a proposal's source path is checked against the project's checkout and settings before anything goes.
    checkout = None
    if command in ("comment", "propose"):
        checkout, reason = project_checkout(names[0], home, h, place)
        if command == "propose" and args.source_file and checkout is None:
            raise CommandLine("--source-file needs the project's checkout on this device, to check the file's path: " + reason)
        args = argparse.Namespace(**vars(args))
        args.stage = route_stage(args.stage, command, checkout, home, h)
    request = write_request(args, names[0], home, env, h, place.url, checkout) if command in WRITES else None
    asks_checkpoint = request is not None and request[2].get("asks") == "checkpoint"
    reaches = not (command == "outbox" and not args.send)
    remarks = place.remarks if reaches else []
    client, setup_failure = None, None
    if reaches:
        try:
            base = place.url
            if not isinstance(base, str) or not base:
                raise ValueError("no NEXUS address")
            client = (client_factory or transport.Client)(base, transport_env(home, base, env, h), version=h.VERSION)
        except transport.AuthHeaderError:
            setup_failure = "auth_headers must be cf-access or nexus-agent"
        except ValueError:
            setup_failure = "no NEXUS address, or the configured address is invalid"
    rows = []
    for name in names:
        stats = {"sent": 0, "dropped": 0, "waiting": 0}
        if place.source == "environment" and name != place.own[0]:
            failure = ("no project in this checkout" if place.own[1] is None else
                       "not this checkout's project: the checkout holds %s, not %s" % (place.own[0], name))
            rows.append(outcome(command, name, {"outcome": "refused", "failure": failure})); continue
        # In a session's environment every command that reaches the server needs the push list, removal too.
        if reaches and (command != "remove" or place.source == "environment") and name not in allowed:
            rows.append(outcome(command, name, {"outcome": "refused", "failure": "not in " + place.push}, remarks=remarks)); continue
        pending = None
        try:
            box = boxes.Outbox(home, name)
        except (ValueError, OSError):
            value = {"outcome": "failed", "failure": "outbox unavailable"}
            if command in WRITES and request[2].get("look_first") != "stage":
                pending = boxes.new_write(name, request[0], request[1], session, request[2])
                value.update(failure="write lost: outbox could not be written", recovery=pending)
            rows.append(outcome(command, name, value, stats, remarks))
            continue
        if command in WRITES:
            pending = box.make(request[0], request[1], session, request[2])
        project = None
        if command == "push":
            selected = h.select_projects(home, [name])[0]
            if selected[1] is None:
                rows.append(outcome(command, name, {"outcome": "refused", "failure": selected[2]}, remarks=remarks)); continue
            project = selected[1]
            if args.dry_run:
                if setup_failure:
                    rows.append(outcome(command, name, {"outcome": "refused", "failure": setup_failure}, remarks=remarks)); continue
                try:
                    snapshot = h.make_snapshot(project, h.load_status(home, name), home=home)
                except ValueError as error:
                    rows.append(outcome(command, name, {"outcome": "refused", "failure": str(error)}, remarks=remarks)); continue
                h.save_snapshot(home, snapshot)
                answer = {"bytes": len(h.dump(snapshot, compact=True).encode("utf8")), "summary": snapshot["summary"],
                    "pictures": [{"part": p["part"], "stage": p["stage"]} for p in snapshot["pictures"]], "left_out": snapshot["left_out"],
                    "held_commit": "checked when sent", "first_push": "checked when sent"}
                rows.append(outcome(command, name, {"outcome": "done", "answer": answer}, remarks=remarks)); continue
        kept, extra = None, []
        if command == "todo" or asks_checkpoint:
            reads = session_reads(home, name, boxes)
            kept = last_read(reads, session)
            if command == "todo" and getattr(args, "if_due", False) and not read_due(reads, session, time.time(), boxes):
                # Not due: no server and no outbox (SPEC-191).
                rows.append(outcome(command, name, {"outcome": "done", "read": False, "since": kept}, remarks=remarks)); continue
        value = None
        form = Forms(client, name) if client is not None else None
        try:
            with box.lease() as lease:
                if asks_checkpoint and client is not None:
                    value, stats, extra = ask_checkpoint(box, client, lease, home, name, session, pending, kept, boxes, place.url.rstrip("/"), form)
                elif asks_checkpoint and keepable(pending) is None:
                    # A reply that names its stage as the thing to look at first cannot wait unresolved.
                    value = {"outcome": "failed", "failure": setup_failure}
                if value is None and pending is not None:
                    # Publish the original ID before any send; this command
                    # then uses exactly the same ordered drain as a retry.
                    box.save(pending, {"failure": setup_failure} if setup_failure else None, lease, count_attempt=False)
                if value is None and command != "remove":
                    stats, waiting = box.drain(client, lease, send=client is not None and not (command == "outbox" and not args.send), form=form)
                    extra = said(form, bool(box.replies))
                else:
                    waiting = []
                if value is not None:
                    pass
                elif command == "outbox":
                    value = {"outcome": "done", "answer": {"writes": waiting}}
                    if args.send and setup_failure:
                        value = {"outcome": "failed", "answer": {"writes": waiting}, "failure": setup_failure}
                    elif args.send and stats["waiting"]:
                        value = {"outcome": "kept", "answer": {"writes": waiting}, "failure": waiting[0].get("failure")}
                elif command in WRITES:
                    value = box.attempts.get(pending["write"])
                    if value is None:
                        value = {"outcome": "kept", "failure": setup_failure or "an earlier outbox write is waiting"}
                    elif value.get("retry"):
                        value = dict(value, outcome="kept")
                elif setup_failure:
                    value = {"outcome": "refused" if command == "push" else "failed", "failure": setup_failure}
                elif command == "push":
                    lease.renew()
                    held = client.call("GET", "/api/snapshots/" + name + "/held")
                    problem = held.get("problem") or {}
                    if held["outcome"] != "done" and problem.get("code") != "project_not_found":
                        value = held if problem.get("code") else {"outcome": "refused", "failure": "the server needs the 0.2 release"} if held.get("failure") == "HTTP 404" else held
                        if value.get("failure") == "no service token":
                            value = dict(value, outcome="refused", failure="no service token: set CORTHEX_NEXUS_CLIENT_ID and CORTHEX_NEXUS_CLIENT_SECRET")
                    elif problem.get("code") == "project_not_found" and not getattr(args, "first", False):
                        # The server holds no such project, also after a removal: its first push waits for the user's yes.
                        value = {"outcome": "refused", "failure": FIRST_PUSH}
                    else:
                        # First pushes in the current layout require an explicit 0.4 advertisement in the
                        # project_not_found Problem Details; legacy first pushes keep their old 0.2 contract.
                        first = held["outcome"] != "done"
                        offered = problem if first else held.get("answer")
                        if not first or isinstance(problem.get("formats"), list):
                            note_server_formats(home, place.url, offered, h)
                        try:
                            snapshot = h.make_snapshot(project, h.load_status(home, name), home=home,
                                                       offered=offered, negotiate=True, first=first)
                        except ValueError as error:
                            value = {"outcome": "refused", "failure": str(error)}
                        else:
                            h.save_snapshot(home, snapshot)
                            failure = commit_replacement(snapshot, held.get("answer") or {}, project, args.replace_held, h)
                            if failure:
                                value = {"outcome": "refused", "failure": failure}
                            else:
                                lease.renew()
                                value = client.call("POST", "/api/snapshots", snapshot)
                elif command == "remove":
                    # 0.4.0: remove sends no removal. It reads the project's data and gives the address of its
                    # panel, where the user removes the project under their own sign-in (SPEC-115, SPEC-202).
                    lease.renew()
                    value = client.call("GET", "/api/spaces/" + name + "/data")
                    code = (value.get("problem") or {}).get("code")
                    if code == "not_found" or value.get("failure") == "HTTP 404":
                        # How versions meet: a server of before has no project's data; its dry run shows what a removal deletes.
                        lease.renew()
                        value = dict(client.call("GET", "/api/snapshots/" + name + "/removal"), remarks=["server-older"])
                        code = (value.get("problem") or {}).get("code")
                    if code == "project_not_found":
                        value = {"outcome": "done", "answer": {"nothing_to_remove": True}, "remarks": value.get("remarks")}
                    elif value["outcome"] == "done" and "server-older" not in (value.get("remarks") or ()):
                        value = dict(value, address=place.url.rstrip("/") + "/p/" + name + "#data")
                elif command == "todo":
                    value = read_todo(client, home, name, session, kept, boxes)
                    todo = value.get("answer") if value.get("outcome") == "done" else None
                    if isinstance(todo, dict) and "read_at" in todo:
                        # NEXUS v3's to-do always has steps and v2's never has; status builds its links from this record.
                        h.companion("records").remember_server(home, place.url, "steps" in todo, h)
                elif command == "show":
                    kind = {"c": "comments", "p": "proposals", "e": "edits", "k": "checkpoints"}[args.entry[1]]
                    value = client.call("GET", "/api/spaces/" + name + "/" + kind + "/" + args.entry)
                else:
                    value = client.call("POST" if command == "claim" else "DELETE", "/api/spaces/" + name + "/claims/" + args.entry, session=session)
        except boxes.Busy:
            failure = "another hub is sending this project's outbox"
            value = interrupted(box, pending, value, failure, stats)
        except boxes.Lost:
            failure = "the outbox lock was taken over"
            value = interrupted(box, pending, value, failure, stats)
        except (OSError, ValueError):
            value = interrupted(box, pending, value, "outbox cleanup failed" if value is not None else "outbox unavailable", stats)
        # Lease release can itself fail. Publish exactly one outcome only
        # after that cleanup has either completed or been handled above.
        if command == "todo" and "since" not in value:
            value = dict(value, since=kept)
        rows.append(outcome(command, name, value, stats, remarks + extra))
    return scrub(rows, home, env, h)


def interrupted(box, pending, value, failure, stats):
    if value is not None:
        return dict(value, failure=failure)
    if pending is not None:
        # The write as the outbox holds it: a request with its stage's address in place of stage, or the reply
        # that took the request's place on the stage's open one (SPEC-197), whose answer stands for the request's.
        # Recovery neither restores the request nor sends it again, which would make another reply.
        write = box.replies.get(pending["write"], pending["write"])
        remarks = ["sent-as-reply"] if write != pending["write"] else []
        pending = keepable(box.held.get(write, pending))
        if pending is not None:
            attempt = box.attempts.get(write)
            if attempt is not None and not attempt.get("retry"):
                return dict(attempt, failure=failure, remarks=remarks)
            return dict(recover(box, pending, failure, stats), remarks=remarks)
    return {"outcome": "failed", "failure": failure}


def recover(box, pending, failure, stats):
    """Unique-append recovery cannot mutate a new lease holder's file."""
    try:
        box.save(pending, {"failure": failure}, None, count_attempt=False)
        stats["waiting"] = len(box.files())
        return {"outcome": "kept", "failure": failure}
    except (OSError, ValueError, RuntimeError):
        return {"outcome": "failed", "failure": "write lost from outbox; server receipt unconfirmed", "recovery": pending}


def emit(args, rows, h):
    for row in rows:
        if args.json:
            h.say(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
        else:
            h.say((row["project"] or "project") + ": " + row["command"] + " " + row["outcome"])
            if row["failure"]:
                h.say("  " + row["failure"])
                if row["failure"] in NOTES:
                    h.say("  " + NOTES[row["failure"]])
            if row["problem"]:
                h.say("  " + h.one_line(row["problem"].get("code", "refused")) + ": " + h.one_line(row["problem"].get("detail", ""), 300))
            if row["answer"]:
                h.say(json.dumps(row["answer"], ensure_ascii=False, indent=2))
            if row["command"] == "todo":
                h.say("  read: " + ("yes" if row["read"] else "no"))
                if row["since"]:
                    h.say("  since: " + row["since"])
                if row["new"] is not None:
                    h.say("  new: " + json.dumps(row["new"], ensure_ascii=False))
            elif row.get("new") is not None:
                # A checkpoint request held back names what came in since the session's read before.
                h.say("  new: " + json.dumps(row["new"], ensure_ascii=False))
            if row.get("address"):
                h.say("  address: " + row["address"])
            if row["command"] == "remove" and row["outcome"] == "done":
                h.say("  " + (NOTHING_TO_REMOVE if (row["answer"] or {}).get("nothing_to_remove") else
                              REMOVE_OLDER if "server-older" in (row.get("remarks") or ()) else REMOVE_HERE))
            for remark in row.get("remarks") or ():
                h.say("  " + remark + ": " + REMARKS.get(remark, ""))
            if "recovery" in row:
                h.say("  Recovery copy for the calling agent, once; keep it in this session, never a log:")
                h.say(json.dumps(row["recovery"], ensure_ascii=False, indent=2))
            if any(row["outbox"].get(key) for key in ("sent", "dropped", "waiting")):
                h.say("  outbox: " + json.dumps(row["outbox"], ensure_ascii=False))
    return 3 if any(r["outcome"] == "kept" for r in rows) else 1 if any(r["outcome"] in ("failed", "refused") for r in rows) else 0


def configure(top, commands, existing, h):
    def common(parser, session=False):
        parser.add_argument("--url")
        if session:
            parser.add_argument("--session", help="session name (or set CORTHEX_NEXUS_SESSION)")
        parser.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    def text(parser, name, required=False):
        choice = parser.add_mutually_exclusive_group(required=required)
        choice.add_argument("--" + name)
        choice.add_argument("--" + name + "-file")
    top.add_argument("--json", action="store_true", default=False)
    for parser in existing.values():
        parser.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    existing["push"].add_argument("--replace-held", action="store_true")
    existing["push"].add_argument("--first", action="store_true", help="allow the project's first push, after the user's yes for it")
    existing["push"].add_argument("--job", action="store_true", help="a repository's push job: push the checkout's own project from the environment, only a newer commit")
    status = existing["status"]
    for name in ("part", "by", "where", "nexus"):
        status.add_argument("--" + name, default="" if name == "part" else None)
    status.add_argument("--repository", action="store_true")
    sendable = commands.add_parser("can-send", help="say whether this session can send for a project, without contacting the server")
    sendable.add_argument("project")
    sendable.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    for name in ("todo", "comment", "reply", "answered", "decide", "propose", "withdraw", "reflect", "record", "show", "claim", "release", "outbox"):
        parser = commands.add_parser(name)
        parser.add_argument("project", nargs="*" if name == "outbox" else None)
        common(parser, name in SESSION_REQUIRED or name == "todo")
        if name in ("reply", "answered", "decide", "withdraw", "reflect", "record", "show", "claim", "release"):
            parser.add_argument("entry")
        if name in ("comment", "propose"):
            parser.add_argument("--part", default="")
            parser.add_argument("--stage", required=True, choices=ALL_STAGE_KEYS if name == "comment" else PICTURE_STAGES + LEGACY_PICTURE_STAGES)
            parser.add_argument("--item", action="append" if name == "propose" else "store", required=name == "propose")
            parser.add_argument("--commit")
            if name == "comment":
                parser.add_argument("--discrepancy")
        if name in ("comment", "reply", "decide"):
            text(parser, "text", required=name != "decide")
        if name in ("comment", "reply"):
            parser.add_argument("--asks", choices=ASKS)
            parser.add_argument("--look-first", help="with --asks checkpoint: an item's trace ID, an https address, or the word stage for the stage's page")
        if name == "comment":
            parser.add_argument("--quote")
        if name == "decide":
            parser.add_argument("--link", required=True)
            parser.add_argument("--evidence-source-kind")
            parser.add_argument("--evidence-location")
            text(parser, "evidence-text")
            parser.add_argument("--evidence-at")
        if name == "propose":
            parser.add_argument("--adds", nargs="*", default=[])
            text(parser, "reason", True); text(parser, "change", True)
            parser.add_argument("--source-file")
            parser.add_argument("--source-path", help="with --source-file outside the project's checkout: the file's path in the repository")
            target = parser.add_mutually_exclusive_group()
            target.add_argument("--comment")
            target.add_argument("--discrepancy")
        if name in ("reflect", "record"):
            parser.add_argument("event", choices=("opened", "merged", "closed", "reflected", "needs-user") if name == "reflect" else ("opened", "merged", "closed"))
            parser.add_argument("--pr", required=name == "record")
            if name == "reflect":
                parser.add_argument("--commit")
        if name == "todo":
            parser.add_argument("--if-due", action="store_true", help="read only when the session's last read is more than a day old")
        if name == "outbox":
            parser.add_argument("--send", action="store_true")
