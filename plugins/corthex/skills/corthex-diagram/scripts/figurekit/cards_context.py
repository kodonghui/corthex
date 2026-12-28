"""A shared layout for a system context map and all its narration frames."""
from collections import defaultdict
import math

from .blocks import draw_blocks, draw_card, measure_blocks, measure_card
from .cards_graph import card_text_theme
from .draw import Canvas, footer_bottom, footer_width, header_width, label_space
from .icons import ICONS
from .form_spec import EXAMPLE_FIELDS, MARKS, context_semantics, example_items, gap as evidence_gap
from .route import Link, Port, Rect, label_channel_width, route
from .spec import (COMMON_OPTIONAL, OBJECTS, WidthError, array, boolean, choice, error, example_label, failed,
                   identifier, mapping, record, string, whole)
from .theme import ROLES, WIDTHS
from .widths import text_width


_EXCHANGE_STYLES = {
    "exchange": ("pass", "", "Exchange", "교환"),
    "async": ("grade", "5 4", "Asynchronous", "비동기"),
    "gap": ("block", "2 4", "Unverified", "확인 필요"),
    "async-gap": ("block", "5 3 1 3", "Unverified asynchronous exchange", "비동기 · 확인 필요"),
}
_PORT_PITCH = 32
_ACTOR_GAP = 22
_STEP_PAD = 12
_STEP_GAP = 8


def _exchange_style(flow):
    if evidence_gap(flow):
        return "async-gap" if flow.get("async") else "gap"
    return "async" if flow.get("async") else "exchange"


def _exchange_sample(canvas, x, y, style):
    kind, dash, _, _ = _EXCHANGE_STYLES[style]
    return canvas.legend_wire(x, y, kind, dash=dash)


def _validate(data, findings):
    marks = {**EXAMPLE_FIELDS, "verified": MARKS["verified"], "gap": boolean}
    record(data, "spec", findings, {"form": choice("context"), "title": string, "caption": string,
                                   "system": mapping,
                                   "actors": OBJECTS, "flows": OBJECTS},
           {**COMMON_OPTIONAL, "summary": string})
    if failed(findings):
        return
    record(data["system"], "system", findings, {"label": string},
           {**EXAMPLE_FIELDS, "sub": string, "steps": array(mapping),
            "icon": choice(*ICONS)})
    if array(mapping)(data["system"].get("steps", [])):
        for i, step in enumerate(data["system"].get("steps", ())):
            record(step, "system.steps[{}]".format(i), findings,
                   {"id": identifier, "label": string, "role": choice(*ROLES)},
                   {**EXAMPLE_FIELDS, "sub": string, "icon": choice(*ICONS)})
    for i, actor in enumerate(data["actors"]):
        record(actor, "actors[{}]".format(i), findings,
               {"id": identifier, "label": string, "sub": string, "role": choice(*ROLES),
                "side": choice("in", "out"), "row": whole(1)},
               {**marks, "outside": boolean, "icon": choice(*ICONS)})
    for i, flow in enumerate(data["flows"]):
        record(flow, "flows[{}]".format(i), findings,
               {"id": identifier, "actor": identifier, "direction": choice("in", "out"), "label": string},
               {**marks, "async": boolean, "step": identifier, "note": string})
    if not failed(findings):
        context_semantics(data, findings)


def _example_label(item, ko):
    return example_label(item["label"], item.get("example"), "ko" if ko else "en")


def _alternatives(data, findings):
    ko = data.get("lang") == "ko"
    notes = []
    for where, item in example_items(data):
        alternative = item.get("alternative", "")
        if "example" in item and type(item["example"]) is not bool:
            error(findings, "T14", where, "use a boolean example flag", "warn")
        elif item.get("example") is True:
            if len(alternative.strip().splitlines()) != 1:
                error(findings, "T14", where, "give the example a one-line alternative", "warn")
            else:
                notes.append((where, "{} ({}): {}".format(item["label"], "다른 방식" if ko else "Alternative",
                                                               alternative)))
        elif "alternative" in item:
            error(findings, "T14", where, "set example to true to show the alternative", "warn")
    if len(notes) > 3:
        error(findings, "T3", "system", "use up to three example notes per context figure; split the figure")
    return notes


class ContextFigure:
    """Calculate the card bounds and exchange routes once for a whole series."""

    def __init__(self, data, theme, font, alternatives):
        self.theme, self.font = theme, font
        self.data = {"summary": "", "icon": "globe", **data}
        self.alternatives = alternatives
        self.ko = ko = data.get("lang") == "ko"
        t, lang = theme, data.get("lang", "en")
        self.actors = {actor["id"]: actor for actor in data["actors"]}
        self.flow_labels = {flow["id"]: _example_label(flow, ko) for flow in data["flows"]}
        self.styles = {flow["id"]: _exchange_style(flow) for flow in data["flows"]}
        self.legend = [(style, words[3 if ko else 2]) for style, words in _EXCHANGE_STYLES.items()
                       if style in self.styles.values()]
        exchanges = defaultdict(list)
        for flow in data["flows"]:
            exchanges[flow["actor"]].append(flow)
        self.cards, sizing = {}, {}
        for i, actor in enumerate(data["actors"]):
            id = actor["id"]
            card = {"id": id, "label": _example_label(actor, ko), "role": actor["role"], "sub": actor["sub"],
                    "tone": {"person": "orange", "ai": "violet", "automatic": "green", "system": "blue"}[actor["role"]],
                    "outside": actor.get("outside", actor["role"] in ("system", "ai")),
                    "outside_badge": True, "gap": evidence_gap(actor)}
            if "icon" in actor:
                card["icon"] = actor["icon"]
            self.cards[id] = card
            sizing[id] = measure_card(card, t, lang=lang, min_width=216, where="actors[{}]".format(i))
        widths = [max((sizing[id].min_width for id, actor in self.actors.items() if actor["side"] == side),
                      default=216) for side in ("in", "out")]
        channels = [90, 90]
        for i, flow in enumerate(data["flows"]):
            label = label_space(t, self.flow_labels[flow["id"]])
            index = int(self.actors[flow["actor"]]["side"] == "out")
            need = label_channel_width(label, radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"])
            channels[index] = max(channels[index], need)
            if need > 350:
                raise WidthError("flows[{}].label must fit a 350 px context channel; shorten it by at least {} px"
                                 .format(i, need-350))
        system = data["system"]
        system_id = "context-system"
        while system_id in self.actors:
            system_id += "-center"
        self.system = dict(id=system_id, label=_example_label(system, ko), role="system",
                           icon=system.get("icon", "server"), tone="blue")
        if "sub" in system:
            self.system["sub"] = system["sub"]
        margin = t["margin"]
        base = measure_card(self.system, t, lang=lang, min_width=270, where="system")
        steps = []
        central_min = base.min_width
        for i, step in enumerate(system.get("steps", ())):
            en, kr, tone = ROLES[step["role"]]
            row = {"label": _example_label(step, ko), "values": [{"label": kr if ko else en, "tone": tone}]}
            blocks = [{"type": "rows", "items": [row]}]
            if step.get("sub"):
                blocks.append({"type": "heading", "label": step["sub"]})
            where = "system.steps[{}]".format(i)
            icon = step.get("icon")
            inset = 2*_STEP_PAD + 58 + (24 if icon else 0)
            central_min = max(central_min, measure_blocks(blocks, t, where=where).min_width+inset)
            steps.append((step["id"], icon, blocks, inset, where))
        need = max(2*margin+sum(widths)+sum(channels)+central_min,
                   footer_width(self.data, t, self.legend), header_width(self.data, t))
        self.width = next((width for width in WIDTHS if width >= need), None)
        if self.width is None:
            raise WidthError("actors and exchange labels exceed the maximum context width; shorten the labels")
        typical = (self.width-(2*margin+sum(widths)+sum(channels)+central_min))/3
        left_w, right_w = (width+typical for width in widths)
        central_w = central_min+typical
        x = (margin, self.width-margin-right_w)
        cx = margin+left_w+channels[0]
        self.layouts, self.rects, ports = {}, {}, {}
        base_y = t["content_top"]+32
        rows = []
        for row in sorted({actor["row"] for actor in self.actors.values()}):
            placed = []
            for id, actor in self.actors.items():
                if actor["row"] != row:
                    continue
                side = int(actor["side"] == "out")
                layout = measure_card(self.cards[id], t, (left_w, right_w)[side], lang=lang,
                                      min_width=216, where="actor")
                self.layouts[id] = layout
                placed.append((id, x[side]))
            height = max(max(self.layouts[id].height, _PORT_PITCH*len(exchanges[id])) for id, _ in placed)
            rows.append((height, placed))
        self.center = measure_card(self.system, t, central_w, lang=lang, min_width=270, where="system")
        self.steps, step_y = [], base_y+self.center.height
        for id, icon, blocks, inset, where in steps:
            content = measure_blocks(blocks, t, central_w-inset, where=where)
            height = max(52, content.height+12)
            if height > 100:
                raise WidthError(where+" exceeds 100 px in height; shorten the capability text")
            rect = Rect(cx+_STEP_PAD, step_y, cx+central_w-_STEP_PAD, step_y+height)
            self.steps.append((id, rect, icon, content))
            step_y = rect.bottom+_STEP_GAP
        core_height = step_y-base_y+(_STEP_PAD-_STEP_GAP if steps else 0)
        label = label_space(t, "x")
        label_height, label_gap = label.height, label.side_gap
        label_reach = label_height+label_gap

        def reaches(row):
            return {self.actors[id]["side"]: (len(exchanges[id])-1)*_PORT_PITCH/2 +
                    (label_reach if len(exchanges[id]) > 1 else label_height/2)
                    for id, _ in row if exchanges[id]}

        gaps = []
        for (a_height, first), (b_height, second) in zip(rows, rows[1:]):
            a, b = reaches(first), reaches(second)
            needed = max((a[side]+b[side]+4-(a_height+b_height)/2 for side in a.keys() & b.keys()), default=0)
            gaps.append(max(_ACTOR_GAP, math.ceil(needed)))
        actor_height = sum(height for height, _ in rows)+sum(gaps)
        actor_top = base_y+max(0, (core_height-actor_height)/2)
        y = actor_top
        for (height, placed), gap in zip(rows, (*gaps, 0)):
            for id, left in placed:
                layout = self.layouts[id]
                self.rects[id] = Rect(left, y, left+layout.width, y+height)
                ordered = sorted(exchanges[id], key=lambda flow: flow["direction"] != self.actors[id]["side"])
                for i, flow in enumerate(ordered):
                    ports[flow["id"]] = y+height/2+(i-(len(ordered)-1)/2)*_PORT_PITCH
            y += height+gap
        self.bottom = base_y+max(core_height, actor_height)
        self.central = Rect(cx, base_y, cx+central_w, self.bottom)
        room = self.width-2*margin
        for i, flow in enumerate(data["flows"]):
            if text_width(flow.get("note", ""), t["body_size"]) > room:
                raise WidthError("flows[{}].note exceeds its available width; shorten the narration".format(i))
        for where, note in alternatives:
            if text_width(note, t["source_size"]) > room:
                raise WidthError(where+".alternative exceeds its available width")
        self.heading_centers = (x[0]+left_w/2, x[1]+right_w/2)
        self.heading_y = actor_top-18

        links = []
        for flow in data["flows"]:
            id, actor_id = flow["id"], flow["actor"]
            card = self.rects[actor_id]
            abs_y = ports[id]
            side = self.actors[actor_id]["side"]
            edge = Port(actor_id, ("right" if side == "in" else "left",), abs_y-card.top)
            core = Port(system_id, ("left" if side == "in" else "right",), abs_y-self.central.top)
            a, b = (edge, core) if flow["direction"] == "in" else (core, edge)
            links.append(Link(id, a, b, label_space(t, self.flow_labels[id])))
        bounds = {**self.rects, system_id: self.central}
        names = {id: card["label"] for id, card in self.cards.items()}
        names[system_id] = self.system["label"]
        # A label can lie outside the first or last line of its actor.
        top = min(base_y, *(y-label_reach for y in ports.values()))-label_gap
        bottom = max(self.bottom, *(y+label_reach for y in ports.values()))+2*label_gap
        self.wires = route(bounds, links, bounds=Rect(28, top, self.width-28, bottom),
                           radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"], names=names)
        self.notes_top = max(self.bottom, *(wire.label.bottom for wire in self.wires.values()))
        self.footer_y = self.notes_top+52+len(alternatives)*21
        self.height = math.ceil(self.footer_y+footer_bottom(t))

    def frame(self, focus):
        """Paint a focused view with the recap's original positions."""
        t = self.theme
        data = self.data
        note = focus.get("note", "") if focus else ""
        desc = " ".join(part for part in (data["caption"], *(message for _, message in self.alternatives), note) if part)
        canvas = Canvas(dict(data, caption=desc), t, self.width, self.height, self.font)
        for x, label in zip(self.heading_centers, ("입력", "출력") if self.ko else ("Inputs", "Outputs")):
            canvas.text(x, self.heading_y, label, weight=600, anchor="middle", fill=t["on_background"])
        draw_card(canvas, self.central, self.system, self.center, center_empty=not self.steps)
        for i, (id, rect, icon, layout) in enumerate(self.steps):
            if focus and focus.get("step") == id:
                canvas.rect(rect, t["key_row"], t["wire"]["key"][0], radius=7)
            else:
                canvas.inner(rect)
            x, y = rect.left+10, rect.center[1]
            canvas.number(x, y-12, i+1)
            if icon:
                canvas.icon(icon, x+30, y-9, 18, stroke=t["sub"])
            start = rect.right-_STEP_PAD-layout.width
            body = y-layout.height/2
            draw_blocks(canvas, Rect(start, body, start+layout.width, body+layout.height), layout)
        for id, card in self.cards.items():
            box = self.rects[id]
            draw_card(canvas, box, card, self.layouts[id])
            if focus and focus["actor"] == id:
                canvas.rect(box, "none", t["wire"]["key"][0], 1.6, t["card_radius"],
                            dash=t["outside_dash"] if card.get("outside") else None)
        for flow in data["flows"]:
            wire = self.wires[flow["id"]]
            kind, dash, _, _ = _EXCHANGE_STYLES[self.styles[flow["id"]]]
            if focus and focus["id"] == flow["id"]:
                kind = "key"
            canvas.wire(flow["id"], wire.points, kind, dash=dash)
            canvas.wire_label(flow["id"], wire.label, self.flow_labels[flow["id"]], kind, on_line=wire.on_line)
        for i, (where, alternative) in enumerate(self.alternatives):
            canvas.text(t["margin"], self.notes_top+28+21*i, alternative, size=t["source_size"],
                        fill=t["on_background"], where=where+".alternative", layer="labels")
        canvas.text(self.width/2, self.notes_top+31+len(self.alternatives)*21, note,
                    anchor="middle", weight=600, fill=t["on_background"], layer="labels")
        canvas.footer(self.footer_y, self.legend, sample=_exchange_sample)
        return canvas

    def svg(self):
        return self.frame(None).svg()

    def check_layout(self):
        for focus in (*self.data["flows"], None):
            self.frame(focus).check_layout()


def context(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    notes = _alternatives(data, findings)
    return None if failed(findings) else ContextFigure(data, card_text_theme(theme), font, notes)
