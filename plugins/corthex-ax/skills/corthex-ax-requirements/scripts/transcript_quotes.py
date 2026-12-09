#!/usr/bin/env python3
"""List candidate transcript lines that carry numbers, dates, amounts or promises.

    transcript_quotes.py TRANSCRIPT [--speaker NAME] [--context N] [--json]

Each finding keeps its line number so notes can cite it. A line like
"이름: 말" or "[00:12:03] 이름: 말" is read as speaker and text; --speaker keeps
only lines whose speaker contains NAME. Python 3.8+, standard library only;
reads the file and writes nothing.

The list is a set of candidates found by patterns (digits, Korean number words
with a counter, common promise endings), not every number or promise said: read
the transcript as well.
"""

import argparse
import json
import re
import sys

SPEAKER = re.compile(r"^\s*(?:\[?\d{1,2}:\d{2}(?::\d{2})?\]?\s*)?(?P<speaker>[^:：\d][^:：]{0,30})[:：]\s*(?P<text>.*)$")
# Native and Sino-Korean number words that come before a counter ("다섯 장", "세 명", "십 건").
NUMBER_WORDS = r"(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|스무|서른|마흔|쉰|일|이|삼|사|오|육|칠|팔|구|십|백|천|만)(?:\s*(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|십|백|천))*"
KINDS = [
    ("amount", re.compile(r"\d[\d,.]*\s*(?:원|만\s*원|억|천\s*원|KRW|USD|달러|%|퍼센트)|[\d,.]+\s*(?:만|억)\b")),
    ("date", re.compile(r"\d{1,2}\s*월\s*\d{1,2}\s*일|\d{1,2}[/.]\d{1,2}\b|\d{4}-\d{2}-\d{2}|(?:월|화|수|목|금|토|일)요일|다음\s*주|이번\s*주|내일|모레"
                        r"|\b(?:monday|tuesday|wednesday|thursday|friday|next week|tomorrow)\b", re.IGNORECASE)),
    ("count", re.compile(r"(?:\d+|" + NUMBER_WORDS + r")\s*(?:명|개|건|곳|장|대|일|주|개월|시간|분|초|번|회|가지|군데|페이지|쪽)")),
    ("promise", re.compile(r"(?:하|드리|보내|올리|전달하|공유하|준비하|정리하|만들|챙기|확인하|알려\s*드리|연락드리)겠"
                           r"|드릴게|할게|할께|해\s*드릴|보내\s*드|까지\s*(?:드|보내|하)|약속"
                           r"|\b(?:will|shall)\b|we'll|i'll|by\s+(?:the\s+)?\w+day", re.IGNORECASE)),
    ("number", re.compile(r"\d")),
]


def scan(lines, speaker=None, context=0):
    findings = []
    for number, raw in enumerate(lines, 1):
        text = raw.rstrip("\n")
        if not text.strip():
            continue
        match = SPEAKER.match(text)
        who, said = (match.group("speaker").strip(), match.group("text")) if match else ("", text.strip())
        if speaker and speaker not in who:
            continue
        kinds = [name for name, pattern in KINDS if pattern.search(said)]
        if "number" in kinds and len(kinds) > 1:
            kinds.remove("number")
        if not kinds:
            continue
        item = {"line": number, "speaker": who, "kinds": kinds, "text": said.strip()}
        if context:
            low, high = max(0, number - 1 - context), min(len(lines), number + context)
            item["context"] = [l.rstrip("\n") for l in lines[low:high]]
        findings.append(item)
    return findings


def to_markdown(findings, path):
    out = ["# Numbers, dates and promises in %s" % path, "",
           "| Line | Speaker | Kind | Text | Keep? |", "| ---: | --- | --- | --- | --- |"]
    for item in findings:
        text = item["text"].replace("|", "\\|")
        out.append("| %d | %s | %s | %s | |" % (item["line"], item["speaker"] or "—", ", ".join(item["kinds"]), text))
    out.append("")
    out.append("%d lines found. Keep each line you cite with its line number." % len(findings))
    return "\n".join(out)


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("transcript")
    parser.add_argument("--speaker", help="keep lines whose speaker contains this text")
    parser.add_argument("--context", type=int, default=0, help="lines of context to include in --json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        with open(args.transcript, encoding="utf-8-sig") as handle:
            lines = handle.readlines()
    except (OSError, UnicodeDecodeError) as error:
        print("transcript_quotes: %s" % error, file=sys.stderr)
        return 2
    findings = scan(lines, args.speaker, max(0, args.context))
    print(json.dumps(findings, ensure_ascii=False, indent=2) if args.json else to_markdown(findings, args.transcript))
    return 0


if __name__ == "__main__":
    sys.exit(main())
