#!/usr/bin/env python3
"""Advisory Korean prose checks; no morphology or Markdown parser required."""
import argparse
import re
import sys
from pathlib import Path

SPAN = re.compile(r'`+[^`\n]*`+|\([^()\n]*\)')
NUMBER_UNIT = re.compile(r'(?<!\S)(\d+(?:[.,]\d+)?)\s+(%|kg|km|cm|mm|ms|GB|MB|초|분|시간|일|개|명|원|어절)(?:은|는|이|가|을|를|에|에서|으로|로)?(?=\s|[.,!?]|$)')
CONNECTIVE = re.compile(r'(?<![가-힣])(?!(?:참고|최고|경고|창고|광고|보고|그리고|라고)\b)[가-힣]+(?:고|며|면서|어서|아서|해서|한\s*(?:뒤|후|다음))\s+.+(?:세요|십시오|해라|하라)[.!?。！？]?$')
PASSIVE = re.compile(r'에\s*의해|(?:되어지|돼어지|되어진|쓰여진|보여진)')


def count_eojeol(sentence):
    masked = SPAN.sub("X", sentence)
    masked = NUMBER_UNIT.sub(r"\1\2", masked)
    return len(masked.split())


def check(text, mode):
    """Return line-numbered warnings. Markdown code, tables and headings are excluded."""
    warnings = []
    paragraph = []
    fence = None
    list_item = False

    def flush():
        if not paragraph:
            return
        joined = ' '.join(value for _, value in paragraph)
        protected = SPAN.sub(lambda match: re.sub(r'[.!?。！？]', '·', match.group()), joined)
        matches = list(re.finditer(r'\S.*?(?:[.!?。！？](?=\s|$)|$)', protected))
        sentences = [(match.start(), match.group().strip()) for match in matches]
        line = paragraph[0][0]
        if len(sentences) > 6:
            warnings.append((line, 'paragraph', str(len(sentences))))
        for offset, sentence in sentences:
            position = 0
            loc = line
            for number, value in paragraph:
                if offset < position + len(value):
                    loc = number
                    break
                position += len(value) + 1
            if not re.search(r'[가-힣]', sentence):
                continue
            count = count_eojeol(sentence)
            if count > (16 if mode == 'procedure' else 20):
                warnings.append((loc, 'length', str(count)))
            if mode == 'procedure' and CONNECTIVE.search(sentence):
                warnings.append((loc, 'connected-instructions', sentence))
            if PASSIVE.search(sentence):
                warnings.append((loc, 'passive', sentence))
        paragraph.clear()

    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        marker = re.match(r'^(`{3,}|~{3,})', line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence) and not line[len(marker.group(1)):].strip():
                fence = None
            continue
        if marker and (list_item or len(raw) - len(raw.lstrip()) < 4):
            flush()
            fence = marker.group(1)
            list_item = False
        elif not line or line.startswith(('#', '|')):
            flush()
            list_item = False
        elif line.startswith('>'):
            flush()
            paragraph.append((number, re.sub(r'^>+\s*', '', line)))
            list_item = False
        elif re.match(r'^(?:[-*+]\s|\d+[.)]\s)', line):
            flush()
            paragraph.append((number, re.sub(r'^(?:[-*+]\s|\d+[.)]\s)', '', line)))
            list_item = True
        elif raw.startswith(('    ', '\t')) and not list_item:
            flush()
        else:
            paragraph.append((number, line))
    flush()
    return warnings


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('procedure', 'narrative'), required=True)
    parser.add_argument('files', nargs='+')
    args = parser.parse_args()
    for filename in args.files:
        try:
            content = Path(filename).read_text(encoding='utf-8-sig')
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
        warnings = check(content, args.mode)
        for line, kind, detail in warnings:
            print('{}:{}: {}: {}'.format(filename, line, kind, detail))
        print('{}: {} warning(s)'.format(filename, len(warnings)))


if __name__ == '__main__':
    main()
