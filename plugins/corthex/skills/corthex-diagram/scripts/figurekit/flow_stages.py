"""Project stage panels with one continuous sequence across row wraps."""
from .blocks import draw_card
from .draw import pill_width
from .flow_layout import (CARD_FIELDS, Edge, align_level_links, channel_ports, draw_flow, flow_header,
                          flow_legend, grid_for, make_link, measured_cards, object_record, word)
from .icons import ICONS
from .route import Grid, Rect
from .spec import LayoutError, array, boolean, choice, error, failed, form_fields, identifier, integer, record, string, unique
from .widths import text_width


CADENCE = {"once": ("Once per project", "프로젝트마다 한 번", "info"),
           "repeat": ("Per feature", "기능마다 되풀이", "ok")}
STATUS = {"done": ("Done", "끝남", "ok"), "current": ("Current", "지금", "key"),
          "remaining": ("Remaining", "남음", "off")}
PANEL_HEADER = 54
PANEL_INSET = 24
GROUP_GAP = 22


def _validate(data, findings):
    form_fields(data, findings, {"groups": array(object_record, 1)})
    if failed(findings):
        return
    stages = []
    for i, group in enumerate(data["groups"]):
        where = "groups[{}]".format(i)
        record(group, where, findings, {"id": identifier, "label": string, "cadence": choice(*CADENCE),
                                        "stages": array(object_record, 1)})
        for j, stage in enumerate(group["stages"] if array(object_record)(group.get("stages")) else ()):
            record(stage, "{}.stages[{}]".format(where, j), findings,
                   {"id": identifier, "label": string, "number": integer},
                   {**{field: CARD_FIELDS[field] for field in ("icon", "tone", "role")},
                    "stage_key": identifier, "documents": array(string, 1), "creates": array(identifier, 1),
                    "status": choice(*STATUS), "checkpoint": boolean})
            if "creates" in stage and array(identifier)(stage["creates"]):
                unique(stage["creates"], findings, "{}.stages[{}].creates".format(where, j))
            stages.append(stage)
    if failed(findings):
        return
    unique([group["id"] for group in data["groups"]], findings, "groups")
    unique([stage["id"] for stage in stages], findings, "stages")
    if "icon" in data and data["icon"] not in ICONS:
        error(findings, "T1", "spec.icon", "use an available icon")


def _card(data, stage):
    blocks = []
    if "documents" in stage:
        blocks.extend([{"type": "heading", "label": word(data, "Outputs", "산출물")},
                       {"type": "list", "items": stage["documents"]}])
    chips = [{"label": value, "tone": "info"} for value in stage.get("creates", ())]
    if "status" in stage:
        en, ko, tone = STATUS[stage["status"]]
        chips.append({"label": word(data, en, ko), "tone": tone})
    if chips:
        blocks.append({"type": "chips", "items": chips})
    badge = {"label": word(data, "Human review", "사람 확인"), "tone": "off"} if stage.get("checkpoint") else None
    return {**stage, "sub": stage.get("stage_key", ""), "blocks": blocks, "badge": badge,
            "key": stage.get("status") == "current"}


def _seats(groups, columns):
    positions, row, reverse = {}, 0, False
    for group in groups:
        stages = group["stages"]
        for start in range(0, len(stages), columns):
            for col, stage in enumerate(stages[start:start+columns]):
                positions[stage["id"]] = (columns-1-col if reverse else col, row)
            row += 1
            reverse = not reverse
    return positions


def _panels(data, theme, grid, groups, layouts, cards):
    boxes, panels, titles = {}, [], []
    left = theme["margin"]
    for i, group in enumerate(groups):
        ids = [stage["id"] for stage in group["stages"]]
        offset = i*(PANEL_HEADER+PANEL_INSET+GROUP_GAP-48)
        for id in ids:
            box = grid.boxes[id]
            height = box.height
            if cards[id]["blocks"] and height-layouts[id].height > 32:
                height = layouts[id].height
            boxes[id] = Rect(box.left, box.top+offset, box.right, box.top+offset+height)
        top = min(boxes[id].top for id in ids)-PANEL_HEADER
        bottom = max(boxes[id].bottom for id in ids)+PANEL_INSET
        panel = Rect(left, top, grid.width-left, bottom)
        panels.append(panel)
        en, ko, tone = CADENCE[group["cadence"]]
        badge = word(data, en, ko)
        width = text_width(group["label"], theme["name_size"], 600)+12
        width += pill_width(theme, badge, 11, 600, reserve=True)
        start = panel.left+PANEL_INSET
        title = Rect(start, top+13, start+width, top+35)
        titles.append((title, group["label"], badge, tone))
    return (Grid(boxes, grid.width, panels[-1].bottom, grid.tracks_x, grid.tracks_y), panels, titles)


def project_stages(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    data = flow_header(data, "calendar")
    groups = data["groups"]
    cards = {stage["id"]: _card(data, stage) for group in groups for stage in group["stages"]}
    edges = [Edge("next-{}".format(i+1), a, b, "key") for i, (a, b) in enumerate(zip(cards, list(cards)[1:]))]
    keys = {id for id, card in cards.items() if card["key"]}
    legend = flow_legend(data, edges, {"key": ("Stage order", "단계 순서")})
    for columns in range(min(max(len(group["stages"]) for group in groups), 4), 0, -1):
        positions = _seats(groups, columns)
        layouts, cells = measured_cards(data, theme, list(cards.values()), positions, "stages", minimum=200)
        links = [make_link(e, channel_ports(e, positions) if positions[e.source][1] == positions[e.target][1]
                           else (("bottom",), ("top",)), theme) for e in edges]
        try:
            grid = grid_for(data, theme, cells, links, legend, margin=theme["margin"]+PANEL_INSET,
                            top=theme["content_top"]+PANEL_HEADER, row_gap=48, column_gap=44,
                            equal_height=True, spread=0)
            break
        except LayoutError:
            if columns == 1:
                raise
    grid, panels, titles = _panels(data, theme, grid, groups, layouts, cards)
    links = align_level_links(grid, links, positions, keys, theme)

    def paint(canvas, id, box):
        draw_card(canvas, box, cards[id], layouts[id], center_content=not cards[id]["blocks"])

    def paint_panels(canvas):
        for where, (title, label, badge, tone) in enumerate(titles):
            x, y = title.left, title.center[1]
            width = canvas.pill(x, y, badge, tone, size=11, height=19, weight=600)
            canvas.text(x+width+12, y, label, size=theme["name_size"], weight=600,
                        fill=theme["on_background"], limit=grid.width-theme["margin"]-x-width-36,
                        where="groups[{}].label".format(where))

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint, panels=panels,
                     obstacles=[title for title, *_ in titles], paint_panels=paint_panels)
