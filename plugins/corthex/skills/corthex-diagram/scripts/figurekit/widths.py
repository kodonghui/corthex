"""Pretendard advances measured in Chromium at 100 px, in em units."""
import re
import unicodedata

from .spec import WidthError


FALLBACK_SCALE = 1.08


# In ASCII order, from space (32) through tilde (126).
ASCII_WIDTHS = {
    400: (
        0.25, 0.27, 0.38, 0.6, 0.6, 0.85, 0.61, 0.2, 0.34, 0.33, 0.48, 0.63,
        0.26, 0.43, 0.25, 0.33, 0.59, 0.44, 0.59, 0.61, 0.62, 0.59, 0.61, 0.55,
        0.6, 0.61, 0.25, 0.25, 0.62, 0.63, 0.62, 0.48, 0.88, 0.64, 0.62, 0.69,
        0.68, 0.57, 0.56, 0.71, 0.71, 0.24, 0.51, 0.62, 0.53, 0.85, 0.72, 0.72,
        0.61, 0.72, 0.61, 0.6, 0.61, 0.71, 0.65, 0.92, 0.61, 0.63, 0.59, 0.34,
        0.33, 0.35, 0.44, 0.42, 0.47, 0.53, 0.59, 0.53, 0.59, 0.55, 0.34, 0.58,
        0.57, 0.22, 0.22, 0.52, 0.22, 0.84, 0.56, 0.57, 0.58, 0.58, 0.35, 0.5,
        0.34, 0.56, 0.53, 0.78, 0.51, 0.53, 0.51, 0.34, 0.31, 0.34, 0.62,
    ),
    500: (
        0.24, 0.28, 0.39, 0.61, 0.62, 0.9, 0.62, 0.21, 0.36, 0.35, 0.49, 0.63,
        0.27, 0.43, 0.26, 0.35, 0.61, 0.44, 0.6, 0.62, 0.64, 0.61, 0.62, 0.57,
        0.62, 0.62, 0.26, 0.26, 0.64, 0.64, 0.64, 0.5, 0.88, 0.67, 0.62, 0.7,
        0.69, 0.57, 0.56, 0.72, 0.71, 0.25, 0.53, 0.63, 0.53, 0.86, 0.71, 0.73,
        0.61, 0.73, 0.61, 0.62, 0.63, 0.7, 0.67, 0.94, 0.64, 0.65, 0.61, 0.35,
        0.35, 0.36, 0.44, 0.43, 0.47, 0.54, 0.6, 0.54, 0.6, 0.56, 0.35, 0.59,
        0.57, 0.23, 0.23, 0.53, 0.23, 0.84, 0.57, 0.58, 0.59, 0.59, 0.36, 0.5,
        0.35, 0.56, 0.54, 0.79, 0.53, 0.54, 0.53, 0.36, 0.31, 0.36, 0.63,
    ),
    600: (
        0.24, 0.29, 0.38, 0.62, 0.62, 0.93, 0.63, 0.2, 0.37, 0.37, 0.52, 0.65,
        0.28, 0.44, 0.27, 0.36, 0.64, 0.46, 0.6, 0.63, 0.65, 0.62, 0.63, 0.57,
        0.63, 0.63, 0.27, 0.27, 0.65, 0.64, 0.65, 0.51, 0.88, 0.69, 0.63, 0.71,
        0.7, 0.59, 0.57, 0.73, 0.72, 0.26, 0.53, 0.65, 0.55, 0.88, 0.72, 0.74,
        0.62, 0.74, 0.62, 0.62, 0.62, 0.71, 0.69, 0.97, 0.66, 0.67, 0.62, 0.37,
        0.36, 0.37, 0.46, 0.46, 0.47, 0.56, 0.61, 0.56, 0.61, 0.57, 0.36, 0.6,
        0.59, 0.24, 0.24, 0.55, 0.25, 0.86, 0.59, 0.58, 0.6, 0.6, 0.37, 0.53,
        0.35, 0.58, 0.55, 0.81, 0.54, 0.55, 0.54, 0.38, 0.34, 0.37, 0.64,
    ),
}

MEASURED = {
    400: {
        '가': 0.86, '힣': 0.86, '뷁': 0.86, '읽': 0.86, '는': 0.86, '·': 0.25,
        '→': 0.91, '←': 0.91, '…': 0.75, '①': 0.87, '②': 0.87, '③': 0.87,
        '④': 0.87, '↑': 0.91, '↓': 0.91, '×': 0.63, '✓': 0.84,
    },
    500: {
        '가': 0.86, '힣': 0.86, '뷁': 0.86, '읽': 0.86, '는': 0.86, '·': 0.26,
        '→': 0.92, '←': 0.92, '…': 0.78, '①': 0.88, '②': 0.88, '③': 0.88,
        '④': 0.88, '↑': 0.92, '↓': 0.92, '×': 0.64, '✓': 0.84,
    },
    600: {
        '가': 0.86, '힣': 0.86, '뷁': 0.86, '읽': 0.86, '는': 0.86, '·': 0.27,
        '→': 0.92, '←': 0.92, '…': 0.81, '①': 0.89, '②': 0.89, '③': 0.89,
        '④': 0.89, '↑': 0.92, '↓': 0.92, '×': 0.64, '✓': 0.85,
    },
}


def text_advance(text, size, weight=400):
    """Estimate the Pretendard advance for positioning adjacent elements."""
    regular = ASCII_WIDTHS[weight]
    measured = MEASURED[weight]
    width = 0.0
    for char in text:
        code = ord(char)
        if 32 <= code <= 126:
            width += regular[code - 32]
        elif char in measured:
            width += measured[char]
        elif unicodedata.combining(char) or char in ("\u200d", "\ufe0f"):
            continue
        elif unicodedata.east_asian_width(char) in ("W", "F"):
            width += 0.86 if 0xac00 <= code <= 0xd7a3 else 1.0
        else:
            width += 0.65
    return width * size


def text_width(text, size, weight=400):
    """Estimate a single line's width, including 8% for font fallback."""
    return text_advance(text, size, weight) * FALLBACK_SCALE


def wrap(text, size, width, weight=400, *, width_scale=FALLBACK_SCALE):
    """Break at whitespace while retaining other spacing and all words."""
    lines = []
    for paragraph in text.splitlines():
        line, *parts = re.split(r"(\s+)", paragraph)
        for space, word in zip(parts[::2], parts[1::2]):
            trial = line+space+word
            if line.strip() and word and text_advance(trial, size, weight)*width_scale > width:
                lines.append(line)
                line = space[1:]+word
            else:
                line = trial
        lines.append(line)
    return lines


def _joined_characters(value):
    """Keep marks, emoji modifiers and ZWJ sequences with their base."""
    start = 0
    for i, char in enumerate(value[1:], 1):
        if (unicodedata.category(char).startswith("M") or "\U0001f3fb" <= char <= "\U0001f3ff"
                or char == "\u200d" or value[i-1] == "\u200d"):
            continue
        yield value[start:i]
        start = i
    if value:
        yield value[start:]


def _split_wide_word(value, size, width, weight, scale):
    """Keep path separators with their preceding text before splitting characters."""
    parts, part = [], []
    for character in _joined_characters(value):
        part.append(character)
        if character[0] in "/\\._:-":
            parts.append(part)
            part = []
    if part:
        parts.append(part)
    line, used = "", 0
    for part in parts:
        word = "".join(part)
        advance = text_advance(word, size, weight)*scale
        pieces = (word,) if advance <= width+.01 else part
        for piece in pieces:
            need = text_advance(piece, size, weight)*scale
            if line and used+need > width+.01:
                yield line
                line, used = "", 0
            line += piece
            used += need
    if line:
        yield line


def fit_lines(value, size, width, weight=400, *, where, maximum=None, width_scale=FALLBACK_SCALE,
              split_words=False):
    """Wrap text and name the input field if its text cannot fit."""
    if split_words:
        value = unicodedata.normalize("NFC", value)
    lines = wrap(value, size, width, weight, width_scale=width_scale)
    if split_words:
        lines = [piece for line in lines for piece in
                 ((line,) if text_advance(line, size, weight)*width_scale <= width+.01 else
                  _split_wide_word(line, size, width, weight, width_scale))]
    if any(text_advance(line, size, weight)*width_scale > width+.01 for line in lines):
        raise WidthError("{} needs a shorter word to fit its {:.0f} px column".format(where, width))
    if maximum is not None and len(lines) > maximum:
        raise WidthError("{} needs {} lines; shorten it to fit {} lines".format(where, len(lines), maximum))
    return lines
