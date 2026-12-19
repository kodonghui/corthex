"""Stage 06's six redaction steps. Pure text transformation; errors propagate.

Limits use KiB (1024 UTF-8 bytes). The cut value is the original byte size,
not the redacted size. This module performs no I/O except environment access.
"""

import bisect
import datetime
import os
import re
from dataclasses import dataclass

ENTRY_BYTES = 512 * 1024
WINDOW_BYTES = 520 * 1024
MEMORY_KEYS = ("CORTHEX_MEMORY_ANTHROPIC_API_KEY", "CORTHEX_MEMORY_OPENAI_API_KEY")
SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE | re.ASCII)
SURROGATE = re.compile(r"[\ud800-\udfff]")
PRIVATE = re.compile(r"<private>[\s\S]*?(?:</private>|\Z)", re.IGNORECASE | re.ASCII)
# A value in quotes holds a backslash and the character after it, so JSON's \"
# does not end it. Its closing quote is optional: a value whose quote stays open
# runs on as far as its characters go, since an open quote hides nothing.
VALUE = (r'''"(?:[^"\\\r\n]|\\[^\r\n]){1,512}"?|'''
         r"""'(?:[^'\\\r\n]|\\[^\r\n]){1,512}'?|"""
         r'''[^\s"',;]{1,512}''')
# In quotes, SECRET_VALUE's 8 characters count either as written up to the first
# quote, as before quoted values held escapes, or with a backslash and the
# character after it as one, and its letter may follow a backslash, as in \u0061.
SECRET_VALUE = (r'''"(?=[^"\r\n]{8}|(?:[^"\\\r\n]|\\[^\r\n]){8})(?=(?:[^"\\\r\n]|\\[^\r\n]){0,512}\\?[A-Za-z])(?:[^"\\\r\n]|\\[^\r\n]){1,512}"?|'''
                r"""'(?=[^'\r\n]{8}|(?:[^'\\\r\n]|\\[^\r\n]){8})(?=(?:[^'\\\r\n]|\\[^\r\n]){0,512}\\?[A-Za-z])(?:[^'\\\r\n]|\\[^\r\n]){1,512}'?|"""
                r'''(?=[^\s"',;]{0,512}[A-Za-z])[^\s"',;]{8,512}''')
# Korean names, a particle, ":", "=" or white space, then a value of ASCII
# letters, digits and symbols only: a Hangul value is a sentence, not a secret.
# A name in quotes, as a JSON key, ends with its quote before ":" or "=".
# Quoted values may hold tabs and escapes and lack their closing quote, as above.
KO_PASSWORD = r"(?:비밀[ \t]?번호|비번|패스워드|암호)"
KO_KEY = (r"(?:API[ \t]?키|api[ \t]?키|액세스[ \t]?(?:토큰|키)|비밀[ \t]?키|인증[ \t]?키|시크릿(?:[ \t]?키)?|토큰"
          r"|키(?<![가-힣]키))")
KO_SEPARATOR = r'''(?:[은는이가을를][ \t]*(?:[:=][ \t]*)?|["']?[ \t]*[:=][ \t]*|[ \t]+)'''
KO_VALUE = (r'''"(?:[\t !#-\[\]-~]|\\[\t -~]){1,512}"?|'''
            r"""'(?:[\t -&(-\[\]-~]|\\[\t -~]){1,512}'?|"""
            r'''[!#-&(-+\--:<-~]{1,512}''')
KO_SECRET_VALUE = (r'''"(?=[ !#-~]{8}|(?:[\t !#-\[\]-~]|\\[\t -~]){8})(?=(?:[\t !#-\[\]-~]|\\[\t -~]){0,512}\\?[A-Za-z])(?:[\t !#-\[\]-~]|\\[\t -~]){1,512}"?|'''
                   r"""'(?=[ -&(-~]{8}|(?:[\t -&(-\[\]-~]|\\[\t -~]){8})(?=(?:[\t -&(-\[\]-~]|\\[\t -~]){0,512}\\?[A-Za-z])(?:[\t -&(-\[\]-~]|\\[\t -~]){1,512}'?|"""
                   r'''(?=[!#-&(-+\--:<-~]{0,512}[A-Za-z])[!#-&(-+\--:<-~]{8,512}''')
# The ASCII names of assigned secrets, each with up to 40 more of a name's characters.
PASSWORD_NAME = "(?:password|passwd|secret)[A-Za-z0-9_.-]{0,40}"
TOKEN_NAME = "(?:token|api[_-]?key|access[_-]?key)[A-Za-z0-9_.-]{0,40}"
# A JWT's payload and signature, after its header; `_jwts` uses them without the pattern's start check.
JWT_REST = r"\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"
PATTERNS = (
    ("private-key", r"-{5}BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY[A-Z ]{0,40}-{5}[\s\S]*?(?:-{5}END [A-Z0-9 ]{0,40}PRIVATE KEY[A-Z ]{0,40}-{5}|\Z)"),
    ("anthropic-key", r"sk-ant-[A-Za-z0-9_-]{20,}"),
    ("openai-key", r"sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{20,}"),
    ("github-token", r"gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,}"),
    ("gitlab-token", r"glpat-[A-Za-z0-9_-]{20,}"),
    ("slack-token", r"xox[abposr]-[A-Za-z0-9-]{10,}|https://hooks\.slack\.com/services/[A-Za-z0-9/_-]{8,}"),
    ("aws-key", r"(?:AKIA|ASIA)[A-Z0-9]{16}"),
    ("google-key", r"AIza[0-9A-Za-z_-]{35}|ya29\.[0-9A-Za-z_-]{20,}"),
    ("notion-token", r"ntn_[0-9]{11}[A-Za-z0-9]{35,}|secret_[A-Za-z0-9]{43,}"),
    ("supabase-key", r"sbp_[a-z0-9]{40,}|sb_secret_[A-Za-z0-9_-]{16,}"),
    ("atlassian-token", r"ATATT3[A-Za-z0-9_=-]{186,}"),
    ("stripe-key", r"[rs]k_(?:live|test|prod)_[A-Za-z0-9]{10,}"),
    ("huggingface-token", r"hf_[A-Za-z]{34,}"),
    ("npm-token", r"npm_[A-Za-z0-9]{36,}"),
    ("langsmith-key", r"lsv2_(?:pt|sk|tr)_[A-Za-z0-9_]{20,}|ls__[A-Za-z0-9]{20,}"),
    ("jwt", r"(?:(?<![A-Za-z0-9_-])|(?<=%[0-9A-Fa-f]{2}))eyJ[A-Za-z0-9_-]{8,}" + JWT_REST),
    ("url-credentials", r"(?<=://)[^/\s:@]{1,256}:[^/\s@]{1,256}(?=@)"),
    ("authorization", r"(?i)((?:proxy-)?authorization[ \t]*:[ \t]*)[^\r\n]+"),
    ("bearer-token", r"([Bb]earer[ \t]+)[A-Za-z0-9._~+/-]{16,}=*"),
    ("assigned-secret", "(?i)(" + PASSWORD_NAME + r'''["']?[ \t]*[:=][ \t]*)(?:''' + VALUE + ")"),
    ("assigned-secret", "(?i)(" + TOKEN_NAME + r'''["']?[ \t]*[:=][ \t]*)(?:''' + SECRET_VALUE + ")"),
    ("assigned-secret", "(" + KO_PASSWORD + KO_SEPARATOR + ")(?:" + KO_VALUE + ")"),
    ("assigned-secret", "(" + KO_KEY + KO_SEPARATOR + ")(?:" + KO_SECRET_VALUE + ")"),
    # Stage 06 prints these patterns, so no character class comes right before
    # a parenthesis, which Markdown would read as a link.
    ("resident-number", r"[0-9]{6}(?<![0-9]{7})-[1-8][0-9]{6}(?![0-9])"),
    ("resident-number", "(주민(?:등록)?번호" + KO_SEPARATOR + r'''["']?)[0-9]{6}[1-8][0-9]{6}(?![0-9])'''),
    ("phone-number", r"01(?<![0-9]01)[016789][ -][0-9]{3,4}[ -][0-9]{4}(?![0-9])"),
    ("account-number", r"(계좌(?:[ \t]?번호)?" + KO_SEPARATOR + r'''["']?(?:[가-힣A-Za-z]{1,12}[ \t]+)?)(?!-)(?:-?[0-9]){10,16}(?![0-9])'''),
    ("card-number", r"[0-9]{4}(?<![0-9]{5})(?:[0-9]{9,15}|(?:[ -][0-9]{3,6}){2,4})(?![0-9])"),
)
COMPILED = tuple((kind, re.compile(pattern)) for kind, pattern in PATTERNS)
# The services' key and token formats, which step 5 matches together: one can hold another,
# as an Atlassian token can hold AIza and 35 characters. None has a group or a check.
FORMATS = frozenset(kind for kind, _ in PATTERNS[1:[kind for kind, _ in PATTERNS].index("jwt") + 1])
# Step 5 finds bearer tokens with the formats and step 4's values: a bearer token holds only token
# characters, so a mark inside it would end it and leave the rest of it in the text (BUG-005). The
# value after `Authorization:` is found with them too, since a bearer token written right before the
# name takes its letters, which would leave the value without its name.
JOINED = FORMATS | {"bearer-token", "authorization"}
# The value after `Authorization:` takes the rest of its line, a mark too, so it is looked for once,
# in step 1's text with the private spans, the key blocks and step 4's values hidden, as their marks
# hid them when steps 2 to 4 ran first (`_hide`): a header inside one of them is none, and one whose
# value holds one that runs past the line's end takes the rest of the line where it ends. The URL
# credentials are hidden too, as url-credentials' mark hid them when it ran before the header (`_once`).
ONCE = frozenset({"authorization"})
CREDENTIALS = next(pattern for kind, pattern in COMPILED if kind == "url-credentials")
# The assignments by an ASCII name, `password` to `access_key`, whose letters token characters can take: a
# format, a JWT or a bearer token written right before the name takes them, and the assignment's value
# would then stay. So one whose name a joined match takes in part is found with them (`_once`).
NAMED = tuple(pattern for kind, pattern in COMPILED if kind == "assigned-secret" and pattern.pattern.isascii())
# Where one of them may start, with the group of its pattern: its name, then a quote, white space, `:` or
# `=`, within 51 characters. A name's characters end at the first that NOT_NAME finds.
NAME = re.compile("(?i)(?=(?:(" + PASSWORD_NAME + ")|(" + TOKEN_NAME + "))[\"' \t:=])")
NOT_NAME = re.compile("(?i)[^A-Za-z0-9_.-]")
# Longer than every format's fixed beginning, the Slack webhook's address of 33 characters being the
# longest, and than every key of fixed length, Google's 39 characters being the longest.
REACH = 64
REST = re.compile(JWT_REST)
NOT_TOKEN = re.compile("[^A-Za-z0-9_-]")
SEPARATOR = re.compile("[ -]")
# Luhn doubles every second digit from the right; these are the doubled digits' digit sums.
DOUBLED = str.maketrans("0123456789", "0246813579")
# A number directly followed by one of these is a count, as in 비밀번호 8자 이상.
COUNTER = re.compile("자|글자|문자|회|번|개|단계|일|시간|분|초|년|이상|이하|이내|미만|초과")
# The first of a quote or a line end.
LINE_QUOTE = {quote: re.compile("[" + quote + "\r\n]") for quote in "\"'"}


def _open(value):
    """A value that begins with a quote and that no closing quote ends."""
    if value[0] not in "\"'":
        return False
    if len(value) < 2 or value[-1] != value[0]:
        return True
    body = value[1:-1]
    return (len(body) - len(body.rstrip("\\"))) % 2 == 1  # an odd run of backslashes escapes the last quote


def _phrase(match):
    """A Korean value's quote, left open before a character outside ASCII such as
    Hangul, holds a phrase when a quote of its kind closes it later on the line,
    right after a character other than white space, as in
    API 키는 "Settings 메뉴"에서 만듭니다. Any other open quote hides nothing, and
    a value that holds a backslash is code, never a phrase."""
    value = match.string[match.end(1):match.end()]
    if "\\" in value or not _open(value):
        return False
    after = match.string[match.end():match.end() + 1]
    if not after or after.isascii():  # the end of the text or line, the length limit or a lone backslash
        return False
    found = LINE_QUOTE[value[0]].search(match.string, match.end())
    # A quote after white space opens another quoted text instead.
    return found is not None and found.group() == value[0] and not match.string[found.start() - 1].isspace()


def _korean_value(match):
    """After a Korean password name: not punctuation alone, a count or a phrase in quotes.
    A value with a letter or a backslash is never a count."""
    value = match.string[match.end(1):match.end()]
    if not re.search("[A-Za-z0-9]", value) or _phrase(match):
        return False
    if value[0] in "\"'" and not _open(value) or re.search(r"[A-Za-z\\]", value):
        return True
    return not COUNTER.match(match.string, match.end())


def _korean_key(match):
    """After a Korean key name: not a phrase in quotes."""
    return not _phrase(match)


def _birth_date(match):
    """YYMMDD is a date of the century that the seventh digit gives (1, 2, 5, 6: 1900s; 3, 4, 7, 8: 2000s)."""
    start = match.end(1) if match.re.groups else match.start()
    digits = match.string[start:match.end()].replace("-", "")
    century = 1900 if digits[6] in "1256" else 2000
    try:
        datetime.date(century + int(digits[:2]), int(digits[2:4]), int(digits[4:6]))
    except ValueError:
        return False
    return True


def _industry(digits):
    """Payment card numbers begin with 3, 4, 5, 6 or 9, or with 2221 to 2720."""
    return digits[0] in "34569" or 2221 <= int(digits[:4]) <= 2720


def _card(digits):
    """13 to 19 digits of a payment card's industry that pass the Luhn check."""
    return (13 <= len(digits) <= 19 and _industry(digits) and
            (sum(map(int, digits[-1::-2])) + sum(map(int, digits[-2::-2].translate(DOUBLED)))) % 10 == 0)


def _account(match):
    """An amount of money in won after the name is not an account number."""
    return not match.string.startswith("원", match.end())


def _check(kind, pattern):
    if kind == "assigned-secret" and pattern.startswith("(" + KO_PASSWORD):
        return _korean_value
    if kind == "assigned-secret" and pattern.startswith("(" + KO_KEY):
        return _korean_key
    return {"resident-number": _birth_date, "account-number": _account}.get(kind)


# A pattern with a check replaces only the matches that pass it; others stay as they are.
CHECKS = {compiled: _check(kind, compiled.pattern) for kind, compiled in COMPILED if _check(kind, compiled.pattern)}


@dataclass(frozen=True)
class Redacted:
    text: str
    cut: object = None


def _unicode(text):
    # Keep ordinary scalar text fast; preserve pairs and replace lone units.
    if not SURROGATE.search(text):
        return text
    return text.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")


def _clip(text, limit):
    data = text.encode("utf-8")
    return data[:limit].decode("utf-8", "ignore"), len(data)


def _adjust(boundary, start, end, emitted):
    """Shift an incoming cutoff, keeping a marker that starts before it."""
    return emitted - (min(end, boundary) - start) if boundary is not None and start < boundary else 0


def _cards(text, pattern, mark, boundary):
    """Replace each card number: the most groups of a match, from its first, that pass `_card`.

    The groups can run on into a number written after the card, such as a
    security code or a second card. The card then ends at an earlier group, and
    the search goes on right after it. A match without a card stays.
    """
    pieces, used, position, delta = [], 0, 0, 0
    while True:
        match = pattern.search(text, position)
        if match is None:
            break
        position = end = match.end()
        # Every candidate begins as the match does, so one industry check serves them all.
        if not _industry(match.group(0)):
            continue
        groups = SEPARATOR.split(match.group(0))
        while groups and not _card("".join(groups)):
            end -= len(groups.pop()) + 1  # the last group and the separator before it
        if groups:
            pieces += [text[used:match.start()], mark]
            if boundary is not None:
                delta += _adjust(boundary, match.start(), end, len(mark))
            used = position = end
    return "".join(pieces) + text[used:], None if boundary is None else boundary + delta


def _replace(text, pattern, kind, boundary):
    mark = "[redacted:" + kind + "]"
    if kind == "card-number":
        return _cards(text, pattern, mark, boundary)
    check = CHECKS.get(pattern)
    if boundary is None:
        return pattern.sub(lambda m: m.group(0) if check and not check(m) else
                           (m.group(1) if pattern.groups else "") + mark, text), None
    delta = 0
    def emit(match):
        nonlocal delta
        if check and not check(match):
            return match.group(0)
        prefix = match.group(1) if pattern.groups else ""
        start = match.end(1) if pattern.groups else match.start()
        delta += _adjust(boundary, start, match.end(), len(mark))
        return prefix + mark
    return pattern.sub(emit, text), boundary + delta


def _every(pattern, text):
    """The span of each match of a pattern that runs past the ones before it, as (start, end).

    A match can start inside an earlier match of its pattern and run past its end,
    as a whole key can follow a few characters that begin one. So after each match
    the search goes on from one character after its start, not from its end. A
    match that ends inside the earlier ones adds nothing; the search then goes on
    from REACH characters before its end, if that is later, which keeps it linear.
    A match that starts further inside would take the character that stopped the
    shorter one past its own fixed beginning, and no joined pattern takes there a
    character that ends another of its matches (TC-440 compares this search with
    one from every start). A span leaves out the pattern's group, whose text stays
    before the mark.
    """
    covered = position = 0
    while True:
        match = pattern.search(text, position)
        if match is None:
            return
        if match.end() > covered:
            yield match.end(1) if pattern.groups else match.start(), match.end()
            covered, position = match.end(), match.start() + 1
        else:
            position = max(match.start() + 1, match.end() - REACH)


def _period(value):
    """The least shift after which a value matches itself: its length less its longest border."""
    border, borders = 0, [0] * len(value)
    for index in range(1, len(value)):
        while border and value[index] != value[border]:
            border = borders[border - 1]
        if value[index] == value[border]:
            border += 1
        borders[index] = border
    return len(value) - border


def _places(text, value):
    """Each run of places where a value occurs, places that overlap joined, as (start, end).

    A value occurs again inside one of its places only a period of it later. So
    the next place starts no sooner than the value's least period p after the
    last, and there just when the p characters after the last place end the value
    again; a place further inside overlaps the last by fewer than p characters and
    is searched for once. Checking p characters, not the whole value, keeps a
    value that repeats a short period, such as one character twelve times, linear
    in the text's length. The places of a run share their length and kind, so one
    span for the run marks what a span for each place would.
    """
    start = text.find(value)
    if start < 0:
        return
    length, period = len(value), _period(value)
    tail = value[length - period:]
    while start >= 0:
        first, end = start, start + length
        while period < length:
            if text.startswith(tail, end):
                start, end = start + period, end + period
                continue
            start = text.find(value, start + period + 1, end + length - 1)
            if start < 0:
                break
            end = start + length
        yield first, end
        start = text.find(value, end)


def _jwts(text, ends):
    """The JWT that starts right where a span, a value or a match ends, for each such end, as (start, end).

    A mark ends in `]`, after which a JWT may start, so a JWT right after a span, a
    value or a match is found only once the marks stand, and a key or a value inside
    it would by then be marked too and break it. So the JWT is looked for at each
    such end in the same text, as if the mark stood before it. A JWT's header takes
    the whole run of token characters after `eyJ`, so JWTs whose headers end in the
    same run end alike: each run's end is found and tried once, which keeps this
    linear.
    """
    known, run = {}, -1
    for start in sorted(set(ends)):
        if not text.startswith("eyJ", start):
            continue
        if start + 3 > run:
            other = NOT_TOKEN.search(text, start + 3)
            run = other.start() if other else len(text)
        if run - start - 3 < 8:
            continue
        if run not in known:
            match = REST.match(text, run)
            known[run] = match.end() if match else None
        if known[run] is not None:
            yield start, known[run]


def _hide(text, spans):
    """Step 1's text with the characters of `spans`, (start, end) in order of their starts, hidden.

    When steps 2 to 4 ran first, a mark stood in place of each span, block and
    value: no name or line inside it was read, and the line it stood on went on
    after it. NUL characters, which no name, line end, or BEGIN or END line
    holds, hide the spans in the same way and keep every other character's place.
    """
    pieces, used = [], 0
    for start, end in spans:
        if end > used:
            start = max(start, used)
            pieces += [text[used:start], "\0" * (end - start)]
            used = end
    return "".join(pieces) + text[used:]


def _blocks(text, private):
    """Step 3's key blocks in step 1's text, as (start, end): a line inside a private span counts for none.

    When step 2 ran first, a span's mark stood in place of the lines inside it, so
    such a line neither began nor ended a block; the spans are hidden here in the
    same way, so that the blocks are those that step 3 found then.
    """
    return [match.span() for match in COMPILED[0][1].finditer(_hide(text, private) if private else text)]


def _runs(found):
    """Found items, (start, end, shorter, rank), that overlap joined into runs of the same form.

    Each run covers the characters of its items and takes the kind of the longest,
    or of the first among equally long ones. `found` is sorted in place.
    """
    found.sort()
    runs = []
    for start, end, shorter, rank in found:
        if runs and start < runs[-1][1]:
            run = runs[-1]
            run[1] = max(run[1], end)
            run[2:] = min(run[2:], [shorter, rank])
        else:
            runs.append([start, end, shorter, rank])
    return runs


def _credentials(text, runs, kinds):
    """url-credentials' matches in the text with each run's mark in its place, as (start, end) in `text`.

    When the patterns ran one by one, url-credentials ran after the spans, the key
    blocks, the values and the formats had become marks, and a mark's length and
    its colon decide where its match ends; so it is looked for with the marks in
    their places. A match starts right after `://` and ends right before `@`,
    which no mark holds, so each of its ends lies outside the marks, or at the
    start of one, and is taken back to `text` across the marks before it.
    """
    marked, starts, places, used, shift = [], [], [], 0, 0
    for start, end, _, rank in runs:
        mark = "[redacted:" + kinds[rank] + "]"
        marked += [text[used:start], mark]
        starts.append(start + shift)
        shift += len(mark) - (end - start)
        places.append((start, shift))
        used = end
    marked = "".join(marked) + text[used:]

    def back(position):
        index = bisect.bisect_right(starts, position) - 1
        if index < 0:
            return position
        start, shift = places[index]
        return start if position == starts[index] else position - shift
    return [(back(match.start()), back(match.end())) for match in CREDENTIALS.finditer(marked)]


def _once(text, hidden, found, patterns, kinds):
    """The matches of the patterns in ONCE and of the assignments in NAMED, as found items, in step 1's text
    with `hidden` hidden.

    When the patterns ran one by one, url-credentials ran before `authorization` and
    the assignments, and its mark hid a header or a name inside an address's user
    name and password. So where the text holds `://` and a header or an item is
    found, url-credentials is looked for first, with the marks of the items in their
    places (`_credentials`), and its matches are hidden too.

    An assignment counts only where a run of the items covers part of its name,
    which the run's mark would take; its value is the item, named last. A name and
    its characters are at most 50 long, so such a name starts inside the run or less
    than 50 characters before it, and at most 50 characters before the first
    character from the run's start on that no name holds (NOT_NAME). Only there is
    one looked for (NAME), each pattern going on from the end of its last match
    there, as its search through the text would. The other assignments are found
    after the joined search, with the other patterns.
    """
    once = [(rank, pattern) for rank, (kind, pattern) in enumerate(patterns, 4) if kind in ONCE]
    runs = _runs(found)
    if "://" in text and (runs or any(pattern.search(text) for _, pattern in once)):
        hidden = sorted(hidden + _credentials(text, runs, kinds))
    hidden_text = _hide(text, hidden) if hidden else text
    matches = [(start, end, start - end, rank) for rank, pattern in once for start, end in _every(pattern, hidden_text)]
    starts, named, places, stop, covered = [run[0] for run in runs], len(kinds) - 1, [], 0, [0] * len(NAMED)
    for start, end, _, _ in runs:
        if stop < start:  # the first character from the run's start on that no name holds
            other = NOT_NAME.search(hidden_text, start)
            stop = other.start() if other else len(hidden_text)
        low = max(start - 49, stop - 50)
        if low < end and places and low <= places[-1][1] + 51:  # the last place's search reads that far anyway
            places[-1][1] = end
        elif low < end:
            places.append([low, end])

    def taken(start, end):
        """Whether a run covers a character from `start` to `end`."""
        index = bisect.bisect_right(starts, start) - 1
        return index >= 0 and runs[index][1] > start or index + 1 < len(runs) and starts[index + 1] < end
    for low, high in places:
        for name in NAME.finditer(hidden_text, low, high + 51):
            place, index = name.start(), name.lastindex - 1
            if place >= high:
                break
            match = NAMED[index].match(hidden_text, place) if place >= covered[index] else None
            if match:
                covered[index] = match.end()
                if taken(place, match.end(1)):
                    matches.append((match.end(1), match.end(), match.end(1) - match.end(), named))
    return matches


def _join(text, values, patterns, boundary):
    """Steps 2 to 5: the private spans, the key blocks, step 4's values and the joined patterns, in the same text.

    Run one after another, a span, a value or a format found inside a longer one
    would break it and leave the rest of it in the text, as an environment value
    inside an Atlassian token, a key inside a bearer token or a key block inside an
    environment value would (BUG-003, BUG-005, BUG-006). So each span and each
    value is found wherever it occurs and each pattern with every match that
    `_every` gives, in the same text, and those that overlap become one mark over
    the characters they cover, named for the longest of them, or for the first
    among equally long ones: the memory keys, the other values, the private spans,
    the key blocks, then the patterns in order, the assignments last. A JWT right
    after a span, a value or a match, where a mark will stand, is looked for in the
    same text (`_jwts`). A mark can still let another match start, so the patterns
    are searched again until none is found; the values, the spans, the blocks, the
    patterns in ONCE and the assignments whose names a match takes are looked for
    once, in step 1's text, the last two with the others and the URL credentials
    hidden (`_once`), after the JWTs: a header's value ends at a line's end or the
    text's, where no JWT starts, and `assigned-secret` came after `jwt`.
    """
    kinds = (("memory-key", "environment", "private", "private-key") + tuple(kind for kind, _ in patterns) +
             ("assigned-secret",))
    jwt = kinds.index("jwt") if "jwt" in kinds else None
    first = True
    while True:
        found = []
        if first:
            for value, kind in values.items():
                found += [(start, end, -len(value), kinds.index(kind)) for start, end in _places(text, value)]
            private = [match.span() for match in PRIVATE.finditer(text)]
            found += [(start, end, start - end, 2) for start, end in private]
            found += [(start, end, start - end, 3) for start, end in _blocks(text, private)]
            hidden = sorted(item[:2] for item in found)
        for rank, (kind, pattern) in enumerate(patterns, 4):
            if kind not in ONCE:
                found += [(start, end, start - end, rank) for start, end in _every(pattern, text)]
        if jwt is not None:
            found += [(start, end, start - end, jwt) for start, end in _jwts(text, [end for _, end, _, _ in found])]
        if first:
            found += _once(text, hidden, found, patterns, kinds)
            first = False
        if not found:
            return text, boundary
        pieces, used, delta = [], 0, 0
        for start, end, _, rank in _runs(found):
            mark = "[redacted:" + kinds[rank] + "]"
            pieces += [text[used:start], mark]
            if boundary is not None:
                delta += _adjust(boundary, start, end, len(mark))
            used = end
        text = "".join(pieces) + text[used:]
        if boundary is not None:
            boundary += delta


def _values(environment):
    """Step 4's values of 12 characters or more, each with its kind."""
    values = {}
    for name, value in environment.items():
        if not isinstance(name, str) or not isinstance(value, str):
            continue
        if name not in MEMORY_KEYS and not SECRET_NAME.search(name):
            continue
        value = _unicode(value)
        if len(value) < 12:
            continue
        if name in MEMORY_KEYS:
            values[value] = "memory-key"
        else:
            values.setdefault(value, "environment")
    return values


def _patterns(text, values, boundary):
    """Steps 2 to 5: the spans, the values and the joined patterns together, then each other pattern in order."""
    patterns = COMPILED[1:]
    text, boundary = _join(text, values, [item for item in patterns if item[0] in JOINED], boundary)
    for kind, pattern in patterns:
        if kind not in JOINED:
            text, boundary = _replace(text, pattern, kind, boundary)
    return text, boundary


def redact(text, environment=None):
    """Return redacted text and optional original bytes; never catch an error."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    # 1. Normalize lone surrogates before byte counts and the guard window.
    text = _unicode(text)
    text, original = _clip(text, WINDOW_BYTES)
    cut = original > WINDOW_BYTES
    boundary = None
    if cut:
        prefix = text.encode("utf-8")[:ENTRY_BYTES].decode("utf-8", "ignore")
        boundary = len(prefix)
        # A source character/marker starting before the byte point belongs to
        # its prefix even if that scalar straddles it. The final cut is safe.
        if len(prefix.encode("utf-8")) < ENTRY_BYTES:
            boundary += 1
    # 4. All environment values are used only for redaction, never API auth.
    values = _values(dict(os.environ) if environment is None else environment)
    # 2–5. Private spans, key blocks, values and patterns; each pattern keeps its name/header group.
    text, boundary = _patterns(text, values, boundary)
    # 6. A cut in either step reports the size before any transformation.
    if boundary is not None:
        text = text[:boundary]
    text, size = _clip(text, ENTRY_BYTES)
    return Redacted(text, original if cut or size > ENTRY_BYTES else None)
