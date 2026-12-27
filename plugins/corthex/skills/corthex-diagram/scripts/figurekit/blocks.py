"""Validate, measure and paint the content blocks shared by card forms."""
from dataclasses import dataclass, field
import math
from typing import Callable, Dict, Tuple

from .draw import ROW_GAP, ROW_PAD, boundary_text, number_width, pill_width, row_label_inset
from .icons import ICONS
from .route import Rect
from .spec import (OBJECTS, LayoutError, WidthError, array, boolean, choice, error, identifier, integer,
                   record, string, unique)
from .theme import (BADGE_GAP, BADGE_NAME_GAP, NUMBER_GAP, PILL_HEIGHT, PILL_SIZE, ROLE_ICONS, ROLES,
                    SMALL_PILL_HEIGHT, SMALL_PILL_SIZE, THEMES)
from .widths import text_width


_ICON = choice(*ICONS)
_TONE = choice(*THEMES["board"]["tone"])
_PILL = choice(*(tone for tone in THEMES["board"]["pill"] if tone not in ("tag", "status")))
_KEYS = array(choice("PK", "FK"), 1)
_VISUAL = {"icon": _ICON, "tone": _TONE}
_CHIP = ({"label": string}, {"tone": _PILL})
_ITEMS = {
    "values": ({"label": string, "value": string}, {}),
    "chips": _CHIP,
    "choice": ({"id": identifier, "label": string}, {}),
    "parts": ({"id": identifier, "label": string},
              {**_VISUAL, "description": string, "sub": string, "chips": OBJECTS}),
    "tiles": ({"icon": _ICON, "label": string}, {"tone": _TONE}),
    "rows": ({"label": string}, {"id": identifier, "keys": _KEYS, "detail": string,
                                "values": OBJECTS, "key": boolean, "label_tone": _PILL}),
}
_BLOCKS = {
    **{kind: ({"items": OBJECTS}, {}) for kind in _ITEMS},
    "values": ({"items": OBJECTS}, {"value_lines": lambda value: integer(value) and 1 <= value <= 2}),
    "chips": ({"items": OBJECTS}, {"columns": lambda value: integer(value) and value > 0}),
    "list": ({"items": array(string, 1)}, {}),
    "choice": ({"items": array(lambda value: isinstance(value, dict), 2), "active": identifier}, {}),
    "note": ({"icon": _ICON, "text": string}, {}),
    "progress": ({"label": string, "value": string,
                  "fraction": lambda value: type(value) in (int, float) and 0 <= value <= 1}, {"key": boolean}),
    "heading": ({"label": string}, {}),
}
_CARD_REQUIRED = {"id": identifier, "label": string}
_CARD_OPTIONAL = {**_VISUAL, "sub": string, "role": choice(*ROLES), "key": boolean,
                  "gap": boolean, "outside": boolean, "blocks": lambda value: isinstance(value, list)}


def validate_blocks(blocks, findings, where="blocks"):
    """Append schema errors and check that all port IDs are unique on the card."""
    if not isinstance(blocks, list):
        error(findings, "T1", where, "use a list of card blocks")
        return
    ports = []
    for i, block in enumerate(blocks):
        loc = "{}[{}]".format(where, i)
        kind = block.get("type") if isinstance(block, dict) else None
        if not isinstance(kind, str) or kind not in _BLOCKS:
            error(findings, "T1", loc+".type", "use a listed card block type")
            continue
        required, optional = _BLOCKS[kind]
        record(block, loc, findings, {"type": choice(kind), **required}, optional)
        if kind not in _ITEMS or not OBJECTS(block.get("items")):
            continue
        required, optional = _ITEMS[kind]
        ids = []
        for j, item in enumerate(block["items"]):
            pos = "{}.items[{}]".format(loc, j)
            record(item, pos, findings, required, optional)
            if identifier(item.get("id")):
                ids.append(item["id"])
            if kind == "rows":
                if _KEYS(item.get("keys")):
                    unique(item["keys"], findings, pos+".keys")
                if "detail" in item and "values" in item:
                    error(findings, "T1", pos, "give the row detail text or value pills")
                if "label_tone" in item and ("keys" in item or "values" in item):
                    error(findings, "T1", pos, "a status row uses a leading pill and optional detail")
            chip_field = {"parts": "chips", "rows": "values"}.get(kind)
            if chip_field and OBJECTS(item.get(chip_field)):
                for k, chip in enumerate(item[chip_field]):
                    record(chip, "{}.{}[{}]".format(pos, chip_field, k), findings, *_CHIP)
        if kind == "choice":
            unique(ids, findings, loc+".items")
            if identifier(block.get("active")) and block["active"] not in ids:
                error(findings, "T2", loc+".active", "unknown choice item ID")
        if kind in ("parts", "rows"):
            ports.extend(ids)
    unique(ports, findings, where+" (row and part ports)")


def validate_card(card, findings, where="card", *, required=None, optional=None):
    """Check a card and its blocks. A form may supply validators for its own fields."""
    record(card, where, findings, {**(required or {}), **_CARD_REQUIRED},
           {**(optional or {}), **_CARD_OPTIONAL})
    if isinstance(card, dict) and isinstance(card.get("blocks"), list):
        validate_blocks(card["blocks"], findings, where+".blocks")


@dataclass(frozen=True)
class _Placed:
    height: float
    paint: Callable
    ports: Dict[str, Tuple[float, float]] = field(default_factory=dict)


@dataclass(frozen=True)
class _Piece:
    """A minimum width and the layout calculated for any fitting width."""
    minimum: float
    arrange: Callable


@dataclass(frozen=True)
class BlockLayout:
    min_width: int
    width: float
    _placed: _Placed

    @property
    def height(self):
        return self._placed.height

    @property
    def ports(self):
        """Return each part or row center as an offset from the content top."""
        return {name: (lo+hi)/2 for name, (lo, hi) in self._placed.ports.items()}


@dataclass(frozen=True)
class CardLayout(BlockLayout):
    halo: float

    @property
    def ports(self):
        """Return port offsets from the outside top, including any key halo."""
        return {name: y+self.halo for name, y in super().ports.items()}

    @property
    def port_spans(self):
        """Return the vertical ranges of movable part ports, relative to the outside top."""
        return {name: (lo+self.halo, hi+self.halo) for name, (lo, hi) in self._placed.ports.items() if lo < hi}

    def outer(self, rect):
        """Return the routing obstacle for a card placed at rect."""
        return rect.expand(self.halo)


@dataclass(frozen=True)
class _Text:
    value: str
    size: float
    weight: int
    count: int
    where: str

    def _wrap(self, width):
        space = text_width(" ", self.size, self.weight)
        lines, current, used = [], [], 0
        for word in self.value.split():
            advance = text_width(word, self.size, self.weight)
            if advance > width+1e-6:
                return ()
            if current and used+space+advance > width+1e-6:
                lines.append(" ".join(current))
                if len(lines) == self.count:
                    return ()
                current, used = [], 0
            used += advance + (space if current else 0)
            current.append(word)
        return tuple(lines + [" ".join(current)])

    def lines(self, width):
        lines = self._wrap(width)
        if not lines:
            raise WidthError("{} does not fit in {} lines at {:.1f} px; widen the card or shorten the text"
                             .format(self.where, self.count, max(0, width)))
        return lines

    def line_height(self, lines):
        return self.size*1.2 + (len(lines)-1)*(self.size+4)

    @property
    def full(self):
        return text_width(" ".join(self.value.split()), self.size, self.weight)

    @property
    def minimum(self):
        low = math.ceil(max(text_width(word, self.size, self.weight) for word in self.value.split()) - 1e-6)
        high = math.ceil(self.full)
        while low < high:
            middle = (low + high)//2
            lines = self._wrap(middle)
            if lines:
                high = middle
            else:
                low = middle + 1
        return low

    def label(self, *, fill=None):
        def arrange(width):
            lines = self.lines(width)
            height = self.line_height(lines)

            def paint(canvas, x, y):
                self.write(canvas, x, y+height/2, width, lines, fill=fill)

            return _Placed(height, paint)

        return _Piece(self.minimum, arrange)

    def write(self, canvas, x, cy, width, lines, *, anchor="start", fill=None):
        for i, line in enumerate(lines):
            canvas.text(x, cy+(i-(len(lines)-1)/2)*(self.size+4), line,
                        size=self.size, weight=self.weight, limit=width, where=self.where,
                        anchor=anchor, fill=fill)


def _column(pieces, gap, *, rule_inset=None):
    def arrange(width):
        parts, offsets, ports = [], [], {}
        y = 0
        for piece in pieces:
            item = piece.arrange(width)
            parts.append(item)
            offsets.append(y)
            ports.update({name: (y+lo, y+hi) for name, (lo, hi) in item.ports.items()})
            y += item.height + gap

        def paint(canvas, x, y):
            for i, (item, top) in enumerate(zip(parts, offsets)):
                if rule_inset is not None and i:
                    canvas.hairline(x+rule_inset, y+top, x+width-rule_inset)
                item.paint(canvas, x, y+top)

        return _Placed(y-gap if parts else 0, paint, ports)

    return _Piece(max((piece.minimum for piece in pieces), default=0), arrange)


def _inset(piece, horizontal, vertical, *, inner=False, port=None, min_height=0, extra_height=0):
    def arrange(width):
        inside = piece.arrange(width-2*horizontal)
        height = max(min_height, inside.height + 2*vertical) + extra_height
        top = (height-inside.height)/2

        def paint(canvas, x, y):
            if inner:
                canvas.inner(Rect(x, y, x+width, y+height), radius=9)
            inside.paint(canvas, x+horizontal, y+top)

        ports = {name: (top+lo, top+hi) for name, (lo, hi) in inside.ports.items()}
        if port:
            ports[port] = (0, height)
        return _Placed(height, paint, ports)

    return _Piece(piece.minimum+2*horizontal, arrange)


def _icon_text(piece, icon, theme, *, tone=None, size=18, gap=8, top_aligned=False):
    if not icon:
        return piece

    def arrange(width):
        body = piece.arrange(width-size-gap)
        height = max(size, body.height)
        top = 0 if top_aligned else (height-body.height)/2

        def paint(canvas, x, y):
            iy = y if top_aligned else y+(height-size)/2
            if tone:
                canvas.badge(icon, x, iy, tone, size=size)
            else:
                canvas.icon(icon, x, iy, size, stroke=theme["sub"])
            body.paint(canvas, x+size+gap, y+top)

        return _Placed(height, paint, {name: (top+lo, top+hi) for name, (lo, hi) in body.ports.items()})

    return _Piece(piece.minimum+size+gap, arrange)


def _split(width, left, right, gap):
    """Give two labels their wrap minima, then share room toward one line each."""
    a, b = left.minimum, right.minimum
    room = width-gap-a-b
    if room < 0:
        return width-gap-b, b
    a_extra, b_extra = max(0, left.full-a), max(0, right.full-b)
    a_width = a+room*a_extra/(a_extra+b_extra) if a_extra+b_extra else a
    return a_width, width-gap-a_width


def _pair(left, right, *, left_fill, gap=12, min_height=0):
    def arrange(width):
        lw, rw = _split(width, left, right, gap)
        ll, rl = left.lines(lw), right.lines(rw)
        height = max(min_height, left.line_height(ll), right.line_height(rl))

        def paint(canvas, x, y):
            cy = y+height/2
            left.write(canvas, x, cy, lw, ll, fill=left_fill)
            right.write(canvas, x+width, cy, rw, rl, anchor="end")

        return _Placed(height, paint)

    return _Piece(left.minimum+gap+right.minimum, arrange)


def _item_paths(block, where):
    return [(item, "{}.items[{}]".format(where, i)) for i, item in enumerate(block["items"])]


def _values(block, t, where):
    size = t["detail_size"] + .5
    lines = block.get("value_lines", 2)
    items = [_pair(_Text(item["label"], size, 400, 1, loc+".label"),
                   _Text(item["value"], size, 600, lines, loc+".value"), left_fill=t["sub"], min_height=22)
             for item, loc in _item_paths(block, where)]
    return _inset(_column(items, 0), 12, 6, inner=True)


def _list(block, t, where):
    pieces = []
    for value, loc in _item_paths(block, where):
        label = _Text(value, t["body_size"], 400, 3, loc).label()

        def arrange(width, label=label):
            item = label.arrange(width-14)

            def paint(canvas, x, y):
                canvas.dot(x+4, y+t["body_size"]*.6)
                item.paint(canvas, x+14, y)

            return _Placed(item.height, paint)

        pieces.append(_Piece(label.minimum+14, arrange))
    items = _column(pieces, 5)
    if "inset_extra" in block:
        return _inset(items, 8, 6, inner=True, extra_height=block["inset_extra"])
    return items


def _chip_group(items, t, where, columns=None):
    pad = t["pill_padding"]
    size, gap = PILL_SIZE, t["pill_gap"]
    labels = [_Text(item["label"], size, 500, 2, "{}[{}].label".format(where, i))
              for i, item in enumerate(items)]

    def arrange(width):
        rows, row, used = [], [], 0
        for item, label in zip(items, labels):
            lines = label.lines(width-2*pad)
            need = max(pill_width(t, line, size, reserve=True) for line in lines)
            if row and (len(row) == columns or used+need > width+.01):
                rows.append(row)
                row, used = [], 0
            row.append((used, lines, item.get("tone", "off"), label.where))
            used += max(pill_width(t, line, size) for line in lines) + gap
        rows.append(row)
        heights = [max(PILL_HEIGHT+(len(lines)-1)*(size+4) for _, lines, _, _ in row) for row in rows]

        def paint(canvas, x, y):
            for row, height in zip(rows, heights):
                for left, lines, tone, loc in row:
                    canvas.pill(x+left, y+height/2, lines, tone, size=size, where=loc)
                y += height + 5

        return _Placed(sum(heights)+5*(len(rows)-1), paint)

    minimum = max(label.minimum for label in labels)+2*pad
    if columns:
        widths = [pill_width(t, item["label"], size, reserve=True) for item in items]
        rows = [widths[i:i+columns] for i in range(0, len(widths), columns)]
        minimum = max(sum(row)+gap*(len(row)-1) for row in rows)
    return _Piece(minimum, arrange)


def _chips(block, t, where):
    return _chip_group(block["items"], t, where+".items", block.get("columns"))


def _choice(block, t, where):
    pairs = [(item["id"] == block["active"], item["label"], loc+".label")
             for item, loc in _item_paths(block, where)]
    labels = [_Text(value, t["detail_size"]+.5, 600 if active else 400, 2, loc)
              for active, value, loc in pairs]

    def arrange(width):
        slot = (width-4)/len(labels)
        lines = [label.lines(slot-12) for label in labels]
        height = max(32, 14 + max(label.line_height(text) for label, text in zip(labels, lines)))

        def paint(canvas, x, y):
            canvas.inner(Rect(x, y, x+width, y+height))
            for i, (pair, label, text) in enumerate(zip(pairs, labels, lines)):
                start = x+2+slot*i
                fill, ink, border = t["pill"]["key"]
                if pair[0]:
                    canvas.rect(Rect(start+1, y+3, start+slot-1, y+height-3), fill, border, radius=6)
                label.write(canvas, start+slot/2, y+height/2, slot-12, text,
                            anchor="middle", fill=ink if pair[0] else t["sub"])

        return _Placed(height, paint)

    return _Piece((max(label.minimum for label in labels)+12)*len(labels)+4, arrange)


def _parts(block, t, where, pitch=0):
    pieces = []
    for item, loc in _item_paths(block, where):
        label = _Text(item["label"], t["body_size"], 600, 2, loc+".label").label()
        content = [_icon_text(label, item.get("icon"), t, size=18, tone=item.get("tone"))]
        for name, size, fill in (("description", t["detail_size"]+.5, t["ink"]),
                                 ("sub", t["source_size"], t["sub"])):
            if name in item:
                content.append(_Text(item[name], size, 400, 2, loc+"."+name).label(fill=fill))
        if "chips" in item:
            content.append(_chip_group(item["chips"], t, loc+".chips"))
        pieces.append(_inset(_column(content, 6), 12, 11, inner=True, port=item["id"],
                             min_height=max(0, pitch-12)))
    return _column(pieces, 12 if pitch else 8)


def _tiles(block, t, where):
    gap = 6
    items = [_icon_text(_Text(item["label"], t["body_size"], 500, 2, loc+".label").label(),
                        item["icon"], t, size=18, tone=item.get("tone"))
             for item, loc in _item_paths(block, where)]

    def arrange(width):
        tile = (width-gap)/2
        placed = [item.arrange(tile-20) for item in items]
        rows = [placed[i:i+2] for i in range(0, len(placed), 2)]
        heights = [max(46, max(item.height for item in row)+16) for row in rows]

        def paint(canvas, x, y):
            for row, height in zip(rows, heights):
                for i, item in enumerate(row):
                    left = x+i*(tile+gap)
                    canvas.inner(Rect(left, y, left+tile, y+height))
                    item.paint(canvas, left+10, y+(height-item.height)/2)
                y += height+gap

        return _Placed(sum(heights)+gap*(len(rows)-1), paint)

    return _Piece(2*(max(item.minimum for item in items)+20)+gap, arrange)


def _note(block, t, where):
    label = _Text(block["text"], t["detail_size"]+.5, 400, 2, where+".text").label(fill=t["sub"])
    return _inset(_icon_text(label, block["icon"], t, size=18), 10, 3)


def _heading(block, t, where):
    return _Text(block["label"], t["detail_size"]+.5, 500, 2, where+".label").label(fill=t["sub"])


def _table_row(item, t, where, *, plain=False, compact=False):
    if "label_tone" in item:
        return _status_row(item, t, where, compact)
    keys, hot = item.get("keys", ()), item.get("key", False)
    label = _Text(item["label"], t["body_size"], 600 if keys or hot else 400, 2, where+".label")
    detail = _Text(item["detail"], t["detail_size"], 400, 2, where+".detail") if "detail" in item else None
    values = [(_Text(v["label"], SMALL_PILL_SIZE, 500, 2, "{}.values[{}].label".format(where, i)),
               v.get("tone", "off")) for i, v in enumerate(item.get("values", ()))]
    pill_pad = 2*t["pill_padding"]
    value_minima = [v.minimum for v, _ in values]
    expansions = [max(0, math.ceil(v.full)-v_min) for (v, _), v_min in zip(values, value_minima)]
    extra = sum(expansions)
    fixed = (row_label_inset(t, keys, reserve=True, plain=plain) + (0 if plain else ROW_PAD) + ROW_GAP
             + pill_pad*len(values) + t["pill_gap"]*max(0, len(values)-1))
    minimum = fixed + label.minimum + (detail.minimum if detail else sum(value_minima))

    def arrange(width):
        pills = []
        if detail:
            lw, rw = _split(width-fixed, label, detail, 0)
            details = detail.lines(rw)
        else:
            spare = min(extra, max(0, math.floor(width-minimum)))
            budgets = [base + (math.floor(spare*gain/extra) if extra else 0)
                       for base, gain in zip(value_minima, expansions)]
            pills = [(v.lines(budget), tone) for (v, tone), budget in zip(values, budgets)]
            lw, details = width-fixed-sum(budgets), None
        names = label.lines(lw)
        height = max(25 if compact else t["row_height"], label.line_height(names)+(7 if compact else 12),
                     detail.line_height(details)+12 if detail else 0,
                     max(((23 if compact else 28)+(len(lines)-1)*(SMALL_PILL_SIZE+4) for lines, _ in pills),
                         default=0))

        def paint(canvas, x, y):
            canvas.row(Rect(x, y, x+width, y+height), names, keys=keys, detail=details,
                       values=pills, hot=hot, plain=plain, where=where)

        return _Placed(height, paint, {item["id"]: (height/2, height/2)} if "id" in item else {})

    return _Piece(minimum, arrange)


def _status_row(item, t, where, compact):
    name = item["label"]
    badge = pill_width(t, name, PILL_SIZE, 600, reserve=True)
    detail = _Text(item["detail"], t["detail_size"], 400, 2, where+".detail") if "detail" in item else None
    gap = ROW_GAP if detail else 0

    def arrange(width):
        lines = detail.lines(width-badge-gap) if detail else ()
        height = max(26 if compact else t["row_height"], detail.line_height(lines)+12 if detail else 0)

        def paint(canvas, x, y):
            cy = y+height/2
            canvas.pill(x, cy, name, item["label_tone"], weight=600)
            if detail:
                detail.write(canvas, x+badge+gap, cy, width-badge-gap, lines, fill=t["sub"])

        return _Placed(height, paint, {item["id"]: (height/2, height/2)} if "id" in item else {})

    return _Piece(badge+gap+(detail.minimum if detail else 0), arrange)


def _rows(block, t, where, compact=False):
    plain = not any(item.get("keys") for item in block["items"])
    return _column([_table_row(item, t, loc, plain=plain, compact=compact)
                    for item, loc in _item_paths(block, where)],
                   0, rule_inset=0 if plain else ROW_PAD)


def _progress(block, t, where):
    size = t["detail_size"]+.5
    label = _Text(block["label"], size, 500, 2, where+".label")
    value = _Text(block["value"], size, 600, 2, where+".value")
    pair = _pair(label, value, left_fill=t["sub"], min_height=18)

    def arrange(width):
        labels = pair.arrange(width)
        fraction = block["fraction"]

        def paint(canvas, x, y):
            labels.paint(canvas, x, y)
            top = y+labels.height+6
            canvas.rect(Rect(x, top, x+width, top+7), t["hairline"], radius=3.5)
            if fraction:
                fill, _, border = t["bar_key"] if block.get("key") else (t["total"][0], "", "none")
                canvas.rect(Rect(x, top, x+width*fraction, top+7), fill, border, radius=3.5)

        return _Placed(labels.height+13, paint)

    return _Piece(pair.minimum, arrange)


_BUILD = {"list": _list, "values": _values, "chips": _chips, "choice": _choice, "parts": _parts,
          "tiles": _tiles, "note": _note, "rows": _rows, "progress": _progress, "heading": _heading}


def _blocks(blocks, t, where, part_pitch=0, compact=False):
    pieces = []
    for i, block in enumerate(blocks):
        pos = "{}[{}]".format(where, i)
        kind = block["type"]
        if kind == "parts":
            pieces.append(_parts(block, t, pos, part_pitch))
        elif kind == "rows":
            pieces.append(_rows(block, t, pos, compact))
        else:
            pieces.append(_BUILD[kind](block, t, pos))
    return _column(pieces, 5 if compact else 10)


def _measure(piece, width, where):
    minimum = math.ceil(piece.minimum)
    width = minimum if width is None else width
    if not math.isfinite(width) or width < 0:
        raise WidthError(where+" needs a finite, nonnegative width")
    placed = piece.arrange(width)
    if width+.01 < minimum:
        raise WidthError("{} needs at least {} px of width".format(where, minimum))
    return minimum, width, placed


def measure_blocks(blocks, theme, width=None, *, where="blocks"):
    """Measure validated blocks at width (or their smallest fitting whole-pixel width)."""
    return BlockLayout(*_measure(_blocks(blocks, theme, where), width, where))


def _check_rect(rect, layout):
    if abs(rect.width-layout.width) > .01 or rect.height+.01 < layout.height:
        raise LayoutError("the drawing rectangle must fit the layout measured for its width")


def draw_blocks(canvas, rect, layout):
    """Paint measured blocks and return absolute y positions of part and row ports."""
    _check_rect(rect, layout)
    layout._placed.paint(canvas, rect.left, rect.top)
    return {name: rect.top+y for name, y in layout.ports.items()}


def _subtitle_row(text, badges, t, where):
    """Use one subtitle line and reserve the trailing badges before shortening it."""
    size = t["detail_size"]
    badge_space = sum(pill_width(t, badge["label"], SMALL_PILL_SIZE, 600, reserve=True)+BADGE_GAP for badge in badges)
    minimum = badge_space + (text_width("…", size) if text else 0)

    def arrange(width):
        room = width-badge_space
        value = text
        if text_width(text, size) > room:
            lo, hi = 0, len(text)
            while lo < hi:
                mid = (lo+hi+1)//2
                if text_width(text[:mid]+"…", size) <= room:
                    lo = mid
                else:
                    hi = mid-1
            value = text[:lo].rstrip()+"…"

        def paint(canvas, x, y):
            canvas.text(x, y+SMALL_PILL_HEIGHT/2, value, size=size, fill=t["sub"], limit=room, where=where)
            right = x+width
            for badge in reversed(badges):
                right -= canvas.pill(right, y+SMALL_PILL_HEIGHT/2, badge["label"], badge["tone"],
                                     size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT, weight=600, anchor="end")+BADGE_GAP

        return _Placed(SMALL_PILL_HEIGHT, paint)

    return _Piece(minimum, arrange)


def _card_header(card, t, lang, where, single_line):
    name = _Text(card["label"], t["name_size"], 600, 1 if single_line else 2, where+".label")
    outside_badge = card.get("outside") and card.get("outside_badge")
    subtitle_badges = card.get("subtitle_badges")
    sub = card.get("sub", "").strip()
    if subtitle_badges is None:
        sub = boundary_text(sub, card.get("gap"), card.get("outside") and not outside_badge, lang).strip()
    description = _Text(sub, t["detail_size"], 400, 3, where+".sub").label(fill=t["sub"]) if sub else None
    if subtitle_badges is not None:
        description = _subtitle_row(sub, subtitle_badges, t, where+".sub")

    role = card.get("role")
    badge = card.get("badge")
    badges = [("외부" if lang == "ko" else "Outside", "off")] if outside_badge else []
    if badge:
        badges.append((badge["label"], badge["tone"]))
    if role and (single_line or not badge):
        en, ko, tone = ROLES[role]
        badges.append((ko if lang == "ko" else en, tone))
    badge_width = sum(pill_width(t, label, SMALL_PILL_SIZE, 600, reserve=True)+BADGE_GAP for label, _ in badges)
    if badges:
        badge_width += BADGE_NAME_GAP-BADGE_GAP

    number = card.get("number")
    side = number_width(number) if number is not None else 0
    number_space = side+NUMBER_GAP if side else 0
    icon = card.get("icon") or (ROLE_ICONS.get(role) if number is None else None)
    small_icon = icon if card.get("inline_icon") else None
    leading = number_space + (22 if small_icon else 0)

    def arrange(width):
        name_slot = width-badge_width-leading
        names = name.lines(name_slot)
        title_height = max(name.line_height(names), side, 24)
        subtitle = description.arrange(width-leading) if description else None
        height = title_height+(2+subtitle.height if subtitle else 0)

        def paint(canvas, x, y):
            if number_space:
                canvas.number(x, y+(title_height-side)/2, number, tone="key" if card.get("key") else None)
            if small_icon:
                canvas.icon(small_icon, x+number_space, y+title_height/2-8, 16, stroke=t["sub"])
            name.write(canvas, x+leading, y+title_height/2, name_slot, names)
            if subtitle:
                subtitle.paint(canvas, x+leading, y+title_height+2)
            right = x+width
            for label, tone in reversed(badges):
                right -= canvas.pill(right, y+title_height/2, label, tone, size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT, weight=600,
                                     anchor="end")+BADGE_GAP

        return _Placed(height, paint)

    name_width = name.full if badges else name.minimum
    header = _Piece(leading+max(name_width+badge_width, description.minimum if description else 0), arrange)
    return _icon_text(header, None if small_icon else icon, t, size=t["badge_size"], gap=10,
                      tone=card.get("tone", "gray"), top_aligned=bool(description))


def measure_card(card, theme, width=None, *, lang="en", min_width=None, part_pitch=0, where="card",
                 single_line=False):
    """Measure a validated card, including its header, padding and content ports."""
    header = _card_header(card, theme, lang, where, single_line)
    blocks = card.get("blocks", ())
    body = _column([header, _blocks(blocks, theme, where+".blocks", part_pitch, card.get("compact", False))]
                   if blocks else [header], 12)
    card_piece = _inset(body, theme["card_padding"], theme["card_padding"])
    floor = theme["card_min_width"] if min_width is None else min_width
    card_piece = _Piece(max(floor, card_piece.minimum), card_piece.arrange)
    halo = theme["key_radius"] if card.get("key") else 0
    return CardLayout(*_measure(card_piece, width, where), halo)


def draw_card(canvas, rect, card, layout, *, soft=False, center_empty=True):
    """Paint a measured card. Return its routing rectangle and absolute port y positions."""
    _check_rect(rect, layout)
    outer = canvas.card(rect, id=card["id"], key=card.get("key", False), gap=card.get("gap", False),
                        outside=card.get("outside", False), soft=soft)
    shift = (rect.height-layout.height)/2 if center_empty and not card.get("blocks") else 0
    layout._placed.paint(canvas, rect.left, rect.top+shift)
    return outer, {name: outer.top+offset for name, offset in layout.ports.items()}
