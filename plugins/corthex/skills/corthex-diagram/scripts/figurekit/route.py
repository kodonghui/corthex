"""Deterministic orthogonal routing and a measured grid for card forms."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field, replace
from heapq import heappop, heappush
from itertools import count
import math
from typing import Optional, Tuple

from .spec import LayoutError

Point = Tuple[float, float]
SIDES = ("right", "bottom", "left", "top")
DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))
TURN_DISTANCE = ((0, 1, 2, 1), (1, 0, 1, 2), (2, 1, 0, 1), (1, 2, 1, 0))
MIN_STEP = 20
LINE_SEPARATION = 16
MAX_BENDS = 4
MIN_PORT_OVERLAP = 32
_LABEL_STROKE_GAP = 1.5
_LABEL_LINE_GAP = 4 + 1.5  # Allow for the connector stroke and the label border as well.
ROUTING_LIMIT = 400_000
_GRAPH_LIMIT = 24_000


@dataclass(frozen=True)
class Rect:
    left: float
    top: float
    right: float
    bottom: float

    @property
    def width(self):
        return self.right - self.left

    @property
    def height(self):
        return self.bottom - self.top

    @property
    def center(self):
        return ((self.left + self.right) / 2, (self.top + self.bottom) / 2)

    def expand(self, pad):
        return Rect(self.left - pad, self.top - pad, self.right + pad, self.bottom + pad)

    def contains(self, other):
        return (self.left <= other.left <= other.right <= self.right and
                self.top <= other.top <= other.bottom <= self.bottom)

    def touches(self, other):
        return (max(self.left, other.left) <= min(self.right, other.right) and
                max(self.top, other.top) <= min(self.bottom, other.bottom))


@dataclass(frozen=True)
class Cell:
    id: str
    col: int
    row: int
    width: float
    height: float
    span: Tuple[int, int] = (1, 1)


@dataclass(frozen=True)
class Grid:
    boxes: dict
    width: int
    bottom: float
    tracks_x: tuple
    tracks_y: tuple


@dataclass(frozen=True)
class Port:
    card: str
    sides: Tuple[str, ...] = SIDES
    offset: Optional[float] = None
    note: Optional[Tuple[float, float]] = None
    span: Optional[Tuple[float, float]] = None
    note_side: int = -1
    adjustable: bool = False


@dataclass(frozen=True)
class LineLabel:
    width: float
    height: float
    rise: float = 0
    visible: float = 10
    panel_clearance: float = 0
    vertical_side: int = 0
    vertical: Optional[Tuple[float, float, float]] = None
    card_gap: float = 0
    side_gap: Optional[float] = None
    horizontal_side: int = 0
    # Outer edges of two fixed neighbours whose gap can be too small: top and bottom, or right and left.
    beside: Tuple[float, ...] = ()


@dataclass(frozen=True)
class Link:
    id: str
    start: Port
    end: Port
    label: Optional[LineLabel] = None
    # Kind, text or another property that tells parallel links apart before their IDs.
    tie: tuple = ()


@dataclass(frozen=True)
class Routed:
    points: Tuple[Point, ...]
    label: Optional[Rect] = None
    start_note: Optional[Rect] = None
    end_note: Optional[Rect] = None
    vertical_label: bool = False
    on_line: bool = False


class RouteError(LayoutError):
    """The router exhausted its budget or could not clear an obstacle."""

    def __init__(self, link_id, reason, endpoints=(), blocked=()):
        self.link_id = link_id
        # Every link that failed in one of the tried orders, the reported one included.
        self.blocked = tuple(dict.fromkeys((link_id, *blocked)))
        self.reason = reason
        self.endpoints = endpoints
        if len(endpoints) == 2:
            a, b = endpoints
            message = 'link {} ({} → {}): {}; put {} and {} in a separate figure with their shared links'.format(
                link_id, a, b, reason, a, b)
        else:
            message = 'link {}: {}; split the figure around this connection'.format(link_id, reason)
        super().__init__(message)


@dataclass
class RouteBudget:
    """Count routing candidates and expanded graph states across layout retries."""

    limit: int = ROUTING_LIMIT
    used: int = 0
    stop: int = field(init=False)
    screened: int = field(default=0, init=False)

    def __post_init__(self):
        self.stop = self.limit

    @property
    def spent(self):
        return self.used >= self.stop

    def visit(self, count=1):
        if self.used + count > self.stop:
            self.used = self.stop
            return False
        self.used += count
        return True

    def share(self, attempts):
        """Keep an equal part of the remaining search for each later layout attempt."""
        return _BudgetShare(self, self.used+math.ceil((self.stop-self.used)/max(1, attempts)))

    def allow(self, work):
        """Cap a set of attempts while leaving room for other layouts."""
        return _BudgetShare(self, min(self.stop, self.used+work))

    def recover_screened(self):
        """Release work reserved for templates that were screened without a visit."""
        self.used -= self.screened
        self.screened = 0


class _BudgetShare:
    """Lower a budget's stop inside a with block."""

    def __init__(self, budget, stop):
        self.budget, self.stop = budget, stop

    def __enter__(self):
        self.outer, self.budget.stop = self.budget.stop, self.stop

    def __exit__(self, *error):
        self.budget.stop = self.outer


def link_tie(link):
    """Tell apart links between the same ports by what they say, and by ID only when all of it matches."""
    return tuple(str(link.get(field, ""))
                 for field in ("kind", "path", "label", "event", "condition", "gate", "note", "n"))


def link_order(links, cards):
    """Sort link records by the cards and ports they join, so a layout can ignore their input order."""
    places = {}
    for i, card in enumerate(cards):
        places[card["id"]] = i, -1
        parts = [part for field in ("columns", "branches", "buttons", "blocks") for part in card.get(field, ())]
        parts += [item for part in parts for item in part.get("items", ()) if isinstance(item, dict)]
        places.update(("{}.{}".format(card["id"], part["id"]), (i, j)) for j, part in enumerate(parts) if "id" in part)

    def place(reference):
        return places.get(reference, places.get(reference.split(".")[0], (len(cards), 0)))

    def key(link):
        (source, start), (target, end) = place(link["from"]), place(link["to"])
        return source, target, start, end, link_tie(link), str(link.get("id", ""))

    return sorted(links, key=key)


def label_channel_width(label, *, radius, head, port, clearance=16):
    """Width of a horizontal channel including both sides of its widest label."""
    side = max(clearance, label.card_gap, max(radius, head, port)+label.visible)
    return math.ceil(label.width+2*(side+label.panel_clearance+2))


def label_channel_height(label, *, head, port):
    """Height for a side label, both terminals and the visible straight run."""
    height = label.vertical[2] if label.vertical else label.height
    return math.ceil(height + max(16, head+11) + max(16, port+11) + 2)


def size_side_ports(cells, links):
    """Leave enough card height for the horizontal ports on each face."""
    cells = list(cells)
    by_id = {cell.id: cell for cell in cells}
    groups = defaultdict(list)
    for link in links:
        for port, other in ((link.start, link.end), (link.end, link.start)):
            if port.offset is not None or port.card == other.card:
                continue
            card, peer = by_id[port.card], by_id[other.card]
            if port.sides in (("left",), ("right",)):
                side = port.sides[0]
            elif card.row == peer.row and card.col != peer.col:
                side = "right" if peer.col > card.col else "left"
                if side not in port.sides:
                    continue
            else:
                continue
            groups[card.id, side].append(link.label.height if link.label else 0)
    heights = defaultdict(float)
    for (id, _), labels in groups.items():
        pitch = max(LINE_SEPARATION, max(labels)+4)
        heights[id] = max(heights[id], 24+(len(labels)-1)*pitch)
    return [replace(cell, height=max(cell.height, heights[cell.id])) for cell in cells]


class RoutingSpace:
    """Grow only the grid channels around a relationship that could not route."""

    def __init__(self, cells, *, columns=(), rows=()):
        locations = tuple((cell.col, cell.row, cell.span, cell.id) for cell in cells)
        self.axes = []
        self.extra = []
        self.widened = 0
        for axis, additional in enumerate((columns, rows)):
            indexes = sorted({item[axis]+i for item in locations for i in range(item[2][axis])} | set(additional))
            rank = {value: i for i, value in enumerate(indexes)}
            self.axes.append({item[3]: (rank[item[axis]], rank[item[axis]+item[2][axis]-1])
                              for item in locations})
            self.extra.append([0]*(len(indexes)+1))

    def margins(self, margin):
        a, b = margin if isinstance(margin, tuple) else (margin, margin)
        return a+self.extra[0][0], b+self.extra[0][-1]

    def gaps(self, axis, base):
        extras = self.extra[axis][1:-1]
        base = base if isinstance(base, tuple) else (base,)*len(extras)
        return tuple(gap+extra for gap, extra in zip(base, extras))

    def adjust(self, grid):
        """Insert channels into an already measured layout without resizing cards."""
        boxes = {}
        for id, box in grid.boxes.items():
            x, y = (sum(channels[:axis[id][0]+1]) for axis, channels in zip(self.axes, self.extra))
            boxes[id] = Rect(box.left+x, box.top+y, box.right+x, box.bottom+y)
        gap = max(0, grid.bottom-max(box.bottom for box in grid.boxes.values()))
        bottom = max(box.bottom for box in boxes.values())+gap+self.extra[1][-1]
        return Grid(boxes, grid.width+sum(self.extra[0]), bottom, (), ())

    def widen(self, error, links):
        """Grow the channels beside the blocked link that needs fewest, and later beside every blocked link."""
        def beside(slots, link):
            a, b = sorted((slots[link.start.card], slots[link.end.card]))
            return (a[1]+1, b[0]) if a[1] < b[0] else (a[0], max(a[1], b[1])+1)

        by_id = {link.id: link for link in links}
        blocked = [by_id[id] for id in error.blocked]
        if not self.widened:
            blocked = [min(blocked, key=lambda link: sum(len(set(beside(slots, link))) for slots in self.axes))]
        self.widened += 1
        for slots, extra in zip(self.axes, self.extra):
            channels = {channel for link in blocked for channel in beside(slots, link)}
            if self.widened > 2:
                # Crossing diagonals can need a way around the cards, however wide the inner channels are.
                channels.update((0, len(extra)-1))
            for channel in channels:
                if channel in (0, len(extra)-1):
                    # A boundary can carry several returns along different tracks.
                    edge = 0 if channel == 0 else len(extra)-2
                    traffic = sum(all(slots[p.card][int(channel != 0)] == edge for p in (other.start, other.end))
                                  for other in links)
                    extra[channel] = max(extra[channel]+20, 8+traffic*LINE_SEPARATION)
                else:
                    extra[channel] += 20


def _grid_axis(cells, links, dimension, gap, track_gap, label_width=None, halos=None):
    start = (lambda c: c.col) if dimension == 0 else (lambda c: c.row)
    size = (lambda c: c.width) if dimension == 0 else (lambda c: c.height)
    slots = {c.id: tuple(range(start(c), start(c) + c.span[dimension])) for c in cells}
    indexes = sorted({i for span in slots.values() for i in span})
    positions = {i: j for j, i in enumerate(indexes)}
    sizes = [0.0] * len(indexes)
    traffic = [Counter() for _ in range(len(sizes) - 1)]
    label_gaps = [0] * len(traffic)
    by_id = {cell.id: cell for cell in cells}
    across = (lambda c: c.row) if dimension == 0 else (lambda c: c.col)
    across_slots = sorted({across(cell) for cell in cells})
    for link in links:
        a, b = slots[link.start.card], slots[link.end.card]
        if a[0] > b[0]:
            a, b = b, a
        first, last = sorted((across(by_id[link.start.card]), across(by_id[link.end.card])))
        for i in range(positions[a[-1]], positions[b[0]]):
            # Crossings at distant rows or columns can use the same lane
            # width. Count concurrent demand in each part of the channel.
            traffic[i].update(c for c in across_slots if first <= c <= last)
            if label_width and link.label and (dimension == 0 or
                    first == last and positions[b[0]]-positions[a[-1]] == 1):
                padding = halos.get(link.start.card, 0)+halos.get(link.end.card, 0)
                label_gaps[i] = max(label_gaps[i], label_width(link.label)+padding)
    minima = gap if isinstance(gap, tuple) else (gap,)*len(traffic)
    if len(minima) != len(traffic):
        raise LayoutError("give a gap for each occupied column or row channel")
    gaps = [max(minimum, label, (max(demand.values(), default=0) + 1) * track_gap)
            for minimum, label, demand in zip(minima, label_gaps, traffic)]
    for cell in sorted(cells, key=lambda c: c.span[dimension]):
        indices = [positions[i] for i in slots[cell.id]]
        first, last = indices[0], indices[-1]
        extra = max(0, size(cell) - sum(sizes[first:last+1]) - sum(gaps[first:last]))
        for i in indices:
            sizes[i] += math.ceil(extra / len(indices))
    return slots, positions, sizes, gaps


def _place_axis(sizes, gaps, start):
    edges, tracks = [], []
    for size, gap in zip(sizes, gaps + [0]):
        end = start + size
        edges.append((start, end))
        if gap:
            tracks.append(end + gap / 2)
        start = end + gap
    return edges, tuple(tracks)


def layout_grid(cells, links, *, top, margin, widths, min_width=0,
                column_gap=76, row_gap=62, track_gap=18, stretch=True, halos=None, label_width=None,
                label_height=None):
    """Fit logical cells into the smallest available width, with room for links."""
    left_margin, right_margin = margin if isinstance(margin, tuple) else (margin, margin)
    if not cells or not widths or any(cell.width <= 0 or cell.height <= 0 for cell in cells):
        raise LayoutError("the layout needs supported canvas widths and positive card dimensions")
    if len({cell.id for cell in cells}) != len(cells):
        raise LayoutError("give every cell a distinct ID")
    cells = size_side_ports(cells, links)
    halos = halos or {}
    x_slots, x_pos, x_sizes, x_gaps = _grid_axis(cells, links, 0, column_gap, track_gap, label_width, halos)
    y_slots, y_pos, y_sizes, y_gaps = _grid_axis(cells, links, 1, row_gap, track_gap, label_height, halos)
    margin_width = left_margin + right_margin
    need = max(min_width, sum(x_sizes) + sum(x_gaps) + margin_width)
    width = next((w for w in widths if w >= need), None)
    if width is None:
        raise LayoutError("columns and their channels exceed the canvas by {:.0f} px; change card col/row or split the figure"
                          .format(need - max(widths)))
    if stretch:
        extra = width - sum(x_sizes) - sum(x_gaps) - margin_width
        x_sizes = [size + extra / len(x_sizes) for size in x_sizes]
    xs, tracks_x = _place_axis(x_sizes, x_gaps, left_margin)
    ys, tracks_y = _place_axis(y_sizes, y_gaps, top)
    boxes = {}
    for cell in cells:
        x, y = x_slots[cell.id], y_slots[cell.id]
        left, right = xs[x_pos[x[0]]][0], xs[x_pos[x[-1]]][1]
        y0 = ys[y_pos[y[0]]][0]
        box = Rect(left, y0, right if stretch else left + cell.width, y0 + cell.height)
        if any(_interiors_overlap(box, placed) for placed in boxes.values()):
            raise LayoutError("cards occupy overlapping grid cells; change card col/row or span")
        boxes[cell.id] = box
    outer = align_fixed_ports({key: box.expand(halos.get(key, 0)) for key, box in boxes.items()}, links)
    boxes = {key: box.expand(-halos.get(key, 0)) for key, box in outer.items()}
    return Grid(boxes, width, max(box.bottom for box in boxes.values()), tracks_x, tracks_y)


def _interiors_overlap(a, b):
    return (max(a.left, b.left) < min(a.right, b.right) and
            max(a.top, b.top) < min(a.bottom, b.bottom))


def _interval(box, direction):
    return (box.top, box.bottom) if direction % 2 == 0 else (box.left, box.right)


def _faces(a, b, direction):
    return (a.right <= b.left, a.bottom <= b.top, b.right <= a.left, b.bottom <= a.top)[direction]


def align_fixed_ports(boxes, links, *, obstacles=()):
    """Lower a card to straighten a short jog or make room for both turns."""
    boxes = dict(boxes)
    pairs = []
    for link in links:
        a, b = link.start, link.end
        if a.offset is None or b.offset is None:
            continue
        first, second = boxes[a.card], boxes[b.card]
        if any(SIDES[i] in a.sides and SIDES[(i+2)%4] in b.sides and _faces(first, second, i)
               for i in (0, 2)):
            pairs.append((a, b))

    def short(candidate):
        return [(a, b, delta) for a, b in pairs
                for delta in (candidate[b.card].top+b.offset-candidate[a.card].top-a.offset,)
                if .001 < abs(delta) < MIN_STEP-.001]

    def wider(key):
        moves = set()
        for a, b in pairs:
            if a.card == key:
                moves.add(boxes[b.card].top+b.offset-boxes[a.card].top-a.offset+MIN_STEP)
            elif b.card == key:
                moves.add(boxes[a.card].top+a.offset-boxes[b.card].top-b.offset+MIN_STEP)
        return ((key, down) for down in sorted(moves) if 0 < down <= 2*MIN_STEP)

    pending = short(boxes)
    while pending:
        for a, b, delta in pending:
            early, late = (a.card, b.card) if delta > 0 else (b.card, a.card)
            for key, down in ((early, abs(delta)), (late, MIN_STEP-abs(delta)), *wider(late), *wider(early)):
                box = boxes[key]
                moved = Rect(box.left, box.top+down, box.right, box.bottom+down)
                if any(_interiors_overlap(moved, other) for name, other in boxes.items() if key != name):
                    continue
                if any(_interiors_overlap(moved, other) for other in obstacles):
                    continue
                candidate = boxes.copy()
                candidate[key] = moved
                remaining = short(candidate)
                if len(remaining) < len(pending):
                    boxes, pending = candidate, remaining
                    break
            else:
                continue
            break
        else:
            break
    return boxes


def _segment_box(a, b, pad=0):
    return Rect(min(a[0], b[0])-pad, min(a[1], b[1])-pad,
                max(a[0], b[0])+pad, max(a[1], b[1])+pad)


def _label_box(x, y, width, height):
    return Rect(x-width/2, y-height/2, x+width/2, y+height/2)


def _label_spans(low, high, y, left_card, right_card, panels):
    """Return the stretches from a card to its nearest crossed panel edge."""
    entries = {box.left for box in panels if box.top < y < box.bottom and low < box.left < high}
    exits = {box.right for box in panels if box.top < y < box.bottom and low < box.right < high}
    borders = entries | exits
    if not borders:
        return [(low, high)]
    spans = []
    if left_card:
        edge = min(borders)
        spans.append((low, edge, edge in entries))
    if right_card:
        edge = max(borders)
        spans.append((edge, high, edge in exits))
    outside = any(item[2] for item in spans)
    return [(lo, hi) for lo, hi, external in spans if external or not outside]


def _slide_label(rect, axis, low, high, avoid):
    """Try positions along the same run, nearest the original position first."""
    yield rect
    start, end = ((rect.left, rect.right), (rect.top, rect.bottom))[axis]
    cross = ((rect.top, rect.bottom), (rect.left, rect.right))[axis]
    offsets = set()
    for box in avoid:
        a, b = ((box.left, box.right), (box.top, box.bottom))[1-axis]
        if a <= cross[1] and b >= cross[0]:
            a, b = ((box.left, box.right), (box.top, box.bottom))[axis]
            offsets.update((a-end-.01, b-start+.01))
    for d in sorted(offsets, key=lambda d: (abs(d), d)):
        if low <= start+d and end+d <= high:
            yield (Rect(rect.left+d, rect.top, rect.right+d, rect.bottom) if axis == 0
                   else Rect(rect.left, rect.top+d, rect.right, rect.bottom+d))


def label_candidates(points, label, radius, head, port, *, panels=(), avoid=()):
    """Yield label bounds along the longest available run first, then between the panels beside a horizontal run."""
    legs = list(zip(points, points[1:]))
    aside = []
    for i, (a, b) in sorted(enumerate(legs), key=lambda item: -_distance(*item[1])):
        start_card, end_card = i == 0, i+1 == len(legs)
        # The visible edge starts past the painted port and arrowhead, including their stroke.
        clear_a, clear_b = (port if start_card else radius, head if end_card else radius)
        if not label.rise:
            clear_a += 1.3 if start_card else .5
            clear_b += 1 if end_card else .5
        if a[0] == b[0]:
            if label.vertical or label.side_gap is not None or label.vertical_side:
                width, height = (sum(label.vertical[:2]), label.vertical[2]) if label.vertical else (
                    label.width, label.height)
                low, high = sorted((a[1], b[1]))
                middle = (low+high)/2
                clear_top, clear_bottom = (clear_a, clear_b) if a[1] < b[1] else (clear_b, clear_a)
                low += max(16, clear_top+10)
                high -= max(16, clear_bottom+10)
                if high-low >= height:
                    y = min(max(middle, low+height/2), high-height/2)
                    offset = (label.side_gap if label.side_gap is not None else 8)+width/2
                    side = label.vertical_side or 1
                    for direction in (side, -side):
                        box = _label_box(a[0]+direction*offset, y, width, height)
                        yield from ((i, shifted) for shifted in _slide_label(box, 1, low, high, avoid))
            continue
        if a[1] != b[1]:
            continue
        low, high = sorted((a[0], b[0]))
        clear_left, clear_right = clear_a, clear_b
        left_card, right_card = start_card, end_card
        if a[0] > b[0]:
            clear_left, clear_right = clear_right, clear_left
            left_card, right_card = right_card, left_card
        spans = (_label_spans(low, high, a[1], left_card, right_card, panels)
                 if label.panel_clearance else [(low, high)])
        for lo, hi in spans:
            shift = label.horizontal_side*(8+label.height/2) if label.horizontal_side else -label.rise
            edge_clearance = label.panel_clearance if (lo, hi) != (low, high) else 0
            edges = sorted({lo, hi, *(x for panel in panels for x in (panel.left, panel.right) if lo < x < hi)})
            middle = (lo+hi)/2
            for x in (middle, *((p+q)/2 for p, q in zip(edges, edges[1:]) if len(edges) > 2)):
                box = _label_box(x, a[1]+shift, label.width, label.height)
                if (box.left-low >= clear_left+label.visible and high-box.right >= clear_right+label.visible
                        and box.left-lo >= edge_clearance and hi-box.right >= edge_clearance):
                    left = max(low+clear_left+label.visible, lo+edge_clearance)
                    right = min(high-clear_right-label.visible, hi-edge_clearance)
                    if x == middle:
                        yield from ((i, shifted) for shifted in _slide_label(box, 0, left, right, avoid))
                    else:
                        aside.extend((i, shifted) for shifted in _slide_label(box, 0, left, right, avoid))
    yield from aside


def beside_labels(points, label):
    """Yield label bounds next to a short straight line: inside the gap, just outside it, then on the other side."""
    (x, y), (u, v) = points
    level = y == v
    gap = 8 if level else label.side_gap or 8
    for side, edge in zip((-1, 1) if level else (1, -1), label.beside):
        for start, space in ((y if level else x, gap), (edge, 8)):
            across = start+side*(space+(label.height if level else label.width)/2)
            yield _label_box(*(((x+u)/2, across) if level else (across, (y+v)/2)), label.width, label.height)


def _distance(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def _direction(a, b):
    if a[1] == b[1] and a[0] != b[0]:
        return 0 if b[0] > a[0] else 2
    if a[0] == b[0] and a[1] != b[1]:
        return 1 if b[1] > a[1] else 3
    return None


def corners(points):
    """Drop duplicate and collinear forward points, preserving genuine turns."""
    result = []
    for point in points:
        if result and result[-1] == point:
            continue
        if len(result) >= 2:
            direction = _direction(result[-2], result[-1])
            if direction is not None and direction == _direction(result[-1], point):
                result.pop()
        result.append(point)
    return tuple(result)


@dataclass(frozen=True)
class _Endpoint:
    point: Point
    escape: Point
    direction: int
    note: Optional[Rect]


def _shared_port_lines(a, b, alo, ahi, blo, bhi):
    lines = []
    if a.offset is not None:
        line = alo+a.offset
        if b.offset is None or abs(line-(blo+b.offset)) <= 1e-6:
            lines.append(line)
    elif b.offset is not None:
        lines.append(blo+b.offset)
    else:
        lines.append((max(alo, blo)+min(ahi, bhi))/2)

    if a.span or b.span:
        def limits(port, low, high):
            if port.span:
                return low+port.span[0], low+port.span[1]
            if port.offset is not None:
                return low+port.offset, low+port.offset
            return low, high

        alo, ahi = limits(a, alo, ahi)
        blo, bhi = limits(b, blo, bhi)
        low, high = max(alo, blo), min(ahi, bhi)
        lines = [line for line in lines if low <= line <= high]
        if high-low >= MIN_PORT_OVERLAP and (low+high)/2 not in lines:
            lines.append((low+high)/2)
    return lines


def _port_options(boxes, links, lead, bounds, note_offset, note_rise, parallel):
    automatic = defaultdict(list)
    fixed = defaultdict(list)
    for link in links:
        for is_start, port in ((True, link.start), (False, link.end)):
            for side in port.sides:
                if port.offset is None:
                    automatic[(port.card, side)].append((link.id, is_start))
                else:
                    fixed[(port.card, side)].append((port.offset, link.id))
    # Slots follow the cards at the other ends, so neighbouring lines leave without crossing.
    by_id = {link.id: link for link in links}
    for (card, side), keys in automatic.items():
        axis = 1 if side in ("left", "right") else 0

        def peer(key):
            link = by_id[key[0]]
            port, other = (link.start, link.end) if key[1] else (link.end, link.start)
            near, far = boxes[card].center, boxes[other.card].center
            if abs(far[axis]-near[axis]) > 1:
                return far[axis], 0, 0, len(port.sides)
            # Of the cards in line with this one, the farther goes around the nearer: on the side its
            # port faces, or on the right. A line back to the same card goes around them all.
            toward = {("left", "top")[axis]: -1, ("right", "bottom")[axis]: 1}
            return (far[axis], toward.get(other.sides[0], 0) if len(other.sides) == 1 else 0,
                    abs(far[1-axis]-near[1-axis]) if other.card != card else math.inf, len(port.sides))

        keys.sort(key=peer)
    offsets = {}
    for (card, side), keys in automatic.items():
        lo, hi = _interval(boxes[card], SIDES.index(side))
        extent, count = hi-lo, len(keys)
        pitch = extent/(count+1)
        if count > 1 and extent >= 20+(count-1)*LINE_SEPARATION:
            pitch = max(pitch, LINE_SEPARATION)
        taken = [offset for offset, _ in fixed[card, side]]
        for i, key in enumerate(keys):
            slot = extent/2+(i-(count-1)/2)*pitch
            # A slot leaves room for the lines of the fixed rows on the same side.
            free = [value for value in (slot, *(offset+step for offset in taken
                                                for step in (-LINE_SEPARATION, LINE_SEPARATION)))
                    if 10 <= value <= extent-10 and all(abs(value-offset) >= LINE_SEPARATION for offset in taken)]
            offsets[card, side, key] = min(free, key=lambda value: (abs(value-slot), value), default=slot)
            if fixed[card, side]:
                taken.append(offsets[card, side, key])

    def at(box, port, direction, shift):
        dx, dy = DIRECTIONS[direction]
        start, stop = _interval(box, direction)
        if not 5 <= shift <= stop-start-5:
            return None
        x = box.right if dx > 0 else box.left if dx < 0 else start+shift
        y = box.bottom if dy > 0 else box.top if dy < 0 else start+shift
        escape = (x+dx*lead, y+dy*lead)
        note = None
        if port.note:
            w, h = port.note
            note = _label_box(x+(dx*note_offset if dx else w/2+8),
                              y+(dy*note_offset if dy else port.note_side*note_rise), w, h)
        if bounds.contains(_segment_box((x, y), escape)) and (not note or bounds.contains(note)):
            return _Endpoint((x, y), escape, direction, note)
        return None

    options, aligned = {}, {}
    for link in links:
        for is_start, port in ((True, link.start), (False, link.end)):
            key = (link.id, is_start)
            box = boxes[port.card]
            options[key] = []
            for side in port.sides:
                direction = SIDES.index(side)
                shift = port.offset if port.offset is not None else offsets[port.card, side, key]
                option = at(box, port, direction, shift)
                if option:
                    options[key].append(option)

        a, b = link.start, link.end
        first, second = boxes[a.card], boxes[b.card]
        aligned[link.id] = []
        for side in a.sides:
            forward = SIDES.index(side)
            back = (forward+2) % 4
            if SIDES[back] not in b.sides or not _faces(first, second, forward):
                continue
            alo, ahi = _interval(first, forward)
            blo, bhi = _interval(second, back)
            lines = _shared_port_lines(a, b, alo, ahi, blo, bhi)
            if a.offset is None and b.offset is None and not (a.span or b.span):
                low, high = max(alo, blo)+8, min(ahi, bhi)-8
                if low <= high:
                    center = (low+high)/2
                    step = LINE_SEPARATION
                    rank, peers = parallel[link.id]
                    if peers > 1:
                        lines = [center + (rank-(peers-1)/2)*step]
                    else:
                        lines.extend(value for i in (1, 2, 3) for value in (center-i*step, center+i*step)
                                     if low <= value <= high)
                        lines.extend((low, high))
            for line in dict.fromkeys(lines):
                if any(port.offset is None and any(abs(line-low-offset) < LINE_SEPARATION-.001
                       for offset, owner in fixed[port.card, side] if owner != link.id)
                       for port, side, low in ((a, side, alo), (b, SIDES[back], blo))):
                    continue
                start = at(first, a, forward, line-alo)
                end = at(second, b, back, line-blo)
                if start and end:
                    aligned[link.id].append((start, end))
    return options, aligned


def _parallel_span(box, gap, axis, value):
    along = (box.left, box.right) if axis == 0 else (box.top, box.bottom)
    first, last = (box.top, box.bottom) if axis == 0 else (box.left, box.right)
    limit = gap-1e-6
    return along if abs(value-first) < limit or abs(value-last) < limit else None


def _border_clear(a, b, borders):
    direction = _direction(a, b)
    if direction is None:
        return a == b
    axis = direction % 2
    low, high = sorted((a[axis], b[axis]))
    for box, gap in borders:
        span = _parallel_span(box, gap, axis, a[1-axis])
        if span and max(low, span[0]) < min(high, span[1]):
            return False
    return True


class _Tracks:
    """A lazy rectilinear graph with blocked intervals indexed by track."""

    def __init__(self, bounds, padded, ends, preferred, spacing, borders):
        self.padded = padded
        self.preferred = preferred
        self.borders = borders
        self.border_spans = (
            [(box.top, box.bottom, box.left, box.right, gap-1e-6) for box, gap in borders],
            [(box.left, box.right, box.top, box.bottom, gap-1e-6) for box, gap in borders],
        )
        self.axes = tuple(self._axis(i, bounds, ends, spacing) for i in (0, 1))
        self.indexes = tuple({v: i for i, v in enumerate(axis)} for axis in self.axes)
        self.intervals = ({}, {})
        self.steps = {}
        self.centers = ({}, {})

    def _axis(self, i, bounds, ends, spacing):
        attr = ("left", "right") if i == 0 else ("top", "bottom")
        lo, hi = (getattr(bounds, key) for key in attr)
        coords = {lo, hi, *(end.escape[i] for end in ends),
                  *self.preferred[i], *(getattr(r, key) for r in self.padded for key in attr)}
        coords.update(getattr(box, key)+delta for box, gap in self.borders for key in attr for delta in (-gap, gap))
        axis = sorted(v for v in coords if lo <= v <= hi)
        # Add channels between obstacle edges, including a choice on each
        # side of the center when there is room for several parallel lines.
        for a, b in zip(axis, axis[1:]):
            if b-a >= 2*spacing:
                coords.update((a+(b-a)/4, a+3*(b-a)/4))
            if b-a >= spacing:
                coords.add((a+b)/2)
        return sorted(v for v in coords if lo <= v <= hi)

    def _blocked(self, i, value):
        cache = self.intervals[i]
        if value not in cache:
            if i == 0:
                spans = [(r.left, r.right) for r in self.padded if r.top < value < r.bottom]
            else:
                spans = [(r.top, r.bottom) for r in self.padded if r.left < value < r.right]
            spans.extend((lo, hi) for first, last, lo, hi, limit in self.border_spans[i]
                         if abs(value-first) < limit or abs(value-last) < limit)
            starts, ends = [], []
            for lo, hi in sorted(spans):
                if ends and lo < ends[-1]:
                    ends[-1] = max(ends[-1], hi)
                else:
                    starts.append(lo)
                    ends.append(hi)
            cache[value] = (starts, ends)
        return cache[value]

    def open(self, a, b):
        x, y = a
        u, v = b
        if y == v:
            if x == u:
                return True
            i, value, low, high = 0, y, x, u
        elif x == u:
            i, value, low, high = 1, x, y, v
        else:
            return False
        if high < low:
            low, high = high, low
        starts, ends = self._blocked(i, value)
        j = bisect_right(ends, low)
        return j == len(starts) or starts[j] >= high

    def joining_tracks(self, a, b, axis):
        """Find the tracks both endpoints can reach with an unobstructed first leg."""
        low, high = -math.inf, math.inf
        for point in (a, b):
            value = point[axis]
            starts, ends = self._blocked(axis, point[1-axis])
            i = bisect_right(ends, value)
            if i < len(starts) and starts[i] < value:
                before = after = value  # An endpoint in a blocked interval can only stay put.
            else:
                before = ends[i-1] if i else -math.inf
                after = starts[i] if i < len(starts) else math.inf
            low, high = max(low, before), min(high, after)
        tracks = self.axes[axis]
        return tracks[bisect_left(tracks, low):bisect_right(tracks, high)]

    def next_point(self, point, direction):
        i = direction % 2
        positions = self.axes[i]
        j = self.indexes[i][point[i]] + (1 if direction < 2 else -1)
        if 0 <= j < len(positions):
            return (positions[j], point[1]) if i == 0 else (point[0], positions[j])
        return None

    def step(self, point, direction):
        """Return the next open point, or None at the edge or a blocked interval."""
        key = point, direction
        if key not in self.steps:
            target = self.next_point(point, direction)
            if target is not None:
                clear = self.open(point, target)
                self.steps[target, direction ^ 2] = point if clear else None
                self.steps[key] = target if clear else None
            else:
                self.steps[key] = None
        return self.steps[key]

    def preference(self, point, direction):
        # A tie between equal-length routes favors the center of a channel.
        i = direction % 2
        value, known = point[i], self.centers[i]
        if value not in known:
            known[value] = min((abs(value - v) for v in self.preferred[i]), default=0)
        return known[value]


def _templates(a, b, grid, centered, x_tracks, y_tracks):
    """Open direct, L and Z/U routes, ordered later by turns and Manhattan length."""
    x, y = a.escape
    z, w = b.escape
    mid_x, mid_y = (x+z)/2, (y+w)/2
    direct = [(a.escape, b.escape)] if x == z or y == w else []
    direct.extend(((a.escape, (z, y), b.escape), (a.escape, (x, w), b.escape)))
    if centered:
        direct.extend(((a.escape, (mid_x, y), (mid_x, w), b.escape),
                       (a.escape, (x, mid_y), (z, mid_y), b.escape)))
    for inner in direct:
        if all(grid.open(p, q) for p, q in zip(inner, inner[1:])):
            yield inner, 0
    # Include excursions around a card or back into the same side.
    for t in x_tracks:
        if grid.open((t, y), (t, w)):
            yield (a.escape, (t, y), (t, w), b.escape), abs(t-mid_x)
    for t in y_tracks:
        if grid.open((x, t), (z, t)):
            yield (a.escape, (x, t), (z, t), b.escape), abs(t-mid_y)


def _graph_routes(starts, ends, grid, budget):
    """Search by turns first, then estimated total Manhattan distance."""
    goals = defaultdict(list)
    for end in ends:
        goals[end.escape].append(end)
    serial = count()
    queue, costs, previous = [], {}, {}
    estimates = {}
    distances = {}
    terminals = [(end.escape[0], end.escape[1], (end.direction+2) % 4) for end in ends]

    def regions(axis):
        """Coordinates in the same region have the same directions to all terminals."""
        edges = sorted({point[axis] for point in goals})
        buckets = {}
        for value in grid.axes[axis]:
            i = bisect_left(edges, value)
            buckets[value] = 2*i + (i < len(edges) and edges[i] == value)
        return buckets

    horizontal, vertical = regions(0), regions(1)

    def turns(point, direction):
        x, y = point
        key = horizontal[x], vertical[y], direction
        known = estimates.get(key)
        if known is not None:
            return known
        best = math.inf
        turns_from_here = TURN_DISTANCE[direction]
        for z, w, last in terminals:
            if x == z and y == w:
                need = turns_from_here[last]
            elif x == z:
                along = 1 if w > y else 3
                need = turns_from_here[along]+TURN_DISTANCE[along][last]
            elif y == w:
                along = 0 if z > x else 2
                need = turns_from_here[along]+TURN_DISTANCE[along][last]
            else:
                h, v = (0 if z > x else 2), (1 if w > y else 3)
                need = 1+min(turns_from_here[h]+TURN_DISTANCE[v][last],
                             turns_from_here[v]+TURN_DISTANCE[h][last])
            if need < best:
                best = need
                if best == 0:
                    break
        estimates[key] = best
        return best

    def push(point, direction, index, cost, parent):
        state = (point, direction, index)
        known = costs.get(state)
        if cost[0] > MAX_BENDS or (known is not None and cost >= known):
            return
        bends, length, tie = cost
        estimate = bends+turns(point, direction)
        if estimate > MAX_BENDS:
            return
        costs[state], previous[state] = cost, parent
        if point not in distances:
            x, y = point
            distances[point] = min(abs(x-u)+abs(y-v) for u, v in goals)
        heappush(queue, (estimate, length + distances[point], tie, next(serial), state, cost))

    # States hold the start's position in the list, which is quicker to hash than the start itself.
    for index, a in enumerate(starts):
        push(a.escape, a.direction, index, (0, 0, 0), None)
    expanded = 0
    while queue:
        _, _, _, _, state, cost = heappop(queue)
        if costs[state] != cost:
            continue
        expanded += 1
        if expanded > _GRAPH_LIMIT or not budget.visit():
            return
        point, direction, index = state
        for end in goals.get(point, ()):
            if direction == end.direction:
                continue
            path = [end.point, point]
            parent = previous[state]
            while parent is not None:
                path.append(parent[0])
                parent = previous[parent]
            path.append(starts[index].point)
            yield starts[index], end, corners(reversed(path))
        for next_dir in (direction, (direction+1) % 4, (direction-1) % 4):
            target = grid.step(point, next_dir)
            if target is None:
                continue
            turn = next_dir != direction
            tie = grid.preference(point, direction) if turn else 0
            axis = next_dir % 2
            push(target, next_dir, index, (cost[0]+turn, cost[1]+abs(point[axis]-target[axis]), cost[2]+tie), state)


def _attached(a, b, points):
    directions = [_direction(p, q) for p, q in zip(points, points[1:])]
    if not directions or None in directions:
        return False
    return (directions[0] == a.direction and directions[-1] == (b.direction+2) % 4 and
            all((u-v) % 4 != 2 for u, v in zip(directions, directions[1:])))


def _label_obstacles(boxes, obstacles, label, clearance):
    pad = max(0, max(clearance, label.card_gap)-_LABEL_STROKE_GAP)
    return [box.expand(pad) if pad else box for box in boxes] + obstacles


def _fit_label(wire, label, segments, solid, blockers, label_obstacles,
               bounds, radius, head, port, panels, *, avoid=()):
    points = wire.points
    for i, box in label_candidates(points, label, radius, head, port, panels=panels, avoid=avoid):
        if label.panel_clearance:
            padded = box.expand(label.panel_clearance)
            if any(_interiors_overlap(padded, panel) and not panel.contains(padded) for panel in panels):
                continue
        padded = box.expand(_LABEL_STROKE_GAP)
        if (bounds.contains(box) and not any(box.touches(r) for r in avoid) and
                not any(padded.touches(r) for r in label_obstacles + blockers) and
                not any(padded.touches(r) for j, r in enumerate(segments) if i != j)):
            vertical = points[i][0] == points[i+1][0]
            on_line = not vertical and box.top <= points[i][1] <= box.bottom
            return replace(wire, label=box, vertical_label=vertical, on_line=on_line)
    if label.beside and len(points) == 2:
        for box in beside_labels(points, label):
            padded = box.expand(_LABEL_STROKE_GAP)
            if (bounds.contains(box) and not any(box.touches(r) for r in avoid) and
                    not any(padded.touches(r) for r in solid + blockers)):
                return replace(wire, label=box, vertical_label=points[0][0] == points[1][0], on_line=False)
    return None


def _fit(a, b, points, link, solid, wires, label_obstacles, bounds, radius, head, port, panels):
    if len(points)-2 > MAX_BENDS:
        return None
    if any(_distance(p, q) < MIN_STEP-.001 for p, q in zip(points[1:-2], points[2:-1])):
        return None
    segments = [_segment_box(p, q) for p, q in zip(points, points[1:])]
    if any(segment.touches(other) for i, segment in enumerate(segments) for other in segments[:max(0, i-1)]):
        return None
    notes = tuple(end.note for end in (a, b) if end.note)
    for note in notes:
        if any(note.expand(1.5).touches(obstacle) for obstacle in solid + wires + segments):
            return None
    if len(notes) == 2 and notes[0].touches(notes[1]):
        return None
    wire = Routed(points, start_note=a.note, end_note=b.note)
    if link.label:
        return _fit_label(wire, link.label, segments, solid, wires+list(notes), label_obstacles,
                          bounds, radius, head, port, panels)
    return wire


def _space_labels(chosen, links, boxes, obstacles, bounds, radius, head, port, panels, label_clearance):
    """Move labels where the finished lines leave room for a wider gap."""
    if len(chosen) < 2 or not any(wire.label for wire in chosen.values()):
        return
    segments = {id: [_segment_box(a, b) for a, b in zip(wire.points, wire.points[1:])]
                for id, wire in chosen.items()}
    solid = list(boxes.values()) + obstacles
    for link in links:
        wire = chosen[link.id]
        if wire.label is None:
            continue
        avoid = [segment.expand(_LABEL_LINE_GAP) for id, legs in segments.items() if id != link.id
                 for segment in legs]
        if not any(wire.label.touches(segment) for segment in avoid):
            continue
        blockers = [box.expand(2) for id, other in chosen.items()
                    for box in (other.label if id != link.id else None, other.start_note, other.end_note) if box]
        # Allow for the painted endpoint shapes as well as their connector spines.
        for id, other in chosen.items():
            if id != link.id:
                blockers.append(_segment_box(other.points[0], other.points[0], port+1))
                blockers.append(_segment_box(other.points[-1], other.points[-1], head))
        moved = _fit_label(wire, link.label, segments[link.id], solid, blockers,
                           _label_obstacles(boxes.values(), obstacles, link.label, label_clearance),
                           bounds, radius, head, port, panels, avoid=avoid)
        if moved:
            chosen[link.id] = moved


def _find(link, options, aligned, boxes, obstacles, wires, bounds, preferred, borders, clearance,
          label_clearance, radius, head, port, budget, panels, *, straight_only=False):
    padded = {id: box.expand(clearance) for id, box in boxes.items()}
    solid = list(boxes.values()) + obstacles
    label_obstacles = _label_obstacles(boxes.values(), obstacles, link.label, label_clearance) if link.label else []
    # Give labels and endpoint notes a small stroke-clearance buffer.
    blockers = [r.expand(clearance) for r in obstacles] + wires
    other_cards = [box for id, box in padded.items() if id not in (link.start.card, link.end.card)]
    for a, b in aligned[link.id]:
        if not budget.visit():
            return None
        points = (a.point, b.point)
        if not _attached(a, b, points) or not _border_clear(*points, borders):
            continue
        segment = _segment_box(*points)
        if not any(segment.touches(box) for box in other_cards+blockers):
            found = _fit(a, b, points, link, solid, wires, label_obstacles, bounds, radius, head, port, panels)
            if found:
                return found
    if straight_only:
        return None

    def clear_stub(endpoint, card):
        stub = _segment_box(endpoint.point, endpoint.escape)
        return (_border_clear(endpoint.point, endpoint.escape, borders) and
                not any(stub.touches(r) for key, r in padded.items() if key != card) and
                not any(stub.touches(r) for r in blockers))

    pairs = [(a, b) for a, b in aligned[link.id]
             if clear_stub(a, link.start.card) and clear_stub(b, link.end.card)]
    starts = [a for a in options[link.id, True] if clear_stub(a, link.start.card)]
    ends = [b for b in options[link.id, False] if clear_stub(b, link.end.card)]
    if not starts or not ends:
        return None
    grid = _Tracks(bounds, list(padded.values()) + blockers, starts + ends + [p for pair in pairs[:2] for p in pair],
                   preferred, 2*clearance, borders)
    centered = link.label is None
    # Charge for every template, including tracks that the interval index can skip together.
    track_count = len(grid.axes[0]) + len(grid.axes[1])
    per_pair = track_count + 2 + 2*centered
    aligned_count = sum(a.escape[0] == b.escape[0] or a.escape[1] == b.escape[1] for a in starts for b in ends)
    before = budget.used
    if not budget.visit(per_pair*len(starts)*len(ends) + aligned_count):
        budget.screened += budget.used-before
        return None
    candidates = []
    for a in starts:
        for b in ends:
            x_tracks = grid.joining_tracks(a.escape, b.escape, 0)
            y_tracks = grid.joining_tracks(a.escape, b.escape, 1)
            budget.screened += track_count-len(x_tracks)-len(y_tracks)
            for inner, bias in _templates(a, b, grid, centered, x_tracks, y_tracks):
                points = corners((a.point, *inner, b.point))
                if _attached(a, b, points):
                    length = sum(_distance(p, q) for p, q in zip(points, points[1:]))
                    if centered and len(points) == 4:
                        axis = a.direction % 2
                        first, last = sorted((a.point[axis], b.point[axis]))
                        center = (first+last)/2
                        if axis == 1:
                            center = min((y for y in preferred[1] if first < y < last),
                                         key=lambda y: abs(y-center), default=center)
                        bias = abs(points[1][axis]-center)
                    candidates.append((len(points), length, bias, points, a, b))
    for _, _, _, points, a, b in sorted(candidates, key=lambda option: option[:4]):
        result = _fit(a, b, points, link, solid, wires, label_obstacles, bounds, radius, head, port, panels)
        if result is not None:
            return result
    for a, b, points in _graph_routes(starts, ends, grid, budget):
        if not _attached(a, b, points):
            continue
        result = _fit(a, b, points, link, solid, wires, label_obstacles, bounds, radius, head, port, panels)
        if result is not None:
            return result
    return None


def route(boxes, links, *, bounds, obstacles=(), tracks_x=(), tracks_y=(),
          clearance=7, radius=9, head=9, port=4, note_offset=15, note_rise=11, budget=None,
          panels=(), panel_clearance=14, card_clearance=0, label_clearance=0,
          straight_first=False, names=None, priority=None, short_second=False, reuse_attempts=False):
    """Return all routes or raise RouteError; reserve tracks and label bounds.

    Boxes and bounds are in Canvas coordinates. Container outlines are
    decorative; pass their headings or other opaque areas as obstacles.
    Card clearance applies only to parallel segments. Label clearance
    reserves space between label bounds and card silhouettes.
    With straight_first, reserve all clear paths between facing ports before bends.
    A RouteBudget can be shared across layout retries.
    """
    if not links:
        return {}
    if budget is None:
        budget = RouteBudget()
    if any(port.card not in boxes for link in links for port in (link.start, link.end)):
        raise LayoutError("each routed port must name an existing box")
    given = [link.id for link in links]

    def place_key(link):
        ends = [(boxes[port.card].top, boxes[port.card].left, port.offset if port.offset is not None else -1, port.sides)
                for port in (link.start, link.end)]
        label = (link.label.width, link.label.height) if link.label else (0, 0)
        return (*ends, label, link.tie, link.id)

    links = sorted(links, key=place_key)
    groups = defaultdict(list)
    for link in links:
        groups[tuple(sorted((link.start.card, link.end.card)))].append(link)
    for group in groups.values():
        if all(link.start.offset is not None and all(side in ("left", "right") for side in link.start.sides)
               for link in group):
            group.sort(key=lambda link: boxes[link.start.card].top+link.start.offset)
    parallel = {link.id: (i, len(group)) for group in groups.values() for i, link in enumerate(group)}
    links = [replace(link, label=replace(link.label, horizontal_side=(-1 if i < n/2 else 1)))
             if link.label and n > 1 else link
             for link in links for i, n in (parallel[link.id],)]
    by_id = {link.id: link for link in links}
    if len(by_id) != len(links):
        raise LayoutError("give every routed link a distinct ID")
    lead = max(max(radius, head) + clearance + 2, card_clearance)
    options, aligned = _port_options(boxes, links, lead, bounds, note_offset, note_rise, parallel)
    panels = tuple(panels)
    borders = [(box, panel_clearance) for box in panels]
    if card_clearance:
        borders.extend((box, card_clearance) for box in boxes.values())

    def distance(link):
        return _distance(boxes[link.start.card].center, boxes[link.end.card].center)

    obstacles = list(obstacles)
    tested = {}

    def reserve(wire, wires, spines):
        steps = list(zip(wire.points, wire.points[1:]))
        wires.extend(_segment_box(a, b, clearance) for a, b in steps)
        spines.extend((_segment_box(a, b), LINE_SEPARATION) for a, b in steps)
        wires.extend(box.expand(2) for box in (wire.label, wire.start_note, wire.end_note) if box)

    def cost(wire):
        return len(wire.points)-2, round(sum(_distance(a, b) for a, b in zip(wire.points, wire.points[1:])), 3)

    def place(link_id, wires, spines, placed, *, straight_only=False, refining=False):
        # Alternate orders can encounter the same link after the same reserved geometry.
        key = (link_id, straight_only, frozenset(placed.items())) if reuse_attempts and not refining else None
        if key is not None and key in tested:
            found = tested[key]
        else:
            found = _find(by_id[link_id], options, aligned, boxes, obstacles, wires, bounds, (tracks_x, tracks_y),
                          borders+spines, clearance, label_clearance, radius, head, port, budget, panels,
                          straight_only=straight_only)
            if key is not None and (found is not None or not budget.spent):
                tested[key] = found
        if found is None:
            return False
        placed[link_id] = found
        reserve(found, wires, spines)
        return True

    def unobstructed(link):
        solid = [box.expand(clearance) for id, box in boxes.items() if id not in (link.start.card, link.end.card)]
        solid += [box.expand(clearance) for box in obstacles]
        return any(not any(_segment_box(a.point, b.point).touches(box) for box in solid) for a, b in aligned[link.id])

    direct = {link.id for link in links if unobstructed(link)}

    def certainty(link):
        """Place links with one clear course first: straight ones, fixed ports, then near cards."""
        free = sum(port.offset is None for port in (link.start, link.end))
        return link.id not in direct, bool(aligned[link.id]) and link.id not in direct, free, distance(link)

    # Retry different orders without randomness. None depends on the input order.
    links.sort(key=certainty)
    initial = tuple(link.id for link in links)
    short = tuple(link.id for link in sorted(links, key=distance))
    long = tuple(link.id for link in sorted(links, key=lambda link: -distance(link)))
    orders = deque((initial, short, long, initial[::-1]))
    if priority in by_id:
        orders.appendleft((priority,)+tuple(id for id in initial if id != priority))
    attempted = set()
    failure, blocked = initial[0], []
    best = None
    successes = 0
    while orders and len(attempted) < 8 and not budget.spent:
        order = orders.popleft()
        if order in attempted:
            continue
        attempted.add(order)
        wires, spines, placed = [], [], {}
        if straight_first and len(attempted) == 1:
            for link_id in order:
                if aligned[link_id]:
                    place(link_id, wires, spines, placed, straight_only=True)
        for link_id in order:
            if link_id not in placed and not place(link_id, wires, spines, placed):
                failure = link_id
                blocked.append(link_id)
                orders.appendleft((link_id,) + tuple(other for other in order if other != link_id))
                if link_id not in direct:
                    # Move the blocked link forward, first behind the straight ones and then before them.
                    rest = tuple(other for other in order if other != link_id)
                    orders.appendleft((*(id for id in rest if id in direct), link_id,
                                       *(id for id in rest if id not in direct)))
                    at = max(order.index(link_id)-1, 0)
                    orders.appendleft((*rest[:at], link_id, *rest[at:]))
                break
        else:
            score = tuple(map(sum, zip(*map(cost, placed.values()))))
            if best is None or score < best[0]:
                best = score, placed
            successes += 1
            if score[0] == 0 or successes == 3:
                break
        if short_second and len(attempted) == 1:
            # In a swimlane retry, give nearby handoffs a turn before repairing the first order.
            orders.appendleft(short)
    if best is not None:
        chosen = best[1]
        # A bent line may have a shorter way now that the tracks beside the others exist.
        for link_id in initial:
            if len(chosen[link_id].points) > 2 and not budget.spent:
                wires, spines, again = [], [], {}
                for id in initial:
                    if id != link_id:
                        reserve(chosen[id], wires, spines)
                if place(link_id, wires, spines, again, refining=True) and cost(again[link_id]) < cost(chosen[link_id]):
                    chosen[link_id] = again[link_id]
        _space_labels(chosen, links, boxes, obstacles, bounds, radius, head, port, panels, label_clearance)
        return {link_id: chosen[link_id] for link_id in given}
    link = by_id[failure]
    names = names or {}
    endpoints = tuple(names.get(p.card, p.card) for p in (link.start, link.end))
    reason = ("searched {} routing candidates and states".format(budget.limit) if budget.used >= budget.limit
              else "no clear orthogonal route with room for its labels")
    raise RouteError(failure, reason, endpoints, blocked)
