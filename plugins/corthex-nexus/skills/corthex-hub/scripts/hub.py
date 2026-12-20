#!/usr/bin/env python3
"""CORTHEX hub: one page with the stages, checks and trace links of every project.

The 20 commands have --help. Snapshot/build/status work locally. Explicit
server commands use only the configured NEXUS address and permitted projects.
It reads profile/registration/project settings and stage sources; pictures and
repository records come from the fetched default commit. Generated files and
queued writes stay under ~/.corthex/hub/. Status may write repository stage
records, and never commits, pushes Git or opens a PR. Standard library only.
"""

import argparse
import importlib.util
import bisect
import csv
import html
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

VERSION = "0.12.1"
SCHEMA = "corthex-hub/0.4"
LEGACY_SCHEMA = "corthex-hub/0.2"
PAGE_SCHEMA = "corthex-hub-page/0.3"
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "hub.html"
PLACEHOLDER = "__CORTHEX_HUB_DATA__"
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")

# The stage contract of the `corthex` skill: key, name, default source, the ID
# kinds the stage creates, and whether the hub reads the stage's files for IDs.
# tests/test_hub.py keeps this table equal to references/stage-contract.md.
LEGACY_STAGES = (
    ("01-domain", "Domain discovery", "docs/01-domain/", ("context", "term"), True),
    ("02-prd", "PRD", "docs/02-prd/requirements.md", ("requirement", "policy"), True),
    ("03-user-flow", "User flow", "docs/03-user-flow/", ("flow",), True),
    ("04-functional-spec", "Functional spec", "docs/04-functional-spec/spec.md", ("spec",), True),
    ("05-erd", "ERD", "db/schema.sql", ("table",), True),
    ("06-api", "API", "api/openapi.yaml", ("api",), True),
    ("07-sitemap", "Sitemap", "docs/07-sitemap/sitemap.yaml", ("screen",), True),
    ("08-screen-states", "Screen states", "docs/08-screens/", (), True),
    ("09-mockup", "Mockup", "design/base.tokens.json", (), False),
    ("10-wbs", "WBS", "docs/10-wbs/wbs.md", ("task",), True),
    ("11-development", "Development", None, (), False),
    ("12-qa", "QA", "docs/12-qa/", ("test", "bug"), True),
    ("13-presentation", "Presentation", "docs/13-presentation/script.md", ("scene",), True),
)
LEGACY_STAGE_KEYS = tuple(stage[0] for stage in LEGACY_STAGES)
# Order is the position in this table, never parsed from a key.
STAGES = (
    ("brief", "Product brief", "docs/brief/brief.md", ("goal", "metric"), True),
    ("domain", "Domain discovery", "docs/domain/", ("context", "term"), True),
    ("requirements", "Requirements and policies", "docs/requirements/requirements.md", ("requirement", "policy"), True),
    ("user-flow", "User flow", "docs/user-flow/", ("flow",), True),
    ("service-flow", "Service flow", "docs/service-flow/", (), True),
    ("wireframe", "Wireframe", "docs/screens/sitemap.yaml", ("screen",), True),
    ("functional-spec", "Functional spec", "docs/spec/spec.md", ("spec",), True),
    ("erd", "ERD", "db/schema.sql", ("table",), True),
    ("api", "API", "api/openapi.yaml", ("api", "internal_api", "job"), True),
    ("integration", "Integration", "docs/integration/integration.md", (), True),
    ("wbs", "WBS", "docs/wbs/wbs.md", ("task",), True),
    ("mockup", "Mockup", "design/base.tokens.json", (), False),
    ("development", "Development", None, (), False),
    ("qa", "QA", "docs/qa/", ("test", "bug"), True),
    ("presentation", "Presentation", "docs/presentation/script.md", ("scene",), True),
)
STAGE_KEYS = tuple(stage[0] for stage in STAGES)
STAGE_ALIASES = {
    "01-domain": "domain",
    "02-prd": "requirements",
    "03-user-flow": "user-flow",
    "04-functional-spec": "functional-spec",
    "05-erd": "erd",
    "06-api": "api",
    "07-sitemap": "wireframe",
    "08-screen-states": "wireframe",
    "09-mockup": "mockup",
    "10-wbs": "wbs",
    "11-development": "development",
    "12-qa": "qa",
    "13-presentation": "presentation",
}
ALL_STAGE_KEYS = STAGE_KEYS + LEGACY_STAGE_KEYS
STAGE_ORDER = {key: number for number, key in enumerate(STAGE_KEYS, 1)}
POLICY_SOURCE = "docs/requirements/policies.md"
SCREEN_SOURCE = "docs/screens/"


def canonical_stage(key):
    return STAGE_ALIASES.get(key, key) if isinstance(key, str) and key in ALL_STAGE_KEYS else None


class StageLayout:
    """The old table remains a wire contract until all projects have migrated."""

    def __init__(self, legacy):
        self.legacy = legacy
        self.stages = LEGACY_STAGES if legacy else STAGES
        self.keys = LEGACY_STAGE_KEYS if legacy else STAGE_KEYS
        self.defined_in = {kind: row[0] for row in self.stages for kind in row[3]}
        self.requirements = "02-prd" if legacy else "requirements"
        self.spec = "04-functional-spec" if legacy else "functional-spec"
        self.api = "06-api" if legacy else "api"
        self.sitemap = "07-sitemap" if legacy else "wireframe"
        self.screen_docs = "08-screen-states" if legacy else "wireframe"
        self.qa = "12-qa" if legacy else "qa"
        self.policy_source = "docs/02-prd/policies.md" if legacy else POLICY_SOURCE

    def sources(self):
        for row in self.stages:
            yield row, "source"
            if not self.legacy and row[0] == "wireframe":
                yield (row[0], row[1], SCREEN_SOURCE, (), True), "screens"


LEGACY_LAYOUT = StageLayout(True)
CURRENT_LAYOUT = StageLayout(False)

# ID kinds and their default prefixes, in the documented settings order.
KINDS = (
    ("context", "CTX"), ("term", "TERM"), ("requirement", "REQ"), ("policy", "POL"), ("flow", "FL"),
    ("spec", "SPEC"), ("table", "TBL"), ("api", "API"), ("screen", "SCR"),
    ("task", "TASK"), ("test", "TC"), ("bug", "BUG"), ("decision", "DEC"), ("scene", "SCENE"),
    ("goal", "GOAL"), ("metric", "METRIC"), ("internal_api", "IAPI"), ("job", "JOB"),
)
BRIEF_KINDS = {"goal", "metric"}
SERVER_KINDS = frozenset({"internal_api", "job"})
OPERATION_KINDS = ("api", "internal_api")
DEFAULT_SERVER_KINDS = {prefix: kind for kind, prefix in KINDS if kind in SERVER_KINDS}
DEFAULT_SERVER_ID = re.compile(r"(IAPI|JOB)-[0-9]{1,6}")
KIND_NAMES = tuple(kind for kind, _ in KINDS)
# Each item of these kinds names at least one item of the kinds it comes from.
UPSTREAM = {
    "metric": ("goal",),
    "flow": ("requirement",),
    "spec": ("requirement",),
    "table": ("spec",),
    "api": ("spec",),
    "internal_api": ("spec",),
    "job": ("spec",),
    "task": ("spec",),
    "test": ("requirement", "flow", "spec"),
    "bug": ("test", "screen", "spec"),
}
STATES = ("done", "in_progress", "not_started", "skipped")
LEVELS = ("error", "warn", "info")

MAX_FILE_BYTES = 1024 * 1024
MAX_FILES = 400
MAX_ITEMS = 3000
MAX_CHECKS = 2000
MAX_LINKS = 60
MAX_PLACES = 3
MAX_SNAPSHOT_BYTES = 1000 * 1000
TITLE_CHARS = 120
TEXT_CHARS = 300

MARKDOWN = {".md", ".markdown", ".mdx"}
YAML = {".yaml", ".yml"}
TABLES = {".csv": ",", ".tsv": "\t"}
TEXT = MARKDOWN | YAML | set(TABLES) | {".json", ".sql", ".txt", ".mmd", ".mermaid", ".feature", ".rst", ".adoc"}
SKIP_DIRS = {"node_modules", "__pycache__", "venv"}
# The language tag of a translation's name, as in spec.ko.md or spec.pt-BR.md.
LANGUAGE_TAG = re.compile(r"^[a-z]{2}(?:[-_][A-Za-z]{4})?(?:[-_](?:[A-Za-z]{2}|[0-9]{3}))?$")
SECRET_NAME = re.compile(
    r"(?i)(?:^|[._-])(?:secrets?|credentials?|passwords?|passwd|api[-_]?keys?|private[-_]?keys?"
    r"|access[-_]?tokens?|auth[-_]?tokens?)(?:[._-]|$)|\.(?:pem|key|p12|pfx)$"
)
# A key starts a word, so "Task-board-…" in a title or a page address is not one.
SECRET_KEYS = (r"(?<![A-Za-z0-9])(?:sk-[A-Za-z0-9_-]{20,}|(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}"
               r"|xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})|-----BEGIN [A-Z ]*PRIVATE KEY-----")
EMAIL_TEXT = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"


class SecretText:
    """The matches of one pattern, SECRET_KEYS or EMAIL_TEXT, found leftmost first as re.sub finds them.

    0.6.0: a 0.3 page can hold a long run of the characters an address starts with, such as an encoded image.
    Tried at every place in such a run, the pattern takes time that grows with the square of the run's length.
    An address can start only where its run starts, or where the match before it ended, so `fast` tries it
    there and `pattern` is tried once where a match ended: the same matches, in time that grows with the text.
    """

    def __init__(self):
        self.pattern = re.compile(SECRET_KEYS + "|" + EMAIL_TEXT)
        self.fast = re.compile(SECRET_KEYS + r"|(?<![A-Za-z0-9._%+-])" + EMAIL_TEXT)

    def finditer(self, text):
        found = self.fast.search(text)
        while found:
            yield found
            found = self.pattern.match(text, found.end()) or self.fast.search(text, found.end())

    def search(self, text):
        return self.fast.search(text)

    def sub(self, replacement, text):
        """text with each match replaced by replacement, which is plain text."""
        parts, last = [], 0
        for found in self.finditer(text):
            parts += [text[last:found.start()], replacement]
            last = found.end()
        return "".join(parts) + text[last:]


SECRET_TEXT = SecretText()

csv.field_size_limit(max(csv.field_size_limit(), MAX_FILE_BYTES))

PREFIX = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*$")
ALIAS = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME = ALIAS
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[ T][0-9:.+\-Z ]{2,25}[A-Z]{0,5})?$")
STATE = re.compile(r"#([a-z][a-z0-9_-]{0,30})")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(?:`{3,}|~{3,})")
SEPARATOR = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)*\|?\s*$")
CELL_SPLIT = re.compile(r"(?<!\\)\|")
LEAD = re.compile(r"^[\s*_`~\[(]+")
TRAIL = re.compile(r"^[\s\]):：.\-–—·|*_`~]+")
MD_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
TAG = re.compile(r"<[^>]{0,300}>")
MARKUP = re.compile(r"\*\*|__|~~|`")
STRUCK = re.compile(r"~~[^~\n]+~~")
URL = re.compile(r"https?://[^\s<>\"'`|\])]+")
YAML_KEY = re.compile(r"^(\s*)(-\s+)?(\"[^\"]*\"|'[^']*'|[^\s#\"'-][^:#]*?|-[^\s:#][^:#]*?)\s*:(?:\s+(.*))?$")
YAML_ITEM = re.compile(r"^(\s*)-\s+(.*)$")
YAML_COMMENT = re.compile(r"(?:^|\s)#.*$")
JSON_ID = re.compile(r'"id"\s*:\s*"([^"\\]{1,80})"')
# One SQL token: a comment, a string (also N'…', E'…' and $tag$…$tag$), a name (also quoted) or a
# mark. In the first reading a backslash in '…' escapes the next character, as in MySQL, MariaDB,
# Snowflake and Databricks; in the second it is a character, as in PostgreSQL, Oracle, SQL Server
# and SQLite. E'…' always escapes.
SQL_READINGS = tuple((escapes, re.compile(
    r"(?P<comment>--[^\n]*|#(?!\S)[^\n]*|/\*.*?(?:\*/|\Z))"
    r"|(?P<string>[Ee]'(?:[^'\\]|''|\\.)*(?:'|\Z)|[Nn]?'(?:" + quoted + r")*(?:'|\Z)"
    r"|\$(?P<tag>[A-Za-z_]\w*|)\$.*?(?:\$(?P=tag)\$|\Z))"
    r"|(?P<name>\"(?:[^\"]|\"\")*(?:\"|\Z)|`(?:[^`]|``)*(?:`|\Z)|\[[^\]\n]*\]|[A-Za-z_@][\w$@#]*)"
    r"|(?P<number>[0-9]+(?:\.[0-9]+)?)"
    r"|(?P<mark>\S)",
    re.S,
)) for escapes, quoted in ((True, r"[^'\\]|''|\\."), (False, r"[^']|''")))
SQL_ESCAPE = re.compile(r"''|\\(.)", re.S)
SQL_ESCAPES = {"n": "\n", "r": "\r", "t": "\t"}
# A line that ends a statement: SQL Server's `GO` or Oracle's `/`.
SQL_END_LINE = re.compile(r"^\s*(?:GO(?:\s+\d+)?|/)\s*(?:--.*)?$", re.I)
SQL_EXTENDED_PROPERTY = ("sp_addextendedproperty", "sp_updateextendedproperty")
SQL_PROPERTY_ARGS = ("name", "value", "level0type", "level0name", "level1type", "level1name", "level2type", "level2name")
GITHUB = re.compile(
    r"^(?:https://(?:[^@/\s]+@)?github\.com/|ssh://git@github\.com/|git@github\.com:)"
    r"([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$"
)
METHODS = {"get", "put", "post", "delete", "patch", "options", "head", "trace", "query"}

# Column and property names, compared after norm(). The first title column wins.
TITLE_NAMES = (
    "title", "name", "item", "requirement", "behaviour", "behavior", "task", "case", "term",
    "message", "decision", "summary", "screen name", "제목", "이름", "항목", "요구사항", "기능명",
    "화면명", "용어", "작업", "케이스", "장면", "메시지", "결정",
)
TITLE_WEAK = ("flow", "feature", "흐름", "기능", "내용")
FIELD_NAMES = {
    "status": {"status", "state", "상태"},
    "type": {"type", "category", "유형", "구분", "종류"},
    "priority": {"priority", "우선순위", "중요도"},
    "link": {"link", "url", "notion", "notion url", "notion_url", "notion link", "notion 링크", "링크", "원문"},
}
COPY_TIMES = {"exported_at", "refreshed_at", "copied_at", "synced_at", "refreshed", "exported"}
ID_HEADERS = {"id", "key", "아이디", "번호", "키"}

EMPTY = {"", "-", "none", "null", "n a", "na", "tbd", "없음", "비어 있음", "미정"}
MUST = {"must", "must have", "mandatory", "required", "p0", "필수"}
NON_FUNCTIONAL = {"non-functional", "nonfunctional", "non functional", "nfr", "quality", "비기능"}
OUT_OF_SCOPE = {"backlog", "overview", "later", "백로그", "개요"}
REMOVED = {"removed", "deleted", "dropped", "cancelled", "canceled", "deprecated", "obsolete", "삭제", "삭제됨", "폐기", "제외", "취소"}
# A deferred item keeps its ID and is drawn as it is, but the checks pass over it as they pass over a removed one.
DEFERRED = {"deferred", "postponed", "보류", "연기"}


# ---------------------------------------------------------------- small helpers

_COMPANIONS = {}

def companion(name):
    if name not in {"snapshot02", "snapshot03", "snapshot04", "domain", "erd", "sitemap", "records", "transport", "outbox", "commands", "ci", "publication_v2", "stage_migration"}:
        raise ValueError("unknown hub companion")
    if name not in _COMPANIONS:
        path = Path(__file__).resolve().with_name(name + ".py")
        spec = importlib.util.spec_from_file_location("corthex_hub_" + name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _COMPANIONS[name] = module
    return _COMPANIONS[name]

def parse_picture(stage, documents, checks, helpers, part):
    helper = SimpleNamespace(**vars(helpers))
    helper.picture_stage = stage
    return companion({"domain": "domain", "erd": "erd", "wireframe": "sitemap"}[canonical_stage(stage)]).parse(documents, checks, helper, part)


def now_text():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def say(text, stream=None):
    """Print a line, replacing what the console encoding cannot show."""
    stream = stream or sys.stdout
    try:
        stream.write(text + "\n")
    except UnicodeEncodeError:
        encoding = getattr(stream, "encoding", None) or "ascii"
        stream.write(text.encode(encoding, "replace").decode(encoding) + "\n")


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = item
    return value


def load_json(path):
    """The JSON object in a file, or None when it is missing or not an object."""
    try:
        with open(path, encoding="utf-8-sig") as handle:
            data = json.load(handle, object_pairs_hook=unique_object)
    except (OSError, ValueError, RecursionError):
        return None
    return data if isinstance(data, dict) else None


def dump(data, compact=False):
    if compact:
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def write_file(path, text):
    """Write text through a temporary file, so a failed write keeps the old file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    os.replace(temp, path)


def hub_dir(home):
    return home / ".corthex" / "hub"


def is_dir(path):
    try:
        return path.is_dir()
    except OSError:
        return False


def is_file(path):
    try:
        return path.is_file()
    except OSError:
        return False


def resolve(raw):
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        return Path(raw).expanduser().resolve()
    except (OSError, RuntimeError, ValueError):
        return None


def same_folder(path, root):
    """Whether path is root, also when it is spelled another way, such as in other letter cases."""
    try:
        return path is not None and (path == root or os.path.samefile(path, root))
    except OSError:
        return False


def plain_path(path):
    """A resolved path without Windows' extended-length prefix, which Python 3.10 and later can keep on a path that
    does not exist when a folder missing from it appears while it is resolved (outbox.plain_path)."""
    text = str(path)
    if text.startswith("\\\\?\\UNC\\"):
        return type(path)("\\\\" + text[8:])
    if text.startswith("\\\\?\\") and text[5:7] == ":\\":
        return type(path)(text[4:])
    return path


def inside(path, root):
    """Whether a resolved path is the resolved root or lies in it, whichever of the two kept the prefix."""
    path, root = plain_path(path), plain_path(root)
    return path == root or root in path.parents


def one_line(value, limit=TEXT_CHARS):
    """A string value on one line with secrets removed, or "" for anything else."""
    if not isinstance(value, str):
        return ""
    text = " ".join(SECRET_TEXT.sub("[redacted]", value).split())
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def plain(value, limit=TITLE_CHARS):
    """Markdown or HTML text as plain text on one line, with secrets removed."""
    if not isinstance(value, str):
        return ""
    text = MD_LINK.sub(r"\1", value)
    text = TAG.sub(" ", text.replace("<br>", " "))
    text = MARKUP.sub("", html.unescape(text))
    return one_line(text, limit)


def norm(value):
    """A name or value in lowercase words, without emoji or punctuation, for comparing."""
    text = re.sub(r"[^\w\s-]", " ", str(value).lower()).replace("_", " ")
    return " ".join(text.split())


def field_value(field, raw):
    """A field value as stored in a snapshot; empty markers become ""."""
    if field == "link":
        return web_link(raw)
    value = plain(raw, 60)
    return "" if norm(value) in EMPTY else value


def web_link(raw):
    """The first http(s) address in raw text, without any user name or password.

    A link that holds a secret or an email address, even percent-encoded, is
    left out whole: with the secret taken out it would no longer work.
    """
    match = URL.search(raw if isinstance(raw, str) else "")
    if not match:
        return ""
    try:
        parts = urllib.parse.urlsplit(match.group(0))
        port = parts.port
    except ValueError:
        return ""
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return ""
    netloc = parts.hostname + (":%d" % port if port else "")
    link = urllib.parse.urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
    if SECRET_TEXT.search(link) or SECRET_TEXT.search(urllib.parse.unquote(link)):
        return ""
    return link[:500]


def field_of(name):
    """The snapshot field that a column or property name stands for, or None."""
    if name in TITLE_NAMES or name in TITLE_WEAK:
        return "title"
    for field, names in FIELD_NAMES.items():
        if name in names:
            return field
    return None


def id_key(ident):
    """Sort key for IDs: prefix, then number."""
    prefix, _, number = ident.rpartition("-")
    return (prefix, int(number) if number.isdigit() else 0, ident)


# ---------------------------------------------------------------- trace IDs

def id_format(value, default):
    """(prefixes, digits) from one entry of a project's `ids`; digits is None when unset."""
    if isinstance(value, str) and PREFIX.match(value):
        return [value], None
    if isinstance(value, dict):
        raw = value.get("prefix")
        prefixes = [raw] if isinstance(raw, str) else raw if isinstance(raw, list) else []
        prefixes = [p for p in prefixes if isinstance(p, str) and PREFIX.match(p)]
        digits = value.get("digits")
        if isinstance(digits, bool) or not isinstance(digits, int) or not 1 <= digits <= 6:
            digits = None
        if prefixes:
            return prefixes, digits
    return [default], None


class IdFormat:
    """The trace ID prefixes of one project, and a pattern that finds them in text."""

    def __init__(self, ids, include_policy=True, include_brief=False, server_kinds=frozenset()):
        ids = ids if isinstance(ids, dict) else {}
        self.server_kinds = server_kinds
        self.kind_of = {}
        self.digits = {}
        self.clashes = []
        for kind, default in KINDS:
            if kind == "policy" and not include_policy:
                continue
            if kind in SERVER_KINDS and kind not in server_kinds:
                continue
            if kind in BRIEF_KINDS and not include_brief:
                continue
            prefixes, digits = id_format(ids.get(kind), default)
            for prefix in prefixes:
                if prefix in self.kind_of:
                    # A new default must not take a prefix from an existing custom kind.
                    if kind in BRIEF_KINDS and kind not in ids:
                        continue
                    self.clashes.append((prefix, self.kind_of[prefix], kind))
                else:
                    self.kind_of[prefix] = kind
            if digits:
                self.digits[kind] = digits
        names = sorted(self.kind_of, key=lambda p: (-len(p), p))
        self.pattern = re.compile(
            r"(?<![A-Za-z0-9_])(%s)-([0-9]{1,6})(?![0-9A-Za-z_])" % "|".join(map(re.escape, names))
        )

    def kind(self, ident):
        return self.kind_of.get(ident.rpartition("-")[0])

    def find(self, text):
        """(id, kind, end) for each ID in text."""
        for match in self.pattern.finditer(text):
            yield match.group(0), self.kind_of[match.group(1)], match.end()

    def lead(self, text):
        """(id, kind, state, rest) when text starts with an ID, else None."""
        text = LEAD.sub("", text)
        match = self.pattern.match(text)
        if not match:
            return None
        rest = text[match.end():]
        state = STATE.match(rest)
        if state:
            rest = rest[state.end():]
        return match.group(0), self.kind_of[match.group(1)], state and state.group(1), TRAIL.sub("", rest)

    def whole(self, text):
        """(id, kind, state) when text is one ID, optionally with a #state, else None."""
        text = text.strip()
        match = self.pattern.match(text)
        if not match:
            return None
        rest = text[match.end():]
        state = STATE.fullmatch(rest) if rest else None
        if rest and not state:
            return None
        return match.group(0), self.kind_of[match.group(1)], state and state.group(1)

    def only_ids(self, text):
        """True when text holds IDs and punctuation only."""
        return not re.search(r"\w", self.pattern.sub("", text))


# ---------------------------------------------------------------- reading sources

class Source:
    """One file of a stage source: where it is, which IDs it can define and which it does."""

    def __init__(self, stage, kinds, alias, rel, screen_definition=None):
        self.stage = stage
        self.kinds = kinds
        self.screen_definition = stage == "08-screen-states" if screen_definition is None else screen_definition
        self.alias = alias
        self.rel = rel
        self.defined = set()
        self.translation = False
        self.job_rows = set()
        self.original_job_rows = ()
        stem = rel.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        self.stem = stem
        # Listings, such as an exported database index, only fill in what the
        # items' own files leave out, so they never count as a second definition.
        self.listing = stem.startswith("_") or stem.lower() in ("index", "readme", "list", "목록")

    def where(self, line):
        prefix = "" if self.alias == "." else self.alias + ":"
        return "%s%s:%d" % (prefix, self.rel, line)


class Scan:
    """What the stage sources of one project define, link and mention."""

    def __init__(self, ids, layout=LEGACY_LAYOUT):
        self.ids = ids
        self.layout = layout
        self.screen_sitemap = set()
        self.defs = {}
        self.links = {}
        self.mentions = {}
        self.states = {}
        self.screen_docs = {}
        self.copied = {}
        # Internal only: do not change the snapshot contract. Conflicts stay
        # ambiguous rather than hiding a requirement's warning.
        self.features = {}
        self.requirement_features = {}
        self.feature_cycle = False
        self.feature_parts = []
        self.feature_parts_declared = False
        self.policy_issues = []
        self.policy_read = False
        self.policy_figures = {}
        self.team = False
        self.spec_api = {}
        self.operation_specs = {}
        self.unconfigured_server_ids = set()
        self.ambiguous_jobs = set()

    def feature_row(self, src, row, header):
        if src.stage != self.layout.requirements or not header or not getattr(src, "feature_row_allowed", True):
            return
        column = id_column(header)
        found = self.ids.whole(plain(row[column], 200)) if column is not None and column < len(row) else None
        index = header.index("feature") if "feature" in header else None
        key = plain(row[index], 60) if index is not None and index < len(row) else ""
        feature = (getattr(src, "feature_part", ""), key)
        if found and found[1] == "requirement":
            # A table without the column, such as one in a translation with its
            # headers translated, says nothing about the feature.
            if index is not None:
                self.requirement_features.setdefault(found[0], []).append(feature if NAME.fullmatch(key) else None)
        elif column is None and NAME.fullmatch(key) and "status" in header and "name" in header:
            status_index = header.index("status")
            if status_index < len(row) and key != "all":
                self.features.setdefault(feature, []).append(plain(row[status_index], 60).lower())

    def claim(self, ident, kind, src, line, fields, parent=None, *, server_definition=False):
        """Define ident when the file's stage creates its kind. Returns the entry or None."""
        if kind in SERVER_KINDS and not server_definition:
            return None
        if kind in src.kinds:
            strong = not src.listing
            if kind == "screen":
                self.screen_sitemap.add(ident)
        elif kind == "screen" and src.screen_definition:
            strong = False
            self.screen_docs.setdefault(ident, src.where(line))
        else:
            return None
        entry = {"kind": kind, "stage": src.stage, "where": src.where(line), "strong": strong}
        for name, value in fields.items():
            if value:
                entry[name] = value
        if parent:
            entry["parent"] = parent
        self.defs.setdefault(ident, []).append(entry)
        src.defined.add(ident)
        return entry

    def policy_id(self, src, line, found, header, row):
        """A policy table row without a valid ID is otherwise invisible to the hub."""
        if ("policy" in src.kinds and header and "policy" in header and "requirement" not in header and
                ("used by" in header or ("context" in header and "source" in header)) and
                any(plain(cell) for cell in row) and
                (not found or found[1] != "policy") and getattr(src, "feature_row_allowed", True)):
            message = "policy row has no valid policy ID"
            if "policy" not in self.ids.kind_of.values():
                message += "; set stages.%s.policies to the policy file or configure ids.policy" % src.stage
            self.policy_issues.append(check("policy-fields", "warn",
                                            "%s: %s" % (src.where(line), message),
                                            stage=src.stage))

    def policy_row(self, entry, row, header):
        """Keep policy-only review metadata out of the wire item fields."""
        if not entry or entry["kind"] != "policy":
            return
        values = dict(zip(header or (), row))
        if values.get("policy"):
            entry["title"] = plain(values["policy"])
        used = plain(values.get("used by", ""), TEXT_CHARS)
        # A reason is prose, rather than an empty marker or a bare reference.
        # "none: reason" disambiguates reasons containing trace IDs.
        reason = re.match(r"(?i)^none\s*:\s*(.+)$", used)
        entry["policy_pending"] = bool(re.match(r"(?i)^pending\s*:", used))
        entry["policy_reason"] = not entry["policy_pending"] and (
            bool(reason and norm(reason.group(1)) not in EMPTY and not self.ids.only_ids(reason.group(1))) or
            (norm(used) not in EMPTY and not list(self.ids.find(used)) and
             not re.fullmatch(r"[A-Z][A-Z0-9-]*-[0-9]+", used)))
        entry["policy_missing"] = [name for name in ("policy", "context", "source", "status", "used by")
                                   if not plain(values.get(name, ""), TEXT_CHARS)]

    def link(self, source, target):
        if source and source != target:
            self.links.setdefault(source, set()).add(target)

    def mention(self, ident, src, line):
        places = self.mentions.setdefault(ident, [])
        where = src.where(line)
        if len(places) < MAX_PLACES and where not in places:
            places.append(where)

    def refer(self, text, src, line, subject=None):
        """Record each ID in text, as a link from subject when there is one."""
        for ident, kind, end in self.ids.find(text):
            self.mention(ident, src, line)
            self.link(subject, ident)
            if kind == "screen" and src.screen_definition:
                state = STATE.match(text, end)
                if state:
                    self.states.setdefault(ident, set()).add(state.group(1))

    def add_state(self, ident, state, src):
        # Only screens have states; `API-001#default` names a response.
        if state and src.screen_definition and self.ids.kind(ident) == "screen":
            self.states.setdefault(ident, set()).add(state)


def front_matter(lines):
    """(fields, body start) for a Markdown file that starts with a `---` block."""
    if not lines or lines[0].strip() != "---":
        return {}, 0
    fields = {}
    for number in range(1, min(len(lines), 200)):
        line = lines[number]
        if line.strip() in ("---", "..."):
            return fields, number + 1
        if line[:1].isspace():
            continue
        key, sep, value = line.partition(":")
        if sep:
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            fields[key.strip().lower()] = value
    return {}, 0


def meta_fields(meta):
    fields = {}
    for key, value in meta.items():
        field = field_of(norm(key)) or ("link" if key in ("notion_url", "source_url") else None)
        if field and not fields.get(field):
            fields[field] = plain(value) if field == "title" else field_value(field, value)
    return fields


def copy_time(meta):
    for key in COPY_TIMES:
        value = one_line(meta.get(key), 40)
        if value:
            return value
    return ""


def cells(line):
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    return [cell.strip() for cell in CELL_SPLIT.split(text)]


def is_table(line):
    return line.lstrip().startswith("|")


def id_column(header):
    """The index of a table's ID column, from its header, or None."""
    for index, name in enumerate(header or ()):
        if name in ID_HEADERS or name.endswith(" id"):
            return index
    return None


def row_fields(ids, row, header, skip):
    """Title, status, type, priority and link of one table row."""
    fields = {}
    strong, weak, rest = [], [], []
    for index, cell in enumerate(row):
        if index == skip:
            continue
        name = header[index] if header and index < len(header) else ""
        field = field_of(name)
        if field == "title":
            (strong if name in TITLE_NAMES else weak).append(index)
        elif field:
            if not fields.get(field):
                fields[field] = field_value(field, cell)
        else:
            rest.append(index)
    for index in strong + weak + rest:
        text = plain(row[index])
        if text and not ids.only_ids(text):
            fields["title"] = text
            break
    return fields


def exact_id(ids, text, kinds):
    found = ids.whole(text) if isinstance(text, str) else None
    return found[0] if found and found[1] in kinds and not found[2] else None


def declared_ids(ids, values, kinds, *, allow_unconfigured=False):
    """Read a list of distinct whole IDs, including an empty list when allowed."""
    parsed = {}
    for value in values:
        ident = exact_id(ids, value, kinds)
        if ident is None and allow_unconfigured and unconfigured_server_kind(ids, value) in kinds:
            ident = value.strip()
        if not ident or ident in parsed:
            return None
        parsed[ident] = None
    return parsed


SPEC_API_ROLE_KINDS = {"calls": OPERATION_KINDS, "runs-in": OPERATION_KINDS, "job": ("job",)}
UNLINKED_SPEC = ("none", "pending")
REASON_PUNCTUATION = str.maketrans("‐‑‒–—−－﹣﹘︱︲⁃：﹕︓∶꞉˸", "------------::::::")
REASON_GAP = re.compile(r"`+|\*+|~{2,}|(?<!\w)_+|_+(?!\w)")
REASON_INLINE_TAG = re.compile(
    r"</?(?:a|abbr|b|bdi|bdo|big|cite|code|data|del|dfn|em|i|ins|kbd|label|mark|q|s|samp|small|"
    r"span|strike|strong|sub|sup|time|tt|u|var|wbr)(?=[ \t/>])|<!--", re.I)
REASON_INLINE_LINK = re.compile(r'''\[([^\[\]\n]+)\]\(((?:[^()\n"']|"[^"\n]*"|'[^'\n]*'|\([^()\n]*\))*)\)''')
REASON_REFERENCE_LINK = re.compile(r"\[([^\[\]\n]+)\](?:\[([^\[\]\n]*)\])?")
INLINE_ROLE_START = r"(?<![\w-])(?:(?P<relative>which|who|that)\s+)?"
INLINE_ROLE_TARGET = r"[\[(<]*\s*(?P<target>\S+)"
INLINE_SPEC_ROLE = re.compile(
    INLINE_ROLE_START + r"(?P<role>calls|runs-in)"
    r"(?:(?P<colon>\s*:\s*)|\s+(?:(?:a|an|the|this|that|our|their|its|both|into)\s+){0,2})"
    + INLINE_ROLE_TARGET, re.I)
INLINE_JOB_ROLE = re.compile(
    INLINE_ROLE_START + r"(?P<role>job)(?P<colon>\s*:\s*)" + INLINE_ROLE_TARGET, re.I)


def valid_spec_reason(ids, text, subject, *, require_content=True, visible_boundaries=False):
    text = re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", html.unescape(text).translate(REASON_PUNCTUATION))
    text = "".join(char for char in text if unicodedata.category(char) != "Cf")
    if visible_boundaries:
        text = REASON_GAP.sub(" ", text)
    else:
        text = MARKUP.sub("", text).replace("*", "").replace("_", "")
    if require_content and not text.partition(";")[0].strip():
        return False
    spec_ends = {end: ident for ident, kind, end in ids.find(text) if kind == "spec"}
    for segment in re.finditer(r"[^;,.]+", text):
        part = segment[0]
        word, colon, _ = part.strip().lower().partition(":")
        if colon and word.strip() in ("calls", "runs-in") + UNLINKED_SPEC:
            return False
        matches = (match for pattern in (INLINE_SPEC_ROLE, INLINE_JOB_ROLE) for match in pattern.finditer(part))
        for match in matches:
            kinds = SPEC_API_ROLE_KINDS[match["role"].lower()]
            if not any(kind in kinds for _, kind, _ in ids.find(match["target"])):
                continue
            # "SPEC-201, which calls ..." describes that other SPEC.
            end = segment.start() + match.start()
            while end and (text[end - 1].isspace() or text[end - 1] in ",(–—-"):
                end -= 1
            owner = spec_ends.get(end)
            if not (match["relative"] and not match["colon"] and owner and owner != subject):
                return False
    return True


def reason_display(reason, formatting, gap):
    def keep_label(match):
        if match[2]:
            formatting.append(match[2])
        return gap + match[1] + gap

    def remove_tag(match):
        if REASON_INLINE_TAG.match(match[0]):
            formatting.append(match[0])
            return gap
        return match[0]

    visible = REASON_REFERENCE_LINK.sub(keep_label, REASON_INLINE_LINK.sub(keep_label, reason))
    visible = re.sub(r"<br\s*/?>", " ", visible, flags=re.I)
    return TAG.sub(remove_tag, visible)


def unlinked_reason(ids, reason, subject):
    # Delimited exports can display formatting literally. Check joins around
    # formatting and the text that may be visible in a spreadsheet.
    formatting = []
    visible = reason_display(reason, formatting, "")
    spaced = reason_display(reason, [], " ")
    return (valid_spec_reason(ids, visible, subject)
            and valid_spec_reason(ids, spaced, subject, visible_boundaries=True)
            and all(valid_spec_reason(ids, piece, subject, require_content=False) for piece in formatting))


def operation_targets(ids, text, kinds):
    """Defer references to unconfigured server kinds while checking known kinds."""
    values = text.split(",")
    if not all(value.strip() for value in values):
        return None
    return declared_ids(ids, (value for value in values if unconfigured_server_kind(ids, value) not in kinds), kinds)


def parse_api_cell(ids, text, flat_only=False, subject=None):
    if flat_only and norm(text) in EMPTY:
        return "unspecified", {}
    role, _, reason = (part.strip() for part in text.partition(":"))
    if role in UNLINKED_SPEC and not flat_only:
        return (role, {}) if unlinked_reason(ids, reason, subject) else ("invalid", {})
    clauses = text.split(";")
    if len(clauses) == 1 and ":" not in text:
        related = operation_targets(ids, text, OPERATION_KINDS)
        return ("flat", dict.fromkeys(related, "related")) if related is not None else ("invalid", {})
    if flat_only:
        return "invalid", {}
    roles = {}
    seen = set()
    for clause in clauses:
        role, _, value = (part.strip() for part in clause.partition(":"))
        if role not in SPEC_API_ROLE_KINDS or role in seen:
            return "invalid", {}
        kinds = SPEC_API_ROLE_KINDS[role]
        targets = operation_targets(ids, value, kinds)
        if targets is None or roles.keys() & targets.keys():
            return "invalid", {}
        roles.update(dict.fromkeys(targets, role))
        seen.add(role)
    return "known", roles


def record_spec_api(scan, src, ident, entry, header, row):
    if (scan.layout.legacy or src.stage != scan.layout.spec or not entry
            or entry["kind"] != "spec" or not getattr(src, "feature_row_allowed", True)):
        return
    primary = id_column(header)
    columns = [n for n, name in enumerate(header) if name in ("api", "api id") and n != primary]
    state, links = "absent", {}
    if getattr(src, "spec_source_ambiguous", False):
        state = "unsupported"
    elif len(columns) > 1 or header[primary] == "api id":
        state = "invalid"
    elif columns:
        column = columns[0]
        value = row[column] if column < len(row) else ""
        state, links = parse_api_cell(scan.ids, value, flat_only=header[column] == "api id", subject=ident)
    scan.spec_api.setdefault(ident, []).append((entry, state, links))


def record_operation_specs(scan, ident, entry, meta, state):
    spec = meta.get("spec")
    links = {}
    flat = isinstance(spec, list)
    if state == "known":
        if flat:
            related = declared_ids(scan.ids, spec, ("spec",))
            if "also" not in meta and related:
                state, links = "flat", dict.fromkeys(related, "related")
            else:
                state = "invalid"
        else:
            owner = exact_id(scan.ids, spec, ("spec",))
            also = meta.get("also", [])
            linked = declared_ids(scan.ids, also, ("spec",)) if isinstance(also, list) else None
            if not owner or linked is None or owner in linked:
                state = "invalid"
            else:
                links = {owner: "calls", **dict.fromkeys(linked, "runs-in")}
    scan.operation_specs.setdefault(ident, []).append((entry, state, links, flat))


def unconfigured_server_kind(ids, value):
    """Identify an unused default prefix without reserving it for existing projects."""
    if not isinstance(value, str):
        return None
    match = DEFAULT_SERVER_ID.fullmatch(value.strip())
    if not match:
        return None
    kind = DEFAULT_SERVER_KINDS[match.group(1)]
    if kind not in ids.server_kinds and match.group(1) not in ids.kind_of:
        return kind
    return None


def notice_unconfigured_server_id(scan, src, value, kind):
    if not src.translation and unconfigured_server_kind(scan.ids, value) == kind:
        scan.unconfigured_server_ids.add(value.strip())


def starter_ids(ids, value):
    if isinstance(value, str):
        role, separate, detail = value.partition(":")
        if separate:
            return () if role.strip() in ("event", "schedule") and detail.strip() else None
        value = [value]
    if isinstance(value, list) and value:
        targets = declared_ids(ids, value, OPERATION_KINDS + ("job",), allow_unconfigured=True)
        if targets:
            return tuple(targets)
    return None


def record_starter(scan, src, entry, ident, number, value):
    entry["starters"] = starter_ids(scan.ids, value)
    for target in entry["starters"] or ():
        if scan.ids.kind(target):
            scan.link(ident, target)
            scan.mention(target, src, number)


def record_internal_operation(scan, src, entry, ident, number, meta):
    for field in ("caller", "provider"):
        value = meta.get(field)
        if isinstance(value, str) and value.strip():
            entry[field] = value.strip()
    record_starter(scan, src, entry, ident, number, meta.get("startedBy"))


def job_trace_cell(raw):
    """Read the job table's visible label, including a Markdown reference link."""
    return plain(reason_display(raw, [], ""), len(raw))


def record_job_row(scan, src, number, row, header):
    """Handle job-shaped rows without reading their narrative fields as links."""
    if (scan.layout.legacy or src.stage != scan.layout.api or not row or not header
            or header[0] not in ID_HEADERS or not {"spec", "started by"}.intersection(header)):
        return False
    value = job_trace_cell(row[0])
    ident = exact_id(scan.ids, value, ("job",))
    canonical = header[0] == "id"
    if canonical and ident is not None:
        # A readable translation can't turn a hidden or uncertain original row into a definition.
        src.job_rows.add(ident)
    if ident in src.original_job_rows:
        return True
    if not canonical or (ident is None and unconfigured_server_kind(scan.ids, value) != "job"):
        return False
    if getattr(src, "job_row_hidden", False):
        return True
    if not getattr(src, "feature_row_allowed", True) or getattr(src, "spec_source_ambiguous", False):
        if ident is not None and not src.translation:
            scan.ambiguous_jobs.add(ident)
        return True
    notice_unconfigured_server_id(scan, src, value, "job")
    body = dict(zip(header, row))
    specs = job_trace_cell(body.get("spec", ""))
    started = job_trace_cell(body.get("started by", ""))
    if ident is None:
        # Keep navigation to existing kinds without treating the unconfigured ID as a definition.
        scan.refer(specs, src, number)
        if ":" not in started:
            scan.refer(started, src, number)
        return True
    spec = declared_ids(scan.ids, specs.split(","), ("spec",))
    fields = {"title": plain(body.get("name", "")), "status": field_value("status", body.get("status", ""))}
    entry = scan.claim(ident, "job", src, number, fields, server_definition=True)
    if entry:
        scan.mention(ident, src, number)
        state, links = ("known", dict.fromkeys(spec, "job")) if spec else ("invalid", {})
        scan.operation_specs.setdefault(ident, []).append((entry, state, links, False))
        for target in links:
            scan.link(ident, target)
            scan.mention(target, src, number)
        if "," in started and ":" not in started:
            started = started.split(",")
        record_starter(scan, src, entry, ident, number, started)
    return True

def policy_fences(scan, src, lines):
    """Mask fenced content in a policy source; Mermaid IDs are figure references, not links."""
    fence = None
    mermaid = False
    body = []
    for number, line in enumerate(lines, 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if not fence and not marker:
            marker = re.match(r"^\s*(?:[-+*]|[0-9]{1,9}[.)])\s+(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence) and not marker.group(2).strip():
                fence = None
            elif mermaid:
                for ident, kind, _ in scan.ids.find(line):
                    if kind == "policy":
                        places = scan.policy_figures.setdefault(ident, [])
                        where = src.where(number)
                        if len(places) < MAX_PLACES and where not in places:
                            places.append(where)
            body.append("")
        elif marker and (marker.group(1)[0] != "`" or "`" not in marker.group(2)):
            fence = marker.group(1)
            mermaid = marker.group(2).strip().lower().split()[:1] == ["mermaid"]
            body.append("")
        else:
            body.append(line)
    return body


def scan_markdown(scan, src, text):
    # Struck-through text is deleted text, as in exports from Notion.
    lines = [STRUCK.sub(" ", line) for line in text.splitlines()]
    if src.kinds == ("policy",):
        lines = policy_fences(scan, src, lines)
    meta, body = front_matter(lines)
    subject = None
    declared = scan.ids.whole(meta.get("id", ""))
    if declared and declared[1] not in SERVER_KINDS and (declared[1] not in BRIEF_KINDS or declared[1] in src.kinds):
        subject = declared[:2]
    else:
        match = scan.ids.pattern.match(src.stem)
        if match and (match.end() == len(src.stem) or src.stem[match.end()] in " _-."):
            kind = scan.ids.kind_of[match.group(1)]
            if kind not in SERVER_KINDS and (kind not in BRIEF_KINDS or kind in src.kinds):
                subject = match.group(0), kind
    if subject:
        scan_item_file(scan, src, lines, meta, body, subject)
    else:
        scan_sections(scan, src, lines, body)
    copied = copy_time(meta)
    if copied:
        scan.copied.setdefault(src.stage, []).append(copied)


def scan_item_file(scan, src, lines, meta, body, subject):
    """A file about one item, such as REQ-23.md: every ID in it links from that item."""
    ident, kind = subject
    fields = meta_fields(meta)
    meta_title = fields.get("title")
    heading_title = ""
    in_fence = False
    for number, line in enumerate(lines, 1):
        scan.refer(line, src, number, ident)
        if FENCE.match(line):
            in_fence = not in_fence
        if in_fence or number <= body:
            continue
        heading = HEADING.match(line)
        if heading and len(heading.group(1)) == 1 and not heading_title:
            text = plain(heading.group(2), 400)
            lead = scan.ids.lead(text)
            heading_title = plain(lead[3]) if lead and lead[0] == ident else plain(text)
        elif is_table(line) and not SEPARATOR.match(line):
            if number < len(lines) and SEPARATOR.match(lines[number]):
                continue  # a header row names columns; it is not a field
            row = cells(line)
            if len(row) == 2:
                field = field_of(norm(plain(row[0], 60)))
                if field and not fields.get(field):
                    fields[field] = plain(row[1]) if field == "title" else field_value(field, row[1])
    if heading_title and not meta_title:
        fields["title"] = heading_title
    scan.claim(ident, kind, src, 1, fields)


def feature_comment_line(line, inside, *, raw_html=False):
    """Track real comments while leaving Markdown inline code examples literal."""
    runs = []
    for match in (() if raw_html else re.finditer(r"`+", line)):
        if len(runs) >= 10000:
            # If an opener might have been missed, keep later rows ambiguous.
            return inside or "<!--" in line, True
        runs.append((match.start(), match.end()))
    next_run = [None] * len(runs)
    next_short = [None] * len(runs)
    last = {}
    for index in range(len(runs) - 1, -1, -1):
        length = runs[index][1] - runs[index][0]
        next_run[index] = last.get(length)
        next_short[index] = last.get(length - 1)
        last[length] = index
    offset = 0
    run = 0
    had_comment = inside
    opener = line.find("<!--")
    while offset < len(line):
        if inside:
            end = line.find("-->", offset)
            if end < 0:
                break
            offset = end + 3
            inside = False
            continue
        if opener >= 0 and opener < offset:
            opener = line.find("<!--", offset)
        while run < len(runs) and runs[run][0] < offset:
            run += 1
        if run < len(runs) and (opener < 0 or runs[run][0] < opener):
            slash = runs[run][0]
            while slash > 0 and line[slash - 1] == "\\":
                slash -= 1
            escaped = (runs[run][0] - slash) % 2
            close = next_short[run] if escaped else next_run[run]
            offset = runs[close][1] if close is not None else runs[run][1]
            run = close + 1 if close is not None else run + 1
        elif opener >= 0:
            offset = opener + 4
            had_comment = True
            if line.startswith("->", offset):
                offset += 2
            elif line.startswith(">", offset):
                offset += 1
            else:
                inside = True
        else:
            break
    return inside, had_comment


MARKDOWN_LIST = re.compile(r"([-+*]|[0-9]{1,9}[.)])([ \t]+|$)")
MARKDOWN_BREAK = re.compile(r"(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,}")
MARKDOWN_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
MARKDOWN_LIST_FENCE = re.compile(r"^ {0,3}(?:[-+*]|[0-9]{1,9}[.)])[ \t]+(?:`{3,}|~{3,})")
HTML_BLOCK_TAGS = (
    "address article aside base basefont blockquote body caption center col colgroup dd details dialog dir div dl dt "
    "fieldset figcaption figure footer form frame frameset h1 h2 h3 h4 h5 h6 head header hr html iframe legend li "
    "link main menu menuitem nav noframes ol optgroup option p param search section summary "
    "table tbody td tfoot th thead title tr track ul"
)
MARKDOWN_BLOCK_START = re.compile(
    r"(?:#{1,6}(?:[ \t]|$)|>|<!--|<!\[CDATA\[|<!(?-i:[A-Z])|<\?|</?(?:"
    + "|".join(HTML_BLOCK_TAGS.split()) + r")(?=[ \t/>]|$))",
    re.I,
)
MARKDOWN_LITERAL_HTML = re.compile(r"<(script|style|pre|textarea)(?=[ \t>]|$)", re.I)
MARKDOWN_LITERAL_CLOSE = re.compile(r"</(?:script|style|pre|textarea)[ \t]*>", re.I)
MARKDOWN_BLOCK_HTML = re.compile(r"</?(?:" + "|".join(HTML_BLOCK_TAGS.split()) + r")(?=[ \t/>]|$)", re.I)
MARKDOWN_STANDALONE_HTML = re.compile(
    r"</[A-Za-z][A-Za-z0-9-]*[ \t]*>|<[A-Za-z][A-Za-z0-9-]*"
    r"(?:[ \t]+[A-Za-z_:][\w.:-]*(?:[ \t]*=[ \t]*(?:[^ \t\"'=<>`]+|\"[^\"]*\"|'[^']*'))?)*[ \t]*/?>"
)
MARKDOWN_QUOTE = re.compile(r"^ {0,3}(?:(?:[-+*]|[0-9]{1,9}[.)])[ \t]+)*(?:>[ \t]?)+")


def markdown_fence(text):
    marker = MARKDOWN_FENCE.match(text)
    return marker if marker and (marker[1][0] != "`" or "`" not in marker[2]) else None


def markdown_container_text(line, indent, container):
    """The text at a supported Markdown block start, inside or outside a list."""
    text = line.lstrip(" \t")
    if indent < container:
        marker = MARKDOWN_LIST.match(text)
        if marker:
            start = len(line) - len(text) + marker.end()
            if len(line[:start].expandtabs(4)) == container:
                return line[start:]
        return ""
    return text if indent - container < 4 else ""


def markdown_paragraph(text, in_table=False):
    return bool(text and not (MARKDOWN_LIST.match(text) or MARKDOWN_BREAK.fullmatch(text)
                              or MARKDOWN_BLOCK_START.match(text) or markdown_fence(text)
                              or MARKDOWN_LITERAL_HTML.match(text)
                              or in_table))


def markdown_block_comment(line, indent, list_indents, comment_indent, paragraph, in_table):
    """Bound comments in list items by the indentation of the containing item."""
    text = line.lstrip(" \t")
    if not text:
        return comment_indent is not None, comment_indent, False
    separator = MARKDOWN_BREAK.fullmatch(text)
    marker = None if separator else MARKDOWN_LIST.match(text)
    prose = markdown_paragraph(text, in_table)
    if comment_indent is None and paragraph and prose and list_indents and indent < list_indents[-1]:
        # An ordinary line can continue the current list item's paragraph at the margin.
        return False, None, True
    while list_indents and indent < list_indents[-1]:
        list_indents.pop()
    if comment_indent is not None and indent >= comment_indent:
        return True, None if "-->" in text else comment_indent, False
    container = list_indents[-1] if list_indents else 0
    if indent - container >= 4:
        return False, None, paragraph and prose
    if marker:
        start = len(line) - len(text) + marker.end()
        column = len(line[:start].expandtabs(4))
        after_marker = indent + len(marker[1])
        text = line[start:]
        container = column if text and 0 < column - after_marker <= 4 else after_marker + 1
        list_indents.append(container)
        prose = markdown_paragraph(text, in_table)
        if text and column > container:
            return False, None, False  # Indented code inside the list item.
    if text.startswith("<!--"):
        return True, None if "-->" in text else container, False
    return False, None, prose


def scan_sections(scan, src, lines, body):
    """Headings and table rows that start with an ID define items; the rest links."""
    sections = []
    header = None
    previous_job_header = None
    header_indent = 0
    in_fence = False
    feature_comment = False
    feature_fence = None
    feature_fence_indent = 0
    feature_header = False
    table_interrupted = False
    list_indents = []
    comment_indent = None
    paragraph = False
    quote_paragraph = False
    unclear_table = False
    carried_comment = False
    literal_html = None
    html_indent = 0
    html_comment = False
    strict_spec = not scan.layout.legacy and src.stage == scan.layout.spec
    strict_job = not scan.layout.legacy and src.stage == scan.layout.api
    scoped_comments = strict_spec or strict_job
    ambiguous_evidence = False
    feature_ambiguous = src.stage == scan.layout.requirements and any(
        (FENCE.match(line) and not MARKDOWN_FENCE.match(line)) or MARKDOWN_LIST_FENCE.match(line) for line in lines
    )
    last_comment_end = max((n for n, line in enumerate(lines, 1) if "-->" in line), default=0) if strict_spec else 0
    for number, line in enumerate(lines, 1):
        # Feature status must not come from a commented-out Markdown table.
        # A row with an inline comment is left unassigned, so its warning stays.
        leading = line[:len(line) - len(line.lstrip(" \t"))]
        indent = len(leading.expandtabs(4))
        if feature_fence and line.strip() and indent < feature_fence_indent:
            feature_fence = None
            in_fence = False
        if literal_html is not None and ((line.strip() and indent < html_indent)
                                         or (not literal_html and not line.strip())):
            literal_html = None
        spec_comment_line = False
        opening_comment = comment_indent is None or indent < comment_indent
        continued_paragraph = paragraph or quote_paragraph
        if scoped_comments and not feature_fence and literal_html is None and not html_comment:
            at_margin = list_indents and indent < list_indents[-1]
            table_line = is_table(line)
            table_start = table_line and number < len(lines) and SEPARATOR.match(lines[number])
            if table_start:
                unclear_table = quote_paragraph or bool(paragraph and at_margin)
            in_table = not unclear_table and table_line and (table_start or feature_header)
            quote = MARKDOWN_QUOTE.match(line)
            if quote:
                quote_text = line[quote.end():].lstrip(" \t")
                nested_list = MARKDOWN_LIST.match(quote_text)
                quote_paragraph = markdown_paragraph(quote_text[nested_list.end():] if nested_list else quote_text)
            else:
                quote_paragraph = quote_paragraph and markdown_paragraph(line.strip(), in_table)
            if comment_indent and indent < comment_indent and line.strip():
                carried_comment = True
            spec_comment_line, comment_indent, paragraph = markdown_block_comment(
                line, indent, list_indents, comment_indent, paragraph, in_table)
        else:
            paragraph = False
            quote_paragraph = False
        container = list_indents[-1] if list_indents else 0
        # Preserve navigation for rows after an unfinished comment. A comment
        # can carry into the rendered document when its list item ends.
        if strict_spec and spec_comment_line and (comment_indent != 0 or number <= last_comment_end):
            if carried_comment and "-->" in line:
                carried_comment, _ = feature_comment_line(line, True, raw_html=True)
            tail = line.partition("-->")[2]
            if tail:
                visible = re.sub(r"<!--.*?(?:-->|$)", "", tail)
                scan.refer(visible, src, number, sections[-1][1] if sections else None)
            if container != header_indent or (opening_comment and MARKDOWN_LIST.match(line.lstrip(" \t"))):
                header = None
            table_interrupted = header is not None
            feature_header = False
            continue
        if table_interrupted:
            # Consecutive comments can interrupt evidence from a table while
            # the next row in the same block remains useful for navigation.
            if not (is_table(line) and container == header_indent and container <= indent < container + 4):
                header = None
            table_interrupted = False
        block_text = markdown_container_text(line, indent, container) if scoped_comments else line
        if scoped_comments and not feature_fence and not spec_comment_line and literal_html is None and not html_comment:
            tag = MARKDOWN_LITERAL_HTML.match(block_text)
            if tag:
                literal_html = tag[1].lower()
                html_indent = container
            elif (MARKDOWN_BLOCK_HTML.match(block_text) or
                  (not continued_paragraph and not MARKDOWN_LITERAL_CLOSE.match(block_text)
                   and MARKDOWN_STANDALONE_HTML.fullmatch(block_text.rstrip()))):
                literal_html = ""  # A block tag ends at a blank line or the end of its container.
                html_indent = container
            elif continued_paragraph and indent - container >= 4 and markdown_fence(line.lstrip(" \t")):
                ambiguous_evidence = True
        literal_line = literal_html is not None
        comment_from_html = False
        if html_comment or literal_html in ("", "pre"):
            html_comment, comment_from_html = feature_comment_line(line, html_comment, raw_html=True)
        if literal_html and "</" + literal_html + ">" in line.lower():
            literal_html = None
        src.spec_source_ambiguous = scoped_comments and (ambiguous_evidence or carried_comment or unclear_table)
        if carried_comment and literal_line and "-->" in line:
            carried_comment, _ = feature_comment_line(line, True, raw_html=True)
        had_comment = spec_comment_line or feature_comment
        feature_code = feature_fence is not None
        marker = markdown_fence(block_text) if not literal_line and not comment_from_html else None
        if feature_fence:
            if (marker and marker.group(1)[0] == feature_fence[0] and
                    len(marker.group(1)) >= len(feature_fence) and not marker.group(2).strip()):
                feature_fence = None
        elif not had_comment and marker:
            feature_fence = marker.group(1)
            feature_fence_indent = list_indents[-1] if list_indents else 0
            feature_code = True
        else:
            inside, inline_comment = feature_comment_line(line, feature_comment)
            had_comment = had_comment or inline_comment
            feature_comment = inside and not scoped_comments
        content_indent = indent - container if strict_job else indent
        src.feature_row_allowed = not (((feature_ambiguous or ambiguous_evidence) and not scoped_comments)
                                       or had_comment or comment_from_html or feature_code or literal_line
                                       or content_indent >= 4)
        subject = sections[-1][1] if sections else None
        fence_line = feature_code if scoped_comments else FENCE.match(line)
        if fence_line and not spec_comment_line:
            in_fence = feature_fence is not None if scoped_comments else not in_fence
            feature_header = False
            previous_job_header = None
            if strict_spec:
                header = None
        elif not in_fence and number > body:
            heading = HEADING.match(line)
            if heading:
                level = len(heading.group(1))
                while sections and sections[-1][0] >= level:
                    sections.pop()
                # The heading ends the sections it closes, so its IDs link from what is left.
                subject = sections[-1][1] if sections else None
                header = None
                previous_job_header = None
                feature_header = False
                lead = scan.ids.lead(plain(heading.group(2), 400))
                if lead:
                    ident, kind, state, rest = lead
                    entry = scan.claim(ident, kind, src, number, {"title": plain(rest)})
                    scan.add_state(ident, state, src)
                    sections.append((level, ident, entry))
                    subject = ident
                scan.refer(line, src, number, subject)
                continue
            if is_table(line):
                if SEPARATOR.match(line):
                    # A commented or indented header or separator heads no live
                    # table. A data row that is left out affects only itself.
                    feature_header = feature_header and src.feature_row_allowed
                    continue
                if number < len(lines) and SEPARATOR.match(lines[number]):
                    header = [norm(plain(cell, 60)) for cell in cells(line)]
                    if strict_job:
                        previous_job_header = header
                    header_indent = container
                    feature_header = src.feature_row_allowed
                    continue
                if strict_job:
                    src.job_row_hidden = (spec_comment_line or comment_from_html or feature_code
                                          or literal_line or content_indent >= 4)
                src.feature_row_allowed = src.feature_row_allowed and feature_header
                row = cells(line)
                # A comment opener can detach a JOB row from its table header.
                if (strict_job and spec_comment_line and header is None and previous_job_header
                        and record_job_row(scan, src, number, row, previous_job_header)):
                    continue
                scan_row(scan, src, number, row, header, sections)
                continue
            header = None
            feature_header = False
            if not spec_comment_line and line.strip():
                previous_job_header = None
        scan.refer(line, src, number, subject)


def scan_row(scan, src, number, row, header, sections):
    if record_job_row(scan, src, number, row, header):
        return
    subject = sections[-1][1] if sections else None
    entry = sections[-1][2] if sections else None
    column = id_column(header)
    found = scan.ids.whole(plain(row[column], 200)) if column is not None and column < len(row) else None
    scan.policy_id(src, number, found, header, row)
    claimable = found is not None
    if found is None and row:
        # A row that starts with an ID, as in a trace table, links from that ID.
        found = scan.ids.whole(plain(row[0], 200))
        column = 0
    if found is None:
        scan.feature_row(src, row, header)
        if entry is not None and len(row) == 2:
            field = field_of(norm(plain(row[0], 60)))
            if field and not entry.get(field):
                entry[field] = plain(row[1]) if field == "title" else field_value(field, row[1])
        scan.refer(" | ".join(row), src, number, subject)
        return
    ident, kind, state = found
    scan.mention(ident, src, number)
    scan.add_state(ident, state, src)
    if claimable and ident != subject:
        scan.feature_row(src, row, header)
        entry = scan.claim(ident, kind, src, number, row_fields(scan.ids, row, header, column))
        scan.policy_row(entry, row, header)
        record_spec_api(scan, src, ident, entry, header, row)
    others = " | ".join(cell for index, cell in enumerate(row) if index != column)
    scan.refer(others, src, number, ident)


def is_operation_path(path):
    return (len(path) == 3 and path[0] == "paths" and path[1].startswith("/")
            and path[2] in METHODS)


YAML_TOKEN = re.compile(r'''"(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[^\s'"\[\]{},]+|[,\[\]{}]''')
YAML_BLOCK = re.compile(r"^(?:(?:[&!]\S+)[ \t]+){0,2}[|>](?:[+-][1-9]?|[1-9][+-]?)?$")
SERVER_FIELDS = {"caller", "provider", "startedBy"}
OPERATION_FIELDS = {"id", "spec", "also", "status"} | SERVER_FIELDS


def yaml_parts(text):
    """Split a bounded flow list or map outside quoted text and nested collections."""
    parts = []
    stack = []
    start = end = 0
    for token in YAML_TOKEN.finditer(text):
        if text[end:token.start()].strip():
            raise ValueError("unreadable YAML token")
        value = token.group()
        end = token.end()
        if value in ("[", "{"):
            stack.append("]" if value == "[" else "}")
        elif value in ("]", "}"):
            if not stack or stack.pop() != value:
                raise ValueError("unbalanced YAML collection")
        elif value == "," and not stack:
            parts.append(text[start:token.start()].strip())
            start = end
    if stack or text[end:].strip():
        raise ValueError("incomplete YAML collection")
    tail = text[start:].strip()
    return parts + [tail] if tail else parts


def yaml_no_comment(text):
    # A hash in a quoted scalar or in an ID suffix is not a comment.
    for token in YAML_TOKEN.finditer(text):
        if token.group().startswith("#") and (token.start() == 0 or text[token.start() - 1].isspace()):
            return text[:token.start()].rstrip()
    return text


def yaml_contract_value(text):
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        return [yaml_contract_scalar(part) for part in yaml_parts(text[1:-1])]
    return yaml_contract_scalar(text)


def yaml_contract_scalar(text):
    if text.startswith('"'):
        value = json.loads(text)
        if type(value) is str:
            return value
    elif text.startswith("'") and re.fullmatch(r"'(?:[^']|'')*'", text):
        return text[1:-1].replace("''", "'")
    elif not text.startswith(("'", '"', "&", "*", "!", "|", ">", "{", "[")):
        if text in ("null", "Null", "NULL", "~", ""):
            return None
        return text
    raise ValueError("unsupported YAML scalar")


def yaml_operation_metadata(lines):
    """Read direct x-corthex fields from the same block mapping as the operation.

    This is a subset of OpenAPI YAML. Unsupported structures carry no role evidence.
    """
    keys = []
    paths = set()
    duplicate = set()
    markers = {}
    fields = {}
    unsupported = set()
    unsupported_service_fields = set()
    server_field_lines = {}
    for number, line, level, dash, key, _, raw in lines:
        if dash:
            if keys and keys[-1][0] <= level - 2:
                path = tuple(name for _, name, _ in keys)
                value = fields.get(path)
                item = YAML_ITEM.match(line)
                if value is not None and item:
                    value[2].append((number, yaml_no_comment(item.group(2))))
                elif len(path) > 5 and path[:5] in server_field_lines:
                    server_field_lines[path[:5]].add(number)
            continue
        if key is None:
            if len(keys) >= 4 and level > keys[3][0]:
                path = tuple(name for _, name, _ in keys)
                if level > keys[-1][0] and path[:5] in server_field_lines:
                    unsupported_service_fields.add(path[:5])
                    server_field_lines[path[:5]].add(number)
                elif (path in fields and level > keys[-1][0]) or line.lstrip().startswith(("? ", ": ")):
                    # A folded or explicitly keyed value can change a direct
                    # field's meaning. It remains visible to navigation.
                    unsupported.add(path[:4])
            continue
        while keys and keys[-1][0] >= level:
            keys.pop()
        path = tuple(name for _, name, _ in keys) + (key,)
        has_children = not any(raw_parent for _, _, raw_parent in keys)
        keys.append((level, key, yaml_no_comment(raw)))
        if len(path) > 5 and path[:5] in server_field_lines:
            unsupported_service_fields.add(path[:5])
            server_field_lines[path[:5]].add(number)
        if not has_children or path[0] != "paths" or len(path) > 5:
            continue
        if path in paths:
            duplicate.add(path)
        paths.add(path)
        if len(path) < 4 or not is_operation_path(path[:3]) or path[3] != "x-corthex":
            continue
        if len(path) == 4:
            markers[path] = (number, yaml_no_comment(raw))
        elif key in OPERATION_FIELDS or key == "<<":
            fields.setdefault(path, [number, yaml_no_comment(raw), []])
            if key in SERVER_FIELDS:
                server_field_lines.setdefault(path, set()).add(number)

    result = {}
    for path, (marker_line, raw) in markers.items():
        state = "invalid" if any(path[:n] in duplicate for n in range(1, 5)) else "known"
        if path in unsupported:
            state = "unsupported"
        meta = {}
        navigation = ""
        number = marker_line
        if raw:
            if not raw.startswith("{") or not raw.endswith("}"):
                continue
            pairs = {}
            try:
                for part in yaml_parts(raw[1:-1]):
                    key, sep, value = part.partition(":")
                    key = yaml_contract_scalar(key.strip())
                    if not sep or key in pairs:
                        state = "invalid"
                    pairs.setdefault(key, value.strip())
            except ValueError:
                continue
            columns = {key: (number, value, []) for key, value in pairs.items()}
            navigation = " ".join(value for key, value in pairs.items()
                                  if key not in SERVER_FIELDS and key not in {"id", "<<"})
        else:
            columns = {key: fields[path + (key,)] for key in OPERATION_FIELDS | {"<<"}
                       if path + (key,) in fields}
            if any(path + (key,) in duplicate for key in columns if key not in SERVER_FIELDS):
                state = "invalid"
        if "<<" in columns:
            state = "unsupported"
        service_lines = set()
        for key in ("id", *sorted(OPERATION_FIELDS - {"id"})):
            if key not in columns:
                continue
            field_line, value, items = columns[key]
            if key == "id":
                number = field_line
            if key in SERVER_FIELDS:
                field = path + (key,)
                service_lines.update([field_line, *(line for line, _ in items)])
                service_lines.update(server_field_lines.get(field, ()))
                if field in duplicate or field in unsupported_service_fields or (items and value):
                    continue
            try:
                meta[key] = ([yaml_contract_scalar(item) for _, item in items]
                             if items and not value else yaml_contract_value(value))
                if items and value:
                    state = "invalid"
            except ValueError:
                if key not in SERVER_FIELDS:
                    state = "unsupported"
        result[number] = (path[:3], meta, state, service_lines, navigation)
    return result


def single_yaml_document(lines):
    started = ended = False
    directive = False
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ended or re.match(r"^ *\t", line):
            return False
        if not started and re.fullmatch(r"%YAML[ \t]+1\.[12][ \t]*(?:#.*)?", line):
            if directive:
                return False
            directive = True
            continue
        start = re.fullmatch(r"---[ \t]*(?:#.*)?", line)
        if (start and started) or (directive and not start):
            return False
        directive = False
        ended = re.fullmatch(r"\.\.\.[ \t]*(?:#.*)?", line) is not None
        started = True
    return not directive


def scan_yaml(scan, src, text, role_evidence=True):
    """Mappings with an `id:` key define items; the rest of the mapping links from them."""
    lines = []
    contract_source = not scan.layout.legacy and src.stage == scan.layout.api
    read_contract = role_evidence and contract_source
    document_lines = []
    block = None
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = YAML_KEY.match(line)
        item = YAML_ITEM.match(line)
        indent = len(line) - len(line.lstrip(" "))
        if block is not None and indent > block:
            lines.append((number, line, indent, False, None, "", ""))
            continue
        document_lines.append(line)
        block = None
        dash = bool(match and match.group(2)) or (item is not None and not match)
        level = indent + (len(match.group(2)) if match and match.group(2) else 2 if dash else 0)
        key = match.group(3).strip().strip("\"'") if match else None
        raw = (match.group(4) or "") if match else ""
        value = yaml_value(raw)
        if contract_source and YAML_BLOCK.fullmatch(yaml_no_comment(raw).strip()):
            block = level
        elif contract_source and key is None and item and YAML_BLOCK.fullmatch(yaml_no_comment(item.group(2)).strip()):
            block = indent
        lines.append((number, line, level, dash, key, value, raw))
    markers = yaml_operation_metadata(lines) if read_contract and single_yaml_document(document_lines) else {}
    internal_lines = set()
    for _, meta, _, service_lines, _ in markers.values():
        notice_unconfigured_server_id(scan, src, meta.get("id"), "internal_api")
        if exact_id(scan.ids, meta.get("id"), ("internal_api",)):
            internal_lines.update(service_lines)
    # The keys of a mapping may come in any order, so first find each mapping's
    # ID and fields: [level, enclosing mapping, ID, line of the ID, fields].
    maps = []
    owners = []
    open_maps = []
    for number, line, level, dash, key, value, raw in lines:
        while open_maps and (level < maps[open_maps[-1]][0] or (level == maps[open_maps[-1]][0] and dash)):
            open_maps.pop()
        if key is not None and not (open_maps and maps[open_maps[-1]][0] == level):
            maps.append([level, open_maps[-1] if open_maps else None, None, 0, {}])
            open_maps.append(len(maps) - 1)
        owners.append(open_maps[-1] if open_maps else None)
        if key is None:
            continue
        mapping = maps[open_maps[-1]]
        if key.lower() == "id":
            found = scan.ids.whole(value)
            if found and mapping[2] is None:
                mapping[2], mapping[3] = found, number
            continue
        # Only clear names give a title here; `feature:` may be anything.
        field = field_of(norm(key))
        if field == "title" and norm(key) not in TITLE_NAMES:
            field = None
        if field and not mapping[4].get(field):
            mapping[4][field] = plain(value) if field == "title" else field_value(field, value)
    # Each mapping speaks for its own ID, else for that of the nearest mapping around it.
    subjects = []
    for _, outer, found, _, _ in maps:
        subjects.append(found[0] if found else subjects[outer] if outer is not None else None)
    keys = []
    for (number, line, level, dash, key, value, raw), owner in zip(lines, owners):
        if key is not None:
            while keys and keys[-1][0] >= level:
                keys.pop()
            keys.append((level, key))
            _, outer, found, id_line, fields = maps[owner]
            if number in markers:
                path, meta, state, _, navigation = markers[number]
                ident = exact_id(scan.ids, meta.get("id"), OPERATION_KINDS)
                if ident and (key != "id" or not id_line or id_line == number):
                    kind = scan.ids.kind(ident)
                    operation_fields = dict(fields) if id_line == number else {}
                    operation_fields["title"] = api_title(list(enumerate(path)))
                    if "status" in meta:
                        operation_fields["status"] = field_value("status", meta["status"])
                    parent = subjects[outer] if key == "id" and outer is not None else None
                    entry = scan.claim(ident, kind, src, number, operation_fields, parent, server_definition=True)
                    if entry:
                        record_operation_specs(scan, ident, entry, meta, state)
                        if kind == "internal_api":
                            record_internal_operation(scan, src, entry, ident, number, meta)
                            if navigation:
                                scan.refer(navigation, src, number, ident)
                            else:
                                for spec in scan.operation_specs[ident][-1][2]:
                                    scan.link(ident, spec)
                                    scan.mention(spec, src, number)
                    scan.mention(ident, src, number)
                    if kind == "api" and id_line != number:
                        scan.refer(yaml_no_comment(raw), src, number, ident)
                    continue
            if number in internal_lines:
                continue
            if id_line == number:
                ident, kind, _ = found
                fields = dict(fields)
                if kind == "api" and api_title(keys):
                    fields["title"] = api_title(keys)
                scan.claim(ident, kind, src, number, fields, subjects[outer] if outer is not None else None)
                scan.mention(ident, src, number)
                continue
            inline = re.search(r"\bid\s*:\s*[\"']?([^\s,\"'}]+)", value) if value.startswith("{") else None
            found = scan.ids.whole(inline.group(1)) if inline else None
            if found:
                scan.claim(found[0], found[1], src, number, {"title": api_title(keys) if found[1] == "api" else ""})
                scan.refer(value, src, number, found[0])
                continue
        if number not in internal_lines:
            scan.refer(line, src, number, subjects[owner] if owner is not None else None)


def yaml_value(value):
    """A YAML scalar without its quotes or its trailing comment."""
    value = value.strip()
    if value[:1] in ("\"", "'"):
        end = value.find(value[0], 1)
        return value[1:end] if end > 0 else value[1:]
    return YAML_COMMENT.sub("", value).strip()


def api_title(keys):
    """"POST /orders" from the keys around an OpenAPI operation, or ""."""
    names = [key for _, key in keys]
    for index in range(len(names) - 1, 0, -1):
        if names[index].lower() in METHODS and names[index - 1].startswith("/"):
            return "%s %s" % (names[index].upper(), names[index - 1])
    return ""


def scan_json(scan, src, text):
    read_contract = not scan.layout.legacy and src.stage == scan.layout.api
    state = "known"

    def navigation_object(pairs):
        nonlocal state
        try:
            return unique_object(pairs)
        except ValueError:
            # The old reader keeps the last value for navigation. A duplicate
            # anywhere in the document makes the contract evidence ambiguous.
            state = "unsupported"
            return dict(pairs)

    try:
        data = json.loads(text, object_pairs_hook=navigation_object if read_contract else None)
    except (ValueError, RecursionError):
        scan_yaml(scan, src, text, role_evidence=False)
        return
    first_line = {}
    id_lines = {}
    for number, line in enumerate(text.splitlines(), 1):
        for ident, _, _ in scan.ids.find(line):
            first_line.setdefault(ident, number)
        for match in JSON_ID.finditer(line):
            found = scan.ids.whole(match.group(1))
            if found:
                id_lines.setdefault(found[0], []).append(number)

    def line_of(ident):
        return first_line.get(ident, 1)

    def definition_line(ident):
        """The line of the next `"id": "<ident>"`, in the order the walk meets them."""
        lines = id_lines.get(ident)
        return lines.pop(0) if lines else line_of(ident)

    def walk(node, subject, path):
        if isinstance(node, dict):
            found = scan.ids.whole(node["id"]) if isinstance(node.get("id"), str) else None
            marker = node.get("x-corthex")
            operation = read_contract and is_operation_path(path)
            if operation and isinstance(marker, dict):
                notice_unconfigured_server_id(scan, src, marker.get("id"), "internal_api")
            from_marker = False
            if found is None and isinstance(marker, dict) and isinstance(marker.get("id"), str):
                found = scan.ids.whole(marker["id"])
                from_marker = found is not None
            if found:
                ident, kind, _ = found
                title = node.get("name") or node.get("title") or node.get("summary") or ""
                if kind in OPERATION_KINDS:
                    title = api_title(list(enumerate(path))) or title
                fields = {"title": plain(title) if isinstance(title, str) else ""}
                for key, value in node.items():
                    field = field_of(norm(key))
                    if field and field != "title" and isinstance(value, str):
                        fields[field] = field_value(field, value)
                number = definition_line(ident)
                contract = None
                if read_contract and kind in OPERATION_KINDS and not found[2]:
                    if operation and from_marker:
                        contract = marker
                    elif not from_marker and path[-1:] == ["x-corthex"] and is_operation_path(path[:-1]):
                        contract = node
                if contract is not None:
                    fields["status"] = field_value("status", contract.get("status"))
                entry = scan.claim(ident, kind, src, number, fields, subject, server_definition=contract is not None)
                if contract is not None and entry:
                    record_operation_specs(scan, ident, entry, contract, state)
                    if kind == "internal_api":
                        record_internal_operation(scan, src, entry, ident, number, contract)
                scan.mention(ident, src, number)
                subject = ident
            for key, value in node.items():
                if key == "id" and found and not from_marker:
                    continue
                if found and found[1] == "internal_api" and contract is node and key in SERVER_FIELDS:
                    continue
                if key == "x-corthex" and from_marker:
                    ignored = SERVER_FIELDS | {"id"} if operation and found[1] == "internal_api" else {"id"}
                    value = {k: v for k, v in value.items() if k not in ignored}
                walk(value, subject, path + [str(key)])
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, subject, path + [str(index)] if read_contract else path)
        elif isinstance(node, str):
            for ident, _, _ in scan.ids.find(node):
                scan.mention(ident, src, line_of(ident))
                scan.link(subject, ident)

    walk(data, None, [])


def sql_reading(text):
    """(escapes, pattern): how to read the strings of an SQL text.

    The readings differ only where a backslash comes before a quote. Read the wrong way, a string
    runs on over the code after it or breaks into pieces, so the text is read the way that leaves
    fewer line breaks in its strings, then fewer strings."""
    def spread(pattern):
        strings = [match.group() for match in pattern.finditer(text) if match.lastgroup == "string"]
        return sum(value.count("\n") for value in strings), len(strings)

    escaped, plain_reading = SQL_READINGS
    if "\\'" in text and spread(escaped[1]) < spread(plain_reading[1]):
        return escaped
    return plain_reading


def sql_statements(text):
    """The statements of an SQL text, each a list of (group, text, line, depth, last line) tokens.
    The text of a string token is its value.

    A statement ends at `;` or at a `GO` or `/` line. The comments before a statement belong to it,
    and a comment on the line where a statement ends belongs to that statement."""
    starts, offset = [], 0
    for piece in text.splitlines(True):
        starts.append(offset)
        offset += len(piece)
    end_lines = {number for number, line in enumerate(text.splitlines(), 1) if SQL_END_LINE.match(line)}
    escapes, pattern = sql_reading(text)
    statements, tokens, depth, ended = [], [], 0, None
    for match in pattern.finditer(text):
        group, value = match.lastgroup, match.group()
        line = bisect.bisect_right(starts, match.start())
        token = (group, sql_string(value, escapes) if group == "string" else value, line, depth,
                 bisect.bisect_right(starts, match.end() - 1))
        if group == "comment" and not tokens and line == ended:
            statements[-1].append(token)
        elif not tokens and line == ended and line in end_lines:
            continue  # the count of `GO 2`
        elif group == "mark" and value == "(":
            tokens.append(token)
            depth += 1
        elif group == "mark" and value == ")":
            tokens.append(token)
            depth = max(depth - 1, 0)
        else:
            tokens.append(token)
            on_end_line = line in end_lines and (group, value.upper()) in (("name", "GO"), ("mark", "/"))
            if (group, value) == ("mark", ";") or on_end_line:
                statements.append(tokens)
                tokens, depth, ended = [], 0, line
    if tokens:
        statements.append(tokens)
    return statements


def sql_name(value):
    """A name without its quotes."""
    if len(value) >= 2 and value[0] + value[-1] in ('""', "``"):
        return value[1:-1].replace(value[0] * 2, value[0])
    if len(value) >= 2 and value[0] + value[-1] == "[]":
        return value[1:-1]
    return value


def sql_string(value, escapes):
    """The value of a string token, reading a backslash in '…' as an escape when `escapes` is set."""
    if value.startswith("$"):
        tag = value[:value.index("$", 1) + 1]
        body = value[len(tag):]
        return body[:-len(tag)] if len(body) >= len(tag) and body.endswith(tag) else body
    escapes = escapes or value[0] in "Ee"
    if value[0] in "NnEe":
        value = value[1:]
    body = value[1:-1] if len(value) >= 2 and value.endswith("'") else value[1:]
    if not escapes:
        return body.replace("''", "'")
    return SQL_ESCAPE.sub(lambda match: SQL_ESCAPES.get(match.group(1), match.group(1)) if match.group(1) else "'", body)


def sql_arguments(code):
    """The string arguments of a procedure call as {name: (text, line)}, by position or by @name."""
    args, position, argument = {}, 0, []
    for token in code + [("mark", ",", 0, 0, 0)]:
        if token[:2] != ("mark", ","):
            argument.append(token)
            continue
        if len(argument) >= 3 and argument[0][1].startswith("@") and argument[1][1] == "=":
            key, value = argument[0][1][1:].lower(), argument[2]
        elif argument and position < len(SQL_PROPERTY_ARGS):
            key, value = SQL_PROPERTY_ARGS[position], argument[0]
            position += 1
        else:
            key = value = None
        if key and value[0] == "string":
            args[key] = (value[1], value[2])
        argument = []
    return args


def sql_about(tokens):
    """(table, creates, comment) of a statement: the table it is about as ((schema, name) key, name),
    whether it creates the table, and the table's own comment in it as (text, line)."""
    code = [token for token in tokens if token[0] != "comment"]
    words = [value.upper() if group == "name" else value for group, value, *_ in code]

    def name_at(index):
        parts = []
        while index < len(code) and code[index][0] == "name":
            parts.append(sql_name(code[index][1]))
            index += 1
            if words[index:index + 1] != ["."]:
                break
            index += 1
        return parts, index

    def string_at(index):
        if index < len(code) and code[index][0] == "string":
            return code[index][1], code[index][2]
        return None

    table, creates, comment = [], False, None
    if words[:1] == ["CREATE"]:
        place = next((k for k in range(1, min(len(words), 7)) if words[k] == "TABLE"), None)
        if place and all(code[k][0] == "name" for k in range(1, place)):
            index = place + 1
            if words[index:index + 3] == ["IF", "NOT", "EXISTS"]:
                index += 3
            table, index = name_at(index)
            creates = True
            # MySQL, MariaDB, Snowflake and Databricks keep the table's comment after its columns.
            for k in range(index, len(code)):
                if words[k] == "COMMENT" and code[k][3] == 0:
                    comment = string_at(k + 2 if words[k + 1:k + 2] == ["="] else k + 1)
                    break
        elif "INDEX" in words[1:4] and "ON" in words:
            index = words.index("ON") + 1
            table = name_at(index + 1 if words[index:index + 1] == ["ONLY"] else index)[0]
    elif words[:2] == ["ALTER", "TABLE"]:
        index = 4 if words[2:4] == ["IF", "EXISTS"] else 2
        table = name_at(index + 1 if words[index:index + 1] == ["ONLY"] else index)[0]
    elif words[:3] == ["COMMENT", "ON", "TABLE"]:
        table, index = name_at(3)
        if words[index:index + 1] == ["IS"]:
            comment = string_at(index + 1)
    elif words[:3] == ["COMMENT", "ON", "COLUMN"]:
        table = name_at(3)[0][:-1]
    elif words[:1] in (["EXEC"], ["EXECUTE"]):
        parts, index = name_at(1)
        if parts and parts[-1].lower() in SQL_EXTENDED_PROPERTY:
            # SQL Server keeps comments as MS_Description properties of a table or its columns.
            args = sql_arguments(code[index:])
            kinds = {key: args[key][0].lower() for key in ("name", "level0type", "level1type", "level2type") if key in args}
            if kinds.get("name") == "ms_description" and kinds.get("level1type") == "table" and "level1name" in args:
                schema = [args["level0name"][0]] if kinds.get("level0type") == "schema" and "level0name" in args else []
                table = schema + [args["level1name"][0]]
                if not kinds.get("level2type"):
                    comment = args.get("value")
    if not table:
        return None, False, None
    schema = table[-2].casefold() if len(table) > 1 else None
    return ((schema, table[-1].casefold()), table[-1]), creates, comment


def scan_sql(scan, src, text):
    """A table comment that starts with an ID defines the table: `-- TBL-001 orders ← SPEC-001`
    before `CREATE TABLE`, or the comment the database keeps with the table, as ERD Editor
    writes it (`COMMENT '…'` after the columns, `COMMENT ON TABLE … IS '…'` or an
    `MS_Description` property). The lines of the statements about a table link from its ID;
    other lines link from the ID defined last above them."""
    statements = [(tokens,) + sql_about(tokens) for tokens in sql_statements(text)]
    created = {}
    for _, table, creates, _ in statements:
        if creates:
            created.setdefault(table[0][1], set()).add(table[0][0])
    owner, found = {}, []
    for tokens, table, creates, comment in statements:
        # A name with another schema or none, such as SQL Server's `dbo`, means the one table of
        # that name the file creates.
        made = created.get(table[0][1], ()) if table else ()
        if len(made) == 1 and table[0][0] not in made:
            table = ((next(iter(made)), table[0][1]), table[1])
        for group, value, line, depth, _ in tokens:
            if group == "comment" and value.startswith("--") and depth == 0:
                found.append((line, value[2:], table if creates else None))
        if comment:
            found.append((comment[1], comment[0], table))
        if table:
            first = next(token[2] for token in tokens if token[0] != "comment")
            for number in range(first, tokens[-1][4] + 1):
                owner[number] = table[0]
    defined, subjects, ident_of = set(), {}, {}
    for line, comment, table in sorted(found, key=lambda entry: entry[0]):
        lead = scan.ids.lead(comment)
        if not lead or lead[1] not in src.kinds:
            continue
        ident, kind, _, rest = lead
        if table and (ident, table[0]) in defined:
            continue
        name = plain(re.split(r"[(←<,;]|\s-\s", rest, maxsplit=1)[0]) or (plain(table[1]) if table else "")
        scan.claim(ident, kind, src, line, {"title": name})
        if table:
            defined.add((ident, table[0]))
            ident_of.setdefault(table[0], ident)
        subjects[line] = ident
    subject = None
    for number, line in enumerate(text.splitlines(), 1):
        if number in subjects:
            subject = current = subjects[number]
        elif number in owner:
            current = ident_of.get(owner[number])
        else:
            current = subject
        scan.refer(line, src, number, current)


def scan_table_file(scan, src, text, delimiter):
    # The stream keeps its line breaks, so a quoted field can span lines; each
    # record is numbered by the line it starts on.
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
    rows = []
    start = 1
    try:
        for row in reader:
            rows.append((start, row))
            start = reader.line_num + 1
    except csv.Error:
        scan_text(scan, src, text)
        return
    if not rows:
        return
    header = [norm(plain(cell, 60)) for cell in rows[0][1]]
    column = id_column(header)
    for number, row in rows[1:]:
        if record_job_row(scan, src, number, row, header):
            continue
        scan.feature_row(src, row, header)
        found = scan.ids.whole(plain(row[column], 200)) if column is not None and column < len(row) else None
        scan.policy_id(src, number, found, header, row)
        if found is None:
            scan.refer(" | ".join(row), src, number)
            continue
        ident, kind, _ = found
        scan.mention(ident, src, number)
        entry = scan.claim(ident, kind, src, number, row_fields(scan.ids, row, header, column))
        scan.policy_row(entry, row, header)
        record_spec_api(scan, src, ident, entry, header, row)
        scan.refer(" | ".join(c for i, c in enumerate(row) if i != column), src, number, ident)


def scan_text(scan, src, text):
    match = scan.ids.pattern.match(src.stem)
    subject = match.group(0) if match and match.end() == len(src.stem) else None
    kind = scan.ids.kind(subject) if subject else None
    if kind in SERVER_KINDS or (kind in BRIEF_KINDS and kind not in src.kinds):
        subject = None
    for number, line in enumerate(text.splitlines(), 1):
        scan.refer(line, src, number, subject)


def scan_file(scan, src, text):
    suffix = os.path.splitext(src.rel)[1].lower()
    if suffix in MARKDOWN:
        scan_markdown(scan, src, text)
    elif suffix in YAML:
        scan_yaml(scan, src, text)
    elif suffix == ".json":
        scan_json(scan, src, text)
    elif suffix == ".sql":
        scan_sql(scan, src, text)
    elif suffix in TABLES:
        scan_table_file(scan, src, text, TABLES[suffix])
    else:
        scan_text(scan, src, text)


def source_files(target, root, skipped, qa_default=False, extensions=TEXT):
    """The text files of a stage source, in a stable order, counting what is skipped."""
    if is_file(target):
        candidates = [target]
    else:
        candidates = []
        for folder, dirs, files in os.walk(target):
            folder = Path(folder)
            if qa_default and folder == target:
                dirs[:] = [name for name in dirs if name == "bugs"]
                files = [name for name in files if name == "test-plan.md"]
            elif qa_default:
                dirs.clear()
                files = [name for name in files if Path(name).suffix.lower() in MARKDOWN]
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS)
            candidates.extend(folder / name for name in sorted(files) if not name.startswith("."))
    chosen = []
    for path in candidates:
        reason = None
        try:
            real = path.resolve()
            if path.suffix.lower() not in extensions:
                reason = "format"
            elif secret_path(path, root) or secret_path(real, root):
                # A link with a plain name can still lead into a secret folder.
                reason = "secret"
            elif not inside(real, root):
                reason = "outside"
            elif path.stat().st_size > MAX_FILE_BYTES:
                reason = "size"
            elif len(chosen) >= MAX_FILES:
                reason = "limit"
        except (OSError, RuntimeError):  # before Python 3.13, a link loop raises RuntimeError
            reason = "unreadable"
        if reason:
            skipped[reason] = skipped.get(reason, 0) + 1
        else:
            chosen.append(path)
    return chosen


def original_of(path, present):
    """The file that a name with a language tag translates, such as spec.md for spec.ko.md, when it is in present."""
    stem, dot, tag = path.stem.rpartition(".")
    original = path.with_name(stem + path.suffix)
    if dot and stem and LANGUAGE_TAG.match(tag) and original in present:
        return original
    return None


def secret_path(path, root):
    """True when the file's name, or a folder between it and the repository root, looks like a secret."""
    try:
        parts = path.relative_to(root).parts
    except ValueError:
        parts = (path.name,)
    return any(SECRET_NAME.search(part) for part in parts)


def read_text(path):
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as handle:
            return handle.read()
    except OSError:
        return None


# ---------------------------------------------------------------- projects

def find_project_file(start):
    """The nearest .corthex/project.json from start up to the repository root."""
    for folder in (start,) + tuple(start.parents):
        candidate = folder / ".corthex" / "project.json"
        if is_file(candidate):
            return candidate
        if (folder / ".git").exists():
            return None
    return None


def registered(home):
    """The entries of ~/.corthex/projects.json that have a valid name."""
    data = load_json(home / ".corthex" / "projects.json") or {}
    projects = data.get("projects")
    if not isinstance(projects, list):
        return []
    return [p for p in projects if isinstance(p, dict) and isinstance(p.get("name"), str) and NAME.match(p["name"])]


def checkouts_of(entry):
    repos = entry.get("repos") if entry else None
    if not isinstance(repos, dict):
        return {}
    return {alias: path for alias, path in repos.items() if isinstance(alias, str) and resolve(path)}


class Project:
    """A project to read: its folder, its settings and the local checkouts of its other repositories."""

    def __init__(self, name, root, settings, checkouts):
        self.name = name
        self.root = root
        self.settings = settings
        self.checkouts = checkouts


def open_project(root, entry=None, extra=None):
    """The Project in root, or (None, reason)."""
    path = root / ".corthex" / "project.json"
    settings = load_json(path)
    if settings is None:
        return None, "no readable .corthex/project.json in the project folder"
    name = settings.get("name") if isinstance(settings.get("name"), str) else ""
    if entry and NAME.match(name) and name != entry["name"]:
        # Snapshots are saved and sent under the registered name, so the settings may not give another.
        return None, "its .corthex/project.json names it %s, but ~/.corthex/projects.json registers it as %s; use one name in both" % (name, entry["name"])
    if not NAME.match(name or ""):
        name = entry.get("name") if entry else ""
    if not NAME.match(name or ""):
        return None, "the project has no valid name in .corthex/project.json"
    checkouts = checkouts_of(entry)
    checkouts.update(extra or {})
    return Project(name, root, settings, checkouts), None


def environment_mode(home):
    """True on a device with neither a profile nor a list of projects, such as a cloud session (SPEC-192)."""
    folder = Path(home) / ".corthex"
    return not any(os.path.lexists(str(folder / name)) for name in ("profile.json", "projects.json"))


def select_projects(home, names, path=None, extra=None):
    """[(name, Project or None, reason)] for the named projects, or for the current folder."""
    if names and path is None and environment_mode(home):
        # A session's environment reads the checkout's own project only, under its settings' name.
        own, project, _ = select_projects(home, [], None, extra)[0]
        if project is None:
            return [(name, None, "no project in this checkout") for name in names]
        return [(name, project, None) if name == own else
                (name, None, "not this checkout's project: the checkout holds %s, not %s" % (own, name)) for name in names]
    entries = registered(home)
    by_name = {entry["name"]: entry for entry in entries}
    if path is not None or not names:
        start = Path(path or os.getcwd()).expanduser().resolve()
        found = find_project_file(start)
        if found is None:
            return [(None, None, "no .corthex/project.json from %s up to the repository root" % start)]
        root = found.parent.parent
        entry = next((e for e in entries if same_folder(resolve(e.get("path")), root)), None)
        project, reason = open_project(root, entry, extra)
        if project and entry is None and project.name in by_name:
            return [(None, None, "%s is registered for another folder in ~/.corthex/projects.json; update that entry's path if the project moved here, or give this project its own name" % project.name)]
        return [(project.name if project else None, project, reason)]
    result = []
    for name in names:
        entry = by_name.get(name)
        if entry is None:
            result.append((name, None, "not in ~/.corthex/projects.json"))
            continue
        root = resolve(entry.get("path"))
        if root is None or not is_dir(root):
            result.append((name, None, "its folder is not on this machine"))
            continue
        project, reason = open_project(root, entry, extra)
        result.append((name, project, reason))
    return result


# ---------------------------------------------------------------- repositories

def git_program():
    """Git's full path, found in the absolute folders of PATH.

    Windows looks for a program in the current folder before PATH, and a relative
    PATH entry is the current folder too, so a repository could supply its own git.
    """
    name = "git.exe" if os.name == "nt" else "git"
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        folder = folder.strip('"')
        path = os.path.join(folder, name)
        if os.path.isabs(folder) and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def run_git(root, args, data=None):
    """Git's output as bytes, or None when Git fails."""
    program = git_program()
    if program is None:
        return None
    try:
        result = subprocess.run(
            # The fsmonitor hook would run a program from the repository's config,
            # and optional locks let `git status` rewrite the index.
            [program, "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(root)] + list(args),
            # Git starts in its own folder, so no file of the repository sits in the current folder.
            cwd=os.path.dirname(program),
            capture_output=True, timeout=30,
            # Partial clones must not fetch a missing object (or invoke a
            # remote helper) from an otherwise local snapshot command.
            env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL=""),
            **({"input": data} if data is not None else {"stdin": subprocess.DEVNULL}),
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout if result.returncode == 0 else None


def git(root, *args):
    out = run_git(root, args)
    return None if out is None else out.decode("utf-8", "replace").strip()


def filter_drivers(root):
    """Names of the filter drivers that Git's configuration gives a command, or None if unreadable."""
    listed = run_git(root, ["config", "-z", "--list"])
    if listed is None:
        return None
    names = set()
    for entry in listed.split(b"\0"):
        key, _, value = entry.partition(b"\n")
        if key.startswith(b"filter.") and key.endswith((b".clean", b".process")) and value.strip():
            names.add(key[len(b"filter."):key.rindex(b".")])
    return names


def worktree_changed(root):
    """Whether the working tree has changes, or None when Git fails or could only tell by running a program.

    To compare a file, Git runs its clean filter, such as Git LFS, and `git status`
    in a submodule follows that submodule's own settings. So this leaves out
    changes inside submodules, and answers None when a tracked file uses a filter.
    """
    drivers = filter_drivers(root)
    if drivers is None or any(b"=" in name for name in drivers):  # `-c` cannot name such a driver
        return None
    if drivers:
        # Git for Windows and `git lfs install` set filters for every repository; most use none.
        tracked = run_git(root, ["ls-files", "-z"])
        used = None if tracked is None else run_git(root, ["check-attr", "-z", "--stdin", "filter"], tracked)
        if used is None or drivers & set(used.split(b"\0")[2::3]):
            return None
    off = []
    for name in sorted(drivers):
        name = name.decode("utf-8", "surrogateescape")
        off += ["-c", "filter.%s.clean=" % name, "-c", "filter.%s.process=" % name, "-c", "filter.%s.required=false" % name]
    status = run_git(root, off + ["status", "--porcelain", "--ignore-submodules=dirty"])
    return None if status is None else bool(status.strip())


def github_base(url):
    match = GITHUB.match(url or "")
    return "https://github.com/%s/%s" % match.groups() if match else ""


def repo_info(root, url=""):
    """Commit, branch and whether the working tree has changes; no local paths."""
    info = {}
    link = web_link(url)
    if link:
        info["url"] = link
    commit = git(root, "rev-parse", "--verify", "-q", "HEAD")
    if commit:
        info["commit"] = commit
        branch = git(root, "symbolic-ref", "--short", "-q", "HEAD")
        if branch:
            info["branch"] = one_line(branch, 120)
        dirty = worktree_changed(root)
        if dirty is not None:
            info["dirty"] = dirty
    web = github_base(url) or github_base(git(root, "remote", "get-url", "origin") or "")
    if web:
        info["web"] = web
    return info


# ---------------------------------------------------------------- snapshots

def split_source(source):
    """(alias, path) of a stage source; the alias is "." for the project's own repository."""
    alias, sep, rel = source.partition(":")
    if not sep or not ALIAS.match(alias):
        return ".", source
    return alias, rel


def is_absolute(rel):
    return rel.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", rel) is not None


def shown_source(source):
    """A source as a snapshot may hold it: never a path of this machine."""
    return "[absolute path]" if is_absolute(split_source(source)[1]) else source


def locate(source, project, problems, key):
    """(alias, repository root, target path, state) for a stage source."""
    alias, rel = split_source(source)
    if "\\" in rel or is_absolute(rel):
        shown = shown_source(source)
        problems.append(check("source-invalid", "error", "%s: the source %s is not a relative path with forward slashes" % (key, shown), stage=key, args={"stage": key, "source": shown}))
        return alias, None, None, "invalid"
    if alias == ".":
        root = project.root
    else:
        declared = project.settings.get("repos")
        if not isinstance(declared, dict) or alias not in declared:
            problems.append(check("unknown-alias", "error", "%s: %s is not a repository in the project's repos" % (key, alias), stage=key, args={"stage": key, "alias": alias}))
            return alias, None, None, "invalid"
        root = resolve(project.checkouts.get(alias))
        if root is None or not is_dir(root):
            problems.append(check("no-checkout", "warn", "%s: the %s repository has no local checkout on this machine; add its path to ~/.corthex/projects.json" % (key, alias), stage=key, args={"stage": key, "alias": alias}))
            return alias, None, None, "no-checkout"
    root = root.resolve()
    target = (root / rel).resolve() if rel not in ("", ".") else root
    if not inside(target, root):
        problems.append(check("source-outside", "error", "%s: the source %s points outside its repository" % (key, source), stage=key, args={"stage": key, "source": source}))
        return alias, root, None, "invalid"
    return alias, root, target, "found" if target.exists() else "missing"


def check(rule, level, message, refs=(), stage=None, args=None, by="scan"):
    entry = {"rule": rule, "level": level, "message": one_line(message, 600), "by": by}
    if stage:
        entry["stage"] = stage
    refs = sorted(set(refs), key=id_key)
    if refs:
        entry["refs"] = refs[:50]
    if args:
        entry["args"] = args
    return entry


def policy_source(project, layout=LEGACY_LAYOUT):
    """The policy output of stage 02. Its default is optional for old projects."""
    stages = project.settings.get("stages")
    given = stages.get(layout.requirements) if isinstance(stages, dict) else None
    if isinstance(given, dict):
        if given.get("skip") is True:
            return None
        if "policies" in given:
            return given["policies"]
    if is_file(project.root / layout.policy_source):
        return layout.policy_source
    # A custom primary file or folder can already contain the conventional
    # policy file. Discover it using the same limits and path checks as the scan.
    primary = given.get("source") if isinstance(given, dict) else None
    if isinstance(primary, str) and primary.strip():
        alias, root, target, state = locate(primary.strip(), project, [], layout.requirements)
        if state == "found":
            for path in source_files(target, root, {}):
                if path.name == "policies.md":
                    rel = path.relative_to(root).as_posix()
                    return rel if alias == "." else alias + ":" + rel
    return None


def read_policy_source(project, scan, problems, stage, prd_files, source):
    if source is None:
        return
    key = scan.layout.requirements
    if not isinstance(source, str) or not source.strip():
        problems.append(check("source-invalid", "error", "%s: policies must name a relative file" % key, stage=key))
        return
    alias, root, target, state = locate(source.strip(), project, problems, key)
    if state == "missing":
        problems.append(check("source-missing", "warn", "%s: the policy source %s does not exist" % (key, source), stage=key,
                              args={"stage": key, "source": shown_source(source)}))
        return
    if state != "found":
        return
    if not is_file(target):
        problems.append(check("source-invalid", "error", "%s: policies must name a file" % key, stage=key))
        return
    if target in prd_files:
        return  # The primary source folder or file already included it.
    skipped = {}
    if len(prd_files) >= MAX_FILES:
        files, skipped["limit"] = [], 1
    else:
        files = source_files(target, root, skipped)
    for path in files:
        text = read_text(path)
        if text is None:
            skipped["unreadable"] = skipped.get("unreadable", 0) + 1
            continue
        src = Source(key, ("policy",), alias, path.resolve().relative_to(root).as_posix())
        scan_file(scan, src, text)
        scan.policy_read = True
        if not stage.get("files"):
            # An empty primary folder can have read=True but no text files.
            # The additional policy file must not make it a scanned REQ source.
            stage.pop("read", None)
        stage["files"] = stage.get("files", 0) + 1
    if skipped:
        for reason, count in skipped.items():
            stage.setdefault("skipped", {})[reason] = stage.get("skipped", {}).get(reason, 0) + count
        reasons = ", ".join("%d %s" % (count, reason) for reason, count in sorted(skipped.items()))
        problems.append(check("files-skipped", "info", "%s: policy file not read (%s)" % (key, reasons), stage=key,
                              args={"stage": key, "count": sum(skipped.values()), "reasons": skipped}))


def read_stages(project, scan, problems, policy, brief_ids=None):
    stages = {}
    layout = scan.layout
    prd_files = set()
    policy_target = None
    if isinstance(policy, str) and policy.strip():
        _, _, policy_target, _ = locate(policy.strip(), project, [], layout.requirements)
    settings = project.settings.get("stages")
    settings = settings if isinstance(settings, dict) else {}
    standard_ids = scan.ids
    for (key, name, default, kinds, readable), source_field in layout.sources():
        if brief_ids is not None:
            if key == "brief":
                scan.ids = brief_ids
            else:
                # Brief is scanned first. Its definitions opt later stages into the new IDs.
                if not any(brief_ids.kind(ident) in BRIEF_KINDS for ident in scan.defs):
                    scan.ids = standard_ids
                brief_ids = None
        given = settings.get(key) if isinstance(settings.get(key), dict) else None
        stage = {"name": name, "truth": "source"}
        if given:
            for field in ("human", "truth"):
                value = one_line(given.get(field), 40)
                if value:
                    stage[field] = value
            link = web_link(given.get("link")) if isinstance(given.get("link"), str) else ""
            if link:
                stage["link"] = link
            note = one_line(given.get("note"))
            if note:
                stage["note"] = note
        if source_field == "screens":
            # Same stage, different source role: do not let a screen document claim a second SCR.
            stage = {}
            stages[key]["screen_source"] = stage
        else:
            stages[key] = stage
        if given and given.get("skip") is True:
            stage["skip"] = True
            stage["source_state"] = "skipped"
            continue
        # Only a stage without an entry takes the default path; an entry, even
        # an empty one, is read from its own `source` or not at all.
        source = given.get(source_field) if given is not None else default
        if not isinstance(source, str) or not source.strip():
            stage["source_state"] = "none"
            continue
        stage["source"] = one_line(shown_source(source.strip()), 200)
        if source_field == "screens":
            stages[key]["screens"] = stage["source"]
        if given is None:
            stage["default_source"] = True
        alias, root, target, state = locate(source.strip(), project, problems, key)
        stage["source_state"] = state
        if alias != ".":
            stage["repo"] = alias
        if state == "missing" and given is not None:
            problems.append(check("source-missing", "warn", "%s: the source %s does not exist" % (key, source), stage=key, args={"stage": key, "source": source}))
        if state != "found" or not readable:
            continue
        skipped = {}
        extensions = TEXT
        screen_definition = key == layout.screen_docs if layout.legacy else source_field == "screens"
        if not layout.legacy and key == layout.sitemap:
            extensions = MARKDOWN if screen_definition else YAML
        qa_default = key == layout.qa and (given is None or
                     (not layout.legacy and given.get("legacy") == "12-qa" and given.get("legacy_default") is True))
        files = source_files(target, root, skipped, qa_default=qa_default, extensions=extensions)
        if key == layout.requirements:
            prd_files.update(path.resolve() for path in files)
        stage["read"] = True
        present = set(files)
        originals = {path: original_of(path, present) for path in files}
        policy_files = {path for path in files if key == layout.requirements and
                        (path.resolve() == policy_target or
                         (originals[path] and originals[path].resolve() == policy_target))}
        if policy_files and not present - policy_files:
            # A folder containing only policy text is not a requirements source.
            stage.pop("read", None)
        # Translations come after the files they translate, shorter names first,
        # so that each is compared with what its original defines.
        order = [path for path in files if not originals[path]]
        order += sorted((path for path in files if originals[path]), key=lambda path: len(path.name))
        file_ids = {}
        file_features = {}
        for path in order:
            text = read_text(path)
            if text is None:
                skipped["unreadable"] = skipped.get("unreadable", 0) + 1
                continue
            rel = path.resolve().relative_to(root).as_posix()
            file_kinds = ("policy",) if path in policy_files else kinds
            if path in policy_files:
                scan.policy_read = True
            src = Source(key, file_kinds, alias, rel, screen_definition)
            if key == layout.requirements and scan.feature_parts:
                src.feature_part = companion("snapshot02").part_of(rel, target.relative_to(root).as_posix(), scan.feature_parts)
            original = originals[path]
            if original in file_ids:
                original_ids, original_job_rows = file_ids[original]
                src.translation = True
                src.original_job_rows = original_job_rows
                candidate = Scan(scan.ids, layout)
                scan_file(candidate, src, text)
                candidate_ids = src.defined | (src.job_rows & original_ids)
                same_ids = candidate_ids and candidate_ids <= original_ids
                own_ids = bool(src.defined - original_ids)
                original_features = file_features.get(original, {})
                before_features = {name: statuses[:] for name, statuses in scan.features.items()}
                if same_ids:
                    # It would only define its original's IDs again. A file with
                    # an ID of its own, such as spec.ui.md beside spec.md, is read.
                    skipped["translation"] = skipped.get("translation", 0) + 1
                    for ident, assignments in candidate.requirement_features.items():
                        # Several files may list the requirement, so compare the features named.
                        if set(assignments) != set(scan.requirement_features.get(ident, [])):
                            # A translation disagrees about the requirement's
                            # feature: keep the warning rather than choosing one.
                            scan.requirement_features.setdefault(ident, []).append(None)
                else:
                    src = Source(key, file_kinds, alias, rel, screen_definition)
                    src.translation = True
                    src.original_job_rows = original_job_rows
                    if key == layout.requirements and scan.feature_parts:
                        src.feature_part = companion("snapshot02").part_of(rel, target.relative_to(root).as_posix(), scan.feature_parts)
                    scan_file(scan, src, text)
                    # Keep the file's other mentions and links, but compare its
                    # feature rows separately with the original or prior files.
                    for feature in candidate.features:
                        if feature in before_features:
                            scan.features[feature] = before_features[feature][:]
                        else:
                            scan.features.pop(feature, None)
                for feature, statuses in candidate.features.items():
                    baseline = original_features.get(feature, before_features.get(feature, []))
                    if (baseline and statuses != baseline) or (not baseline and own_ids):
                        scan.features.setdefault(feature, []).extend(statuses)
                file_features[path] = candidate.features
            else:
                before_features = {name: len(statuses) for name, statuses in scan.features.items()}
                scan_file(scan, src, text)
                file_features[path] = {name: statuses[before_features.get(name, 0):]
                                       for name, statuses in scan.features.items()
                                       if len(statuses) > before_features.get(name, 0)}
            file_ids[path] = src.defined, src.job_rows
        stage["files"] = len(files) - skipped.get("translation", 0)
        if skipped:
            stage["skipped"] = skipped
            noted = {reason: count for reason, count in skipped.items() if reason not in ("format", "translation")}
            if noted:
                total = sum(noted.values())
                reasons = ", ".join("%d %s" % (count, reason) for reason, count in sorted(noted.items()))
                problems.append(check("files-skipped", "info", "%s: files not read (%d): %s" % (key, total, reasons), stage=key, args={"stage": key, "count": total, "reasons": noted}))
    read_policy_source(project, scan, problems, stages[layout.requirements], prd_files, policy)
    for key, times in scan.copied.items():
        stages[key]["copied"] = {"oldest": min(times), "newest": max(times)}
    return stages


def build_items(scan):
    items = {}
    for ident, defs in scan.defs.items():
        strong = [d for d in defs if d["strong"]]
        main = strong[0] if strong else defs[0]
        ordered = [main] + [d for d in strong + defs if d is not main]
        item = {"id": ident, "kind": main["kind"], "stage": main["stage"], "where": main["where"]}
        for field in ("title", "status", "type", "priority", "link", "parent"):
            value = next((d[field] for d in ordered if d.get(field)), "")
            if value:
                item[field] = value
        if ident in scan.screen_docs:
            item["screen_doc"] = scan.screen_docs[ident]
        if ident in scan.states:
            item["states"] = sorted(scan.states[ident])
        links = sorted(scan.links.get(ident, ()), key=id_key)
        if links:
            item["links"] = links[:MAX_LINKS]
        items[ident] = item
    return items


def neighbours(items, scan):
    """IDs linked to each ID in either direction."""
    result = {}
    for source, targets in scan.links.items():
        for target in targets:
            result.setdefault(source, set()).add(target)
            result.setdefault(target, set()).add(source)
    return result


def is_removed(item):
    return any(word in REMOVED for word in norm(item.get("status", "")).split())


def is_inactive(item):
    """Removed or deferred: the checks want no links from it and count none to it."""
    return any(word in REMOVED or word in DEFERRED for word in norm(item.get("status", "")).split())


CONFIRMED_SPEC_API = {"known", "flat", "none"}


def stage_read(stage):
    return stage.get("read") and stage.get("files", 0) > stage.get("skipped", {}).get("unreadable", 0)


def unique_declarations(declarations, active, duplicates):
    for ident, entries in declarations.items():
        strong = [entry for entry in entries if entry[0]["strong"]]
        if ident in active and ident not in duplicates and len(strong) == 1:
            yield ident, strong[0]


def spec_api_checks(scan, items, stages, duplicates):
    """Compare declarations, independently of navigation links and output limits."""
    if scan.layout.legacy:
        return []
    spec_stage, api_stage = scan.layout.spec, scan.layout.api
    active = {ident for ident, item in items.items() if not is_inactive(item)}
    specs = dict(unique_declarations(scan.spec_api, active, duplicates))
    operations = dict(unique_declarations(scan.operation_specs, active, duplicates))
    checks = []
    info = {}

    def note(stage, reason, ident, level="info"):
        if level == "info":
            info.setdefault((stage, reason), set()).add(ident)
        else:
            message = "%s has incomplete SPEC/API evidence (%s)" % (ident, reason)
            checks.append(check("spec-api-incomplete", level, message, [ident], stage,
                                {"id": ident, "reason": reason}))

    for ident in scan.ambiguous_jobs - items.keys():
        note(api_stage, "unsupported", ident)

    for ident, (_, state, _) in specs.items():
        if state == "invalid":
            note(spec_stage, state, ident, "warn")
        elif state in ("pending", "flat", "unsupported"):
            note(spec_stage, "untyped" if state == "flat" else state, ident)
    for ident, (_, state, links, flat) in operations.items():
        if state == "invalid" and items[ident]["kind"] != "job":
            note(api_stage, state, ident, "warn")
        elif state == "unsupported":
            note(api_stage, state, ident)
        if scan.team and flat and state != "unsupported":
            note(api_stage, "owner-required", ident, "warn")
        elif state == "flat":
            note(api_stage, "untyped", ident)
        for target, role in links.items():
            if role == "calls" and target in items and target not in active and target not in duplicates:
                note(api_stage, "inactive-owner", ident, "warn")

    left = {(ident, target): role for ident, (_, state, links) in specs.items()
            if state in CONFIRMED_SPEC_API for target, role in links.items()}
    right = {(target, ident): role for ident, (_, state, links, _) in operations.items()
             if state in CONFIRMED_SPEC_API for target, role in links.items()}
    for (stage, other) in ((spec_stage, operations), (api_stage, specs)):
        if not stage_read(stages[stage]) and any(record[1] in CONFIRMED_SPEC_API for record in other.values()):
            checks.append(check("spec-api-incomplete", "info", stage + ": source unread", stage=stage,
                                args={"stage": stage, "reason": "source-unread"}))

    for spec, operation in sorted(left.keys() | right.keys(), key=lambda pair: tuple(map(id_key, pair))):
        if spec not in active or operation not in active or spec in duplicates or operation in duplicates:
            continue
        spec_record, operation_record = specs.get(spec), operations.get(operation)
        if spec_record is None:
            note(spec_stage, "unsupported", spec)
        elif spec_record[1] == "absent":
            note(spec_stage, "no-api-column", spec)
        elif spec_record[1] == "unspecified":
            note(spec_stage, "untyped", spec)
        if operation_record is None:
            note(api_stage, "unsupported", operation)
        if (spec_record is None or operation_record is None or spec_record[1] not in CONFIRMED_SPEC_API
                or operation_record[1] not in CONFIRMED_SPEC_API):
            continue
        declared = left.get((spec, operation), "missing")
        contracted = right.get((spec, operation), "missing")
        if declared == contracted:
            continue
        if declared == "missing":
            reason = "missing-spec"
        elif contracted == "missing":
            reason = "missing-api"
        elif "related" in (declared, contracted):
            continue
        else:
            reason = "role"
        args = {"spec": spec, "operation": operation, "left": declared, "right": contracted, "reason": reason}
        message = "{spec} / {operation}: SPEC declares {left}, contract declares {right} ({reason})".format(**args)
        checks.append(check("spec-api-mismatch", "warn", message, [spec, operation], api_stage, args))

    for (stage, reason), values in sorted(info.items()):
        ids = sorted(values, key=id_key)
        args = {"stage": stage, "reason": reason, "count": len(ids), "ids": ids[:20]}
        message = "%s: %s (%d): %s" % (stage, reason, len(ids), ", ".join(ids[:20]))
        checks.append(check("spec-api-incomplete", "info", message, ids, stage, args))
    return checks


def server_contract_checks(scan, items, stages, duplicates):
    checks = []
    active = {ident for ident, item in items.items() if not is_inactive(item)}
    operations = unique_declarations(scan.operation_specs, active, duplicates)
    spec_read = stage_read(stages[scan.layout.spec])
    for ident, (entry, state, links, _) in operations:
        kind = entry["kind"]
        if kind not in SERVER_KINDS:
            continue
        missing = []
        if kind == "internal_api":
            if not entry.get("caller"):
                missing.append("caller")
            if not entry.get("provider") or entry["provider"] == entry.get("caller"):
                missing.append("provider")
        elif not links:
            missing.append("spec")
        starters = entry.get("starters")
        if starters is None or starters == (ident,) or any(
            target in items and target not in active
            or not scan.ids.kind(target) and target not in scan.unconfigured_server_ids
            for target in starters
        ):
            missing.append("startedBy")
        for field in missing:
            checks.append(check("server-contract-gap", "warn", "%s needs %s" % (ident, field),
                                [ident], scan.layout.api, {"id": ident, "field": field}))
        if spec_read and state in CONFIRMED_SPEC_API and not active.intersection(links):
            checks.append(check("missing-upstream", "warn", "%s links no spec" % ident, [ident],
                                scan.layout.api, {"id": ident, "kinds": ["spec"]}))
    if scan.unconfigured_server_ids:
        ids = sorted(scan.unconfigured_server_ids, key=id_key)
        message = "Configure the server ID kinds before scanning (%d): %s" % (len(ids), ", ".join(ids[:20]))
        checks.append(check("server-id-unconfigured", "info", message, ids, scan.layout.api,
                            {"count": len(ids), "ids": ids[:20]}))
    return checks


def item_checks(scan, items, stages):
    """Checks that need the whole project: duplicates, unknown IDs and missing links."""
    found = []
    scanned = {key for key, stage in stages.items() if stage.get("read") and stage.get("files")}
    kinds_with_items = {item["kind"] for item in items.values()}
    duplicates = set()
    for ident, defs in sorted(scan.defs.items(), key=lambda pair: id_key(pair[0])):
        places = []
        for entry in defs:
            if entry["strong"] and entry["where"] not in places:
                places.append(entry["where"])
        # Distinct OpenAPI operations can share a line in compact JSON.
        operations = scan.operation_specs.get(ident, ())
        if len(places) > 1 or sum(record[0]["strong"] for record in operations) > 1:
            duplicates.add(ident)
            found.append(check("duplicate-id", "error", "%s is defined more than once: %s" % (ident, ", ".join(places[:MAX_PLACES])), [ident], defs[0]["stage"], {"id": ident, "places": places[:MAX_PLACES]}))
    for ident in sorted(scan.mentions, key=id_key):
        kind = scan.ids.kind(ident)
        stage = scan.layout.defined_in.get(kind)
        if ident in items or ident in scan.ambiguous_jobs or (stage not in scanned and not (kind == "policy" and scan.policy_read)):
            continue
        places = scan.mentions[ident]
        found.append(check("unknown-ref", "warn", "%s is mentioned but not defined in %s: %s" % (ident, stage, ", ".join(places)), [ident], stage, {"id": ident, "stage": stage, "places": places}))
    near = neighbours(items, scan)
    for ident in sorted(items, key=id_key):
        item = items[ident]
        kind = item["kind"]
        if is_inactive(item):
            continue
        if (kind == "screen" and scan.layout.sitemap in scanned and
                (item["stage"] == scan.layout.screen_docs if scan.layout.legacy else ident not in scan.screen_sitemap)):
            found.append(check("screen-not-in-sitemap", "warn", "%s has a screen definition but is not in the sitemap" % ident, [ident], scan.layout.screen_docs, {"id": ident}))
        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items or kind == "metric"]
        related = scan.links.get(ident, ()) if kind == "metric" else near.get(ident, ())
        linked = {scan.ids.kind(other) for other in related if not (other in items and is_inactive(items[other]))}
        if kind not in SERVER_KINDS and wanted and not linked.intersection(UPSTREAM[kind]):
            names = "/".join(UPSTREAM[kind])
            found.append(check("missing-upstream", "warn", "%s links no %s" % (ident, names), [ident], item["stage"], {"id": ident, "kinds": list(UPSTREAM[kind])}))
    found.extend(requirement_checks(scan, items, near, scanned))
    found.extend(policy_checks(scan, items))
    found.extend(spec_api_checks(scan, items, stages, duplicates))
    if not scan.layout.legacy:
        found.extend(server_contract_checks(scan, items, stages, duplicates))
    found.extend(format_checks(scan, items))
    screen_source = stages[scan.layout.screen_docs] if scan.layout.legacy else stages["wireframe"].get("screen_source", {})
    if screen_source.get("read") and screen_source.get("files"):
        bare = [i for i, item in items.items() if item["kind"] == "screen" and "screen_doc" not in item and not is_inactive(item)]
        if bare:
            bare.sort(key=id_key)
            found.append(check("screen-without-states", "info", "Screens without a screen definition yet (%d): %s" % (len(bare), ", ".join(bare[:20])), bare, scan.layout.screen_docs, {"count": len(bare), "ids": bare[:20]}))
    return found


def policy_status(item):
    """The leading status word may be followed by a date or question annotation."""
    leading = re.match(r"\w+", norm(item.get("status", "")))
    return leading.group(0) if leading else ""


def policy_checks(scan, items):
    """A policy's Used by list is not proof its consumers actually name it."""
    found = scan.policy_issues[:]
    consumers = {"requirement", "spec", "test"}
    incoming = {}
    for ident, item in items.items():
        if item["kind"] in consumers and not is_inactive(item):
            for other in scan.links.get(ident, ()):
                if other in items and items[other]["kind"] == "policy":
                    incoming.setdefault(other, set()).add(ident)
    for ident in sorted(items, key=id_key):
        item = items[ident]
        if item["kind"] != "policy":
            continue
        definitions = scan.defs[ident]
        for entry in definitions:
            missing = entry.get("policy_missing")
            if missing:
                found.append(check("policy-fields", "warn", "%s lacks policy fields: %s" % (ident, ", ".join(missing)),
                                   [ident], item["stage"]))
        status = policy_status(item)
        users = incoming.get(ident, set())
        implementation_users = any(items[user]["kind"] in ("requirement", "spec") for user in users)
        if status == "active" and any(d.get("policy_pending") for d in definitions):
            found.append(check("policy-unused", "warn", "%s is active but Used by is still pending; resolve the trace gap" % ident,
                               [ident], item["stage"]))
        elif status == "active" and not implementation_users and not any(d.get("policy_reason") for d in definitions):
            found.append(check("policy-unused", "warn", "%s is active but no REQ or SPEC names it and Used by gives no reason" % ident,
                               [ident], item["stage"]))
        if status in REMOVED or status == "open":
            for user in sorted(users, key=id_key):
                found.append(check("policy-inactive-ref", "warn", "%s names %s, a policy that is %s" % (user, ident, status),
                                   [user, ident], items[user]["stage"]))
    for ident, places in sorted(scan.policy_figures.items(), key=lambda pair: id_key(pair[0])):
        item = items.get(ident)
        reason = "unknown" if not item or item["kind"] != "policy" else "removed" if policy_status(item) in REMOVED else None
        if reason:
            found.append(check("policy-figure-ref", "warn", "Policy figure names %s, a policy that is %s: %s" %
                               (ident, reason, ", ".join(places)), [ident], scan.layout.requirements))
    return found


def requirement_checks(scan, items, near, scanned):
    found = []
    requirements = [items[i] for i in sorted(items, key=id_key) if items[i]["kind"] == "requirement"]
    in_scope = [r for r in requirements if not is_inactive(r) and norm(r.get("type", "")) not in OUT_OF_SCOPE]
    if scan.layout.spec in scanned:
        for req in in_scope:
            features = scan.requirement_features.get(req["id"], [])
            if (scan.feature_cycle and features and None not in features and
                    len(features) == len(scan.defs[req["id"]]) and len(set(features)) == 1 and
                    (not scan.feature_parts_declared or features[0][0])):
                key = features[0]
                statuses = scan.features.get(key, [])
                if len(statuses) == 1 and statuses[0] in ("planned", "deferred", "removed"):
                    continue
            if norm(req.get("priority", "")) not in MUST or norm(req.get("type", "")) in NON_FUNCTIONAL:
                continue
            # The stage was read, so a spec that is not defined there, or is removed or deferred, covers nothing.
            if any(scan.ids.kind(other) == "spec" and other in items and not is_inactive(items[other]) for other in near.get(req["id"], ())):
                continue
            unknown = not req.get("type")
            message = "%s is a %sMust requirement with no spec row" % (req["id"], "" if unknown else "functional ")
            found.append(check("req-without-spec", "warn", message + (" (its type is not set)" if unknown else ""), [req["id"]], scan.layout.spec, {"id": req["id"], "type_unknown": unknown}))
    if any(r.get("priority") for r in requirements):
        bare = [r["id"] for r in in_scope if not r.get("priority")]
        if bare:
            found.append(check("req-without-priority", "info", "Requirements without a priority (%d): %s" % (len(bare), ", ".join(bare[:20])), bare, scan.layout.requirements, {"count": len(bare), "ids": bare[:20]}))
    return found


def format_checks(scan, items):
    found = []
    for prefix, first, second in scan.ids.clashes:
        found.append(check("id-config", "warn", "The prefix %s is set for both %s and %s; it counts as %s" % (prefix, first, second, first), args={"prefix": prefix, "kinds": [first, second]}))
    seen = set(items) | set(scan.mentions)
    for kind, digits in sorted(scan.ids.digits.items()):
        odd = sorted((i for i in seen if scan.ids.kind(i) == kind and len(i.rpartition("-")[2]) != digits), key=id_key)
        if odd:
            sample = "%s-%s" % (next(p for p, k in scan.ids.kind_of.items() if k == kind), "0" * digits)
            found.append(check("id-format", "info", "IDs not in the format %s (%d): %s" % (sample, len(odd), ", ".join(odd[:20])), odd, scan.layout.defined_in.get(kind), {"kind": kind, "format": sample, "count": len(odd), "ids": odd[:20]}))
    return found


def stage_status(status, key):
    entry = (status or {}).get("stages", {}).get(key)
    return entry if isinstance(entry, dict) else {}


def apply_status(stages, status, ids):
    """Copy recorded progress and review checks into the stages; returns the review checks."""
    found = []
    recorded = status.get("stages", {}) if isinstance(status, dict) else {}
    if isinstance(recorded, dict) and set(recorded) - set(ALL_STAGE_KEYS):
        found.append(check("records-invalid", "warn", "device status file: unknown stage key",
                           args={"source": "device status file"}))
    if isinstance(recorded, dict) and (set(recorded) & set(ALL_STAGE_KEYS)) - set(stages):
        found.append(check("records-invalid", "warn", "device status file: stage keys from the other layout are not used",
                           args={"source": "device status file"}))
    for key, stage in stages.items():
        entry = stage_status(status, key)
        state = entry.get("state")
        stage["state"] = state if state in STATES else "skipped" if stage.get("skip") else "unknown"
        for field in ("checkpoint", "checkpoint_date", "next", "updated"):
            value = one_line(entry.get(field), 300)
            if value:
                stage[field] = value
        reviews = entry.get("checks")
        for review in reviews if isinstance(reviews, list) else ():
            if not isinstance(review, dict) or review.get("level") not in LEVELS:
                continue
            message = one_line(review.get("message"), 600)
            if message:
                refs = [ident for ident, _, _ in ids.find(message)]
                entry_check = check("review", review["level"], message, refs, key, by="review")
                if one_line(review.get("at"), 40):
                    entry_check["at"] = one_line(review.get("at"), 40)
                found.append(entry_check)
    return found


MIGRATE_FIRST = "legacy stage keys are still present; use the per-project stage migration before writing new-key records"
MIXED_LAYOUT = "old and new stage layouts differ; finish the per-project stage migration and fetch the default branch"


def layout_hint(data):
    """Recognize the two layouts without interpreting or changing any stage record."""
    stages = data.get("stages") if isinstance(data, dict) else None
    if not isinstance(stages, dict):
        return None
    old = any(key in LEGACY_STAGE_KEYS for key in stages)
    new = any(key in STAGE_KEYS for key in stages)
    if old and new:
        raise ValueError(MIXED_LAYOUT)
    return LEGACY_LAYOUT if old else CURRENT_LAYOUT if new else None


def source_layout(project):
    """Unconfigured stages retain old default paths when those are the existing sources."""
    hint = layout_hint(project.settings)
    if hint is not None:
        return hint
    old_paths = {row[2] for row in LEGACY_STAGES if row[2]}
    new_paths = {row[2] for row in STAGES if row[2]} | {SCREEN_SOURCE}
    old = any((project.root / name).exists() for name in old_paths - new_paths)
    new = any((project.root / name).exists() for name in new_paths - old_paths)
    if old and new:
        raise ValueError(MIXED_LAYOUT)
    return LEGACY_LAYOUT if old else CURRENT_LAYOUT if new else None


def tree_json(tree, rel):
    if tree is None or rel not in tree.files:
        return None
    try:
        data = json.loads(tree.read(rel), object_pairs_hook=unique_object)
        return data if isinstance(data, dict) else None
    except (TypeError, ValueError, RecursionError):
        return None


def snapshot_layout(project, status, tree, *, fallback=LEGACY_LAYOUT):
    """Keep an old snapshot old, including its approval scopes and defaults.

    The default commit's repository records outrank the device's status file,
    just as in 0.2/0.3. A partially migrated project is refused instead of
    losing (or silently combining) an approval. No files are modified.
    """
    hints = [layout_hint(project.settings)]
    hints.append(layout_hint(tree_json(tree, ".corthex/project.json")))
    records = companion("snapshot02")
    parts = records.parts_of(project.settings, [], SimpleNamespace(check=check))
    paths = [".corthex/stages/" + part + ".json" for part in parts] if parts else [".corthex/stages.json"]
    present = [path for path in paths if tree is not None and path in tree.files]
    # An orphaned global/part record from a partial migration must not be
    # silently lost even if a different record file is authoritative now.
    if tree is not None:
        candidates = (path for path in tree.files if path == ".corthex/stages.json" or
                      re.fullmatch(r"\.corthex/stages/[^/]+\.json", path))
        hints.extend(layout_hint(tree_json(tree, path)) for path in candidates)
    if not present:
        hints.append(layout_hint(status))
    known = {hint for hint in hints if hint is not None}
    if len(known) > 1:
        raise ValueError(MIXED_LAYOUT)
    # Unversioned projects with no evidence of either layout remain legacy.
    # Registration of a new project explicitly uses the current stage keys.
    # A first device write may distinguish no evidence from a known legacy layout.
    return next(iter(known)) if known else source_layout(project) or fallback


def make_snapshot(project, status=None, now=None, home=None, schema=None, *, offered=None, negotiate=False, first=False):
    """Scan in the project's own layout; negotiate before sending any snapshot."""
    settings = project.settings
    repos = repos_of(project)
    tree_default = companion("snapshot02").default_tree(project, {"repos": repos}, SimpleNamespace(**globals()))
    layout = snapshot_layout(project, status, tree_default[0])
    formats = companion("snapshot03")
    if negotiate:
        schema = formats.choose(None if first else offered) if layout.legacy else companion("snapshot04").choose(offered)
    elif schema is None:
        schema = LEGACY_SCHEMA if layout.legacy else SCHEMA
    if layout.legacy and schema not in (LEGACY_SCHEMA, formats.NEW):
        raise ValueError("legacy projects use snapshot 0.2 or 0.3 until migrated")
    if not layout.legacy and schema != SCHEMA:
        raise ValueError("new-key projects require snapshot corthex-hub/0.4; no downgrade is possible")
    configured = settings.get("ids")
    policy = policy_source(project, layout)
    include_policy = policy is not None or (isinstance(configured, dict) and "policy" in configured)
    brief_configured = not layout.legacy and isinstance(configured, dict) and bool(BRIEF_KINDS & configured.keys())
    server_kinds = (SERVER_KINDS.intersection(configured)
                    if not layout.legacy and isinstance(configured, dict) else frozenset())
    ids = IdFormat(configured, include_policy=include_policy, include_brief=brief_configured, server_kinds=server_kinds)
    brief_ids = (IdFormat(configured, include_policy=include_policy, include_brief=True, server_kinds=server_kinds)
                 if not layout.legacy and not brief_configured else None)
    scan = Scan(ids, layout)
    scan.team = settings.get("team") is True
    cycle = settings.get("cycle")
    scan.feature_cycle = cycle == "feature"
    scan.feature_parts_declared = settings.get("parts") is not None
    if scan.feature_parts_declared:
        scan.feature_parts = companion("snapshot02").parts_of(settings, [], SimpleNamespace(check=check))
    problems = []
    if "cycle" in settings and cycle not in ("feature", "project"):
        problems.append(check("cycle-invalid", "warn", "Invalid cycle; treating the project as a project cycle"))
    stages = read_stages(project, scan, problems, policy, brief_ids)
    items = build_items(scan)
    for key, stage in stages.items():
        if stage.get("read") or (key == layout.requirements and scan.policy_read):
            stage["items"] = sum(1 for item in items.values() if item["stage"] == key)
    if layout.legacy:
        if stages[layout.screen_docs].get("read"):
            stages[layout.screen_docs]["items"] = len(scan.screen_docs)
    else:
        for key, stage in stages.items():
            stage["order"] = STAGE_ORDER[key]
        screen_source = stages["wireframe"]["screen_source"]
        if screen_source.get("read"):
            screen_source["items"] = len(scan.screen_docs)
            stages["wireframe"]["items"] = sum(1 for item in items.values() if item["stage"] == "wireframe")
    checks = problems + item_checks(scan, items, stages) + apply_status(stages, status, scan.ids)
    checks.sort(key=lambda c: (LEVELS.index(c["level"]), layout.keys.index(c["stage"]) if c.get("stage") in layout.keys else 99))
    ordered = sorted(items.values(), key=lambda item: (layout.keys.index(item["stage"]) if item["stage"] in layout.keys else 99,)
                     + id_key(item["id"]))
    records = settings.get("records") if isinstance(settings.get("records"), dict) else {}
    snapshot = {
        "schema": schema,
        "generator": "corthex-nexus " + VERSION,
        "generated_at": now or now_text(),
        "project": {
            "name": project.name,
            "title": one_line(settings.get("title"), 120) or project.name,
            "team": settings.get("team") is True,
            "language": one_line(settings.get("language"), 20),
            "records": {
                "kind": one_line(records.get("kind"), 20),
                "link": web_link(records.get("location")) if isinstance(records.get("location"), str) else "",
            },
        },
        "ids": dict(sorted(scan.ids.kind_of.items())),
        "repos": repos,
        "stages": stages,
        "items": ordered,
        "checks": checks,
        "summary": summary(ordered, checks, stages),
        "truncated": False,
    }
    # 0.6.0: corthex-hub/0.3 adds the sources of stages 03, 08 and 09 and has a larger budget (snapshot03).
    limit = formats.budget(formats.NEW if schema == SCHEMA else schema, MAX_SNAPSHOT_BYTES)
    snapshot = companion("snapshot02").augment(snapshot, project, home, dict(globals(), MAX_SNAPSHOT_BYTES=limit),
                                               parse_picture, tree_default=tree_default)
    return fit(snapshot, limit)


def repos_of(project):
    """Commit and web address of the project's repository and of each declared other one."""
    repos = {".": repo_info(project.root)}
    declared = project.settings.get("repos")
    for alias, url in sorted(declared.items()) if isinstance(declared, dict) else ():
        if not isinstance(alias, str) or not ALIAS.match(alias):
            continue
        url = url if isinstance(url, str) else ""
        root = resolve(project.checkouts.get(alias))
        if root and is_dir(root):
            repos[alias] = repo_info(root, url)
            continue
        info = {"checkout": False}
        if web_link(url):
            info["url"] = web_link(url)
        if github_base(url):
            info["web"] = github_base(url)
        repos[alias] = info
    return repos


def summary(items, checks, stages):
    kinds = {}
    for item in items:
        kinds[item["kind"]] = kinds.get(item["kind"], 0) + 1
    states = {}
    for stage in stages.values():
        states[stage["state"]] = states.get(stage["state"], 0) + 1
    return {
        "items": len(items),
        "kinds": kinds,
        "checks": {level: sum(1 for c in checks if c["level"] == level) for level in LEVELS},
        "states": states,
    }


def fit(snapshot, limit=None):
    """Keep a snapshot under the size limits by dropping items, then checks, from the end."""
    limit = MAX_SNAPSHOT_BYTES if limit is None else limit
    items, checks = snapshot["items"], snapshot["checks"]
    shown_items, shown_checks = min(len(items), MAX_ITEMS), min(len(checks), MAX_CHECKS)
    while True:
        cut = shown_items < len(items) or shown_checks < len(checks)
        notice = [truncation(shown_items, len(items), shown_checks, len(checks))] if cut else []
        result = dict(snapshot, items=items[:shown_items], checks=notice + checks[:shown_checks], truncated=cut)
        if len(dump(result, compact=True).encode("utf-8")) <= limit:
            return result
        if shown_items:
            shown_items = shown_items * 3 // 4
        elif shown_checks:
            shown_checks = shown_checks * 3 // 4
        else:
            raise ValueError("%s: the project's settings alone are over the snapshot size limit" % snapshot["project"]["name"])


def truncation(shown_items, total_items, shown_checks, total_checks):
    parts = []
    if shown_items < total_items:
        parts.append("%d of %d items" % (shown_items, total_items))
    if shown_checks < total_checks:
        parts.append("%d of %d checks" % (shown_checks, total_checks))
    return check(
        "truncated", "warn", "The snapshot was cut to %s to stay under the size limit" % " and ".join(parts),
        args={"shown": shown_items, "total": total_items, "checks_shown": shown_checks, "checks_total": total_checks},
    )


# ---------------------------------------------------------------- stored files

def status_path(home, name):
    return hub_dir(home) / "status" / (name + ".json")


def snapshot_path(home, name):
    return hub_dir(home) / "snapshots" / (name + ".json")


def load_status(home, name):
    path = status_path(home, name)
    data = load_json(path)
    if os.path.lexists(str(path)) and (not isinstance(data, dict) or data.get("project") != name or
                                       not isinstance(data.get("stages"), dict)):
        raise ValueError("existing device status file is invalid; preserve and repair it before reading or writing")
    return data or {"project": name, "stages": {}}


def save_snapshot(home, snapshot):
    path = snapshot_path(home, snapshot["project"]["name"])
    write_file(path, dump(snapshot))
    return path


def stored_snapshots(home):
    folder = hub_dir(home) / "snapshots"
    result = {}
    if not is_dir(folder):
        return result
    for path in sorted(folder.glob("*.json")):
        data = load_json(path)
        if data and data.get("schema") in ("corthex-hub/0.1", LEGACY_SCHEMA, "corthex-hub/0.3", SCHEMA) and isinstance(data.get("project"), dict):
            name = data["project"].get("name")
            if isinstance(name, str) and NAME.match(name):
                result[name] = data
    return result


def record_status(home, name, stage, state=None, checkpoint=None, date=None, next_action=None,
                  checks=(), clear_checks=False, reset=False, now=None):
    """Update one stage in ~/.corthex/hub/status/<name>.json and return its entry."""
    if not NAME.match(name or ""):
        raise ValueError("the project name must be lowercase letters, digits and hyphens")
    if stage in ("07-sitemap", "08-screen-states"):
        raise ValueError("write the merged stage with the explicit wireframe key; old screen keys name different approval scopes")
    stage = canonical_stage(stage)
    if stage is None:
        raise ValueError("unknown stage; use one of %s" % ", ".join(STAGE_KEYS))
    if state is not None and state not in STATES:
        raise ValueError("the state must be one of %s" % ", ".join(STATES))
    if date is not None and not DATE.match(date):
        raise ValueError("the date must start with YYYY-MM-DD")
    for level, message in checks:
        if level not in LEVELS:
            raise ValueError("a check level must be one of %s" % ", ".join(LEVELS))
        if not one_line(message):
            raise ValueError("a check needs a message")
    now = now or now_text()
    data = load_status(home, name)
    stages = data.setdefault("stages", {})
    if not isinstance(stages, dict):
        raise ValueError("the existing status file is invalid; preserve and repair it before writing")
    if set(stages) - set(ALL_STAGE_KEYS):
        raise ValueError("the existing status file contains unknown stages; preserve and repair it before writing")
    if set(stages).intersection(LEGACY_STAGE_KEYS):
        raise ValueError(MIGRATE_FIRST)
    if reset:
        stages.pop(stage, None)
        entry = {}
    else:
        entry = stages.setdefault(stage, {})
        if state is not None:
            entry["state"] = state
        if checkpoint is not None:
            entry["checkpoint"] = one_line(checkpoint)
        if date is not None:
            entry["checkpoint_date"] = date
        if next_action is not None:
            entry["next"] = one_line(next_action)
        if clear_checks:
            entry.pop("checks", None)
        for level, message in checks:
            entry.setdefault("checks", []).append({"level": level, "message": one_line(message, 600), "at": now[:10]})
        if entry.get("state") == "done" and not (entry.get("checkpoint") and DATE.match(entry.get("checkpoint_date") or "")):
            raise ValueError("record done with its checkpoint: --checkpoint (what was approved, by whom, where) and --date")
        entry["updated"] = now
    data["project"] = name
    path = status_path(home, name)
    if is_file(path):
        write_file(path.with_name(path.name + ".bak"), path.read_text(encoding="utf-8"))
    write_file(path, dump(data))
    return entry


# ---------------------------------------------------------------- the page

def profile_of(home):
    return load_json(home / ".corthex" / "profile.json") or {}


def page_data(home, snapshots, missing, now=None):
    language = one_line(profile_of(home).get("language"), 20)
    return {
        "schema": PAGE_SCHEMA,
        "generated_at": now or now_text(),
        "lang": "ko" if language.lower().startswith("ko") else "en",
        "origin": "local",
        "projects": snapshots,
        "spaces": {},
        "missing": missing,
    }


def render_page(data, template=TEMPLATE):
    """The hub page: the template with the data in a JSON script block."""
    with open(template, encoding="utf-8") as handle:
        page = handle.read()
    if page.count(PLACEHOLDER) != 1:
        raise ValueError("the hub template must hold %s exactly once" % PLACEHOLDER)
    payload = dump(data, compact=True)
    # Inside <script>, "<" could end the block; JSON allows these escapes.
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = page.replace('<html lang="en">', '<html lang="%s">' % ("ko" if data.get("lang") == "ko" else "en"), 1)
    return page.replace(PLACEHOLDER, payload)


def build_hub(home, names=(), out=None, scan=True, now=None):
    """Refresh the snapshots, then write the hub page. Returns (path, snapshots, notes)."""
    notes = []
    entries = registered(home)
    wanted = list(names) or [entry["name"] for entry in entries]
    if not wanted and environment_mode(home):
        own = select_projects(home, [], None)[0]
        wanted = [own[0]] if own[1] is not None else []
    failed = set()
    if scan and wanted:
        for name, project, reason in select_projects(home, wanted):
            if project is None:
                notes.append("%s: %s" % (name, reason))
                continue
            try:
                snapshot = make_snapshot(project, load_status(home, project.name), now, home=home)
                save_snapshot(home, snapshot)
            except ValueError as error:
                notes.append("%s: %s" % (name, error))
                failed.add(name)
    stored = stored_snapshots(home)
    snapshots = [stored[n] for n in wanted if n in stored and n not in failed]
    if not names:
        for name in sorted(n for n in stored if n not in wanted):
            notes.append("%s: left off the page because it is not in ~/.corthex/projects.json; its saved snapshot stays in %s" % (name, snapshot_path(home, name).parent))
    missing = [{"name": n, "reason": "refresh failed" if n in failed else "no snapshot"}
               for n in wanted if n in failed or n not in stored]
    path = Path(out).expanduser().resolve() if out else hub_dir(home) / "index.html"
    write_file(path, render_page(page_data(home, snapshots, missing, now)))
    return path, snapshots, notes


# ---------------------------------------------------------------- push

class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Cloudflare Access answers a refused token with a redirect to its login page."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def nexus_url(raw):
    """The server address, checked: https, or http only for this machine."""
    parts = urllib.parse.urlsplit((raw or "").strip())
    local = parts.hostname in ("localhost", "127.0.0.1", "::1")
    if parts.scheme not in ("https", "http") or not parts.hostname or (parts.scheme == "http" and not local):
        raise ValueError("the NEXUS address must start with https://")
    if parts.username or parts.password:
        raise ValueError("put the service token in environment variables, not in the address")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", "")), local


def nexus_settings(home, url, env):
    """The server address, whether it is on this machine, and the projects that may be sent."""
    settings = profile_of(home).get("nexus")
    settings = settings if isinstance(settings, dict) else {}
    address = url or env.get("CORTHEX_NEXUS_URL") or settings.get("url")
    if not isinstance(address, str) or not address.strip():
        raise ValueError("no NEXUS address: set nexus.url in ~/.corthex/profile.json, CORTHEX_NEXUS_URL or --url")
    base, local = nexus_url(address)
    listed = settings.get("push")
    allowed = [n for n in listed if isinstance(n, str)] if isinstance(listed, list) else []
    return base, local, allowed


def service_token(env, local, dry_run):
    client_id = env.get("CORTHEX_NEXUS_CLIENT_ID", "")
    secret = env.get("CORTHEX_NEXUS_CLIENT_SECRET", "")
    if not (client_id and secret) and not local and not dry_run:
        raise ValueError("set CORTHEX_NEXUS_CLIENT_ID and CORTHEX_NEXUS_CLIENT_SECRET to the service token")
    return (client_id, secret) if client_id and secret else None


def nexus_request(base, path, method, token, body=None, auth_headers="nexus-agent"):
    request = urllib.request.Request(base + path, data=body, method=method)
    if body is not None:
        request.add_header("Content-Type", "application/json")
    request.add_header("User-Agent", "corthex-nexus/" + VERSION)
    if token:
        prefix = "CF-Access" if auth_headers == "cf-access" else "Nexus-Agent"
        request.add_header(prefix + "-Client-Id", token[0])
        request.add_header(prefix + "-Client-Secret", token[1])
    return request


def nexus_opener(local):
    handlers = [NoRedirect()] + ([urllib.request.ProxyHandler({})] if local else [])
    return urllib.request.build_opener(*handlers)


def push(home, names=(), url=None, dry_run=False, env=None, timeout=30):
    """Send the stored snapshots of opted-in projects. Returns a list of result lines."""
    env = os.environ if env is None else env
    base, local, allowed = nexus_settings(home, url, env)
    chosen = list(names) or allowed
    refused = [n for n in chosen if n not in allowed]
    if refused:
        raise ValueError("add %s to nexus.push in ~/.corthex/profile.json before sending it" % ", ".join(refused))
    if not chosen:
        raise ValueError("no project is listed in nexus.push in ~/.corthex/profile.json")
    stored = stored_snapshots(home)
    missing = [n for n in chosen if n not in stored]
    if missing:
        raise ValueError("no snapshot for %s yet; run `hub.py snapshot` or `hub.py build` first" % ", ".join(missing))
    if not dry_run and any(stored[name].get("schema") == SCHEMA for name in chosen):
        raise ValueError("new-key projects need the negotiated push command; no unnegotiated snapshot was sent")
    token = service_token(env, local, dry_run)
    opener = nexus_opener(local)
    lines = []
    for name in chosen:
        body = dump(stored[name], compact=True).encode("utf-8")
        if dry_run:
            lines.append("%s: would send %d bytes to %s/api/snapshots" % (name, len(body), base))
            continue
        code, reply = send(opener, nexus_request(base, "/api/snapshots", "POST", token, body, companion("commands").transport_env(home, base, env, SimpleNamespace(**globals()))["CORTHEX_NEXUS_AUTH_HEADERS"]), timeout)
        try:
            revision = json.loads(reply).get("revision")
        except (ValueError, AttributeError):
            revision = None
        lines.append("%s: sent, HTTP %d%s" % (name, code, ", revision %s" % revision if isinstance(revision, int) else ""))
    return lines


def remove(home, names, url=None, dry_run=False, env=None, timeout=30):
    """Remove projects from the NEXUS server. Returns a list of result lines."""
    env = os.environ if env is None else env
    base, local, _ = nexus_settings(home, url, env)
    names = list(names)
    if not names:
        raise ValueError("name the projects to remove from the server")
    wrong = [n for n in names if not isinstance(n, str) or not NAME.match(n)]
    if wrong:
        raise ValueError("%s is not a project name" % ", ".join(str(n) for n in wrong))
    token = service_token(env, local, dry_run)
    opener = nexus_opener(local)
    lines = []
    for name in names:
        if dry_run:
            lines.append("%s: would remove it from %s" % (name, base))
            continue
        try:
            send(opener, nexus_request(base, "/api/snapshots/" + name, "DELETE", token, auth_headers=companion("commands").transport_env(home, base, env, SimpleNamespace(**globals()))["CORTHEX_NEXUS_AUTH_HEADERS"]), timeout)
        except ServerRefused as error:
            if error.code == 404 and error.reason:
                lines.append("%s: not on the server" % name)
                continue
            raise
        lines.append("%s: removed from the server" % name)
    return lines


class ServerRefused(RuntimeError):
    """A request the server or Cloudflare Access did not accept."""

    def __init__(self, message, code, reason=""):
        RuntimeError.__init__(self, message)
        self.code = code
        self.reason = reason


def server_reason(error):
    """The reason a NEXUS server gave, from its JSON reply, on one line and
    without control characters, since it is printed to the terminal."""
    try:
        reply = json.loads(error.read(4096).decode("utf-8", "replace"))
    except (ValueError, OSError, AttributeError):
        return ""
    reason = (reply.get("error") or reply.get("detail")) if isinstance(reply, dict) else None
    return one_line(CONTROL.sub(" ", reason), 300) if isinstance(reason, str) else ""


def send(opener, request, timeout):
    """Send one request. Returns (status, reply text) or raises ServerRefused."""
    try:
        with opener.open(request, timeout=timeout) as response:
            return response.getcode(), response.read(4096).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        reason = server_reason(error)
        if reason:
            raise ServerRefused("the server refused it (HTTP %d): %s" % (error.code, reason), error.code, reason)
        if error.code in (301, 302, 303, 307, 308, 401, 403):
            raise ServerRefused("the server refused the service token (HTTP %d); check the token and the Access policy" % error.code, error.code)
        raise ServerRefused("the server answered HTTP %d" % error.code, error.code)
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("could not reach the server (%s)" % type(error).__name__)


# ---------------------------------------------------------------- command line

def counts_line(snapshot):
    found = snapshot["summary"]["checks"]
    return "%s: %d items, %d errors, %d warnings, %d notes" % (
        snapshot["project"]["name"], snapshot["summary"]["items"], found["error"], found["warn"], found["info"],
    )


def repo_args(values):
    extra = {}
    for value in values or ():
        alias, sep, path = value.partition("=")
        if not sep or not ALIAS.match(alias) or not path:
            raise ValueError("--repo takes ALIAS=FOLDER, such as design=../acme-design")
        extra[alias] = str(Path(path).expanduser().resolve())
    return extra


def run_snapshot(args, home):
    results = select_projects(home, args.project, args.path, repo_args(args.repo))
    status = 0
    for name, project, reason in results:
        if project is not None:
            try:
                snapshot = make_snapshot(project, load_status(home, project.name), home=home, schema=args.format)
            except ValueError as error:
                reason = str(error)
                project = None
        if project is None:
            if args.json:
                _local_result(args, home, name, {"failure": reason}, "failed")
            else:
                say("%s: %s" % (name or "project", reason), sys.stderr)
            status = 1
            continue
        if args.json:
            if not args.print:
                save_snapshot(home, snapshot)
            _local_result(args, home, project.name, {"snapshot": snapshot})
            continue
        if args.print:
            sys.stdout.buffer.write(dump(snapshot).encode("utf-8"))
            sys.stdout.flush()
            continue
        path = save_snapshot(home, snapshot)
        say(counts_line(snapshot))
        say("  saved %s" % path)
    return status


def run_status(args, home):
    selected = select_projects(home, [args.project])[0]
    if selected[1] is None and (args.repository or args.part):
        raise ValueError(selected[2])
    if args.stage in ("07-sitemap", "08-screen-states"):
        raise ValueError("write the merged stage with the explicit wireframe key; old screen keys name different approval scopes")
    args.stage = canonical_stage(args.stage)
    writer = companion("records")
    if args.by is not None and not writer.role(args.by, SimpleNamespace(**globals()), home):
        raise companion("commands").CommandLine("--by needs a role without secrets or email addresses")
    if args.where is not None and not writer.safe_link(args.where, SimpleNamespace(**globals()), home):
        raise companion("commands").CommandLine("--where needs an HTTPS link without secrets or email addresses")
    written = writer.write(selected[1], home, args, globals()) if selected[1] else None
    if written is not None:
        entry, path = written
        if args.json:
            _local_result(args, home, args.project, {"stage": args.stage, "record": entry, "from": "repository"})
        else:
            say("%s %s: repository record saved" % (args.project, args.stage))
        return 0
    entry = record_status(
        home, args.project, args.stage, args.state, args.checkpoint, args.date, getattr(args, "next"),
        args.check or (), args.clear_checks, args.reset,
    )
    if args.json:
        _local_result(args, home, args.project, {"stage": args.stage, "record": entry, "from": "status-file"})
    elif not entry:
        say("%s %s: status removed" % (args.project, args.stage))
    else:
        say("%s %s: %s" % (args.project, args.stage, entry.get("state", "state not set")))
    return 0


def run_build(args, home):
    path, snapshots, notes = build_hub(home, args.project, args.out, scan=not args.no_scan)
    if args.json:
        for snapshot in snapshots:
            _local_result(args, home, snapshot["project"]["name"], {"page": str(path), "summary": snapshot["summary"]})
        for note in notes:
            _local_result(args, home, note.split(":", 1)[0], {"failure": note}, "failed")
        return int(bool(notes))
    for note in notes:
        say(note, sys.stderr)
    for snapshot in snapshots:
        say(counts_line(snapshot))
    say("Hub page: %s" % path)
    return 0


def _local_result(args, home, project, answer, state="done"):
    module = companion("commands")
    value = {"outcome": state, "answer": answer if state == "done" else None,
             "failure": answer.get("failure") if state != "done" else None}
    row = module.outcome(args.command, project, value)
    module.emit(args, module.scrub([row], home, os.environ, SimpleNamespace(**globals())), SimpleNamespace(**globals()))


def run_push(args, home):
    for line in push(home, args.project, args.url, args.dry_run):
        say(line)
    return 0


def run_remove(args, home):
    for line in remove(home, args.project, args.url, args.dry_run):
        say(line)
    return 0


class CommandParser(argparse.ArgumentParser):
    def error(self, message):
        safe = companion("commands").scrub(message, Path.home(), os.environ, SimpleNamespace(**globals()))
        super().error(safe)


def parser():
    top = CommandParser(prog="hub.py", description="CORTHEX hub: stages, checks and trace links of your projects.")
    top.add_argument("--home", help="the folder that holds .corthex (default: your home folder)")
    top.add_argument("--version", action="version", version="corthex-nexus " + VERSION)
    commands = top.add_subparsers(dest="command", required=True)

    snap = commands.add_parser("snapshot", help="read a project's stage sources and save a snapshot")
    snap.add_argument("project", nargs="*", help="registered project names (default: the project of the current folder)")
    snap.add_argument("--path", help="read the project in this folder instead")
    snap.add_argument("--repo", action="append", metavar="ALIAS=FOLDER", help="local checkout of another repository of the project")
    snap.add_argument("--print", action="store_true", help="print the snapshot instead of saving it")
    snap.add_argument("--format", choices=(LEGACY_SCHEMA, "corthex-hub/0.3", SCHEMA),
                      help="default: 0.2 for a legacy project, 0.4 for a new-key project; push negotiates the format")

    stat = commands.add_parser("status", help="record a stage's progress, last checkpoint and next action")
    stat.add_argument("project")
    stat.add_argument("stage", choices=ALL_STAGE_KEYS)
    stat.add_argument("--state", choices=STATES)
    stat.add_argument("--checkpoint", help="the last human checkpoint: what was approved, by whom, where")
    stat.add_argument("--date", help="the date of that checkpoint, YYYY-MM-DD")
    stat.add_argument("--next", help="the next action")
    stat.add_argument("--check", nargs=2, action="append", metavar=("LEVEL", "MESSAGE"), help="add a review finding; LEVEL is error, warn or info")
    stat.add_argument("--clear-checks", action="store_true", help="remove this stage's review findings first")
    stat.add_argument("--reset", action="store_true", help="remove everything recorded for this stage")

    build = commands.add_parser("build", help="refresh the snapshots and write the hub page")
    build.add_argument("project", nargs="*", help="only these registered projects (default: all)")
    build.add_argument("--out", help="write the page here (default: ~/.corthex/hub/index.html)")
    build.add_argument("--no-scan", action="store_true", help="use the saved snapshots without reading the projects again")

    send_cmd = commands.add_parser("push", help="send saved snapshots to your own NEXUS server")
    send_cmd.add_argument("project", nargs="*", help="projects to send (default: all in nexus.push)")
    send_cmd.add_argument("--url", help="the server address (default: CORTHEX_NEXUS_URL, then nexus.url in the profile)")
    send_cmd.add_argument("--dry-run", action="store_true", help="show what would be sent without sending it")

    drop = commands.add_parser("remove", help="show what removing projects from NEXUS deletes and where the user removes them; sends no removal")
    drop.add_argument("project", nargs="+", help="projects whose data to show")
    drop.add_argument("--url", help="the server address (default: CORTHEX_NEXUS_URL, then nexus.url in the profile)")
    drop.add_argument("--dry-run", action="store_true", help="the same: remove never sends a removal")
    companion("commands").configure(top, commands, {"snapshot":snap, "status":stat, "build":build, "push":send_cmd, "remove":drop}, None)
    companion("ci").configure(commands)
    companion("publication_v2").configure(commands)
    companion("stage_migration").configure(commands.add_parser("migrate-records", help="preview, apply or roll back a project stage migration"))
    return top


def main(argv=None):
    command_parser = parser()
    args = command_parser.parse_args(argv)
    home = Path(args.home).expanduser().resolve() if args.home else Path.home()
    commands = {"snapshot": run_snapshot, "status": run_status, "build": run_build, "push": run_push, "remove": run_remove}
    try:
        if args.command == "migrate-records":
            return companion("stage_migration").main(args, home)
        if args.command in ("preview-v2", "publish-v2"):
            return companion("publication_v2").main(args, home, SimpleNamespace(**globals()))
        if args.command == "setup-ci":
            return companion("ci").main(args, home, SimpleNamespace(**globals()))
        if args.command in companion("commands").ANSWERED:
            helper = SimpleNamespace(**globals())
            rows = companion("commands").execute(args, home, globals())
            result = companion("commands").emit(args, rows, helper)
            companion("ci").after_first(args, home, rows, helper)
            return result
        return commands[args.command](args, home)
    except companion("commands").CommandLine as error:
        command_parser.error(str(error))
    except (ValueError, RuntimeError, OSError) as error:
        safe_error = companion("commands").scrub(str(error), home, os.environ, SimpleNamespace(**globals()))
        if args.json:
            names = args.project if isinstance(args.project, list) else [args.project]
            for name in names or [""]:
                _local_result(args, home, name, {"failure": safe_error}, "failed")
        else:
            say("hub.py %s: %s" % (args.command, safe_error), sys.stderr)
        return 1


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())
