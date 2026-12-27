"""Project stage panels with one continuous sequence across row wraps."""
from .blocks import draw_card, measure_card
from .draw import pill_width
from .flow_layout import (CARD_FIELDS, Edge, accent_cards, channel_ports, draw_flow, flow_header,
                          flow_legend, grid_for, make_link, measured_cards, object_record, word)
from .icons import ICONS
from .route import Grid, Rect, Routed, corners
from .spec import LayoutError, array, boolean, choice, error, failed, form_fields, identifier, integer, record, string, unique
from .theme import BADGE_NAME_GAP, SMALL_PILL_HEIGHT, SMALL_PILL_SIZE
from .widths import text_width


CADENCE = {"once": ("Once per project", "프로젝트마다 한 번", "info"),
           "repeat": ("Per feature", "기능마다 되풀이", "ok")}
STATUS = {"done": ("Done", "끝남", "ok"), "current": ("Current", "지금", "key"),
          "remaining": ("Remaining", "남음", "off")}
STAGE_ICONS = {
    "brief": "file", "domain": "shapes", "requirements": "list", "user-flow": "user",
    "service-flow": "branch", "wireframe": "window", "functional-spec": "book", "erd": "db",
    "api": "link", "integration": "merge", "wbs": "calendar", "mockup": "pen",
    "development": "code", "qa": "shield", "presentation": "play",
}
PANEL_HEADER = 58
PANEL_INSET = 24
GROUP_GAP = 28
ROW_GAP = 48
MAX_GROUPS = 6
MAX_STAGES = 48


def _validate(data, findings):
    form_fields(data, findings, {"groups": array(object_record, 1)}, {"checkpoint": boolean})
    if failed(findings):
        return
    if len(data["groups"]) > MAX_GROUPS:
        error(findings, "T3", "groups", word(data, "use at most {} groups; split the figure",
                                            "그룹은 최대 {}개까지 넣고 그림을 나누세요").format(MAX_GROUPS))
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
                    "status": choice(*STATUS), "checkpoint": boolean, "accent": boolean})
            if "creates" in stage and array(identifier)(stage["creates"]):
                unique(stage["creates"], findings, "{}.stages[{}].creates".format(where, j))
            stages.append(stage)
    if failed(findings):
        return
    if len(stages) > MAX_STAGES:
        error(findings, "T3", "groups[].stages", word(data, "use at most {} stages total; split the figure",
                                                    "단계는 모두 {}개까지 넣고 그림을 나누세요").format(MAX_STAGES))
    unique([group["id"] for group in data["groups"]], findings, "groups")
    unique([stage["id"] for stage in stages], findings, "stages")
    if "icon" in data and data["icon"] not in ICONS:
        error(findings, "T1", "spec.icon", "use an available icon")


def _card(data, stage, checkpoint, keys):
    blocks = []
    if "documents" in stage:
        blocks.extend([{"type": "heading", "label": word(data, "Outputs", "산출물")},
                       {"type": "list", "items": stage["documents"], "inset_extra": 0}])
    chips = [{"label": value, "tone": "info"} for value in stage.get("creates", ())]
    if "status" in stage:
        en, ko, tone = STATUS[stage["status"]]
        chips.append({"label": word(data, en, ko), "tone": tone})
    if chips:
        blocks.append({"type": "chips", "items": chips})
    review = stage.get("checkpoint", checkpoint)
    badge = None
    if review != checkpoint:
        label = word(data, "Human review", "사람 확인") if review else word(data, "No checkpoint", "확인 없음")
        badge = {"label": label, "tone": "off"}
    stage_key = stage.get("stage_key", "")
    return {**stage, "sub": stage.get("stage_key", ""), "blocks": blocks, "badge": badge,
            "icon": stage.get("icon", STAGE_ICONS.get(stage_key, "box" if stage_key else None)),
            "inline_icon": True, "key": stage["id"] in keys}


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


def _panels(data, theme, grid, groups):
    boxes, panels, titles = {}, [], []
    left = theme["margin"]
    for i, group in enumerate(groups):
        ids = [stage["id"] for stage in group["stages"]]
        offset = i*(PANEL_HEADER+PANEL_INSET+GROUP_GAP-ROW_GAP)
        for id in ids:
            box = grid.boxes[id]
            boxes[id] = Rect(box.left, box.top+offset, box.right, box.bottom+offset)
        top = min(boxes[id].top for id in ids)-PANEL_HEADER
        bottom = max(boxes[id].bottom for id in ids)+PANEL_INSET
        panel = Rect(left, top, grid.width-left, bottom)
        panels.append(panel)
        en, ko, tone = CADENCE[group["cadence"]]
        badge = word(data, en, ko)
        width = text_width(group["label"], theme["name_size"], 600)+BADGE_NAME_GAP
        width += pill_width(theme, badge, SMALL_PILL_SIZE, 600, reserve=True)
        start = panel.left+PANEL_INSET
        title = Rect(start, top+13, start+width, top+35)
        titles.append((title, group["label"], badge, tone))
    return (Grid(boxes, grid.width, panels[-1].bottom, grid.tracks_x, grid.tracks_y), panels, titles)


def _stage_routes(grid, panels, titles, groups, edges, positions, keys, theme):
    group_index = {stage["id"]: i for i, group in enumerate(groups) for stage in group["stages"]}
    # The inset beside the cards is clear on every row. Between panels use it
    # to pass the next group's heading before turning down to its first card.
    right_track = grid.width-theme["margin"]-PANEL_INSET/2
    routes = {}
    for edge in edges:
        start, end = (grid.boxes[id].expand(theme["key_radius"] if id in keys else 0)
                      for id in (edge.source, edge.target))
        first, last = group_index[edge.source], group_index[edge.target]
        if positions[edge.source][1] == positions[edge.target][1]:
            a, b = (start.right, end.left) if start.left < end.left else (start.left, end.right)
            points = ((a, start.center[1]), (b, end.center[1]))
        elif first == last or (start.center[0] == end.center[0]
                               and end.center[0] > titles[last][0].right+12):
            points = ((start.center[0], start.bottom), (end.center[0], end.top))
        else:
            above_heading = (panels[first].bottom+panels[last].top)/2
            below_heading = panels[last].top+PANEL_HEADER-14
            points = ((start.center[0], start.bottom), (start.center[0], above_heading),
                      (right_track, above_heading), (right_track, below_heading),
                      (end.center[0], below_heading), (end.center[0], end.top))
        routes[edge.id] = Routed(tuple(corners(points)))
    return routes


def project_stages(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    data = flow_header(data, "calendar")
    groups = data["groups"]
    stages = [stage for group in groups for stage in group["stages"]]
    keys = accent_cards(stages, findings, "stages")
    if failed(findings):
        return None
    checkpoint = data.get("checkpoint", all(stage.get("checkpoint") for stage in stages))
    if checkpoint:
        label = word(data, "Human review at each stage", "단계마다 사람 확인")
        if data.get("tag") and data["tag"] != label:
            label = data["tag"]+" · "+label
        data = {**data, "tag": label}
    cards = {stage["id"]: _card(data, stage, checkpoint, keys) for stage in stages}
    edges = [Edge("next-{}".format(i+1), a, b, "key") for i, (a, b) in enumerate(zip(cards, list(cards)[1:]))]
    legend = flow_legend(data, edges, {"key": ("Stage order", "단계 순서")})
    options = {"margin": theme["margin"]+PANEL_INSET, "top": theme["content_top"]+PANEL_HEADER,
               "row_gap": ROW_GAP, "column_gap": 44, "equal_height": True}
    for columns in range(min(max(len(group["stages"]) for group in groups), 4), 0, -1):
        positions = _seats(groups, columns)
        _, cells = measured_cards(data, theme, list(cards.values()), positions, "stages",
                                  minimum=200, equal_width=True)
        links = [make_link(e, channel_ports(e, positions) if positions[e.source][1] == positions[e.target][1]
                           else (("bottom",), ("top",)), theme) for e in edges]
        try:
            initial = grid_for(data, theme, cells, links, legend, spread=None, **options)
            width = next(iter(initial.boxes.values())).width
            layouts, cells = measured_cards(data, theme, list(cards.values()), positions, "stages", width=width)
            grid = grid_for(data, theme, cells, links, legend, spread=0, **options)
            break
        except LayoutError:
            if columns == 1:
                raise
    grid, panels, titles = _panels(data, theme, grid, groups)
    routes = _stage_routes(grid, panels, titles, groups, edges, positions, keys, theme)

    def paint(canvas, id, box):
        card, layout = cards[id], layouts[id]
        extra = box.height-layout.height
        if "documents" in card and extra > .01:
            blocks = list(card["blocks"])
            blocks[1] = {**blocks[1], "inset_extra": extra}
            card = {**card, "blocks": blocks}
            layout = measure_card(card, theme, box.width, lang=data.get("lang", "en"), single_line=True)
        draw_card(canvas, box, card, layout, center_empty=False)

    def paint_panels(canvas):
        for where, (title, label, badge, tone) in enumerate(titles):
            x, y = title.left, title.center[1]
            width = canvas.pill(x, y, badge, tone, size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT, weight=600)
            label_x = x+width+BADGE_NAME_GAP
            canvas.text(label_x, y, label, size=theme["name_size"], weight=600,
                        fill=theme["on_background"], limit=grid.width-theme["margin"]-label_x-PANEL_INSET,
                        where="groups[{}].label".format(where))

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint, panels=panels,
                     paint_panels=paint_panels, routes=routes)
