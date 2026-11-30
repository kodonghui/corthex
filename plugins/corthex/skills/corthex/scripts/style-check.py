#!/usr/bin/env python3
"""Advisory Korean prose checks; no morphology or Markdown parser required."""
import argparse
import re
import sys
from pathlib import Path

SPAN = re.compile(r'(`+)(?!`)(?:[^`\n]|`(?!\1))*?\1(?!`)|\([^()\n]*\)')
INLINE_CODE = re.compile(r'(`+)(?!`)(?:[^`\n]|`(?!\1))*?\1(?!`)')
NUMBER_UNIT = re.compile(r'(?<!\S)(\d+(?:[.,]\d+)?)\s+(%|kg|km|cm|mm|ms|GB|MB|KB|초|분|시간|일|개|명|원|어절|번|회|줄|단계)(?:에서|까지|으로|씩|은|는|이|가|을|를|에|로|의|도|만)?(?=\s|[.,!?]|$)')
ENDING = r'(?:세요|십시오|해라|하라)(?:\([^()]*\))?[.!?。！？:：]*["”]?$'
CONNECTIVE = re.compile(r'(?<![가-힣])(?!(?:참고|최고|경고|창고|광고|재고|사고|신고|그리고|위해서|대해서|통해서|의해서|[가-힣]*(?:다고|라고))\b)[가-힣]+(?:고|며|면서|어서|아서|해서|[한은난든른문분순운진킨튼푼]\s*(?:뒤|후|다음)(?:에)?)[,，]?\s+(?!있[는다면])\S')
INSTRUCTION_END = re.compile(ENDING)
PASSIVE = re.compile(r'에\s*의해|(?:되어지|돼어지|되어진|되어져|되어졌|쓰여진|쓰여졌|보여진|보여졌)')


def count_eojeol(sentence):
    masked = SPAN.sub("X", sentence)
    masked = NUMBER_UNIT.sub(r"\1\2", masked)
    return len(masked.split())


def check(text, mode):
    """Return line-numbered warnings. Markdown code, tables and headings are excluded."""
    warnings = []
    paragraph = []
    fence = None
    fence_quote = False
    fence_list_indent = None
    list_item = False
    quoted = False
    comment = False

    def flush():
        if not paragraph:
            return
        joined = ' '.join(value for _, value in paragraph)
        protected = SPAN.sub(lambda match: re.sub(r'[.!?。！？]', '·', match.group()), joined)
        matches = list(re.finditer(r'\S.*?(?:[.!?。！？]["”’)*_]*(?=\s|$)|$)', protected))
        sentences = [(match.start(), joined[match.start():match.end()].strip()) for match in matches]
        line = paragraph[0][0]
        if len(sentences) > 6 and re.search(r'[가-힣]', joined):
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
            prose = INLINE_CODE.sub('X', sentence)
            ending = INSTRUCTION_END.search(prose) if mode == 'procedure' else None
            if ending and CONNECTIVE.search(prose[:ending.start()]):
                warnings.append((loc, 'connected-instructions', sentence))
            if PASSIVE.search(prose):
                warnings.append((loc, 'passive', sentence))
        paragraph.clear()

    lines = text.splitlines()
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        indent = len(raw.expandtabs(4)) - len(raw.expandtabs(4).lstrip())
        is_quote = line.startswith('>') and (indent < 4 or list_item or bool(paragraph))
        if fence and fence_quote and not is_quote:
            fence = None
        if fence and fence_list_indent is not None and line and indent < fence_list_indent:
            fence = None
        fence_line = re.sub(r'^>+\s?', '', line).strip() if is_quote else line
        marker = re.match(r'^(`{3,}|~{3,})', fence_line)
        if fence:
            if marker and is_quote == fence_quote and indent < (fence_list_indent or 0) + 4 and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence) and not fence_line[len(marker.group(1)):].strip():
                fence = None
            continue
        if indent >= 4 and not list_item and not is_quote and not paragraph and not comment:
            continue
        if comment:
            if '-->' not in line:
                continue
            comment = False
            line = line.split('-->', 1)[1].strip()
            if not line:
                continue
        if line.startswith('<!--'):
            flush()
            if '-->' not in line:
                comment = True
                continue
            line = line.split('-->', 1)[1].strip()
            if not line:
                continue
        if is_quote:
            line = fence_line
        if is_quote != quoted:
            flush()
        quoted = is_quote
        if marker and (is_quote or list_item or indent < 4) and not (marker.group(1)[0] == '`' and '`' in line[len(marker.group(1)) :]):
            flush()
            fence = marker.group(1)
            fence_quote = is_quote
            fence_list_indent = indent if list_item and not is_quote else None
        elif not line:
            flush()
        elif re.fullmatch(r'(?:[-=*]\s*){3,}', line):
            flush()
        elif number < len(lines) and not is_quote and not re.match(r'^(?:[-*+]\s|\d+[.)]\s)', line) and re.fullmatch(r'\s*(?:={3,}|-{3,})\s*', lines[number]):
            flush()
        elif line.startswith(('#', '|')):
            flush()
            list_item = False
        elif re.match(r'^(?:[-*+]\s|\d+[.)]\s)', line):
            flush()
            paragraph.append((number, re.sub(r'^(?:[-*+]\s|\d+[.)]\s)', '', line)))
            list_item = True
        else:
            if not is_quote and not raw.startswith((' ', '\t')):
                list_item = False
            paragraph.append((number, line))
    flush()
    return warnings


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('procedure', 'narrative'), required=True)
    parser.add_argument('files', nargs='+')
    args = parser.parse_args()
    failed = False
    for filename in args.files:
        try:
            content = sys.stdin.buffer.read().decode('utf-8-sig') if filename == '-' else Path(filename).read_text(encoding='utf-8-sig')
        except (OSError, UnicodeError) as exc:
            print('{}: {}'.format(filename, exc), file=sys.stderr)
            failed = True
            continue
        warnings = check(content, args.mode)
        for line, kind, detail in warnings:
            print('{}:{}: {}: {}'.format(filename, line, kind, detail))
        print('{}: {} warning(s)'.format(filename, len(warnings)))
    return 2 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
