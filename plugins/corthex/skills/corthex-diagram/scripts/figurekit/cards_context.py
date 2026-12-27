"""A shared layout for a system context map and all its narration frames."""
from collections import defaultdict
import math

from .blocks import draw_blocks, draw_card, measure_blocks, measure_card
from .draw import Canvas, footer_bottom, footer_width, header_width, label_space
from .icons import ICONS
from .legacy import EXAMPLE_FIELDS, MARKS, context_semantics, example_items, gap as evidence_gap
from .route import Link, Port, Rect, route
from .spec import (COMMON_OPTIONAL, OBJECTS, WidthError, array, boolean, choice, error, failed,
                   identifier, integer, record, string)
from .theme import ROLES, WIDTHS
from .widths import text_width


def _validate(data, findings):
    marks = {**EXAMPLE_FIELDS, "verified": MARKS["verified"], "gap": boolean}
    record(data, "spec", findings, {"form": choice("context"), "title": string, "caption": string,
                                   "system": lambda value: isinstance(value, dict),
                                   "actors": OBJECTS, "flows": OBJECTS},
           {**COMMON_OPTIONAL, "summary": string})
    if "icon" in data and not choice(*ICONS)(data["icon"]):
        error(findings, "T1", "spec.icon", "use a listed line icon")
    if failed(findings):
        return
    record(data["system"], "system", findings, {"label": string},
           {**EXAMPLE_FIELDS, "sub": string, "steps": array(lambda item: isinstance(item, dict)),
            "icon": choice(*ICONS)})
    if array(lambda item: isinstance(item, dict))(data["system"].get("steps", [])):
        for i, step in enumerate(data["system"].get("steps", ())):
            record(step, "system.steps[{}]".format(i), findings,
                   {"id": identifier, "label": string, "role": choice(*ROLES)}, EXAMPLE_FIELDS)
    for i, actor in enumerate(data["actors"]):
        record(actor, "actors[{}]".format(i), findings,
               {"id": identifier, "label": string, "sub": string, "role": choice(*ROLES),
                "side": choice("in", "out"), "row": lambda value: integer(value) and value > 0},
               {**marks, "outside": boolean, "icon": choice(*ICONS)})
    for i, flow in enumerate(data["flows"]):
        record(flow, "flows[{}]".format(i), findings,
               {"id": identifier, "actor": identifier, "direction": choice("in", "out"), "label": string},
               {**marks, "async": boolean, "step": identifier, "note": string})
    if not failed(findings):
        context_semantics(data, findings)


def _example_label(item, ko):
    suffix = " (예시)" if ko else " (example)"
    label = item["label"]
    return label.rstrip()+suffix if item.get("example") is True and not label.rstrip().endswith(suffix) else label


def _alternatives(data, findings):
    ko = data.get("lang") == "ko"
    notes = []
    for where, item in example_items(data):
        alternative = item.get("alternative", "").strip()
        if "example" in item and type(item["example"]) is not bool:
            error(findings, "T14", where, "use a boolean example flag", "warn")
        elif item.get("example") is True:
            if len(alternative.splitlines()) != 1:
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
        exchanges = defaultdict(list)
        for flow in data["flows"]:
            exchanges[flow["actor"]].append(flow)
        self.cards, sizing = {}, {}
        for i, actor in enumerate(data["actors"]):
            id = actor["id"]
            calls = sorted(exchanges[id], key=lambda flow: flow["direction"] != actor["side"])
            blocks = []
            external = actor.get("outside", actor["role"] in ("system", "ai"))
            if external:
                blocks.append({"type": "chips", "items": [{"label": "바깥" if ko else "Outside", "tone": "off"}]})
            blocks.append({"type": "rows", "items": [
                {"id": flow["id"], "label": self.flow_labels[flow["id"]]} for flow in calls]})
            card = {"id": id, "label": _example_label(actor, ko), "role": actor["role"], "sub": actor["sub"],
                    "tone": {"person": "orange", "ai": "violet", "automatic": "green", "system": "blue"}[actor["role"]],
                    "blocks": blocks}
            if "icon" in actor:
                card["icon"] = actor["icon"]
            self.cards[id] = dict(card, outside=external, gap=evidence_gap(actor))
            sizing[id] = measure_card(card, t, lang=lang, min_width=216, where="actors[{}]".format(i))
        widths = [max((sizing[id].min_width for id, actor in self.actors.items() if actor["side"] == side),
                      default=216) for side in ("in", "out")]
        channels = [90, 90]
        for i, flow in enumerate(data["flows"]):
            label = label_space(t, self.flow_labels[flow["id"]])
            index = int(self.actors[flow["actor"]]["side"] == "out")
            need = label.width+2*(max(t["arrow_length"], t["wire_radius"])+label.visible)+4
            channels[index] = max(channels[index], need)
            if need > 350:
                raise WidthError("flows[{}].label is too long for a context exchange".format(i))
        system = data["system"]
        system_id = "context-system"
        while system_id in self.actors:
            system_id += "-center"
        self.system = dict(id=system_id, label=_example_label(system, ko), role="system",
                           icon=system.get("icon", "server"), tone="blue")
        if "sub" in system:
            self.system["sub"] = system["sub"]
        self.legend = [("pass", "교환" if ko else "Exchange")]
        if any(flow.get("async") for flow in data["flows"]):
            self.legend.append(("grade", "비동기" if ko else "Asynchronous"))
        if any(evidence_gap(flow) or evidence_gap(self.actors[flow["actor"]]) for flow in data["flows"]):
            self.legend.append(("block", "확인 필요" if ko else "Unverified"))
        margin = t["margin"]
        base = measure_card(self.system, t, lang=lang, min_width=270, where="system")
        need = max(2*margin+sum(widths)+sum(channels)+base.min_width,
                   footer_width(self.data, t, self.legend), header_width(self.data, t))
        self.width = next((width for width in WIDTHS if width >= need), None)
        if self.width is None:
            raise WidthError("actors and exchange labels exceed the maximum context width; shorten the labels")
        typical = (self.width-(2*margin+sum(widths)+sum(channels)+base.min_width))/3
        left_w, right_w = (width+typical for width in widths)
        central_w = base.min_width+typical
        x = (margin, self.width-margin-right_w)
        cx = margin+left_w+channels[0]
        self.layouts, self.rects = {}, {}
        base_y = t["content_top"]+32
        y = base_y
        for row in sorted({actor["row"] for actor in self.actors.values()}):
            placed = []
            for id, actor in self.actors.items():
                if actor["row"] != row:
                    continue
                side = int(actor["side"] == "out")
                width = (left_w, right_w)[side]
                layout = measure_card(dict(self.cards[id], gap=False, outside=False), t, width, lang=lang,
                                      min_width=216, where="actor")
                self.layouts[id] = layout
                placed.append((id, layout, x[side]))
            height = max(layout.height for _, layout, _ in placed)
            for id, layout, start in placed:
                top = y+(height-layout.height)/2
                self.rects[id] = Rect(start, top, start+layout.width, top+layout.height)
            y += height+24
        self.center = measure_card(self.system, t, central_w, lang=lang, min_width=270, where="system")
        self.steps = []
        for i, step in enumerate(system.get("steps", ())):
            en, kr, tone = ROLES[step["role"]]
            row = {"label": _example_label(step, ko), "values": [{"label": kr if ko else en, "tone": tone}]}
            content = measure_blocks([{"type": "rows", "items": [row]}], t, central_w-80,
                                     where="system.steps[{}]".format(i))
            self.steps.append((step["id"], content))
        need_height = self.center.height+sum(content.height+18 for _, content in self.steps)+12
        self.bottom = max(y-24, base_y+need_height)
        self.central = Rect(cx, base_y, cx+central_w, self.bottom)
        self.footer_y = self.bottom+52+len(alternatives)*21
        self.height = math.ceil(self.footer_y+footer_bottom(t))
        room = self.width-2*margin
        for i, flow in enumerate(data["flows"]):
            if text_width(flow.get("note", ""), t["body_size"]) > room:
                raise WidthError("flows[{}].note exceeds its available width; shorten the narration".format(i))
        for where, note in alternatives:
            if text_width(note, t["source_size"]) > room:
                raise WidthError(where+".alternative exceeds its available width")
        self.heading_centers = (x[0]+left_w/2, x[1]+right_w/2)
        self.heading_y = base_y-18

        links = []
        for flow in data["flows"]:
            id, actor_id = flow["id"], flow["actor"]
            card = self.rects[actor_id]
            abs_y = card.top+self.layouts[actor_id].ports[id]
            side = self.actors[actor_id]["side"]
            edge = Port(actor_id, ("right" if side == "in" else "left",), abs_y-card.top)
            core = Port(system_id, ("left" if side == "in" else "right",), abs_y-self.central.top)
            a, b = (edge, core) if flow["direction"] == "in" else (core, edge)
            links.append(Link(id, a, b, label_space(t, self.flow_labels[id])))
        bounds = {**self.rects, system_id: self.central}
        self.wires = route(bounds, links, bounds=Rect(28, base_y-8, self.width-28, self.bottom+16),
                           radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"])

    def frame(self, focus):
        """Paint a focused view with the recap's original positions."""
        t = self.theme
        data = self.data
        note = focus.get("note", "") if focus else ""
        desc = " ".join([data["caption"], *(message for _, message in self.alternatives), note]).strip()
        canvas = Canvas(dict(data, caption=desc), t, self.width, self.height, self.font)
        for x, label in zip(self.heading_centers, ("입력", "출력") if self.ko else ("Inputs", "Outputs")):
            canvas.text(x, self.heading_y, label, weight=600, anchor="middle", fill=t["on_background"])
        draw_card(canvas, self.central, self.system, self.center, center_empty=not self.steps)
        padding = 12
        inner = self.central.width-2*padding
        step_need = sum(content.height+18 for _, content in self.steps)
        spare = max(0, self.central.height-self.center.height-step_need-12)
        extra = spare/len(self.steps) if self.steps else 0
        top = self.central.top+self.center.height+2
        for i, (id, layout) in enumerate(self.steps):
            left, height = self.central.left+padding, layout.height+8+extra
            rect = Rect(left, top, left+inner, top+height)
            if focus and focus.get("step") == id:
                canvas.rect(rect, t["key_row"], t["wire"]["key"][0], radius=7)
            else:
                canvas.inner(rect)
            canvas.number(left+9, top+height/2-12, i+1)
            start = left+42
            body = top+(height-layout.height)/2
            draw_blocks(canvas, Rect(start, body, start+layout.width, body+layout.height), layout)
            top += height+10
        for id, card in self.cards.items():
            box = self.rects[id]
            draw_card(canvas, box, card, self.layouts[id])
            if focus and focus["actor"] == id:
                canvas.rect(box, "none", t["wire"]["key"][0], 1.6, t["card_radius"],
                            dash=t["outside_dash"] if card.get("outside") else None)
        for flow in data["flows"]:
            wire = self.wires[flow["id"]]
            gap = evidence_gap(flow)
            kind = "key" if focus and focus["id"] == flow["id"] else (
                "block" if gap else "grade" if flow.get("async") else "pass")
            dash = "5 3 1 3" if gap and flow.get("async") else "2 4" if gap else "5 4" if flow.get("async") else None
            canvas.wire(flow["id"], wire.points, kind, dash=dash)
            canvas.wire_label(flow["id"], wire.label, self.flow_labels[flow["id"]], kind)
        for i, (where, alternative) in enumerate(self.alternatives):
            canvas.text(t["margin"], self.bottom+28+21*i, alternative, size=t["source_size"], fill=t["on_background"],
                        where=where+".alternative", layer="labels")
        canvas.text(self.width/2, self.bottom+31+len(self.alternatives)*21, note,
                    anchor="middle", weight=600, fill=t["on_background"], layer="labels")
        canvas.footer(self.footer_y, self.legend)
        return canvas

    def svg(self):
        return self.frame(None).svg()


def context(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    notes = _alternatives(data, findings)
    return None if failed(findings) else ContextFigure(data, theme, font, notes)
