"""Measured schedules, swimlanes, work breakdowns and journey maps."""
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from itertools import accumulate
import math
import re
from typing import Optional

from figurekit import spec

from .blocks import BlockLayout, draw_blocks, measure_blocks, validate_blocks
from .draw import (Canvas, _attrs, _n, connector_legend, footer_bottom, footer_width, header_width, label_space,
                   number_width, pill_width, readable_header, route_frame)
from .icons import ICONS
from .planning import fit_plan, page_height
from .route import SIDES, Cell, Link, Port, Rect, RouteBudget, RouteError, link_order, link_tie, route, size_side_ports
from .spec import localized as _local, wire_kind as _wire_kind
from .theme import (BADGE_GAP, BADGE_NAME_GAP, BOARD, LINE_LABELS, NUMBER_GAP, ROLE_ICONS, ROLES,
                    SMALL_PILL_HEIGHT, SMALL_PILL_SIZE, WIDTHS)
from .widths import fit_lines, text_advance, text_width, wrap


OBJECT = spec.mapping
ICON = spec.choice(*ICONS)
TONE = spec.choice(*BOARD["tone"])
ROLE = spec.choice(*ROLES)
ID_LABEL = {"id": spec.identifier, "label": spec.string}
IDENTITY = {"sub": spec.string, "icon": ICON, "tone": TONE, "role": ROLE}
REFERENCE = {"id": spec.identifier, "from": spec.identifier, "to": spec.identifier}
WIRE = {"kind": spec.choice(*(kind for kind in LINE_LABELS if kind != "key"))}
HIGHLIGHT = {"key": spec.boolean, "path": spec.choice("key")}


def _columns(widths):
    return [0, *accumulate(widths)]


def _text_width(value, size, weight=400):
    return text_width(value, size, weight) if value else 0


def _identity_width(item, data, theme, columns):
    label = text_width(item["label"], theme["name_size"], 600)
    detail = _text_width(item.get("sub"), theme["detail_size"]) if columns.get("sub") else 0
    icon = theme["badge_size"] + 12 if columns.get("icon") else 0
    role = 0
    if item.get("role") and columns.get("role"):
        name = ROLES[item["role"]][int(data.get("lang") == "ko")]
        role = pill_width(theme, name, SMALL_PILL_SIZE, 600, reserve=True)+BADGE_NAME_GAP+BADGE_GAP
    return math.ceil(28 + icon + role + max(label, detail))


def _identity(canvas, box, item, columns, where, *, on_panel=False):
    theme = canvas.theme
    cy = box.center[1]
    x, right = box.left + 14, box.right - 14
    detail = item.get("sub") if columns.get("sub") else None
    name_y = cy - 9 if detail else cy
    if columns.get("icon"):
        icon = item.get("icon") or ROLE_ICONS.get(item.get("role"))
        if icon:
            canvas.badge(icon, x, cy - theme["badge_size"] / 2, item.get("tone", "gray"), on_panel=on_panel)
        x += theme["badge_size"] + 12
    if item.get("role") and columns.get("role"):
        name_right = right - canvas.role(right, name_y, item["role"]) - BADGE_NAME_GAP
    else:
        name_right = right
    canvas.text(x, name_y, item["label"], size=theme["name_size"], weight=600,
                limit=name_right - x, fill=theme["on_background"] if on_panel else None, where=where + ".label")
    canvas.text(x, cy + 11, detail, size=theme["detail_size"],
                fill=theme["source"] if on_panel and theme["name"] == "stage" else theme["sub"],
                limit=right - x, where=where + ".sub")


def _width(data, theme, content, legend, where, widths=WIDTHS):
    need = max(header_width(data, theme), footer_width(data, theme, legend),
               content + 2 * theme["margin"])
    width = next((width for width in widths if width >= need), None)
    if width is None:
        raise spec.WidthError("{} exceeds available width by {:.0f} px; shorten a label or split the figure"
                              .format(where, need - widths[-1]))
    return width


def _canvas(data, theme, width, height, font):
    source = theme["sub"] if theme["name"] == "board" else theme["on_background"]
    return Canvas(data, dict(theme, source=source), width, height, font)


def _line(canvas, a, b, color, *, dash=None, width=1, opacity=None, layer="under"):
    canvas.add("<line" + _attrs(x1=_n(a[0]), y1=_n(a[1]), x2=_n(b[0]), y2=_n(b[1]), stroke=color,
                               stroke_dasharray=dash, stroke_width=width, opacity=opacity,
                               data_diagram_decoration="true") + "/>", layer)


def _index(items, findings, where):
    spec.unique([item["id"] for item in items], findings, where)
    return {item["id"]: item for item in items}


def _references(items, index, field, findings, where):
    for i, item in enumerate(items):
        if item[field] not in index:
            spec.error(findings, "T2", "{}[{}].{}".format(where, i, field), "ID does not exist")


def _key_path(items, links, findings, where):
    graph = {item["id"]: set() for item in items if item.get("path") == "key"}
    for link in links:
        if link.get("path") == "key":
            start, end = (link[field].partition(".")[0] for field in ("from", "to"))
            graph.setdefault(start, set()).add(end)
            graph.setdefault(end, set()).add(start)
    if graph:
        seen = set()
        next_items = [next(iter(graph))]
        while next_items:
            id = next_items.pop()
            if id not in seen:
                seen.add(id)
                next_items.extend(graph[id]-seen)
        if len(seen) != len(graph):
            spec.error(findings, "T4", where, "join the marked items with one connected key path")


def _duration(seconds, data):
    seconds = round(seconds)
    if 0 < seconds < 60:
        return _local(data, "{}s".format(seconds), "{}초".format(seconds))
    if seconds == 0:
        return _local(data, "0s", "0초")
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, seconds = divmod(rest, 60)
    units = _local(data, ("d", "h", "m", "s"), ("일", "시간", "분", "초"))
    return " ".join("{}{}".format(value, unit) for value, unit in zip((days, hours, minutes, seconds), units)
                    if value)


CLOCK = re.compile(r"\d{2}:\d{2}(?::\d{2})?")
INSTANT = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})")


def _parse_time(value):
    if spec.valid_date(value):
        return "date", datetime.combine(date.fromisoformat(value), time())
    if CLOCK.fullmatch(value):
        return "clock", datetime.combine(date(2000, 1, 1), time.fromisoformat(value))
    if INSTANT.fullmatch(value):
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        return "instant", datetime.fromisoformat(value)
    raise ValueError


@dataclass(frozen=True)
class Timeline:
    kind: str
    start: datetime
    end: float
    today: Optional[float]
    exact_axis: bool

    def time_label(self, offset, *, mark=False):
        value = self.start + timedelta(seconds=offset)
        if self.kind == "date" or (self.kind == "instant" and self.end >= 86400 * 3 and not mark):
            return value.date().isoformat()
        clock = value.strftime("%H:%M:%S" if self.exact_axis or (mark and value.second) else "%H:%M")
        if self.kind == "instant" and (self.start + timedelta(seconds=self.end)).date() != self.start.date():
            return value.date().isoformat()[5:] + " " + clock
        return clock

    def ticks(self, slots):
        # Use round clock ticks or whole dates, and anchor them to the local axis.
        intervals = (86400, 172800, 604800, 1209600, 2419200)
        if self.kind != "date" and self.end < 86400 * 3:
            intervals = (1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600, 7200, 10800, 21600, 43200)
        interval = next((value for value in intervals if self.end / value <= slots),
                        math.ceil(self.end / slots / 86400) * 86400)
        day_offset = (self.start.hour * 60 + self.start.minute) * 60 + self.start.second
        offset = (-day_offset) % interval
        if offset > interval * .68:
            offset = 0
        if self.kind == "instant" and interval >= 86400:
            # An offset change in the source must not shift the labels out of the axis zone.
            offset = (-day_offset) % 86400
        return [0] + [tick for tick in range(offset, int(self.end) + 1, interval)
                      if interval * .64 <= tick <= self.end - interval * .54] + [self.end]


@dataclass(frozen=True)
class Bar:
    data: dict
    start: float
    end: float
    where: str
    planned: tuple = ()

    @property
    def instant(self):
        return "at" in self.data


def _offset(value, kind, start, findings, where):
    try:
        actual_kind, actual = _parse_time(value)
        if actual_kind == kind:
            return (actual - start).total_seconds()
    except (OverflowError, ValueError):
        pass
    spec.error(findings, "T1", where, "use the same date, clock time, or offset timestamp format as axis.start")
    return None


def _period(item, kind, start, end, findings, where):
    begin = _offset(item["start"], kind, start, findings, where + ".start")
    finish = _offset(item["end"], kind, start, findings, where + ".end")
    if begin is not None and finish is not None:
        if 0 <= begin < finish <= end:
            return begin, finish
        spec.error(findings, "T3", where, "use an increasing span within the time axis")
    return None


def _gantt_schema(data, findings):
    list_of_objects = spec.array(OBJECT)
    spec.form_fields(data, findings, {"axis": OBJECT, "rows": spec.OBJECTS},
                     {"columns": OBJECT, "links": list_of_objects, "total": OBJECT},
                     legend_kinds=tuple(LINE_LABELS))
    if spec.failed(findings):
        return
    spec.record(data["axis"], "axis", findings, {"start": spec.string, "end": spec.string},
                {"label": spec.string, "today": spec.string})
    spec.record(data.get("columns", {}), "columns", findings, {},
                {**dict.fromkeys(("icon", "sub", "role", "duration"), spec.boolean), "checks": list_of_objects})
    if "total" in data:
        spec.record(data["total"], "total", findings, {"label": spec.string, "bars": spec.OBJECTS})
    for i, row in enumerate(data["rows"]):
        spec.record(row, "rows[{}]".format(i), findings, ID_LABEL, {
            **IDENTITY, "group": spec.boolean, "bars": list_of_objects, "checks": spec.array(spec.identifier),
        })
    for i, link in enumerate(data.get("links", ())):
        spec.record(link, "links[{}]".format(i), findings, REFERENCE,
                    {**WIRE, **HIGHLIGHT, "from_side": spec.choice(*SIDES), "to_side": spec.choice(*SIDES)})
    if spec.failed(findings):
        return
    checks = data.get("columns", {}).get("checks", ())
    for i, check in enumerate(checks):
        spec.record(check, "columns.checks[{}]".format(i), findings, ID_LABEL)
    for where, bars in _gantt_bar_groups(data):
        for i, bar in enumerate(bars):
            field = "{}.bars[{}]".format(where, i)
            spec.record(bar, field, findings, {"id": spec.identifier}, {
                "label": spec.string, "start": spec.string, "end": spec.string, "at": spec.string,
                "kind": spec.choice("work", "wait"), "planned": OBJECT,
                "side": spec.choice("left", "right"), **HIGHLIGHT,
            })
            if "planned" in bar:
                spec.record(bar["planned"], field + ".planned", findings, {"start": spec.string, "end": spec.string})
            if "at" in bar:
                if any(key in bar for key in ("start", "end", "planned", "kind")):
                    spec.error(findings, "T1", field, "a milestone uses at without a span, plan or wait kind")
            elif not all(key in bar for key in ("start", "end")):
                spec.error(findings, "T1", field, "provide start and end, or at for a milestone")
            elif "side" in bar:
                spec.error(findings, "T1", field+".side", "choose a side for a milestone only")


def _gantt_bar_groups(data):
    for i, row in enumerate(data["rows"]):
        yield "rows[{}]".format(i), row.get("bars", ())
    if "total" in data:
        yield "total", data["total"]["bars"]


def _gantt_times(data, findings):
    axis = data["axis"]
    try:
        kind, start = _parse_time(axis["start"])
    except (ValueError, OverflowError):
        spec.error(findings, "T1", "axis.start", "use a date, clock time, or offset timestamp")
        return
    end = _offset(axis["end"], kind, start, findings, "axis.end")
    if end is None:
        return
    if end <= 0:
        spec.error(findings, "T3", "axis.end", "must be later than axis.start")
        return
    today = None
    if "today" in axis:
        today = _offset(axis["today"], kind, start, findings, "axis.today")
        if today is not None and not 0 <= today <= end:
            spec.error(findings, "T3", "axis.today", "must be within the axis")
    positions = {}
    for where, items in _gantt_bar_groups(data):
        positions[where] = []
        for i, item in enumerate(items):
            field = "{}.bars[{}]".format(where, i)
            if "at" in item:
                at = _offset(item["at"], kind, start, findings, field + ".at")
                if at is not None and not 0 <= at <= end:
                    spec.error(findings, "T3", field + ".at", "must be within the axis")
                span = (at, at) if at is not None else None
            else:
                span = _period(item, kind, start, end, findings, field)
            plan = _period(item["planned"], kind, start, end, findings, field+".planned") if "planned" in item else ()
            if span is not None:
                positions[where].append(Bar(item, *span, field, plan))
    if not any(positions.values()) and not spec.failed(findings):
        spec.error(findings, "T1", "rows", "add at least one bar or milestone")
    return Timeline(kind, start, end, today, end < 600), positions


def _duration_of(bars):
    return max(bar.end for bar in bars) - min(bar.start for bar in bars) if bars else 0


def _gantt_identity(data, theme, positions):
    columns = data.get("columns", {})
    rows = data["rows"]
    display = {key: columns.get(key, any(row.get(key) for row in rows)) for key in ("icon", "sub", "role")}
    display["icon"] = columns.get("icon", display["icon"] or any(row.get("role") for row in rows))
    text = _local(data, "Owner / task", "담당 · 작업")
    owner = max(130, 28 + text_width(text, theme["body_size"], 500),
                *(_identity_width(row, data, theme, display) for row in rows))
    checks = columns.get("checks", ())
    widths = [max(42, math.ceil(text_width(c["label"], theme["body_size"], 500) + 18)) for c in checks]
    edges = _columns(widths)
    ticks = [owner + (left + right) / 2 for left, right in zip(edges, edges[1:])]
    elapsed_label = _local(data, "Elapsed", "걸린 시간")
    elapsed = (math.ceil(max(104, 32 + text_width(elapsed_label, theme["body_size"], 500),
                   *(32 + text_width(_duration(_duration_of(bars), data), theme["body_size"], 600)
                     for bars in positions.values()))) if columns.get("duration", True) else 0)
    duration_x = owner + sum(widths) + 15
    return display, text, owner, checks, ticks, elapsed_label, duration_x, elapsed


@dataclass(frozen=True)
class PlacedBar:
    bar: Bar
    left: float
    right: float
    text_x: float
    anchor: str
    label: str
    track: int
    occupied: tuple
    marker_x: Optional[float] = None


def _bar_tracks(bars, timeline, time_x, left, right, theme, predecessors, *, total=False):
    tracks, placements = [], []
    placed_tracks = {}
    gap = 0 if total else 5
    for bar in bars:
        begin, end = time_x(bar.start), time_x(bar.end)
        label = bar.data.get("label", "")
        marker = begin if bar.instant else None
        if bar.instant:
            label = " ".join(filter(None, (label, timeline.time_label(bar.start, mark=True))))
            pill = text_width(label, theme["body_size"], 600) + 25
            offsets = ((begin-2, begin-2+pill), (begin+2-pill, begin+2))
            options = [((a+b)/2, "middle", a, b) for a, b in offsets]
            if bar.data.get("side") == "left":
                options.reverse()
        else:
            label_width = _text_width(label, theme["body_size"], 600)
            low, high = (min(begin, time_x(bar.planned[0])), max(end, time_x(bar.planned[1]))) if bar.planned else (begin, end)
            options = [((begin+end)/2, "middle", low, high)]
            if label and label_width + 15 > end - begin:
                options = [(end+9, "start", low, max(high, end+13+label_width)),
                           (begin-9, "end", min(low, begin-13-label_width), high)]
                if total and any(bar.end <= other.start and time_x(other.start) < options[0][3] + 8
                                 for other in bars if other is not bar):
                    options.reverse()
        options = [o for o in options if left <= o[2] and o[3] <= right]
        if not options:
            raise spec.WidthError(bar.where + ".label cannot fit beside its exact time; shorten it or widen the axis")
        if bar.instant and "side" in bar.data:
            options = options[:1]
        available = list(enumerate(tracks+[[]]))
        preferred = placed_tracks.get(predecessors.get(bar.data["id"]))
        if preferred is not None:
            available.insert(0, available.pop(preferred))
        for track, used in available:
            clear = next((opt for opt in options if all(opt[3]+gap <= a or b+gap <= opt[2] for a, b in used)), None)
            if clear is not None:
                if track == len(tracks):
                    tracks.append(used)
                x, anchor, low, high = clear
                used.append((low, high))
                interval = (low, high) if bar.instant else (begin, end)
                placements.append(PlacedBar(bar, *interval, x, anchor, label, track, (low, high), marker))
                placed_tracks[bar.data["id"]] = track
                break
    return placements, len(tracks)


def _gantt_bar(canvas, item, center, time_x, *, total=False, longest=False):
    bar = item.bar
    theme = canvas.theme
    hot = _wire_kind(bar.data) == "key"
    waiting = bar.data.get("kind") == "wait"
    fill, ink, border = theme["bar_key"] if hot else theme["bar"]
    if hot and not waiting and theme["name"] == "board":
        fill = theme["tone"]["orange"][0]
    if waiting:
        fill, ink, border = "url(#hatch)", theme["bar_key"][1], theme["bar_key"][2]
    if total and not waiting and not bar.instant:
        main, alternate, light = theme["total"]
        fill, ink, border = (main, light, "none") if longest else (alternate, theme["ink"], "none")
    if bar.instant:
        fill = theme["card"]
        border = theme["bar_key"][2] if hot else theme["inner_border"]
    height = 30 if bar.instant else 22 if total else 25
    plot = Rect(item.left, center - height / 2, item.right, center + height / 2)
    if bar.planned:
        plan_left, plan_right = (time_x(value) for value in bar.planned)
        canvas.rect(Rect(plan_left, plot.top - 9, plan_right, plot.top - 4), theme["inner"], theme["sub"],
                    radius=2, dash=theme["lane_dash"], obstacle=True)
    canvas.rect(plot, fill, border, 1.2,
                radius=min(6, plot.width / 2), dash=theme["lane_dash"] if waiting else None,
                obstacle=True, key=bar.data["id"])
    if bar.instant:
        canvas.rect(Rect(item.marker_x-2, plot.top, item.marker_x+2, plot.bottom), ink, radius=2)
    color = ink if item.anchor == "middle" else theme["ink"]
    width = _text_width(item.label, theme["body_size"], 600)
    mask = None
    if waiting and item.label and item.anchor == "middle":
        mask = Rect(item.text_x-width/2-4, center-9, item.text_x+width/2+4, center+9)
    elif item.label and item.anchor != "middle":
        x = item.text_x if item.anchor == "start" else item.text_x-width
        mask = Rect(x-4, center-10, x+width+4, center+10)
    if mask:
        canvas.rect(mask, theme["card"], radius=4)
    canvas.text(item.text_x, center, item.label, weight=600, fill=color, anchor=item.anchor,
                where=bar.where + ".label")
    return plot, mask if item.anchor != "middle" else None


def _gantt_row(canvas, row, box, geometry, theme, maximum, seconds, where, hot):
    display, _, owner, _, ticks, _, duration_x, elapsed = geometry
    _identity(canvas, Rect(box.left, box.top, box.left + owner, box.bottom), row, display, where)
    cy = box.center[1]
    checked = set(row.get("checks", ()))
    for x, column in zip(ticks, geometry[3]):
        x += box.left
        yes = column["id"] in checked
        tone = "key" if hot else "info"
        fill, ink, _ = theme["pill"][tone]
        if not yes:
            fill, ink = theme["inner"], theme["inner_border"]
        canvas.rect(Rect(x - 10, cy - 10, x + 10, cy + 10), fill, ink, radius=6)
        if yes:
            canvas.icon("check", x - 8, cy - 8, 16, stroke=ink)
    if elapsed and seconds > 0:
        x = box.left + duration_x
        size = elapsed - 32
        c = theme["wire_ink"]["key"] if hot and theme["name"] == "board" else theme["bar_key"][2] if hot else theme["total"][0]
        canvas.text(x, cy - 7, _duration(seconds, canvas.data), weight=600, limit=size, where=where + ".duration")
        canvas.rect(Rect(x, cy + 9, x + size, cy + 13), theme["hairline"], radius=2)
        canvas.rect(Rect(x, cy + 9, x + size * seconds / maximum, cy + 13), c, radius=2)


def _gantt_paint(data, theme, font, timeline, positions, links):
    # A key wire in this form travels on white timeline rows in both themes.
    if theme["name"] == "stage":
        _, weight, dash = theme["wire"]["key"]
        theme = dict(theme, wire=dict(theme["wire"], key=(theme["port_ring"]["key"], weight, dash)))
    _, head, _, checks, ticks, elapsed_label, duration_x, elapsed = geometry = _gantt_identity(data, theme, positions)
    decorations = []
    if any(bar.data.get("kind") == "wait" for bars in positions.values() for bar in bars):
        decorations.append(("hatch", _local(data, "Waiting", "대기")))
    if any(bar.planned for bars in positions.values() for bar in bars):
        decorations.append(("grade", _local(data, "Dashed: plan", "점선은 계획")))
    legend = connector_legend(data, (_wire_kind(link) for link in links), {
        "key": _local(data, "Longest path", "가장 오래 걸린 경로"),
        "pass": _local(data, "Dependency", "작업 순서"),
    }, extra=decorations)
    margin = theme["margin"]
    time_start = margin + duration_x + (elapsed or 12) + 14
    minimum_width = _width(data, theme, time_start - margin + 520, legend, "Gantt columns and timeline")
    scale_left = time_start + 24
    bar_records = [bar.data for bars in positions.values() for bar in bars]
    predecessors = {link["to"]: link["from"] for link in link_order(links, bar_records)}

    def time_x(offset):
        return scale_left + (scale_right - scale_left) * offset / timeline.end

    for width in (width for width in WIDTHS if width >= minimum_width):
        right = width-margin
        scale_right = right-26
        try:
            tracks = {where: _bar_tracks(bars, timeline, time_x, time_start-12 if where == "total" else time_start+7,
                                         right-7, theme, predecessors, total=where == "total")
                      for where, bars in positions.items()}
        except spec.WidthError:
            if width == WIDTHS[-1]:
                raise
        else:
            break
    top = theme["content_top"]
    axis_has_note = "label" in data["axis"] or timeline.today is not None
    head_height = 62 if axis_has_note else 44
    y = top + head_height + theme["row_gap_small"]
    layout = []
    entries = [(where, data["rows"][i] if i < len(data["rows"]) else data["total"], bars)
               for i, (where, bars) in enumerate(positions.items())]
    for where, row, bars in entries:
        placed, track_count = tracks[where]
        step = 40 if any(b.planned for b in bars) else 36
        height = max(48 if row.get("group") or where == "total" else 64, 16 + track_count * step)
        if any(b.planned for b in bars):
            height += 8
        layout.append((where, row, placed, Rect(margin, y, right, y + height), step))
        y += height + theme["row_gap_small"]
    bottom = y - theme["row_gap_small"]
    canvas = _canvas(data, theme, width, bottom + theme["footer_space"], font)
    if theme["name"] == "board":
        canvas.rect(Rect(margin, top-4, right, bottom+4), theme["strip"], theme["panel_border"],
                    radius=theme["panel_radius"], layer="panels")
    canvas.rect(Rect(margin, top, right, top + head_height), theme["strip"], radius=10, layer="panels")
    header_color = theme["on_background"]
    axis_y = top + head_height - 20
    canvas.text(margin + 14, axis_y, head, size=theme["body_size"], weight=500, fill=header_color)
    for x, column in zip(ticks, checks):
        canvas.text(margin + x, axis_y, column["label"], anchor="middle", weight=500, fill=header_color)
    if elapsed:
        canvas.text(margin + duration_x, axis_y, elapsed_label, weight=500, fill=header_color)
    if data["axis"].get("label"):
        canvas.text(margin + 14, top + 14, data["axis"]["label"], size=theme["detail_size"],
                    weight=500, fill=header_color, limit=time_start-margin-24, where="axis.label")
    tick_space = text_width(timeline.time_label(0), theme["detail_size"])+43
    plot_ticks = timeline.ticks(max(2, int((scale_right-scale_left)/tick_space)))
    last_edge = time_start-8
    rendered_ticks = []
    for tick in plot_ticks:
        x = time_x(tick)
        label = timeline.time_label(tick)
        size = theme["detail_size"]
        label_w = text_width(label, size)
        label_x = min(right-label_w/2-9, max(time_start+label_w/2, x))
        if label_x - label_w/2 >= last_edge + 7:
            canvas.text(label_x, axis_y, label, size=size, fill=header_color, anchor="middle")
            last_edge = label_x + label_w/2
            rendered_ticks.append(x)
    boxes, masks = {}, []
    max_duration = max(_duration_of(bars) for where, bars in positions.items() if where != "total")
    for where, row, placed, box, step in layout:
        total = where == "total"
        group = row.get("group") and not placed
        canvas.rect(box, theme["inner"] if group else theme["card"], radius=theme["card_radius"], layer="panels")
        if total:
            x = box.left + 14
            number = _duration(_duration_of(positions[where]), data)
            label = canvas.text(x, box.center[1], row["label"], fill=theme["sub"],
                                limit=time_start-x-text_width(number, theme["name_size"], 600)-25,
                                where="total.label")
            canvas.text(label.right+12, box.center[1], number, size=theme["name_size"], weight=600)
        else:
            _gantt_row(canvas, row, box, geometry, theme, max_duration, _duration_of(positions[where]),
                       where, any(not item.bar.instant and _wire_kind(item.bar.data) == "key" for item in placed))
        if group:
            continue
        for x in rendered_ticks:
            _line(canvas, (x, box.top+3), (x, box.bottom-3), theme["hairline"])
        if timeline.today is not None:
            today_x = time_x(timeline.today)
            _line(canvas, (today_x, box.top+2), (today_x, box.bottom-2), theme["wire_ink"]["read"] if
                  theme["name"] == "board" else theme["bar"][1], dash=theme["lane_dash"], width=1.3)
        tracks = max((item.track+1 for item in placed), default=0)
        durations = [item for item in placed if not item.bar.instant]
        if tracks > 1 and not total and len(durations) > 2:
            left = min(item.occupied[0] for item in durations)
            end = max(item.occupied[1] for item in durations)
            canvas.inner(Rect(left-5, box.top+5, end+5, box.bottom-5), layer="under")
        offset = 4 if any(item.bar.planned for item in placed) else 0
        longest = max(placed, key=lambda item: item.bar.end-item.bar.start, default=None) if total else None
        for item in placed:
            cy = box.center[1] + (item.track - (tracks-1)/2) * step + offset
            plot, mask = _gantt_bar(canvas, item, cy, time_x, total=total, longest=item is longest)
            boxes[item.bar.data["id"]] = plot
            if mask:
                masks.append(mask)
    if timeline.today is not None:
        value = _local(data, "Today", "오늘")
        x = min(right - 27, max(time_start + 27, time_x(timeline.today)))
        right_anchor = min(right - 8, x + canvas.pill_width(value, SMALL_PILL_SIZE)/2)
        canvas.pill(right_anchor, top+14, value, "info", anchor="end", size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT)
    if links:
        plot = Rect(time_start + 1, top + head_height, right, bottom)
        obstacles = masks + [b for b in canvas.text_bounds if plot.touches(b)
                             and not any(box.contains(b) for box in (*boxes.values(), *masks))]
        # The comparison strip is additional painted geometry beside the actual task.
        obstacles.extend(Rect(time_x(item.bar.planned[0]), box.top-9, time_x(item.bar.planned[1]), box.top-4)
                         for _, _, placed, _, _ in layout for item in placed if item.bar.planned
                         for box in (boxes[item.bar.data["id"]],))
        routed = _route(links, boxes, plot, obstacles, theme)
        for i, link in enumerate(links):
            canvas.wire("gantt-{}".format(i), routed[link["id"]].points, _wire_kind(link))
    canvas.footer(bottom + 29, legend)
    return canvas


def _route(links, boxes, bounds, obstacles, theme, ports=None, *,
           overrides=None, tracks_x=(), tracks_y=(), panels=(), card_clearance=0,
           names=None, budget=None, short_second=False, reuse_attempts=False, labels=None):
    def port(link, end):
        reference = link[end]
        side = link.get(end+"_side")
        if ports and reference in ports:
            fixed = ports[reference]
            return replace(fixed, sides=(side,)) if side else fixed
        if overrides and (link["id"], end) in overrides:
            return overrides[link["id"], end]
        return Port(reference, (side,) if side else SIDES)

    labels = labels or {}
    safe_links = [Link(link["id"], port(link, "from"), port(link, "to"),
                       label=labels.get(link["id"]), tie=link_tie(link)) for link in links]
    return route(boxes, safe_links, bounds=bounds, obstacles=obstacles, tracks_x=tracks_x,
                 tracks_y=tracks_y, radius=theme["wire_radius"], head=theme["arrow_length"],
                 port=theme["port_radius"], panels=panels, panel_clearance=17, card_clearance=card_clearance,
                 names=names, budget=budget, short_second=short_second, reuse_attempts=reuse_attempts)


def gantt(data, findings, theme, font):
    _gantt_schema(data, findings)
    if spec.failed(findings):
        return None
    check_items = data.get("columns", {}).get("checks", ())
    checks = _index(check_items, findings, "columns.checks")
    _index(data["rows"], findings, "rows")
    for i, row in enumerate(data["rows"]):
        ids = row.get("checks", ())
        spec.unique(ids, findings, "rows[{}].checks".format(i))
        if any(value not in checks for value in ids):
            spec.error(findings, "T2", "rows[{}].checks".format(i), "check column ID does not exist")
    all_bars = [bar for _, bars in _gantt_bar_groups(data) for bar in bars]
    index = _index(all_bars, findings, "bars")
    links = data.get("links", ())
    _index(links, findings, "links")
    for field in ("from", "to"):
        _references(links, index, field, findings, "links")
    spec.check_key_budget(all_bars + list(links), findings, "bars and links")
    _key_path(all_bars, links, findings, "bars and links")
    parsed = _gantt_times(data, findings)
    if spec.failed(findings):
        return None
    timeline, positions = parsed
    return _gantt_paint(data, theme, font, timeline, positions, links)


FORMS = {"gantt": gantt}


def _words(value):
    return value.split() if value else []


def _wrap(value, limit, size, weight, where, maximum=4):
    lines = wrap(value, size, limit, weight) if value else []
    for line in lines:
        if text_width(line, size, weight) > limit+.01:
            raise spec.WidthError("{} needs a shorter word to fit its {:.0f} px column".format(where, limit))
    if len(lines) > maximum:
        raise spec.WidthError("{} needs {} lines; a cell fits {}".format(where, len(lines), maximum))
    return lines


def _word_width(value, size, weight=400):
    return max((_text_width(word, size, weight) for word in _words(value)), default=0)


def _paint_lines(canvas, x, first_y, lines, *, step=18, **text_options):
    for i, line in enumerate(lines):
        canvas.text(x, first_y + step*i, line, **text_options)


TASK_FIELDS = {**ID_LABEL, "role": ROLE, "size": spec.string, "status": spec.string}
WBS_INSET = 14
WBS_GROUP_GAP = 14
WBS_FOOTER = 57
WBS_DETAIL_LEADING = 20
WBS_ROW_PAD = 9
WBS_DETAIL_GAP = 4
WBS_BAR_HEIGHT = 5


def _wbs_schema(data, findings):
    spec.form_fields(data, findings, {"groups": spec.OBJECTS}, {"external_tasks": spec.array(spec.identifier)})
    if spec.failed(findings):
        return
    for i, group in enumerate(data["groups"]):
        where = "groups[{}]".format(i)
        spec.record(group, where, findings, {**ID_LABEL, "tasks": spec.OBJECTS},
                    {"sub": spec.string, "icon": ICON, "tone": TONE})
        if spec.OBJECTS(group.get("tasks")):
            for j, task in enumerate(group["tasks"]):
                spec.record(task, "{}.tasks[{}]".format(where, j), findings, TASK_FIELDS, {
                    "depends": spec.array(spec.identifier), "done": spec.boolean,
                    "tone": spec.choice("off", "ok", "warn", "bad", "info"),
                })


def _wbs_dependencies(groups, external, findings):
    _index(groups, findings, "groups")
    tasks = [task for group in groups for task in group["tasks"]]
    index = _index(tasks, findings, "tasks")
    spec.unique(external, findings, "external_tasks")
    outside = set(external)
    if outside.intersection(index):
        spec.error(findings, "T3", "external_tasks", "external predecessors must be outside the displayed groups")
    waiting = {}
    followers = defaultdict(list)
    for i, group in enumerate(groups):
        for j, task in enumerate(group["tasks"]):
            where = "groups[{}].tasks[{}].depends".format(i, j)
            dependencies = task.get("depends", ())
            spec.unique(dependencies, findings, where)
            for dependency in dependencies:
                if dependency not in index and dependency not in outside:
                    spec.error(findings, "T2", where, "predecessor ID does not exist")
                if dependency in index:
                    followers[dependency].append(task["id"])
            waiting[task["id"]] = sum(dependency in index for dependency in dependencies)
    if spec.failed(findings):
        return
    ready = [key for key, degree in waiting.items() if not degree]
    for task in ready:
        for follower in followers[task]:
            waiting[follower] -= 1
            if waiting[follower] == 0:
                ready.append(follower)
    if len(ready) != len(index):
        spec.error(findings, "T3", "tasks", "predecessors contain a cycle; remove the circular dependency")


def _completed(task):
    status = task["status"].casefold()
    return task.get("done", status in ("done", "완료") or status.startswith(("done (", "완료 (")))


@dataclass(frozen=True)
class WbsTask:
    task: dict
    where: str
    label: list
    status: list
    header_height: float
    details: list
    height: float


@dataclass(frozen=True)
class WbsGroup:
    group: dict
    where: str
    label: list
    sub: list
    done: int
    total: int
    bar_top: float
    tasks: list

    @property
    def fixed_height(self):
        return self.bar_top+WBS_BAR_HEIGHT+WBS_INSET-WBS_ROW_PAD

    @property
    def height(self):
        return self.fixed_height+sum(task.height for task in self.tasks)


def _wbs_task(data, theme, task, width, where):
    size, detail, chip = (theme[key] for key in ("name_size", "detail_size", "chip_size"))
    pad, gap = 8, 10
    name_min = min(_word_width(task["label"], size, 600), width*.55)
    status_min = min(_word_width(task["status"], chip, 500)+2*pad, width*.48)
    status_room = min(width-name_min-gap, max(status_min, width*.36))
    status = fit_lines(task["status"], chip, status_room-2*pad, 500, where=where+".status", split_words=True)
    status_width = max(pill_width(theme, line, chip, pad=pad, reserve=True) for line in status)
    label = fit_lines(task["label"], size, width-status_width-gap, 600, where=where+".label", split_words=True)
    header_half = max(10, size*.55)
    header_height = header_half+max(size*.55+(len(label)-1)*19, 10+(len(status)-1)*(chip+4))

    en, ko, role_fill = ROLES[task["role"]]
    role = _local(data, en, ko)
    size_label = _local(data, "Size ", "크기 ")+task["size"]
    predecessors = ", ".join(task.get("depends", ())) or "–"
    after = _local(data, "After ", "선행 작업 ")+predecessors
    details = []
    x, row = 0, 0

    def append(value, size, weight, tone, field):
        nonlocal x, row
        need = (pill_width(theme, value, size, weight, pad, reserve=True) if tone
                else text_width(value, size, weight))
        if x and x+need > width:
            x, row = 0, row+1
        details.append((x, row, value, size, weight, tone, where+field))
        x += need+gap

    for line in fit_lines(task["id"], detail, width, 600, where=where+".id"):
        append(line, detail, 600, None, ".id")
    append(role, chip, 600, role_fill, ".role")
    for line in fit_lines(size_label, detail, width, where=where+".size"):
        append(line, detail, 400, None, ".size")
    if x+text_width(after, detail) > width:
        x, row = 0, row+1
    for line in fit_lines(after, detail, width, where=where+".depends", maximum=12):
        append(line, detail, 400, None, ".depends")
    last_row = max(entry[1] for entry in details)
    last_half = max(9.5 if tone else size*.55 for _, row, _, size, _, tone, _ in details if row == last_row)
    return WbsTask(task, where, label, status, header_height, details,
                   2*WBS_ROW_PAD+header_height+WBS_DETAIL_GAP+9.5+last_row*WBS_DETAIL_LEADING+last_half)


def _wbs_heading(group, theme, width, where, done, total, suffix=""):
    progress = "{}/{}".format(done, total)
    inset = theme["badge_size"]+10 if group.get("icon") else 0
    count = pill_width(theme, progress, theme["detail_size"], 600, reserve=True)
    label = fit_lines(group["label"]+suffix, 16, width-inset-count-10, 600,
                      where=where+".label", maximum=5 if suffix else 4)
    sub = fit_lines(group.get("sub", ""), theme["detail_size"], width-inset, where=where+".sub", maximum=4)
    bar_top = max(51, 32+len(label)*20+len(sub)*17)
    return label, sub, bar_top


def _wbs_group(data, theme, group, index, width):
    where = "groups[{}]".format(index)
    tasks = [_wbs_task(data, theme, task, width, "{}.tasks[{}]".format(where, i))
             for i, task in enumerate(group["tasks"])]
    done, total = sum(_completed(entry.task) for entry in tasks), len(tasks)
    label, sub, bar_top = _wbs_heading(group, theme, width, where, done, total)
    return WbsGroup(group, where, label, sub, done, total, bar_top, tasks)


def _wbs_flow(heights, columns, gap):
    bins = [[] for _ in range(columns)]
    totals = [0] * columns
    for i, height in enumerate(heights):
        col = min(range(columns), key=lambda col: (totals[col], col))
        bins[col].append(i)
        totals[col] += height+gap
    return bins, [total-gap for total in totals]


def _wbs_panel(canvas, layout, box):
    theme = canvas.theme
    group = layout.group
    left, right = box.left+WBS_INSET, box.right-WBS_INSET
    canvas.card(box, id="wbs-"+group["id"])
    x = left
    if group.get("icon"):
        canvas.badge(group["icon"], x, box.top+11, group.get("tone", "gray"))
        x += theme["badge_size"]+10
    done, count = layout.done, layout.total
    canvas.pill(right, box.top+27, "{}/{}".format(done, count), "ok" if done == count else "info",
                size=theme["detail_size"], weight=600, anchor="end")
    _paint_lines(canvas, x, box.top+27, layout.label, step=20, size=16,
                 weight=600, where=layout.where+".label")
    _paint_lines(canvas, x, box.top+27+len(layout.label)*20, layout.sub, step=17,
                 size=theme["detail_size"], fill=theme["sub"], where=layout.where+".sub")
    bar = box.top+layout.bar_top
    canvas.rect(Rect(left, bar, right, bar+WBS_BAR_HEIGHT), theme["hairline"], radius=2.5)
    if done:
        canvas.rect(Rect(left, bar, left+(right-left)*done/count, bar+WBS_BAR_HEIGHT), theme["total"][0], radius=2.5)
    y = bar+WBS_BAR_HEIGHT
    chip = theme["chip_size"]
    extra = box.height-layout.height
    separators = len(layout.tasks)-1
    half_gap = extra/(2*max(1, separators))
    for i, layout_task in enumerate(layout.tasks):
        task, where = layout_task.task, layout_task.where
        if i:
            canvas.hairline(left, y, right)
        canvas.add("<g"+_attrs(data_wbs_task=task["id"])+">")
        above = half_gap if i or not separators else 0
        below = half_gap if i < separators or not separators else 0
        start = y+WBS_ROW_PAD+above
        name_y = start+max(10, theme["name_size"]*.55)
        _paint_lines(canvas, left, name_y, layout_task.label, step=19, size=theme["name_size"],
                     weight=600, where=where+".label")
        tone = task.get("tone", "ok" if _completed(task) else
                        "warn" if task["status"].casefold() in ("in progress", "진행 중") else "off")
        canvas.pill(right, name_y+(len(layout_task.status)-1)*(chip+4)/2, layout_task.status, tone,
                    size=chip, height=20, anchor="end", where=where+".status")
        top = start+layout_task.header_height+WBS_DETAIL_GAP+9.5
        for offset, row, value, size, weight, tone, field in layout_task.details:
            cy = top+row*WBS_DETAIL_LEADING
            if tone:
                canvas.pill(left+offset, cy, value, tone, size=size, height=19, weight=weight, where=field)
            else:
                canvas.text(left+offset, cy, value, size=size, weight=weight, fill=theme["sub"], where=field)
        canvas.add("</g>")
        y += layout_task.height+above+below


def _wbs_page_room(theme):
    slide = theme["name"] == "stage"
    footer = (16+math.ceil(footer_bottom(theme)) if slide else
              max(WBS_FOOTER, 18+math.ceil(footer_bottom(theme))))
    return page_height(theme)-theme["content_top"]-footer


def _wbs_pages(data, groups, theme, panel_width):
    """Fill columns in reading order, continuing tall groups where space remains."""
    room = _wbs_page_room(theme)
    suffix = _local(data, " (continued)", " (계속)")
    pages = []
    columns, current_width, used = [[]], panel_width, 0

    def next_column(width):
        nonlocal columns, current_width, used
        if width == current_width == panel_width and len(columns) == 1 and columns[0]:
            columns.append([])
        else:
            if columns[0]:
                pages.append((columns, current_width))
            columns, current_width = [[]], width
        used = 0

    for group, width in groups:
        if width != current_width:
            next_column(width)
        if group.height <= room+.01 and used and used+WBS_GROUP_GAP+group.height > room+.01:
            next_column(width)
        pending, section = 0, group
        while pending < len(group.tasks):
            first = group.tasks[pending]
            if section.fixed_height+first.height > room+.01:
                raise spec.LayoutError(first.where+" is too tall for a slide; shorten its label, status or predecessors")
            gap = WBS_GROUP_GAP if used else 0
            height = section.fixed_height
            end = pending
            while end < len(group.tasks) and used+gap+height+group.tasks[end].height <= room+.01:
                height += group.tasks[end].height
                end += 1
            if end == pending:
                next_column(width)
                continue
            columns[-1].append(replace(section, tasks=group.tasks[pending:end]))
            used += gap+height
            pending = end
            if pending < len(group.tasks):
                next_column(width)
                if section is group:
                    label, sub, bar = _wbs_heading(group.group, theme, width-2*WBS_INSET, group.where,
                                                   group.done, group.total, suffix)
                    section = replace(group, label=label, sub=sub, bar_top=bar)
    pages.append((columns, current_width))
    return pages


def _wbs_paint(data, theme, font, columns, width, panel_width):
    side, top, gap = theme["margin"], theme["content_top"], WBS_GROUP_GAP
    totals = [sum(group.height for group in column)+gap*(len(column)-1) for column in columns]
    tallest = max(totals)
    bottom = top+tallest
    paged = bool(theme["page"])
    slide = theme["name"] == "stage" and paged
    canvas = _canvas(data, theme, width, page_height(theme) if slide else bottom+WBS_FOOTER, font)
    for col, column in enumerate(columns):
        y = top
        x = (width-panel_width)/2 if len(columns) == 1 else side+col*(panel_width+gap)
        for i, group in enumerate(column):
            extra = tallest-totals[col] if i == len(column)-1 and not paged else 0
            box = Rect(x, y, x+panel_width, y+group.height+extra)
            _wbs_panel(canvas, group, box)
            y = box.bottom+gap
    canvas.footer(bottom+(16 if slide else 18))
    return canvas


def wbs(data, findings, theme, font, *, pages=False):
    _wbs_schema(data, findings)
    if spec.failed(findings):
        return None
    _wbs_dependencies(data["groups"], data.get("external_tasks", ()), findings)
    if spec.failed(findings):
        return None

    def build(width, t):
        full_width = panel_width = width-2*t["margin"]
        if pages or len(data["groups"]) > 1:
            panel_width = (panel_width-WBS_GROUP_GAP)/2
        slide = pages and t["name"] == "stage"
        budget = readable_header(data, t, width, "88 / 88" if pages else "")
        room = _wbs_page_room(budget) if pages else math.inf
        groups = []
        for i, group in enumerate(data["groups"]):
            narrow = _wbs_group(data, t, group, i, panel_width-2*WBS_INSET)
            if slide and any(task.details[-1][1] for task in narrow.tasks):
                wide = _wbs_group(data, t, group, i, full_width-2*WBS_INSET)
                if wide.height <= room+.01:
                    groups.append((wide, full_width))
                    continue
            groups.append((narrow, panel_width))
        if not pages:
            layouts = [group for group, _ in groups]
            bins, _ = _wbs_flow([group.height for group in layouts], min(2, len(layouts)), WBS_GROUP_GAP)
            columns = [[layouts[i] for i in col] for col in bins]
            return _wbs_paint(data, budget, font, columns, width, panel_width)
        series = _wbs_pages(data, groups, budget, panel_width)
        canvases = []
        for i, (page, page_width) in enumerate(series, 1):
            page_theme = readable_header(data, t, width, "{} / {}".format(i, len(series)))
            canvas = _wbs_paint(data, page_theme, font, page, width, page_width)
            canvases.append(canvas)
        return canvases

    return fit_plan(build, theme, name_size=14.5, pages=pages)


EMOTION_STEP = 21
EMOTION_CENTER = 80
EMOTION_TEXT = 140
JOURNEY_KINDS = {
    "action": "info", "touchpoint": "off", "thought": "off",
    "pain": "bad", "opportunity": "ok", "text": "off",
}
JOURNEY_ICONS = {"action": "check", "touchpoint": "window", "thought": "comment",
                 "pain": "alert", "opportunity": "idea", "text": "list"}
CELL_ICONS = {kind: JOURNEY_ICONS[kind] for kind in ("touchpoint", "pain", "opportunity")}
TOOL_INSET = 8
TOOL_ICON = 14
TOOL_LABEL_X = TOOL_INSET+TOOL_ICON+5
TOOL_PADDING = TOOL_LABEL_X+TOOL_INSET


@dataclass(frozen=True)
class JourneyCell:
    label: tuple
    detail: tuple
    icon: Optional[str]
    chips: Optional[BlockLayout]
    height: float


def _journey_chips(cell):
    return [{"type": "chips", "items": cell["chips"]}] if cell.get("chips") else []


def _journey_schema(data, findings):
    spec.form_fields(data, findings, {"stages": spec.OBJECTS, "rows": spec.OBJECTS},
                     {"emotions": spec.OBJECTS})
    if spec.failed(findings):
        return
    for i, stage in enumerate(data["stages"]):
        spec.record(stage, "stages[{}]".format(i), findings, ID_LABEL,
                    {"sub": spec.string, "icon": ICON, "tone": TONE})
    for i, row in enumerate(data["rows"]):
        where = "rows[{}]".format(i)
        spec.record(row, where, findings, {**ID_LABEL, "cells": spec.array(OBJECT)}, {
            "kind": spec.choice(*JOURNEY_KINDS), "icon": ICON, "tone": TONE,
        })
        if isinstance(row.get("cells"), list):
            for j, cell in enumerate(row["cells"]):
                pos = "{}.cells[{}]".format(where, j)
                spec.record(cell, pos, findings, {"stage": spec.identifier, "label": spec.string},
                            {"sub": spec.string, "icon": ICON, "chips": spec.OBJECTS})
                if not OBJECT(cell):
                    continue
                if spec.OBJECTS(cell.get("chips")):
                    validate_blocks(_journey_chips(cell), findings, pos)
    for i, point in enumerate(data.get("emotions", ())):
        spec.record(point, "emotions[{}]".format(i), findings, {
            "stage": spec.identifier,
            "value": spec.rule("a whole number from -2 to 2", lambda v: type(v) is int and -2 <= v <= 2),
        }, {"evidence": spec.string, "label": spec.string})


EMOTION_POINT = .38
EMOTION_NAME_INSET = 16
EMOTION_NAME_CLEARANCE = 11  # At least 8 px from the backing to the riser.
JOURNEY_STAGE_MIN = 130


def _journey_layout(data, theme):
    stages, rows = data["stages"], data["rows"]
    size, body = theme["detail_size"], theme["body_size"]
    head = max(148, 28+text_width(_local(data, "Journey stage", "여정 단계"), theme["name_size"], 600),
               *(57 + text_width(row["label"], theme["name_size"], 600) for row in rows))
    cells = defaultdict(list)
    for i, row in enumerate(rows):
        for cell in row["cells"]:
            cells[cell["stage"]].append((cell, row.get("kind", "text"), "rows[{}].cells".format(i)))
    emotions = {point["stage"]: point for point in data.get("emotions", ())}
    minimums = []
    for number, stage in enumerate(stages, 1):
        stage_id = stage["id"]
        inset = number_width(number)+NUMBER_GAP+(24 if stage.get("icon") else 0)
        words = inset + max(_word_width(stage.get("sub"), size),
                            _word_width(stage["label"], theme["name_size"], 600))
        for cell, kind, where in cells[stage_id]:
            tool = kind == "touchpoint"
            shift = TOOL_PADDING if tool else 24 if cell.get("icon") or kind in CELL_ICONS else 0
            label_width = _word_width(cell["label"], size if tool else body, 600 if tool else 500)
            blocks = _journey_chips(cell)
            chips = measure_blocks(blocks, theme, where=where).min_width if blocks else 0
            words = max(words, label_width+shift, _word_width(cell.get("sub"), size)+shift, chips)
        point = emotions.get(stage_id, {})
        words = max(words, _word_width(point.get("evidence"), size))
        slot = max(JOURNEY_STAGE_MIN, words+28)
        if "label" in point:
            needed = _word_width(point["label"], size, 500)+EMOTION_NAME_INSET+EMOTION_NAME_CLEARANCE
            slot = max(slot, needed/(1-EMOTION_POINT))
            if number < len(stages) and stages[number]["id"] in emotions:
                slot = max(slot, (2*needed-EMOTION_POINT*JOURNEY_STAGE_MIN)/(1-EMOTION_POINT))
        slot = math.ceil(slot)
        minimums.append(slot)
    width = max(1200, _width(data, theme, head + sum(minimums), (),
                             "rows[].label, rows[].cells[].label, stages[].label or emotions[].label",
                             widths=(*WIDTHS, 1920, 2240, 2880)))
    extra = (width-2*theme["margin"]-head-sum(minimums))/len(stages)
    widths = [needed+extra for needed in minimums]
    edges = [theme["margin"]+head+v for v in _columns(widths)]
    sections, heading_lines, emotion_lines = [], [], []
    for i, (stage, slot) in enumerate(zip(stages, widths)):
        where = "stages[{}]".format(i)
        inset = number_width(i+1)+NUMBER_GAP+(24 if stage.get("icon") else 0)
        heading_lines.append((
            _wrap(stage["label"], slot-28-inset, theme["name_size"], 600, where+".label"),
            _wrap(stage.get("sub"), slot-28-inset, size, 400, where+".sub"),
        ))
        point = emotions.get(stage["id"], {})
        to_right = (1-EMOTION_POINT)*slot
        if i+1 < len(stages) and stages[i+1]["id"] in emotions:
            to_right = min(to_right, (to_right+EMOTION_POINT*widths[i+1])/2)
        emotion_lines.append((
            _wrap(point.get("label"), to_right-EMOTION_NAME_INSET-EMOTION_NAME_CLEARANCE,
                  size, 500, "emotions.label", maximum=2),
            _wrap(point.get("evidence"), slot-26, size, 400, "emotions.evidence"),
        ))
    for i, row in enumerate(rows):
        row_cells = {cell["stage"]: cell for cell in row["cells"]}
        section = []
        for j, (stage, slot) in enumerate(zip(stages, widths)):
            cell = row_cells.get(stage["id"], {})
            where = "rows[{}].cells for stage {}".format(i, j+1)
            kind = row.get("kind", "text")
            tool = kind == "touchpoint"
            icon = cell.get("icon") or (CELL_ICONS.get(kind) if cell else None)
            shift = TOOL_PADDING if tool else 24 if icon else 0
            label = _wrap(cell.get("label"), slot-28-shift, size if tool else body,
                          600 if tool else 500, where+".label")
            detail = _wrap(cell.get("sub"), slot-28-shift, size, 400, where+".sub")
            blocks = _journey_chips(cell)
            chips = measure_blocks(blocks, theme, slot-28, where=where) if blocks else None
            height = (23 if tool and label else 17) + 17*max(0, len(label)-1) + 17*len(detail)
            if chips:
                height += 6+chips.height
            section.append(JourneyCell(label, detail, icon, chips, height))
        sections.append(section)
    return width, edges, sections, heading_lines, emotions, emotion_lines


def _journey_head(canvas, data, edges, lines, top, height):
    theme = canvas.theme
    left, right = theme["margin"], edges[-1]
    stage = theme["name"] == "stage"
    canvas.rect(Rect(left, top, right, top+height), theme["strip"], radius=theme["panel_radius"], layer="panels")
    fill = theme["on_background"] if stage else theme["ink"]
    canvas.text(left+14, top+height/2, _local(data, "Journey stage", "여정 단계"),
                size=theme["name_size"], weight=600, fill=fill)
    for i, (item, (name, sub)) in enumerate(zip(data["stages"], lines)):
        x = edges[i]+14
        y = top+height/2-8.5*(len(name)+len(sub)-1)
        x += canvas.number(x, y-number_width(i+1)/2, i+1)+NUMBER_GAP
        if item.get("icon"):
            stroke = theme["tone"][item.get("tone", "gray")][1] if not stage else theme["on_background"]
            canvas.icon(item["icon"], x, y-8.5, 17, stroke=stroke)
            x += 24
        _paint_lines(canvas, x, y, name, step=17, size=theme["name_size"], weight=600, fill=fill)
        _paint_lines(canvas, x, y+17*len(name), sub, step=17, size=theme["detail_size"],
                     fill=theme["source"] if stage else theme["sub"])


def _journey_emotions(canvas, data, edges, chart, emotions, words):
    theme = canvas.theme
    canvas.rect(chart, theme["card"], radius=theme["card_radius"], layer="panels")
    label = _local(data, "Emotion", "감정")
    canvas.text(chart.left+14, chart.top+25, label, size=theme["name_size"], weight=600)
    if any(not point.get("evidence") for point in emotions.values()):
        canvas.pill(chart.left+14, chart.top+51, _local(data, "Example", "예시"), "warn")
    center = chart.top+EMOTION_CENTER
    axis_labels = _local(data, ("Good", "Neutral", "Poor"), ("좋음", "보통", "나쁨"))
    for label, step in zip(axis_labels, (2, 0, -2)):
        canvas.text(edges[0]-12, center-step*EMOTION_STEP, label, size=theme["source_size"],
                    fill=theme["sub"], anchor="end")
    for step in (-2, -1, 0, 1, 2):
        y = center - step*EMOTION_STEP
        _line(canvas, (edges[0]+5, y), (edges[-1]-12, y), theme["hairline"],
              dash=theme["lane_dash"] if step == 0 else None, opacity=".54")
    previous = None
    strong = theme["total"][0]
    for i, stage in enumerate(data["stages"]):
        point = emotions.get(stage["id"])
        if not point:
            previous = None
            continue
        x = edges[i]+(edges[i+1]-edges[i])*EMOTION_POINT
        y = center - point["value"]*EMOTION_STEP
        if previous:
            px, py, confirmed = previous
            mid = (px+x)/2
            canvas.wire("emotion-{}".format(i), ((px, py), (mid, py), (mid, y), (x, y)), "read",
                        start=False, arrow=False, dash="" if confirmed and point.get("evidence") else theme["lane_dash"])
        tone = "ok" if point["value"] > 0 else "bad" if point["value"] < 0 else "off"
        icon = "smile" if point["value"] > 0 else "frown" if point["value"] < 0 else "meh"
        fill, ink, _ = theme["pill"][tone]
        canvas.add("<circle" + _attrs(cx=_n(x), cy=_n(y), r=4.3, fill=strong,
                                      stroke=theme["white"], stroke_width=1.3, data_diagram_decoration="true") + "/>", "labels")
        canvas.rect(Rect(x-10, y-27, x+10, y-7), fill, radius=6, layer="labels")
        canvas.icon(icon, x-8, y-25, 16, stroke=ink, layer="labels")
        names, evidence = words[i]
        if names:
            name_x = x+EMOTION_NAME_INSET
            name_y = y-18-7*(len(names)-1)
            width = max(text_width(text, theme["detail_size"], 500) for text in names)
            canvas.rect(Rect(name_x-3, name_y-7, name_x+width+3, name_y+7+14*(len(names)-1)),
                        theme["card"], radius=3, layer="labels")
            _paint_lines(canvas, name_x, name_y, names, step=14, size=theme["detail_size"],
                         weight=500, fill=theme["sub"], layer="labels")
        _paint_lines(canvas, (edges[i]+edges[i+1])/2, chart.top+EMOTION_TEXT, evidence, step=16, size=theme["detail_size"],
                     fill=theme["sub"], anchor="middle")
        previous = x, y, bool(point.get("evidence"))


def _draw_journey_cell(canvas, cell, row_kind, x, cy):
    theme = canvas.theme
    if not cell.label:
        canvas.text(x, cy, "–", size=theme["detail_size"], fill=theme["sub"])
        return
    y = cy-cell.height/2
    left = x
    if row_kind == "touchpoint":
        height = 23+17*(len(cell.label)-1)
        width = max(text_advance(line, theme["detail_size"], 600) for line in cell.label)+TOOL_PADDING
        fill, ink, stroke = theme["pill"]["info"]
        canvas.rect(Rect(x, y, x+width, y+height), fill, stroke, radius=7)
        canvas.icon(cell.icon, x+TOOL_INSET, y+(height-TOOL_ICON)/2, TOOL_ICON, stroke=ink)
        _paint_lines(canvas, x+TOOL_LABEL_X, y+11.5, cell.label, step=17, size=theme["detail_size"], weight=600, fill=ink)
        y += height
    else:
        if cell.icon:
            tone = "warn" if row_kind == "opportunity" else JOURNEY_KINDS[row_kind]
            canvas.icon(cell.icon, x, y+1, 16, stroke=theme["pill"][tone][1])
            left += 24
        _paint_lines(canvas, left, y+8.5, cell.label, step=17, weight=500)
        y += 17*len(cell.label)
    _paint_lines(canvas, left, y+8.5, cell.detail, step=17, size=theme["detail_size"], fill=theme["sub"])
    if cell.chips:
        top = y+17*len(cell.detail)+6
        draw_blocks(canvas, Rect(x, top, x+cell.chips.width, top+cell.chips.height), cell.chips)


def _journey_paint(data, theme, font):
    # The plot stays on a light card in stage mode as well.
    if theme["name"] == "stage":
        _, weight, dash = theme["wire"]["read"]
        theme = dict(theme, wire=dict(theme["wire"], read=(theme["total"][0], weight, dash)))
    width, edges, sections, header, emotions, words = _journey_layout(data, theme)
    gap = max(5, theme["row_gap_small"])
    top = theme["content_top"]
    head_height = max(42, max(40+17*(len(a)+len(b)-1) for a, b in header))
    chart_height = EMOTION_TEXT+16*max((len(evidence) for _, evidence in words), default=0) if emotions else 0
    heights = [max(51, 16+max(cell.height for cell in section)) for section in sections]
    y = top + head_height + gap
    bottom = y + sum(heights) + gap*(len(heights)-1) + (chart_height+gap if emotions else 0)
    canvas = _canvas(data, theme, width, bottom+theme["footer_space"], font)
    _journey_head(canvas, data, edges, header, top, head_height)
    left, right = theme["margin"], width-theme["margin"]
    if emotions:
        _journey_emotions(canvas, data, edges, Rect(left, y, right, y+chart_height), emotions, words)
        y += chart_height+gap
    for row, section, height in zip(data["rows"], sections, heights):
        box = Rect(left, y, right, y+height)
        canvas.rect(box, theme["card"], radius=theme["card_radius"], layer="panels")
        kind = row.get("kind", "text")
        tone = JOURNEY_KINDS[kind]
        fill, ink, _ = theme["pill"][tone]
        left_box = Rect(left+6, y+5, edges[0]-5, y+height-5)
        canvas.rect(left_box, fill, radius=6)
        x, cy = left+14, box.center[1]
        canvas.icon(row.get("icon", JOURNEY_ICONS[kind]), x+2, cy-9, 18, stroke=ink)
        canvas.text(x+30, cy, row["label"], size=theme["name_size"], weight=600, fill=ink)
        for i, cell in enumerate(section):
            _line(canvas, (edges[i], y+6), (edges[i], y+height-6), theme["hairline"])
            _draw_journey_cell(canvas, cell, kind, edges[i]+14, cy)
        y += height+gap
    canvas.footer(bottom+29)
    return canvas


def journey(data, findings, theme, font):
    _journey_schema(data, findings)
    if spec.failed(findings):
        return None
    stages = _index(data["stages"], findings, "stages")
    _index(data["rows"], findings, "rows")
    for i, row in enumerate(data["rows"]):
        cells = row["cells"]
        where = "rows[{}].cells".format(i)
        spec.unique([cell["stage"] for cell in cells], findings, where)
        _references(cells, stages, "stage", findings, where)
    emotions = data.get("emotions", ())
    spec.unique([point["stage"] for point in emotions], findings, "emotions")
    _references(emotions, stages, "stage", findings, "emotions")
    if spec.failed(findings):
        return None
    return _journey_paint(data, theme, font)


@spec.accepts("a step ID or step.row")
def _port_reference(value):
    return isinstance(value, str) and len(value.split(".")) <= 2 and all(spec.identifier(s) for s in value.split("."))


def _swim_schema(data, findings):
    from .blocks import validate_card

    spec.form_fields(data, findings, {"lanes": spec.OBJECTS, "stages": spec.OBJECTS, "steps": spec.OBJECTS},
                     {"links": spec.array(OBJECT)}, legend_kinds=tuple(LINE_LABELS))
    if spec.failed(findings):
        return
    for i, item in enumerate(data["lanes"]):
        spec.record(item, "lanes[{}]".format(i), findings, {**ID_LABEL, "role": ROLE}, IDENTITY)
    for i, item in enumerate(data["stages"]):
        spec.record(item, "stages[{}]".format(i), findings, ID_LABEL, {"sub": spec.string})
    for i, item in enumerate(data["steps"]):
        validate_card(item, findings, "steps[{}]".format(i),
                      required={"lane": spec.identifier, "stage": spec.identifier},
                      optional={"col": spec.integer, "path": spec.choice("key"), "accent": spec.boolean})
    for i, link in enumerate(data.get("links", ())):
        where = "links[{}]".format(i)
        spec.record(link, where, findings, {"id": spec.identifier, "from": _port_reference, "to": _port_reference},
                    {**WIRE, **HIGHLIGHT, "label": spec.string,
                     "from_side": spec.choice(*SIDES), "to_side": spec.choice(*SIDES)})
        for end in ("from", "to"):
            side = end+"_side"
            if _port_reference(link.get(end)) and "." in link[end] and link.get(side) in ("top", "bottom"):
                spec.error(findings, "T1", where+"."+side, "a named row port uses left or right")


def _swim_slots(steps, findings):
    slots = {}
    occupied = defaultdict(set)
    for item in steps.values():
        if "col" in item:
            part = item["lane"], item["stage"]
            if item["col"] in occupied[part]:
                spec.error(findings, "T3", "steps", "two steps occupy the same lane, stage and col")
            occupied[part].add(item["col"])
            slots[item["id"]] = item["stage"], item["col"]
    for item in steps.values():
        if item["id"] not in slots:
            part = item["lane"], item["stage"]
            col = next(i for i in range(len(occupied[part])+1) if i not in occupied[part])
            slots[item["id"]] = item["stage"], col
            occupied[part].add(col)
    return slots


def _swim_flow_slots(steps, links, *, lanes=None):
    """Try advancing a phase's unpinned cards in handoff order."""
    next_steps = defaultdict(set)
    incoming = defaultdict(set)
    reserved = defaultdict(set)
    for link in links:
        start, end = (link[key].partition(".")[0] for key in ("from", "to"))
        if start != end and link.get("kind") != "back" and steps[start]["stage"] == steps[end]["stage"]:
            incoming[end].add(start)
            next_steps[start].add(end)
    slots = {}
    for id, step in steps.items():
        if "col" in step:
            slots[id] = step["stage"], step["col"]
            reserved[step["stage"]].add(step["col"])

    remaining = dict(steps)
    cursors = defaultdict(int)
    occupied = defaultdict(set)
    channels = defaultdict(set)
    while remaining:
        # Keep input order among independent steps and break cycles in that order.
        id = next((id for id in remaining if not incoming[id]), next(iter(remaining)))
        step = remaining.pop(id)
        stage = step["stage"]
        if id in slots:
            col = slots[id][1]
        else:
            col = cursors[stage]
            if lanes is None:
                while col in reserved[stage]:
                    col += 1
            else:
                row = lanes[step["lane"]]
                peers = [lanes[steps[peer]["lane"]] for peer in occupied[stage, col]
                         if id in next_steps[peer]]
                crossed = {r for peer in peers for r in range(min(peer, row)+1, max(peer, row))}
                used = {lanes[steps[peer]["lane"]] for peer in occupied[stage, col]}
                if row in used or row in channels[stage, col] or crossed & used:
                    col += 1
                    crossed.clear()
                while col in reserved[stage]:
                    col += 1
                    crossed.clear()
                occupied[stage, col].add(id)
                channels[stage, col].update(crossed)
            slots[id] = stage, col
        advance = col + (lanes is None or "col" in step)
        cursors[stage] = max(cursors[stage], advance)
        for successor in next_steps[id]:
            incoming[successor].discard(id)
    return slots


def _swim_cards(data, theme):
    from .blocks import measure_card

    specs, minimums = {}, {}
    for i, task in enumerate(data["steps"]):
        item = dict(task, key=task.get("accent", task.get("key", False)), number=i+1)
        where = "steps[{}]".format(i)
        minimums[item["id"]] = measure_card(item, theme, lang=data.get("lang"), min_width=146, where=where)
        specs[item["id"]] = item, where
    return specs, minimums


SWIM_LANE_GAP = 16
SWIM_STAGE_GAP = 48
SWIM_CARD_INSET = 18
SWIM_TOP_GAP = 40
SWIM_WIDTHS = (*WIDTHS, 1920, 2240, 2880)


@dataclass(frozen=True)
class _SwimSpacing:
    lane: int = SWIM_LANE_GAP
    column: int = SWIM_STAGE_GAP
    inset: int = SWIM_CARD_INSET
    edge: int = 0
    outside: bool = False


def _swim_branches(links, columns, card_lanes):
    groups = defaultdict(list)
    for link in links:
        start, end = link["from"], link["to"]
        if start not in columns or end not in columns or columns[start] == columns[end]:
            continue
        travel = card_lanes[end]-card_lanes[start]
        if not travel:
            continue
        side = "left" if columns[end] > columns[start] else "right"
        edge = "bottom" if travel > 0 else "top"
        if link.get("from_side", edge) == edge and link.get("to_side", side) == side:
            groups[start, edge].append((link, side, abs(travel)))
    return {key: branches for key, branches in groups.items() if len(branches) > 1}


def _swim_fan_ports(groups, boxes):
    ports = {}
    for (start, edge), branches in groups.items():
        # The farther branch stays outside the nearer branch's turn.
        ordered = sorted(branches, key=lambda branch: (
            (0, branch[2]) if branch[1] == "right" else (1, -branch[2])))
        for i, (link, side, _) in enumerate(ordered, 1):
            x = boxes[start].width*i/(len(ordered)+1)
            ports[link["id"], "from"] = Port(start, (edge,), x)
            ports[link["id"], "to"] = Port(link["to"], (side,))
    return ports


def _swim_forward_ports(links, columns):
    """Keep consecutive handoffs in their own channels."""
    ports = {}
    used = set()
    for link in links:
        start, end = link["from"], link["to"]
        if (start not in columns or end not in columns or columns[end] != columns[start]+1 or
                start in used or link.get("kind") == "back" or
                link.get("from_side", "right") != "right" or link.get("to_side", "left") != "left"):
            continue
        used.add(start)
        ports[link["id"], "from"] = Port(start, ("right",))
        ports[link["id"], "to"] = Port(end, ("left",))
    return ports


def _swim_place(data, cards, layouts, slots, xs, stage_boxes, width, theme,
                spacing, budget, *, port_order, short_second):
    lanes, links = data["lanes"], data.get("links", ())
    margin = theme["margin"]
    head_bottom = stage_boxes[0].bottom
    track_x = [(a[1]+b[0])/2 for a, b in zip(list(xs.values()), list(xs.values())[1:])]
    lane_indexes = {lane["id"]: i for i, lane in enumerate(lanes)}
    card_lanes = {id: lane_indexes[card["lane"]] for id, (card, _) in cards.items()}
    names = {id: card["label"] for id, (card, _) in cards.items()}
    columns = {slot: i for i, slot in enumerate(xs)}
    cells = [Cell(id, columns[slots[id]], card_lanes[id], layout.width, layout.height)
             for id, layout in layouts.items()]
    ordered_links = link_order(links, data["steps"])
    labels = {link["id"]: label_space(theme, link["label"]) for link in ordered_links if "label" in link}
    cell_columns = {cell.id: cell.col for cell in cells}
    fan = _swim_branches(ordered_links, cell_columns, card_lanes) if port_order == "fan" else {}
    forward_ports = (_swim_forward_ports(ordered_links, cell_columns)
                     if port_order == "forward" else {})
    card_links = [Link(link["id"], *(Port(link[field], (link[field+"_side"],) if field+"_side" in link else SIDES)
                                    for field in ("from", "to")))
                  for link in ordered_links if link["from"] in cards and link["to"] in cards]
    heights = {cell.id: cell.height for cell in size_side_ports(cells, card_links)}
    row_heights = defaultdict(lambda: 66)
    for id, (card, _) in cards.items():
        row_heights[card["lane"]] = max(row_heights[card["lane"]], heights[id]+2*spacing.inset)

    def arrange(gaps):
        top_gap = SWIM_TOP_GAP+spacing.edge
        y = head_bottom+top_gap
        lane_boxes = {}
        for lane, gap in zip(lanes, (*gaps, 0)):
            id = lane["id"]
            lane_boxes[id] = Rect(margin, y, width-margin, y+row_heights[id])
            y = lane_boxes[id].bottom+gap
        cards_inside, boxes, ports = {}, {}, {}
        for id, (card, _) in cards.items():
            left, right = xs[slots[id]]
            top = lane_boxes[card["lane"]].top+spacing.inset
            layout = layouts[id]
            inside = Rect(left+4, top, right-4, top+heights[id])
            cards_inside[id] = inside
            boxes[id] = layout.outer(inside)
            ports.update({id+"."+name: Port(id, ("right", "left"), offset) for name, offset in layout.ports.items()})
        ordered_lanes = list(lane_boxes.values())
        track_y = [head_bottom+top_gap/2]
        track_y += [(a.bottom+b.top)/2 for a, b in zip(ordered_lanes, ordered_lanes[1:])
                    if b.top-a.bottom >= 34]
        first_slot = next(iter(xs.values()))
        right = width-theme["board_inset"]-4 if spacing.edge or spacing.outside else width-margin
        bounds = Rect(first_slot[0]-7-spacing.edge, head_bottom+17, right, y+22+spacing.edge)
        preferred = _swim_fan_ports(fan, boxes) if fan else forward_ports
        wires = _route(links, boxes, bounds, (), theme, ports, overrides=preferred,
                       tracks_x=track_x, tracks_y=track_y, panels=stage_boxes+ordered_lanes, card_clearance=24,
                       names=names, budget=budget, short_second=short_second, reuse_attempts=True, labels=labels)
        return lane_boxes, cards_inside, wires, y

    def compact(gaps, placed):
        while True:
            lane_boxes, _, wires, _ = placed
            horizontal = {a[1] for wire in wires.values() for a, b in zip(wire.points, wire.points[1:])
                          if a[1] == b[1]}
            ordered = list(lane_boxes.values())
            for i, (a, b) in enumerate(zip(ordered, ordered[1:])):
                if gaps[i] == SWIM_LANE_GAP or any(a.bottom < y < b.top for y in horizontal):
                    continue
                trial = gaps[:]
                trial[i] = SWIM_LANE_GAP
                try:
                    with budget.share(len(lanes)):
                        placed = arrange(trial)
                except RouteError:
                    if budget.spent:
                        return placed
                    continue
                gaps = trial
                break
            else:
                return placed

    gaps = [spacing.lane]*(len(lanes)-1)
    placed = arrange(gaps)
    return compact(gaps, placed) if spacing.lane > SWIM_LANE_GAP else placed


def _swim_grid(data, theme, slots, cards, minimums, head, legend, spacing):
    from .blocks import measure_card

    stages = data["stages"]
    used = defaultdict(list)
    for id, slot in slots.items():
        used[slot].append(id)
    gap = spacing.column
    widths = {}
    stage_slots = {}
    for stage in stages:
        key = stage["id"]
        cols = sorted(slot for slot in used if slot[0] == key) or [(key, 0)]
        stage_slots[key] = cols
        heading = max(_word_width(stage["label"], theme["name_size"], 600),
                      _word_width(stage.get("sub"), theme["detail_size"]))
        for slot in cols:
            widths[slot] = max([116, heading+24 if len(cols) == 1 else 0] +
                               [minimums[id].min_width+8 for id in used[slot]])
    needed = head + 22 + sum(widths.values()) + gap*(len(widths)-1) + 2*spacing.edge
    width = _width(data, theme, needed, legend, "lanes[].label, stages[].label or steps[].label",
                   widths=SWIM_WIDTHS)
    margin = theme["margin"]
    extra = (width - 2*margin - needed)/len(widths)
    xs = {}
    x = margin+head+14+spacing.edge
    for slot, value in widths.items():
        xs[slot] = (x, x+value+extra)
        x = xs[slot][1]+gap
    stage_text = {}
    for stage in stages:
        group = stage_slots[stage["id"]]
        first, last = group[0], group[-1]
        left, right = xs[first][0], xs[last][1]
        stage_text[stage["id"]] = left, right, (
            _wrap(stage["label"], right-left-24, theme["name_size"], 600, "stages.label", maximum=2),
            _wrap(stage.get("sub"), right-left-24, theme["detail_size"], 400, "stages.sub", maximum=2),
        )
    top = theme["content_top"]
    head_height = max(40, max(17*(len(lines)+len(sub))+18 for _, _, (lines, sub) in stage_text.values()))
    layouts = {}
    for id, (card, where) in cards.items():
        left, right = xs[slots[id]]
        layouts[id] = measure_card(card, theme, right-left-8, lang=data.get("lang"), min_width=146, where=where)
    stage_boxes = [Rect(left, top, right, top+head_height) for left, right, _ in stage_text.values()]
    return width, xs, stage_text, stage_boxes, layouts


def _swim_detour(links, slots, wires):
    """Measure the largest detour or leftward handoff inside a phase."""
    worst = 0
    for link in links:
        if _wire_kind(link) == "back":
            continue
        points = wires[link["id"]].points
        (x, y), (u, v) = points[0], points[-1]
        length = sum(abs(a-c)+abs(b-d) for (a, b), (c, d) in zip(points, points[1:]))
        worst = max(worst, length-abs(x-u)-abs(y-v))
        start, end = (slots[link[key].partition(".")[0]] for key in ("from", "to"))
        if start[0] == end[0] and start[1] > end[1]:
            worst = max(worst, x-u)
    return worst


def _swim_routes(data, theme, slots, cards, grid, initial, budget, *, constrained=False):
    links = data.get("links", ())
    best = None
    error = None

    def try_layout(positions, layout, spacing, ports, short_second):
        nonlocal best, error
        width, xs, _, stage_boxes, layouts = layout
        if best is not None and width > best[0][0]:
            return False
        try:
            placed = _swim_place(data, cards, layouts, positions, xs, stage_boxes, width, theme, spacing, budget,
                                 port_order=ports, short_second=short_second)
        except RouteError as exc:
            error = exc
            return False
        wires = placed[2]
        left, right, _ = route_frame(wires.values(), width, theme)
        score = width+left+right, _swim_detour(links, positions, wires)
        if best is None or score < best[0]:
            best = score, (layout, placed)
        return best[0][0] == width and best[0][1] <= 2*SWIM_STAGE_GAP

    # Try the original columns and all original lane and outer channels first.
    steps = {step["id"]: step for step in data["steps"]}
    lanes = {lane["id"]: i for i, lane in enumerate(data["lanes"])}
    original_columns = {slot: i for i, slot in enumerate(initial[1])}
    can_fan = _swim_branches(links, {id: original_columns[slot] for id, slot in slots.items()},
                             {id: lanes[step["lane"]] for id, step in steps.items()})
    channels = ((16, False), (38, True), (54, False), (54, True), (38, False), (16, True))
    primary = tuple(zip(channels, (33334, 33334, 33000, 16000, 8000, 8000)))
    secondary = tuple(zip(channels, (8000, 50000, 11000, 7000, 5500, 6000)))
    legacy = (("fan", primary), (None, secondary)) if can_fan else ((None, primary),)
    variants = ((ports, gap, outside, work) for ports, attempts in legacy for (gap, outside), work in attempts)
    available = budget.stop-budget.used
    with budget.allow(available//2 if constrained else available):
        for ports, gap, outside, work in variants:
            if budget.spent:
                break
            with budget.allow(work):
                accepted = try_layout(slots, initial, _SwimSpacing(lane=gap, outside=outside), ports, False)
            if accepted:
                return best[1], error
            if constrained:
                budget.recover_screened()
    if budget.spent:
        return (best[1] if best is not None else None), error

    packed = _swim_flow_slots(steps, links, lanes=lanes)
    flow = _swim_flow_slots(steps, links)
    separated_work = 52000
    retries = [
        (slots, _SwimSpacing(lane=38, outside=True), "forward", 26000),
        (slots, _SwimSpacing(lane=54, column=72, inset=36, outside=True), None, 29000),
        (packed, _SwimSpacing(), "fan", 31000),
        (packed, _SwimSpacing(lane=38, outside=True), None, 30000),
        (packed, _SwimSpacing(lane=38, outside=True), "forward", 38000),
        (slots, _SwimSpacing(lane=54, column=80, inset=44, edge=32), None, 41000),
        (flow, _SwimSpacing(lane=38, edge=20), None, 38000),
        (flow, _SwimSpacing(lane=54, inset=36, edge=42), "forward", separated_work),
        (flow, _SwimSpacing(lane=54, outside=True), "forward", 36000),
        (slots, _SwimSpacing(lane=74, column=92, inset=58, edge=56), None, 31000),
    ]
    if constrained:
        # A side that points back into its stage may need room on all sides of the card.
        retries.append((flow, _SwimSpacing(lane=74, inset=48, edge=40), None, 62000))
    candidates = []
    for positions, spacing, ports, work in retries:
        if positions is packed and packed == slots:
            continue
        try:
            layout = grid(positions, spacing)
        except spec.WidthError:
            continue
        if best is None or layout[0] <= best[0][0]:
            candidates.append((positions, layout, spacing, ports, work))
    candidates.sort(key=lambda option: option[1][0])
    for i, (positions, layout, spacing, ports, work) in enumerate(candidates):
        if budget.spent or (best is not None and layout[0] > best[0][0]):
            break
        remaining = budget.stop-budget.used
        following = [option for option in candidates[i+1:] if best is None or option[1][0] <= best[0][0]]
        # Consecutive channels can solve the toughest handoffs. Save enough work for that layout.
        reserve = separated_work if any(option[4] == separated_work for option in following) else 0
        available = max(0, remaining-reserve)
        allowance = max(available//(len(following)+1), available-9000*len(following))
        if work == separated_work:
            allowance = max(allowance, separated_work)
        with budget.allow(min(work, allowance) if following else allowance):
            accepted = try_layout(positions, layout, spacing, ports, True)
        if accepted:
            break
        if constrained:
            budget.recover_screened()
    return (best[1] if best is not None else None), error


def _swim_matches_sides(links, wires):
    def exit_side(a, b):
        if a[0] == b[0]:
            return "bottom" if b[1] > a[1] else "top"
        return "right" if b[0] > a[0] else "left"

    for link in links:
        points = wires[link["id"]].points
        for field, a, b in (("from_side", points[0], points[1]), ("to_side", points[-1], points[-2])):
            if field in link and link[field] != exit_side(a, b):
                return False
    return True


def _swim_paint(data, theme, font, slots):
    from .blocks import draw_card

    lanes, links = data["lanes"], data.get("links", ())
    cards, minimums = _swim_cards(data, theme)
    legend = connector_legend(data, (_wire_kind(link) for link in links), {
        "key": _local(data, "Key handoff", "주요 작업 순서"),
        "pass": _local(data, "Handoff", "일 넘기기"),
        "back": _local(data, "Return", "되돌아감"),
    })
    identity = {key: any(lane.get(key) for lane in lanes) for key in ("sub", "icon", "role")}
    identity["icon"] = True
    head = max(155, *(_identity_width(lane, data, theme, identity)+4 for lane in lanes))

    def grid(positions, spacing):
        return _swim_grid(data, theme, positions, cards, minimums, head, legend, spacing)

    budget = RouteBudget()
    initial = grid(slots, _SwimSpacing())
    pinned = any("from_side" in link or "to_side" in link for link in links)
    natural_links = [{key: value for key, value in link.items() if key not in ("from_side", "to_side")}
                     for link in links] if pinned else links
    # Use the same search for inferred sides even when the input specifies them redundantly.
    chosen, error = _swim_routes(dict(data, links=natural_links), theme, slots, cards, grid, initial, budget)
    if pinned and (chosen is None or not _swim_matches_sides(links, chosen[1][2])):
        budget.recover_screened()
        chosen, pinned_error = _swim_routes(data, theme, slots, cards, grid, initial, budget, constrained=True)
        error = pinned_error or error
    if chosen is None:
        if error is None:
            link = next(link for link in links if "from_side" in link or "to_side" in link)
            error = RouteError(link["id"], "no clear orthogonal route", (link["from"], link["to"]))
        first, last = error.endpoints
        reason = ("searched {} routing candidates and states".format(budget.limit)
                  if budget.spent else "no clear orthogonal route")
        sides = "choose or remove" if pinned else "choose"
        raise spec.LayoutError(
            "links[{}] ({}: {} → {}): {}. Split the stage, set steps[].col, or {} from_side/to_side"
            .format(next(i for i, link in enumerate(links) if link["id"] == error.link_id),
                    error.link_id, first, last, reason, sides))

    (width, _, stage_text, stage_boxes, layouts), (lane_boxes, card_boxes, wires, bottom) = chosen
    canvas = _canvas(data, theme, width, bottom+theme["footer_space"], font)
    for box, (_, _, (lines, sub)) in zip(stage_boxes, stage_text.values()):
        canvas.rect(box, theme["strip"], radius=8, layer="panels")
        y = box.center[1]-8.5*(len(lines)+len(sub)-1)
        _paint_lines(canvas, box.left+12, y, lines, step=17, size=theme["name_size"], weight=600,
                     fill=theme["on_background"])
        _paint_lines(canvas, box.left+12, y+len(lines)*17, sub, step=17, size=theme["detail_size"],
                     fill=canvas.theme["source"] if theme["name"] == "stage" else theme["sub"])
    for lane in lanes:
        box = lane_boxes[lane["id"]]
        canvas.panel(box)
        name_box = Rect(box.left+8, box.top+8, box.left+head+4, box.bottom-8)
        _identity(canvas, name_box, lane, identity, "lane", on_panel=True)
    for id, (card, _) in cards.items():
        draw_card(canvas, card_boxes[id], card, layouts[id])
    heads = [canvas.wire("swim-{}".format(i), wires[link["id"]].points, _wire_kind(link))
             for i, link in enumerate(links)]
    for i, link in enumerate(links):
        if "label" not in link:
            continue
        wire = wires[link["id"]]
        border = .5 if theme["label_on_line"] else 0
        label = wire.label.expand(border)
        for j, head in enumerate(heads):
            if j != i and label.touches(head):
                raise spec.LayoutError("links[{}].label ({}) touches the arrowhead for {}; shorten the label"
                                       .format(i, link["id"], links[j]["id"]))
        backing = theme["name"] == "board" and any(
            label.touches(box.expand(1)) and not box.expand(-1).contains(label) for box in lane_boxes.values())
        canvas.wire_label("swim-{}".format(i), wire.label, link["label"], _wire_kind(link),
                          on_line=wire.on_line, backing=backing)
    canvas.frame_routes(wires.values())
    canvas.footer(bottom+29, legend)
    return canvas


def swimlane(data, findings, theme, font):
    _swim_schema(data, findings)
    if spec.failed(findings):
        return None
    lanes = _index(data["lanes"], findings, "lanes")
    stages = _index(data["stages"], findings, "stages")
    steps = _index(data["steps"], findings, "steps")
    links = data.get("links", ())
    _index(links, findings, "links")
    _references(data["steps"], lanes, "lane", findings, "steps")
    _references(data["steps"], stages, "stage", findings, "steps")
    endpoints = set(steps) | {
        card["id"]+"."+part["id"] for card in steps.values() for block in card.get("blocks", ())
        if block["type"] in ("rows", "parts") for part in block["items"] if "id" in part
    }
    for field in ("from", "to"):
        _references(links, endpoints, field, findings, "links")
    spec.check_key_budget(data["steps"] + list(links), findings, "steps and links")
    if 3*sum(bool(card.get("accent", card.get("key"))) for card in steps.values()) > len(steps):
        spec.error(findings, "T4", "steps.accent", "accent up to one third of the cards")
    _key_path(data["steps"], links, findings, "steps and links")
    if spec.failed(findings):
        return None
    slots = _swim_slots(steps, findings)
    if spec.failed(findings):
        return None
    return _swim_paint(data, theme, font, slots)


FORMS.update({"swimlane": swimlane, "wbs": wbs, "journey": journey})
