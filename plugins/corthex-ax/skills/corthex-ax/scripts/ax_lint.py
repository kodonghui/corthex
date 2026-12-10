#!/usr/bin/env python3
"""Read-only checks for the mistakes the first AX engagement made.

    ax_lint.py slide-spec FILE     plans, schedules, owners or criteria without the client's words
    ax_lint.py deck FILE           deck motion gated on the OS setting, no manual switch, no easing
    ax_lint.py delivery-mail FILE  contract terms or next-stage conditions in the delivery mail
    ax_lint.py status FILE         a status report with no time of reading and no "as of the last report"

Prints one finding per line as `file:line: rule: message`; `--json` prints a list.
Exit 0 when clean, 1 with findings, 2 on a usage or read error.
Python 3.8+, standard library only. It reads the file and writes nothing.
"""

import argparse
import json
import re
import sys

# A slide heading in a spec: "##### 4장 · 문제의식", "### 4장 · …" or "## Slide 4 · …".
SLIDE_HEADING = re.compile(r"^#{2,6}\s*(?:화면\s*)?(?:\d+(?:-\d+)?\s*장|slide\s+\d+(?:-\d+)?)\b.*$", re.IGNORECASE)
PLAN_WORDS = re.compile(
    r"도입\s*순서|주차|첫\s*달|일정|로드맵|담당자\s*지정|판정\s*기준|확대\s*기준|완료\s*기준|마일스톤"
    r"|\brollout\b|\bschedule\b|\broadmap\b|\bmilestone|\bweek\s*\d|\bowner(?:s)?\b|\bcriteria\b",
    re.IGNORECASE,
)
SOURCE_LINE = re.compile(r"(근거|출처|source)\s*[:：]", re.IGNORECASE)
CLIENT_SOURCE = re.compile(
    r"(고객|클라이언트|client).{0,40}?(미팅|메일|카톡|채팅|전사|통화|meeting|mail|chat|transcript|call)"
    r"|(미팅|메일|카톡|채팅|전사|meeting|mail|chat|transcript).{0,20}?\d{1,2}[/.-]\d{1,2}",
    re.IGNORECASE,
)
# A client source counts only with the date it was said: 12/8, 12.8, 2026-12-08 or 12월 8일.
SOURCE_DATE = re.compile(r"\d{1,2}[/.-]\d{1,2}|\d{4}-\d{2}-\d{2}|\d{1,2}\s*월\s*\d{1,2}\s*일")
SLIDE_NUMBER = re.compile(r"(\d+(?:-\d+)?)\s*장|slide\s+(\d+(?:-\d+)?)", re.IGNORECASE)
OUR_PROPOSAL = re.compile(r"우리\s*제안|our\s+proposal", re.IGNORECASE)
OPEN_DECISIONS = re.compile(r"같이\s*정할\s*것|정할\s*것|open\s+decisions?", re.IGNORECASE)

MOTION_QUERY = r"matchMedia\s*\(\s*['\"][^'\"]*prefers-reduced-motion[^'\"]*['\"]\s*\)"
REDUCED_MOTION_JS = re.compile(r"([A-Za-z_$][\w$]*)\s*=[^;\n]*" + MOTION_QUERY)
REDUCED_MOTION_INLINE = re.compile(MOTION_QUERY + r"\s*(?:\.matches|\.addEventListener|\.addListener|\.onchange)")
REDUCED_MEDIA = re.compile(r"@media[^{]*prefers-reduced-motion\s*:\s*reduce[^{]*\{")
STEP_SELECTOR = re.compile(r"data-step|\.step\b|\.build\b|\.reveal\b")
# A selector for the revealed state only restates the end of a reveal; it does not remove the build.
REVEALED_STATE = re.compile(r"\.(?:in|on|shown|visible|revealed|built|done|is-in|is-visible)\b|\[data-(?:shown|in)\b")
# Every element: "*", "*::before", "html *", "body *" or ":root *" on its own.
UNIVERSAL_SELECTOR = re.compile(r"^\s*(?:(?:html|body|:root)\s+)?\*(?:::?(?:before|after))?\s*$")
STEP_REMOVED = re.compile(r"animation\s*:\s*none|transition\s*:\s*none|opacity\s*:\s*1\b|visibility\s*:\s*visible")
FADE_REMOVED = re.compile(r"animation\s*:\s*none|transition\s*:\s*none|animation-duration\s*:\s*0|transition-duration\s*:\s*0")
# A browser also ends an element at "</script >" or "</SCRIPT foo>", so end tags allow attributes and spaces.
SCRIPT_BLOCK = re.compile(r"<script\b[^>]*>(.*?)</script\b[^>]*>", re.IGNORECASE | re.DOTALL)
HIDDEN_BLOCKS = re.compile(r"<script\b.*?</script\b[^>]*>|<style\b.*?</style\b[^>]*>|<!--.*?--!?>"
                           r"|<aside\b[^>]*class\s*=\s*['\"][^'\"]*\bnotes\b[^'\"]*['\"][^>]*>.*?</aside\b[^>]*>", re.IGNORECASE | re.DOTALL)
MANUAL_KEY = re.compile(r"""(?:key\s*===?\s*|lower\s*===?\s*|case\s+)['"]m['"]|['"]KeyM['"]""", re.IGNORECASE)
EASING = re.compile(r"cubic-bezier\(|ease-out|ease-in-out")
STORAGE = re.compile(r"localStorage\.(?:getItem|setItem)")
TRY_BLOCK = re.compile(r"\btry\s*\{|\btry\s*$")
BANNED_DECK = re.compile(
    r"가상\s*데이터|가짜\s*데이터|목업|예시\s*화면|점을\s*누르면|클릭하세요|해커톤|가상의\s*이야기|mock-?up|click here|fake data",
    re.IGNORECASE,
)

NEXT_STAGE = re.compile(
    r"하자\s*보수|유지\s*보수|무상\s*(?:수리|보증|기간)|보증\s*기간|2\s*단계|다음\s*단계|계약\s*(?:조건|서|기간)|할인|착수금|잔금"
    r"|warranty|maintenance|next\s+(?:stage|phase)|contract\s+terms|discount",
    re.IGNORECASE,
)

STATUS_TIME = re.compile(r"(?<!\d)\d{1,2}:\d{2}(?!\d)")
# Words for having looked, in the past: "확인했", "열어 보니", "opened". A plan ("확인하겠습니다") does not count.
STATUS_CHECKED = re.compile(r"확인(?:했|함|한\s|결과|시각)|열어\s*(?:보니|봤|확인)|열었|읽었|읽음|봤습니다|opened|checked|read at|as read", re.IGNORECASE)
STATUS_PLANNED = re.compile(r"예정|하겠|할\s*게|will\b|going to|planned", re.IGNORECASE)
STATUS_LAST_REPORT = re.compile(r"마지막\s*보고\s*기준|as of the last report", re.IGNORECASE)


def _slides(lines):
    """Yield (heading line number, heading text, [(line number, text), ...]) per slide."""
    current = None
    for number, text in enumerate(lines, 1):
        if SLIDE_HEADING.match(text.strip()):
            if current:
                yield current
            current = (number, text.strip(), [])
        elif current and re.match(r"^#{1,4}\s", text) and not SLIDE_HEADING.match(text.strip()):
            # a higher-level section ends the slide
            yield current
            current = None
        elif current:
            current[2].append((number, text))
    if current:
        yield current


def check_slide_spec(lines):
    findings = []
    seen = {}
    for number, heading, body in _slides(lines):
        found = SLIDE_NUMBER.search(heading)
        key = (found.group(1) or found.group(2)) if found else re.sub(r"\s+", " ", heading.lstrip("#").strip())
        if key in seen:
            findings.append((number, "one-heading", "slide %s repeats line %d; keep one heading per slide" % (key, seen[key])))
        seen.setdefault(key, number)
        open_slide = bool(OPEN_DECISIONS.search(heading))
        source_lines = [text for _, text in body if SOURCE_LINE.search(text)]
        client_sourced = any(CLIENT_SOURCE.search(text) and SOURCE_DATE.search(text) for text in source_lines)
        proposal = any(OUR_PROPOSAL.search(text) for text in source_lines)
        for line_number, text in [(number, heading)] + body:
            if SOURCE_LINE.search(text) or not PLAN_WORDS.search(text):
                continue
            if open_slide:
                continue
            if not client_sourced or proposal:
                findings.append((line_number, "client-plan",
                                 "a plan, schedule, owner or criterion without the client's words as its source; "
                                 "cite the client (channel and date) or move it to the open-decisions slide as a blank"))
    return findings


def _media_blocks(text):
    """Yield (start offset, body) of each reduced-motion @media block."""
    for match in REDUCED_MEDIA.finditer(text):
        depth, index = 1, match.end()
        while index < len(text) and depth:
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
            index += 1
        yield match.start(), text[match.end():index - 1]


def _scripts(text, html):
    """Yield (offset, script text without comments) for each script; a non-HTML file is one script."""
    blocks = [(m.start(1), m.group(1)) for m in SCRIPT_BLOCK.finditer(text)] if html else [(0, text)]
    for offset, body in blocks:
        # Blank out comments but keep offsets and line breaks.
        body = re.sub(r"/\*.*?\*/|(?<![:\\'\"])//[^\n]*", lambda m: re.sub(r"[^\n]", " ", m.group(0)), body, flags=re.DOTALL)
        yield offset, body


def _step_compound(selector):
    """The last compound selector that names a step, or None."""
    compounds = [c for c in re.split(r"\s*[>+~]\s*|\s+", selector.strip()) if c]
    named = [c for c in compounds if STEP_SELECTOR.search(c)]
    return named[-1] if named else None


def _reduced_motion_findings(lines, text):
    """The build must not depend on the OS setting; only movement may be dropped.

    A script that only declares the query and never uses it passes; any use of the
    query, by name or inline (a condition, a listener, a call), is a finding."""
    findings = []
    html = bool(re.search(r"<(?:script|html|section|style)\b", text, re.IGNORECASE))
    for offset, body in _scripts(text, html):
        def line_of(index):
            return text.count("\n", 0, offset + index) + 1
        for match in REDUCED_MOTION_INLINE.finditer(body):
            findings.append((line_of(match.start()), "os-motion",
                             "the script reads the OS reduced-motion setting; the build must run whatever the setting"))
        for match in REDUCED_MOTION_JS.finditer(body):
            name = match.group(1)
            for use in re.finditer(r"(?<![\w$.])%s(?![\w$])" % re.escape(name), body):
                if match.start() <= use.start() < match.end():
                    continue
                findings.append((line_of(use.start()), "os-motion",
                                 "the build depends on the OS reduced-motion setting (%s); keep the sequence and drop only movement" % name))
    for start, body in _media_blocks(text):
        number = text.count("\n", 0, start) + 1
        for rule in re.finditer(r"([^{}]+)\{([^{}]*)\}", body):
            selector, declarations = rule.group(1), rule.group(2)
            if selector.strip().startswith("@") or re.match(r"\s*(?:from|to|\d+%)\s*$", selector):
                continue
            parts = [s.strip() for s in selector.split(",")]
            # Judge the step by its own compound selector: ".slide.on [data-step]" is a step before its reveal.
            steps = [_step_compound(s) for s in parts if STEP_SELECTOR.search(s)]
            before_reveal = [c for c in steps if c is not None and not REVEALED_STATE.search(c)]
            revealed = [c for c in steps if c is not None and REVEALED_STATE.search(c)]
            if before_reveal and STEP_REMOVED.search(declarations):
                findings.append((number, "os-motion",
                                 "a reduced-motion block removes the build steps; under that setting drop only movement (translate, scale) and keep fading and order"))
                break
            if revealed and FADE_REMOVED.search(declarations):
                findings.append((number, "os-motion",
                                 "a reduced-motion block turns off the reveal's transition or animation, so steps appear without fading; drop only movement"))
                break
            if any(UNIVERSAL_SELECTOR.match(s) for s in parts) and FADE_REMOVED.search(declarations):
                findings.append((number, "os-motion",
                                 "a reduced-motion block turns off every transition or animation, fades included; drop only movement"))
                break
    return findings


def check_deck(lines):
    findings = []
    text = "\n".join(lines)
    findings.extend(_reduced_motion_findings(lines, text))
    # Only text shown on the screen counts: notes, scripts, styles and comments are blanked first.
    screen = HIDDEN_BLOCKS.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    for number, line in enumerate(screen.split("\n"), 1):
        if BANNED_DECK.search(line):
            findings.append((number, "meta-text", "production, data or operating note on a slide: move it to speaker notes"))
    if not MANUAL_KEY.search(text):
        findings.append((1, "manual-key", "no key to switch automatic and manual reveal (M)"))
    if not EASING.search(text):
        findings.append((1, "easing", "no easing curve found for reveals"))
    for number, line in enumerate(lines, 1):
        if STORAGE.search(line) and not TRY_BLOCK.search(line) and not TRY_BLOCK.search(lines[number - 2] if number > 1 else ""):
            findings.append((number, "storage", "localStorage access outside try/catch"))
    return findings


def check_delivery_mail(lines):
    findings = []
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("<!--"):
            continue
        if NEXT_STAGE.search(stripped):
            findings.append((number, "this-stage-only",
                             "contract terms or a next-stage condition in the delivery mail; keep only this stage's deliverables"))
    return findings


def check_status(lines):
    head = "\n".join(lines[:3])
    if STATUS_LAST_REPORT.search(head):
        return []
    for line in lines:
        if STATUS_TIME.search(line) and STATUS_CHECKED.search(line) and not STATUS_PLANNED.search(line):
            return []
    return [(1, "open-first",
             "no time of reading the live artefact; open it and give the time, or start with \"as of the last report\"")]


CHECKS = {
    "slide-spec": check_slide_spec,
    "deck": check_deck,
    "delivery-mail": check_delivery_mail,
    "status": check_status,
}


def run(kind, path):
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    return [{"file": path, "line": n, "rule": r, "message": m} for n, r, m in CHECKS[kind](lines)]


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kind", choices=sorted(CHECKS))
    parser.add_argument("file")
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    args = parser.parse_args(argv)
    try:
        findings = run(args.kind, args.file)
    except (OSError, UnicodeDecodeError) as error:
        print("cannot read %s: %s" % (args.file, error), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(findings, ensure_ascii=False, indent=2))
    else:
        for item in findings:
            print("%(file)s:%(line)d: %(rule)s: %(message)s" % item)
        if not findings:
            print("no findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
