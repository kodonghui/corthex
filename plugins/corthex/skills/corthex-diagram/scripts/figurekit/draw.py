"""Shared SVG primitives for figures built from content and measured bounds."""
from dataclasses import dataclass
import math
from xml.sax.saxutils import escape, quoteattr

from .icons import ICONS
from .route import LineLabel, Rect, corners
from .spec import LayoutError, TextBoundsError, WidthError
from .theme import (BADGE_GAP, BADGE_NAME_GAP, BOARD, FONT_FAMILY, LINE_LABELS, NUMBER_GAP, NUMBER_PADDING,
                    NUMBER_SIDE, NUMBER_TEXT, PILL_HEIGHT, PILL_SIZE, ROLES, SMALL_PILL_HEIGHT,
                    SMALL_PILL_SIZE, WIDTHS, WIRE_PILL_HEIGHT, WIRE_PILL_PADDING)
from .widths import FALLBACK_SCALE, fit_lines, text_advance, text_width, wrap


_CARD_TITLE_ICONS = {"architecture": "server", "deployment": "box", "erd": "db",
                     "class": "code", "context": "globe", "data-flow": "branch", "gantt": "calendar",
                     "swimlane": "branch", "wbs": "table", "journey": "flag", "sequence": "send"}
FOOTER_MARGIN = 24
ROUTE_MARGIN = 16


def route_frame(routes, width, theme):
    """Measure the space finished routes need beside and below the canvas."""
    stroke = max(style[1] for style in theme["wire"].values())/2
    boxes = []
    for route in routes:
        boxes.extend(Rect(x, y, x, y).expand(stroke) for x, y in route.points)
        boxes.extend(box for box in (route.label, route.start_note, route.end_note) if box)
    if not boxes:
        return 0, 0, -math.inf
    inset = (theme["board_inset"] if theme["name"] == "board" else 0) + ROUTE_MARGIN
    left = max(0, math.ceil(inset-min(box.left for box in boxes)))
    right = max(0, math.ceil(max(box.right for box in boxes)+inset-width))
    return left, right, max(box.bottom for box in boxes)


def footer_bottom(theme):
    """Distance from the footer's text center to the bottom of the canvas."""
    inset = theme["board_inset"] if theme["name"] == "board" else 0
    source_rows = max(0, len(theme.get("source_lines", ()))-1)
    return (inset + FOOTER_MARGIN + .55*max(theme["legend_size"], theme["source_size"])
            + source_rows*_text_step(theme["source_size"]))


def _n(number):
    return format(number, ".4f").rstrip("0").rstrip(".") or "0"


def _attrs(**values):
    return "".join(" " + key.replace("_", "-") + "=" + quoteattr(str(value))
                   for key, value in values.items() if value is not None)


def _coords(rect):
    return " ".join(_n(v) for v in (rect.left, rect.top, rect.right, rect.bottom))


def _fit_width(width, limit, where):
    if width > limit + .01:
        raise WidthError("{} exceeds its available width by {:.1f} px".format(where, width-limit))


def pill_width(theme, value, size=PILL_SIZE, weight=500, pad=None, *, reserve=False):
    """Return the painted pill width or its conservative fit width."""
    measure = text_width if reserve else text_advance
    pad = theme["pill_padding"] if pad is None else pad
    return math.ceil(measure(value, size, weight) + pad*2 - 1e-6)


def number_width(number):
    return max(NUMBER_SIDE, math.ceil(text_width(str(number), NUMBER_TEXT, 600) + 2*NUMBER_PADDING))


def label_space(theme, value, *, side_gap=8, beside=()):
    """Measure the clearance needed by a wire label in this theme."""
    size = theme["line_label_size"]
    if theme["label_on_line"]:
        return LineLabel(pill_width(theme, value, size, 600, WIRE_PILL_PADDING, reserve=True), WIRE_PILL_HEIGHT,
                         visible=theme["line_space"], side_gap=side_gap, beside=beside)
    return LineLabel(text_width(value, size, 600), size*1.1, theme["wire_label_rise"], 3,
                     side_gap=side_gap, beside=beside)


ROW_PAD = 14
ROW_GAP = 8


def row_label_inset(theme, keys, *, reserve=False, plain=False):
    if not keys:
        return 0 if plain else 48
    return ROW_PAD + sum(pill_width(theme, key, SMALL_PILL_SIZE, 600, reserve=reserve)+BADGE_GAP for key in keys)


def row_values_width(theme, values, *, reserve=False):
    return (sum(max(pill_width(theme, line, SMALL_PILL_SIZE, reserve=reserve)
                    for line in ((value,) if isinstance(value, str) else value))
                for value, _ in values)
            + theme["pill_gap"]*max(0, len(values)-1))


def row_width(theme, label, *, keys=(), detail=None, values=(), hot=False):
    t = theme
    right = text_width(detail, t["detail_size"]) if detail else 0
    right += row_values_width(t, values, reserve=True)
    if detail and values:
        right += t["pill_gap"]
    return (row_label_inset(t, keys, reserve=True) + text_width(label, t["body_size"], 600 if keys or hot else 400)
            + ROW_GAP + right + ROW_PAD)


def boundary_text(value, gap, outside, language):
    ko = language == "ko"
    external = "외부" if ko else "Outside"
    printed = (external, "바깥") if ko else (external,)
    needs_external = outside and value.strip() not in printed
    if gap:
        value += (" " if value else "") + ("(원문에 없음)" if ko else "(not in the source)")
    if needs_external:
        value = value+" · "+external if value else external
    return value


def _source(data):
    value = data.get("source", "")
    asof = data.get("asof")
    if asof and asof not in value:
        word = "기준" if data.get("lang") == "ko" else "As of"
        value = (value + "  ·  " if value else "") + word + " " + asof
    return value


def _board_header_widths(data, theme):
    title = text_width(data["title"], theme["title_size"], theme["title_weight"])
    badge = pill_width(theme, data["badge"], theme["badge_text_size"], 600, 14,
                       reserve=True)+16 if data.get("badge") else 0
    icon = 34 if data.get("icon") or data.get("form") in _CARD_TITLE_ICONS else 0
    tag = pill_width(theme, data["tag"], theme["tag_size"], reserve=True)+14 if data.get("tag") else 0
    return title+icon+tag, badge


def _text_step(size):
    return math.ceil(1.24*size)


def readable_header(data, theme, width, page=""):
    """Measure the wrapped header and source of a planning or concept figure."""
    t = dict(theme, page=page)
    size, weight = t["title_size"], t["title_weight"]
    room = width-2*t["margin"]
    summary_size = t["summary_size"]
    title_room = summary_room = room
    title = data["title"]
    summary = data["summary"]
    pill_row = 0

    def fit_title(size, available):
        return fit_lines(title, size, available, weight, where="title", maximum=2, split_words=True)

    if t["name"] == "board":
        left, right = _board_header_widths(dict(data, title=""), t)
        page_room = text_width(page, t["detail_size"], 600)+16 if page else 0
        icon = bool(data.get("icon") or data.get("form") in _CARD_TITLE_ICONS)
        summary_room -= 34*icon
        title_room -= left+right+page_room
        try:
            title_lines = fit_title(size, title_room)
        except WidthError:
            if not (data.get("tag") or data.get("badge")):
                raise
            title_room = summary_room-page_room
            title_lines = fit_title(size, title_room)
            _fit_width(left+right, room, "tag and badge")
            pill_row = 38
    else:
        while True:
            try:
                title_lines = fit_title(size, title_room)
            except WidthError:
                if size <= 28:
                    raise
                size -= 1
            else:
                break
    summary_lines = fit_lines(summary, summary_size, summary_room, where="summary", maximum=3, split_words=True)
    t.update(title_size=size, title_lines=title_lines, summary_lines=summary_lines,
             source_lines=fit_lines(_source(data), t["source_size"], room, where="source",
                                    maximum=2, split_words=True))
    title_extra = max(0, len(title_lines)-1)*_text_step(size)
    summary_extra = max(0, len(summary_lines)-1)*_text_step(summary_size)
    if t["name"] == "board":
        summary_left = bool(summary) and (pill_row or title_extra or text_width(title, size, weight)+24+
                                          text_width(summary, summary_size) > title_room)
        second_row = 22 if summary_left else 0
        t.update(summary_left=summary_left, header_pill_row=pill_row,
                 dots_top=100+title_extra+pill_row+second_row+summary_extra)
        t["content_top"] += pill_row+second_row
    t["content_top"] += title_extra+summary_extra
    return t


def header_width(data, theme):
    """Minimum canvas width, with room for a separate board summary row."""
    summary = text_width(data["summary"], theme["summary_size"])
    if theme["name"] == "board":
        left, right = _board_header_widths(data, theme)
        content = max(left+right, summary)
    else:
        title = text_width(data["title"], theme["title_size"], theme["title_weight"])
        tag = pill_width(theme, data["tag"], theme["tag_size"], 600, 17,
                         reserve=True) if data.get("tag") else 0
        content = max(title, summary, tag)
    return math.ceil(content + 2*theme["margin"])


def _legend_item_width(theme, text):
    return (theme["legend_sample"] + theme["legend_label_gap"] +
            text_width(text, theme["legend_size"], 500) + theme["legend_spacing"])


@dataclass(frozen=True)
class ConnectorLegend:
    items: list
    wrap_labels: bool


def footer_width(data, theme, items):
    """Minimum width for the legend and source, allowing authored labels to wrap."""
    if isinstance(items, ConnectorLegend) and items.wrap_labels:
        legend = max((_legend_item_width(theme, word) for _, text in items.items for word in text.split()),
                     default=0)
        return math.ceil(legend + footer_width(data, theme, ()))
    if isinstance(items, ConnectorLegend):
        items = items.items
    legend = sum(_legend_item_width(theme, text) for _, text in items)
    source = _source(data)
    lines = theme.get("source_lines", (source,)) if source else ()
    source_width = max((text_width(line, theme["source_size"]) for line in lines), default=0)
    return math.ceil(legend + source_width + 2*theme["margin"])


def wrap_legend(data, theme, width, items, *, wrap_labels=False, source_on_last=False):
    """Pack entries into footer rows with room for the source on the right."""
    available = width-footer_width(data, theme, ())
    if source_on_last:
        # Pack the earlier rows at full width. If the final row needs more
        # room than the source leaves, move its last sample to a new row.
        prefix = dict(data, source="", asof="")
        rows = wrap_legend(prefix, theme, width, items, wrap_labels=wrap_labels)
        if sum(_legend_item_width(theme, label) for _, label in rows[-1]) > available:
            last = rows[-1][-1]
            if _legend_item_width(theme, last[1]) <= available:
                rows[-1].pop()
                rows.append([last])
            else:
                rows.append([])
        return rows
    rows, used = [[]], 0
    for kind, text in items:
        need = _legend_item_width(theme, text)
        if wrap_labels and need > available:
            text_width_limit = available-_legend_item_width(theme, "")
            lines = wrap(text, theme["legend_size"], text_width_limit, 500)
            if rows[-1]:
                rows.append([])
            for i, line in enumerate(lines):
                if i:
                    rows.append([])
                used = _legend_item_width(theme, line)
                _fit_width(used, available, "legend label")
                rows[-1].append((None if i else kind, line))
            continue
        _fit_width(need, available, "legend label")
        if used+need > available:
            rows.append([])
            used = 0
        rows[-1].append((kind, text))
        used += need
    return rows


def line_legend(kinds, language="en", names=None):
    """Use supplied legend names and order for the kinds actually drawn."""
    names = names or {}
    return [(kind, names.get(kind, LINE_LABELS[kind][int(language == "ko")]))
            for kind in dict.fromkeys([*names, *LINE_LABELS]) if kind in kinds and kind in LINE_LABELS]


def connector_legend(data, kinds, defaults, *, aliases=None, extra=()):
    """Keep authored entries first, followed by the form's defaults and its decorations."""
    kinds = set(kinds)
    aliases = aliases or {}
    authored = {}
    for item in data.get("legend", ()):
        kind = aliases.get(item["kind"], item["kind"])
        if kind in kinds:
            authored[kind] = item["label"]
    names = {**authored, **{kind: label for kind, label in defaults.items() if kind not in authored}}
    return ConnectorLegend(line_legend(kinds, data.get("lang"), names)+list(extra), bool(authored))


def _gradient(name, stops, x1=0, y1=0, x2=0, y2=1):
    return ('<linearGradient' + _attrs(id=name, x1=x1, y1=y1, x2=x2, y2=y2) + '>' +
            "".join("<stop" + _attrs(offset=o, stop_color=c, stop_opacity=a) + "/>" for o, c, a in stops) +
            "</linearGradient>")


def _shadow(name, settings):
    dy, blur, color, opacity = settings
    return ('<filter' + _attrs(id=name, x="-25%", y="-25%", width="150%", height="165%") +
            '><feDropShadow' + _attrs(dx=0, dy=dy, stdDeviation=blur, flood_color=color, flood_opacity=opacity) +
            '/></filter>')


def _rounded_path(points, radius):
    directions = []
    for a, b in zip(points, points[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        if bool(dx) == bool(dy):
            raise LayoutError("a connector must have nonempty horizontal or vertical segments")
        directions.append((dx, dy))
    if not directions:
        raise LayoutError("a connector needs two distinct points")

    def pair(point):
        return " ".join(_n(v) for v in point)

    data = ["M" + pair(points[0])]
    for i, b in enumerate(points[1:-1]):
        dx, dy = directions[i]
        sx, sy = directions[i+1]
        a_len, b_len = abs(dx)+abs(dy), abs(sx)+abs(sy)
        if bool(dx) == bool(sx):
            raise LayoutError("a connector must turn without retracing its own line")
        # Leave a measurable straight shoulder even between two tight turns.
        r = min(radius, a_len/2-.025, b_len/2-.025)
        if r <= .025:
            data.append("L" + pair(b))
            continue
        p = (b[0]-dx/a_len*r, b[1]-dy/a_len*r)
        q = (b[0]+sx/b_len*r, b[1]+sy/b_len*r)
        data.extend(("L" + pair(p), "Q" + pair(b) + " " + pair(q)))
    data.append("L" + pair(points[-1]))
    return " ".join(data)


class Canvas:
    """Layers and drawing methods. Coordinates are logical SVG pixels."""

    def __init__(self, data, theme, width, height, font="", *, wire_prefix=""):
        self.data, self.theme, self.font = data, theme, font
        self.width, self.height = int(width), math.ceil(height)
        self.layers = {layer: [] for layer in ("background", "panels", "under", "cards", "wires", "labels")}
        self.extra_left = self.extra_right = 0
        self._routes_bottom = -math.inf
        self.text_bounds = []
        self._text_fields = []
        self.has_connectors = False
        self.title, self.caption = data["title"], data["caption"]
        self._wire_prefix = "wire-" + wire_prefix
        self._header()
        self._header_count = len(self.layers["labels"])

    def add(self, svg, layer="cards"):
        """Add trusted, generator-owned SVG geometry to an explicit layer."""
        self.layers[layer].append(svg)

    def rect(self, rect, fill="none", stroke="none", stroke_width=1, radius=0, *,
             layer="cards", obstacle=False, key=None, dash=None, **attributes):
        self.add("<rect" + _attrs(x=_n(rect.left), y=_n(rect.top), width=_n(rect.width), height=_n(rect.height),
                                  fill=fill, stroke=stroke, stroke_width=stroke_width, rx=radius,
                                  stroke_dasharray=dash, data_diagram_id=key,
                                  data_diagram_decoration=None if obstacle else "true", **attributes) + "/>", layer)

    def text(self, x, cy, value, *, size=None, weight=400, fill=None, anchor="start",
             limit=None, where="text", layer="cards", tracking=0, width_scale=FALLBACK_SCALE):
        """Place single-line text by its vertical middle. Return its nominal bounds."""
        if not value:
            return Rect(x, cy, x, cy)
        t = self.theme
        size = size if size is not None else t["body_size"]
        if size < 11 or weight not in (400, 500, 600):
            raise LayoutError("use text of at least 11 px at weight 400, 500 or 600")
        spacing = max(0, len(value)-1) * tracking
        advance = text_advance(value, size, weight)
        width = advance * width_scale + spacing
        if limit is not None:
            _fit_width(width, limit, where)
        alignment = {"start": 0, "middle": .5, "end": 1}[anchor]
        left = x - width * alignment
        box = Rect(left, cy-size*.55, left+width, cy+size*.55)
        if not Rect(0, 0, self.width, self.height).contains(box):
            raise TextBoundsError("T9", "{} extends beyond the canvas; shorten the text".format(where))
        self.text_bounds.append(box)
        self._text_fields.append(where)
        self.add("<text" + _attrs(x=_n(x), y=_n(cy + size*.355), font_family=FONT_FAMILY,
                                  font_size=size, font_weight=weight, fill=fill or t["ink"],
                                  text_anchor=anchor, text_rendering="geometricPrecision", letter_spacing=tracking or None,
                                  data_diagram_box=_coords(box), **{"xml:space": "preserve"}) +
                 ">" + escape(value) + "</text>", layer)
        advance += spacing
        left = x - advance * alignment
        return Rect(left, box.top, left+advance, box.bottom)

    def icon(self, name, x, y, size, *, stroke=None, layer="cards"):
        self.add("<g" + _attrs(transform="translate({} {}) scale({})".format(_n(x), _n(y), _n(size/24)),
                               fill="none", stroke=stroke or self.theme["ink"],
                               stroke_width=self.theme["icon_stroke"], stroke_linecap="round",
                               stroke_linejoin="round", data_diagram_decoration="true",
                               aria_hidden="true") + ">" + ICONS[name] + "</g>", layer)

    def badge(self, name, x, y, tone="gray", *, size=None, layer="cards", on_panel=False):
        t = self.theme
        size = size or t["badge_size"]
        fill, ink = (BOARD if on_panel else t)["tone"][tone]
        self.rect(Rect(x, y, x+size, y+size), fill, t["icon_border"], radius=t["icon_radius"], layer=layer)
        self.icon(name, x+size*.2, y+size*.2, size*.6, stroke=ink, layer=layer)

    def pill_width(self, value, size=PILL_SIZE, weight=500, pad=None, *, reserve=False):
        return pill_width(self.theme, value, size, weight, pad, reserve=reserve)

    def pill(self, x, cy, value, tone="off", *, size=PILL_SIZE, height=PILL_HEIGHT, weight=500,
             anchor="start", pad=None, radius=None, layer="cards", where="pill", border=None):
        t = self.theme
        lines = (value,) if isinstance(value, str) else value
        width = max(self.pill_width(line, size, weight, pad) for line in lines)
        leading = size + 4
        height += (len(lines)-1)*leading
        left = x - width * {"start": 0, "middle": .5, "end": 1}[anchor]
        box = Rect(left, cy-height/2, left+width, cy+height/2)
        fill, ink, stroke = t["pill"][tone]
        self.rect(box, fill, stroke if border is None else border,
                  radius=t["pill_radius"] if radius is None else radius, layer=layer)
        for i, line in enumerate(lines):
            self.text(left+width/2, cy+(i-(len(lines)-1)/2)*leading, line, size=size, weight=weight,
                      fill=ink, anchor="middle", layer=layer, where=where)
        return width

    def role(self, x, cy, role, *, anchor="end", layer="cards"):
        en, ko, tone = ROLES[role]
        return self.pill(x, cy, ko if self.data.get("lang") == "ko" else en, tone,
                         size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT, weight=600, anchor=anchor, layer=layer)

    def number(self, x, y, number, *, tone=None, layer="cards"):
        """Draw a square sequence badge at its upper left."""
        t = self.theme
        side = number_width(number)
        fill, ink, stroke = t["pill"][tone or ("tag" if t["name"] == "stage" else "status")]
        self.rect(Rect(x, y, x+side, y+side), fill, stroke, radius=t["pill_radius"], layer=layer, data_diagram_number="true")
        self.text(x+side/2, y+side/2, str(number), size=NUMBER_TEXT, weight=600, fill=ink, anchor="middle", layer=layer)
        return side

    def panel(self, rect, *, layer="panels"):
        """Draw a background scope that connectors can enter or leave."""
        t = self.theme
        self.rect(rect, t["panel"], t["panel_border"], 1.2, t["panel_radius"], layer=layer)

    def card(self, rect, *, key=False, gap=False, outside=False, id=None, soft=False, layer="cards"):
        """Draw a card and return the outside boundary for ports."""
        t = self.theme
        halo = t["key_radius"] if key else 0
        outer = rect.expand(halo)
        dash = t["gap_dash"] if gap else t["outside_dash"] if outside else None
        if halo:
            self.rect(outer, t["key_border"], radius=t["card_radius"]+halo, layer=layer)
        stroke = (t["sub"] if dash else t["key_border"] if key and not halo else t["card_border"])
        self.rect(rect, t["card"], stroke, 1.4 if key and not halo else 1, t["card_radius"],
                  dash=dash, layer=layer, obstacle=True, key=id, data_diagram_box=_coords(outer),
                  filter=None if soft else "url(#card-shadow)")
        return outer

    def card_header(self, rect, label, sub, *, icon=None, tone="gray", role=None,
                    gap=False, outside=False, where="card", layer="cards", number=None, key=False):
        t = self.theme
        x, y = rect.left + t["card_padding"], rect.top
        if number is not None:
            x += self.number(x, y+15, number, tone="key" if key else None, layer=layer)+NUMBER_GAP
        if icon:
            self.badge(icon, x, y+11, tone, layer=layer)
            x += t["badge_size"] + 10
        sub = boundary_text(sub, gap, outside, self.data.get("lang"))
        title_y = y+(27 if not sub and (icon or number is not None) else 19.5)
        side = self.role(rect.right-t["card_padding"], title_y, role, layer=layer)+BADGE_NAME_GAP if role else 0
        right = rect.right-t["card_padding"]
        self.text(x, title_y, label, size=t["name_size"], weight=600, limit=right-x-side,
                  where=where+".label", layer=layer)
        self.text(x, y+37.5, sub, size=t["detail_size"], fill=t["sub"], limit=right-x,
                  where=where+".sub", layer=layer)

    def inner(self, rect, *, layer="cards", radius=8):
        t = self.theme
        self.rect(rect, t["inner"], t["inner_border"], radius=radius, layer=layer)

    def hairline(self, x1, y, x2, *, layer="cards"):
        self.add("<line" + _attrs(x1=_n(x1), y1=_n(y), x2=_n(x2), y2=_n(y), stroke=self.theme["hairline"],
                                  data_diagram_decoration="true") + "/>", layer)

    def dot(self, x, y, radius=2, *, fill=None, layer="cards"):
        self.add("<circle" + _attrs(cx=_n(x), cy=_n(y), r=radius, fill=fill or self.theme["faint"],
                                    data_diagram_decoration="true") + "/>", layer)

    def row(self, rect, label, *, keys=(), detail=None, values=(), hot=False, plain=False, where="row"):
        """Draw a tabular row. Its text and values may use measured line tuples."""
        t = self.theme
        cy = rect.center[1]
        if hot:
            inset = t["row_highlight_inset"]
            self.rect(Rect(rect.left+inset, rect.top+2.5, rect.right-inset, rect.bottom-2.5),
                      t["key_row"], radius=6)
        x = rect.left + ROW_PAD
        for key in keys:
            x += self.pill(x, cy, key, "key" if key == "PK" else "info", size=SMALL_PILL_SIZE,
                           height=SMALL_PILL_HEIGHT, weight=600) + BADGE_GAP
        if not keys and not plain:
            self.dot(rect.left+27, cy)
        label_x = rect.left + row_label_inset(t, keys, plain=plain)
        right_pad = 0 if plain else ROW_PAD
        value_x = rect.right-right_pad
        detail_width = 0
        if detail:
            details = (detail,) if isinstance(detail, str) else detail
            size = t["detail_size"]
            for i, line in enumerate(details):
                self.text(value_x, cy+(i-(len(details)-1)/2)*(size+4), line, size=size, fill=t["sub"],
                          anchor="end", where=where+".detail")
            gap = t["pill_gap"] if values else 0
            value_x -= max(text_advance(line, size) for line in details) + gap
            detail_width = max(text_width(line, size) for line in details) + gap
        for value, tone in reversed(values):
            value_x -= self.pill(value_x, cy, value, tone, size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT,
                                 anchor="end", where=where+".values") + t["pill_gap"]
        end = rect.right - right_pad - detail_width - row_values_width(t, values, reserve=True)
        labels = (label,) if isinstance(label, str) else label
        size = t["body_size"]
        for i, line in enumerate(labels):
            self.text(label_x, cy+(i-(len(labels)-1)/2)*(size+4), line,
                      size=size, weight=600 if keys or hot else 400,
                      limit=end-label_x-ROW_GAP, where=where+".label")
        return cy

    def wire_label(self, id, bounds, value, kind="pass", *, layer="labels", on_line=True, backing=False):
        t = self.theme
        x, y = bounds.center
        size = t["line_label_size"]
        if t["label_on_line"]:
            fill, ink, border = t["wire_pill"][kind]
            if on_line:
                self.add("<g" + _attrs(data_diagram_label_for=self._wire_prefix+id) + ">", layer)
            self.rect(bounds, fill, border, radius=bounds.height/2, layer=layer, obstacle=True,
                      id="label-"+self._wire_prefix+id)
            self.text(x, y, value, size=size, weight=600, fill=ink, anchor="middle",
                      limit=bounds.width-16, layer=layer, where="wire label")
            if on_line:
                self.add("</g>", layer)
        else:
            if backing:
                self.rect(bounds, t["card"], radius=3, layer=layer, id="label-"+self._wire_prefix+id)
            self.text(x, y, value, size=size, weight=600 if kind in ("key", "write") else 500,
                      fill=t["wire_ink"][kind], anchor="middle", limit=bounds.width,
                      layer=layer, where="wire label")

    def port(self, point, kind="pass", *, for_id=None, layer="wires"):
        t = self.theme
        x, y = point
        color = t["wire"][kind][0]
        ring = t.get("port_ring", {}).get(kind)
        self.add("<circle" + _attrs(cx=_n(x), cy=_n(y), r=t["port_radius"],
                                    fill=t["white"] if ring else color, stroke=ring,
                                    stroke_width=1.6 if ring else None,
                                    data_diagram_port_for=self._wire_prefix+for_id if for_id else None,
                                    data_diagram_decoration=None if for_id else "true") + "/>", layer)

    def wire(self, id, points, kind="pass", *, start=True, arrow=True, dash=None, layer="wires"):
        """Draw a connector or sample and return the painted arrowhead bounds, if any."""
        t = self.theme
        points = corners(points)
        path = _rounded_path(points, t["wire_radius"])
        edge = id is not None
        self.has_connectors |= edge
        stroke, sw, default_dash = t["wire"][kind]
        self.add("<path" + _attrs(id=self._wire_prefix+id if edge else None, d=path, fill="none", stroke=stroke, stroke_width=sw,
                                  stroke_dasharray=(default_dash if dash is None else dash) or None,
                                  data_diagram_edge="true" if edge else None,
                                  data_diagram_decoration=None if edge else "true") + "/>", layer)
        if start:
            self.port(points[0], kind, for_id=id, layer=layer)
        if arrow:
            (a, b), (x, y) = points[-2:]
            leg = abs(x-a)+abs(y-b)
            length = min(t["arrow_length"], leg/2)
            ux, uy = (x-a)/leg, (y-b)/leg
            width = length * (.50 if t["arrow_filled"] else .62)
            left = (x-ux*length-uy*width, y-uy*length+ux*width)
            right = (x-ux*length+uy*width, y-uy*length-ux*width)
            head = (left, (x,y), right)
            box = Rect(min(p[0] for p in head), min(p[1] for p in head),
                       max(p[0] for p in head), max(p[1] for p in head))
            shape = "M" + " L".join(" ".join(_n(v) for v in p) for p in head)
            if t["arrow_filled"]:
                shape += " Z"
            head_stroke = 1 if t["arrow_filled"] else sw
            self.add("<path" + _attrs(d=shape, fill=stroke if t["arrow_filled"] else "none", stroke=stroke,
                                      stroke_width=head_stroke, stroke_linejoin="round",
                                      stroke_linecap="round", data_diagram_arrow_for=self._wire_prefix+id if edge else None,
                                      data_diagram_box=_coords(box) if edge else None,
                                      data_diagram_decoration=None if edge else "true") + "/>", layer)
            return box.expand(head_stroke/2)
        return None

    def legend_wire(self, x, y, kind, *, dash=None):
        """Draw a connector or hatch sample and return the legend label's x."""
        t = self.theme
        right = x+t["legend_sample"]
        if kind == "hatch":
            self.rect(Rect(x, y-6, right, y+6), "url(#hatch)", t["bar_key"][2], radius=3, layer="labels")
        else:
            self.wire(None, ((x, y), (right, y)), kind, start=t["name"] == "stage",
                      arrow=False, dash=dash, layer="labels")
        return right+t["legend_label_gap"]

    def frame_routes(self, routes):
        """Move the frame and footer away from finished routes, keeping every drawn coordinate.

        Call this before the footer. The title and footer stay aligned with the
        content when a side grows.
        """
        left, right, bottom = route_frame(routes, self.width, self.theme)
        if bottom != -math.inf:
            self.extra_left, self.extra_right, self._routes_bottom = left, right, bottom

    def footer(self, y, items=(), *, sample=None, rows=None, legend_id=None, source_on_last=False):
        """Place the legend and source at the common bottom margin."""
        t = self.theme
        if isinstance(items, ConnectorLegend):
            if rows is None and items.wrap_labels:
                rows = wrap_legend(self.data, t, self.width, items.items, wrap_labels=True)
            items = items.items
        rows = rows or (items,)
        _fit_width(max(footer_width(dict(self.data, source="", asof="") if source_on_last and i < len(rows)-1
                                    else self.data, t, row) for i, row in enumerate(rows)), self.width,
                   "legend and source")
        offset = footer_bottom(t)
        y = max(y, self._routes_bottom+ROUTE_MARGIN+.55*max(t["legend_size"], t["source_size"]))
        extra = (len(rows)-1)*t["legend_row_gap"]
        self.height = max(self.height, math.ceil(y+extra+offset))
        bottom = self.height-offset + .55*max(t["legend_size"], t["source_size"])
        y = bottom-.55*t["legend_size"]-extra
        draw_sample = sample or Canvas.legend_wire
        if legend_id:
            self.add("<g" + _attrs(data_legend=legend_id) + ">", "labels")
        for row in rows:
            x = t["margin"]
            for kind, label in row:
                x = (x+t["legend_sample"]+t["legend_label_gap"] if kind is None else
                     draw_sample(self, x, y, kind))
                x = self.text(x, y, label, size=t["legend_size"], weight=500, fill=t["on_background"],
                              layer="labels").right + t["legend_spacing"]
            y += t["legend_row_gap"]
        if legend_id:
            self.add("</g>", "labels")
        for i, line in enumerate(t.get("source_lines", (_source(self.data),))):
            self.text(self.width-t["margin"], bottom-.55*t["source_size"]+i*_text_step(t["source_size"]),
                      line, size=t["source_size"], fill=t["source"],
                      anchor="end", layer="labels", where="source")

    def _header(self):
        t, d = self.theme, self.data
        d = dict(d)
        if not d.get("icon") and d.get("form") in _CARD_TITLE_ICONS:
            d["icon"] = _CARD_TITLE_ICONS[d["form"]]
        w, m = self.width, t["margin"]
        if "title_lines" not in t:
            _fit_width(header_width(d, t), w, "title, summary, tag and badge")
        tag, status, icon = (d.get(key) for key in ("tag", "badge", "icon"))
        page = t.get("page", "")
        title = t.get("title_lines", (d["title"],))
        summary = t.get("summary_lines", (d["summary"],))
        title_step = _text_step(t["title_size"])
        title_extra = max(0, len(title)-1)*title_step
        summary_step = _text_step(t["summary_size"])
        if t["name"] == "board":
            x, edge = m, w - m
            if page:
                self.text(edge, 64, page, size=t["detail_size"], weight=600, fill=t["on_background"],
                          anchor="end", layer="labels")
                edge -= text_width(page, t["detail_size"], 600)+16
            if icon:
                self.icon(icon, x, 52, 24, layer="labels")
                x += 34
            for i, line in enumerate(title):
                self.text(x, 64+i*title_step, line, size=t["title_size"], weight=t["title_weight"],
                          layer="labels", where="title" if "title_lines" in t else "text")
            left, right = _board_header_widths(d, t)
            pill_row = t.get("header_pill_row", 0)
            pill_y = 64+title_extra+pill_row if pill_row else 64
            if tag:
                title_width = text_width(title[0] if title else "", t["title_size"], t["title_weight"])
                tag_x = x if pill_row else x+title_width+14
                self.pill(tag_x, pill_y, tag, "tag", size=t["tag_size"], height=28, radius=7, layer="labels")
            if status:
                badge_width = self.pill(w-m if pill_row else edge, pill_y, status, "status",
                                        size=t["badge_text_size"], weight=600, height=36, anchor="end",
                                        pad=14, radius=9, layer="labels")
                if not pill_row:
                    edge -= badge_width+16
            summary_width = text_width(d["summary"], t["summary_size"])
            wrap_summary = left+right+24+summary_width > w-2*m
            second_row = t.get("summary_left")
            summary_y = 99+title_extra+pill_row if second_row or wrap_summary else 64
            for i, line in enumerate(summary):
                self.text(x if second_row else w-m if wrap_summary else edge, summary_y+i*summary_step,
                          line, size=t["summary_size"], anchor="start" if second_row else "end",
                          fill=t["sub"], layer="labels", where="summary" if "summary_lines" in t else "text")
        else:
            cy = 116 if tag else 101
            badge_y = 58
            if page:
                self.text(w-m, badge_y, page, size=t["detail_size"], weight=600, fill=t["on_background"],
                          anchor="end", layer="labels")
                if tag:
                    page_width = text_width(page, t["detail_size"], 600)
                    tag_width = pill_width(t, tag, t["tag_size"], 600, 17, reserve=True)
                    _fit_width(tag_width/2+16+page_width, w/2-m, "tag and page number")
            if tag:
                self.pill(w/2, badge_y, tag, "tag", size=t["tag_size"], weight=600, height=36,
                          anchor="middle", pad=17, radius=18, layer="labels")
            for i, line in enumerate(title):
                self.text(w/2, cy+i*title_step, line, size=t["title_size"], weight=t["title_weight"],
                          fill=t["white"], anchor="middle", tracking=-.6, layer="labels",
                          where="title" if "title_lines" in t else "text")
            for i, line in enumerate(summary):
                self.text(w/2, (168 if tag else 153)+title_extra+i*summary_step, line,
                          size=t["summary_size"], anchor="middle", fill=t["source"], layer="labels",
                          where="summary" if "summary_lines" in t else "text")

    def _background(self):
        t, h = self.theme, self.height
        left, w = -self.extra_left, self.extra_left+self.width+self.extra_right
        bg = ['<rect' + _attrs(x=left or None, width=w, height=h, fill=t["background"]) + '/>']
        if t["name"] == "board":
            positions = ((120, 60, 420, 150, -18), (w*.62, 10, 420, 110, 8),
                         (w, h*.34, 210, 260, 20), (w*.98, h*.74, 260, 230, -20),
                         (30, h*.62, 170, 210, 10), (70, h, 330, 170, 12),
                         (w*.45, h+10, 330, 110, -6), (w*.72, h+10, 280, 90, 6))
            bg.append('<g filter="url(#background-blur)">')
            for (x, y, rx, ry, rot), color in zip(positions, t["wash"]):
                x += left
                bg.append("<ellipse" + _attrs(cx=_n(x), cy=_n(y), rx=rx, ry=ry, fill=color,
                                              transform="rotate({} {} {})".format(rot, _n(x), _n(y))) + "/>")
            bg.append("</g>")
            m = t["board_inset"]
            bg.append("<rect" + _attrs(x=left+m, y=m, width=w-2*m, height=h-2*m, rx=16,
                                       fill="url(#plate)", stroke=t["plate_border"], filter="url(#plate-shadow)") + "/>")
            dots_top = t.get("dots_top", 100)
            bg.append("<rect" + _attrs(x=left+m, y=dots_top, width=w-2*m, height=h-dots_top-m, fill="url(#dots)") + "/>")
        else:
            bg.append('<g filter="url(#background-blur)" opacity=".55">')
            for (x, y, rx, ry), color in zip(((w*.95, 40, 300, 170), (60, h, 420, 190)), t["wash"]):
                bg.append("<ellipse" + _attrs(cx=_n(left+x), cy=y, rx=rx, ry=ry, fill=color) + "/>")
            bg.append("</g>")
        return '<g data-diagram-decoration="true">' + "".join(bg) + "</g>"

    def _defs(self):
        t = self.theme
        hatch, fill = t["hatch"]
        result = [self.font, _shadow("card-shadow", t["shadow"]),
                  '<filter id="background-blur" x="-60%" y="-60%" width="220%" height="220%">'
                  '<feGaussianBlur stdDeviation="{}"/></filter>'.format(t["background_blur"]),
                  '<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                  '<rect width="7" height="7" fill="{}"/><path d="M0 0V7" stroke="{}" stroke-width="2"/></pattern>'
                  .format(fill, hatch)]
        if t["name"] == "board":
            result.extend((_shadow("plate-shadow", t["plate_shadow"]), _gradient("plate", t["plate_stops"]),
                           '<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse">'
                           '<circle cx="2" cy="2" r="1" fill="{}" opacity=".55"/></pattern>'.format(t["dots"])))
        else:
            result.append(_gradient("navy", t["navy_stops"], .1, 0, .75, 1))
        return "<defs>" + "".join(result) + "</defs>"

    def _body(self, header=True):
        return ("".join(el for name, layer in self.layers.items() if name != "labels" for el in layer) +
                "".join(self.layers["labels"][0 if header else self._header_count:]))

    def check_layout(self):
        """Use the measured text bounds with or without connectors."""
        active = []
        for box, where in sorted(zip(self.text_bounds, self._text_fields), key=lambda entry: entry[0].top):
            active = [(other, field) for other, field in active if other.bottom-box.top > .01]
            for other, field in active:
                if min(box.right, other.right)-max(box.left, other.left) > .01:
                    raise TextBoundsError("T10", "{} overlaps {}; shorten the text or split the figure".format(where, field))
            active.append((box, where))

    def svg(self):
        self.check_layout()
        width = self.extra_left+self.width+self.extra_right
        return ('<svg xmlns="http://www.w3.org/2000/svg"' +
                _attrs(width=width, height=self.height,
                       viewBox="{} 0 {} {}".format(-self.extra_left, width, self.height),
                       role="img", aria_labelledby="title desc",
                       data_diagram_static=None if self.has_connectors else "true") + '><title id="title">' +
                escape(self.title) + '</title><desc id="desc">' + escape(self.caption) +
                '</desc>' + self._defs() + self._background() + self._body() + "</svg>\n")


def narrative_canvas_size(data, theme, minimum, *, custom_width=0):
    """Fit the common header with the older forms' optional plot sizes."""
    limit = max(WIDTHS[-1], math.ceil(custom_width))
    _fit_width(minimum, limit, "plot and step column")
    t = dict(theme)
    if not data["title"] and not data["summary"]:
        t["content_top"] = t["margin"] + 12
    if t["name"] == "stage":
        # A longer existing title can fit on stage without changing its text.
        while header_width(data, t) > limit and t["title_size"] > 30:
            t["title_size"] -= 1
    t["source"] = t["on_background"]
    need = max(minimum, header_width(data, t))
    _fit_width(need, limit, "title and summary")
    return next((w for w in WIDTHS if w >= need), limit), t


class StepColumn:
    """Measure the shared rail with one open step and compact closed steps."""

    padding = 14
    gap = 8
    closed_height = 36
    closed_leading = 16
    title_inset = NUMBER_SIDE + BADGE_GAP + 4

    @classmethod
    def min_width(cls, theme, titles, kinds=()):
        from .blocks import _Text

        width = 0
        for j, title in enumerate(titles):
            kind = kinds[j] if kinds else ""
            badge = pill_width(theme, kind, reserve=True)+10 if kind else 0
            word = max(text_width(s, theme["name_size"], 600) for s in (title.split() or ["—"]))
            closed = _Text(title.strip() or "—", theme["step_title_size"], 500, 2, "step title")
            width = max(width, closed.minimum, word+badge)
        return math.ceil(2*cls.padding+cls.title_inset+width)

    def __init__(self, theme, width, titles, active, *, notes=(), kind="", heading="", rows=()):
        from .blocks import measure_blocks

        self.theme, self.width, self.active = theme, width, active
        self.kind, self.heading = kind, heading
        self.usable = width - 2*self.padding
        title_size, body = theme["name_size"], theme["body_size"]
        badge = pill_width(theme, kind, reserve=True)+10 if kind else 0
        self.title_room = self.usable-self.title_inset-badge
        self.title = wrap(titles[active], title_size, self.title_room, 600) or ["—"]
        self.closed_titles = [wrap(title, theme["step_title_size"], self.usable-self.title_inset, 500) or ["—"]
                              for title in titles]
        self.heights = [self.closed_height+(len(lines)-1)*self.closed_leading for lines in self.closed_titles]
        self.notes = [line for note in notes for line in wrap(note, body, self.usable)]
        self.details = measure_blocks([{
            "type": "rows", "items": [{"label": label, "values": [{"label": value, "tone": tone}]}
                                      for label, value, tone in rows],
        }], theme, self.usable, where="step details") if rows else None
        last_title = 22+20*(len(self.title)-1)
        self.note_y = last_title+25
        after_text = (self.note_y+18*(len(self.notes)-1)+.55*body if self.notes
                      else last_title+max(12, .55*title_size))
        self.rule_y = math.ceil(after_text)+12
        self.detail_y = self.rule_y+25
        self.open_height = math.ceil(self.detail_y+self.details.height+8 if self.details else
                                     self.rule_y+25 if self.heading else after_text+12)
        self.heights[active] = self.open_height
        self.height = 28 + sum(self.heights) + len(titles)*self.gap

    def draw(self, canvas, x, y, label):
        t, pad = self.theme, self.padding
        canvas.add('<g data-step-column="true">')
        canvas.text(x+2, y+9, label, size=t["detail_size"], weight=600, fill=t["on_background"],
                    limit=self.width-2, where="steps label")
        y += 26
        for j, (lines, h) in enumerate(zip(self.closed_titles, self.heights)):
            current = j == self.active
            card = Rect(x, y, x+self.width, y+h)
            canvas.add("<g" + _attrs(aria_current="step" if current else None,
                                     data_step_number=j+1) + ">")
            canvas.card(card, soft=not current)
            cy = y+(22 if current else h/2)
            canvas.number(x+pad, cy-number_width(j+1)/2, j+1)
            if current:
                self._open(canvas, card)
            else:
                room = self.usable-self.title_inset
                for i, line in enumerate(lines):
                    line_y = cy+(i-(len(lines)-1)/2)*self.closed_leading
                    canvas.text(x+pad+self.title_inset, line_y, line, size=t["step_title_size"], weight=500,
                                fill=t["sub"], limit=room, where="step {} title".format(j+1))
            canvas.add("</g>")
            y += h + self.gap
        canvas.add("</g>")

    def _open(self, canvas, card):
        from .blocks import draw_blocks

        t, x = self.theme, card.left+self.padding
        for i, line in enumerate(self.title):
            canvas.text(x+self.title_inset, card.top+22+20*i, line, size=t["name_size"], weight=600,
                        limit=self.title_room, where="current step title")
        if self.kind:
            canvas.pill(card.right-self.padding, card.top+22, self.kind, "info", anchor="end")
        for i, line in enumerate(self.notes):
            canvas.text(x, card.top+self.note_y+18*i, line, fill=t["sub"],
                        limit=self.usable, where="current step note")
        if self.heading:
            y = card.top+self.rule_y
            canvas.hairline(x, y, card.right-self.padding)
            canvas.text(x, y+13, self.heading, size=t["detail_size"], weight=600,
                        limit=self.usable, where="step details heading")
        if self.details:
            y = card.top+self.detail_y
            draw_blocks(canvas, Rect(x, y, x+self.usable, y+self.details.height), self.details)


def narrative_sheet(canvases, cols, *, outer_margin=None, fit_views=False):
    """Compose views at full size, with one title and one font rule."""
    first = canvases[0]
    t, margin, gap = first.theme, first.theme["margin"], 16
    cut_x, cut_y = margin-12, t["content_top"]-12
    outer_margin = margin if outer_margin is None else outer_margin
    cell_width = (max(c.width for c in canvases) if fit_views else first.width)-2*cut_x
    rows = [canvases[i:i+cols] for i in range(0, len(canvases), cols)]
    bottom = t["board_inset"] if t["name"] == "board" else 0

    def view_top(canvas):
        return canvas.theme["content_top"]-12 if fit_views else cut_y

    heights = [max(c.height-view_top(c)-bottom for c in row) for row in rows]
    width = 2*outer_margin + cols*cell_width + (cols-1)*gap
    height = t["content_top"] + sum(heights) + (len(rows)-1)*gap + margin
    sheet = Canvas(first.data, t, max(first.width, width), height, first.font)
    sheet.has_connectors = any(canvas.has_connectors for canvas in canvases)
    y = t["content_top"]
    for row, h in zip(rows, heights):
        x = (sheet.width-width)/2 + outer_margin
        for canvas in row:
            canvas.check_layout()
            panel = Rect(x, y, x+cell_width, y+h)
            sheet.panel(panel)
            tile_width = canvas.width-2*cut_x if fit_views else cell_width
            tile_x = x+(cell_width-tile_width)/2
            sheet.add("<svg" + _attrs(x=_n(tile_x), y=y, width=tile_width, height=h,
                                      viewBox="{} {} {} {}".format(cut_x, view_top(canvas), tile_width, h)) +
                      "><title>" + escape(canvas.title) + "</title><desc>" + escape(canvas.caption) +
                      "</desc>" + canvas._body(header=False) + "</svg>", "cards")
            x += cell_width + gap
        y += h + gap
    return sheet.svg()
