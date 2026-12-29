"""Project stage panels ordered along a single vertical rail."""
from dataclasses import dataclass, replace
import math
import re
from typing import Optional

from .blocks import BlockLayout, draw_blocks, measure_blocks
from .draw import Canvas, connector_legend, footer_bottom, number_width, pill_width, readable_header, wrap_legend
from .flow_layout import CARD_FIELDS, accent_cards, flow_header, object_record, word
from .planning import fit_plan, page_height
from .route import Rect
from .spec import (LayoutError, WidthError, array, boolean, choice, error, failed, form_fields,
                   identifier, integer, record, string, unique)
from .theme import ROLE_ICONS, ROLES
from .widths import fit_lines, text_width, wrap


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
PANEL_INSET = 14
GROUP_GAP = 15
ROW_GAP = 9
MAX_PAGE_STAGES = 7
ICON_SIZE = 20
COLUMN_GAP = 15
OUTPUT_LEADING = 20
MAX_GROUPS = 6
MAX_STAGES = 48


def _validate(data, findings):
    form_fields(data, findings, {"groups": array(object_record, 1)}, {"checkpoint": boolean},
                legend_kinds=("key",))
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
                    "stage_key": identifier, "documents": array(string), "creates": array(identifier),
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


@dataclass(frozen=True)
class StageCard:
    stage: dict
    where: str
    icon: str
    title: list
    subtitle: str
    documents: list
    badges: Optional[BlockLayout]
    height: float


@dataclass(frozen=True)
class StageGroup:
    where: str
    title: list
    cadence: tuple
    stages: list

    @property
    def header(self):
        return 28 + 20*len(self.title)

    @property
    def height(self):
        return self.header+sum(card.height+ROW_GAP for card in self.stages)-ROW_GAP+PANEL_INSET


def _stage_badges(data, stage, checkpoint):
    badges = [{"label": prefix, "tone": "info"} for prefix in stage.get("creates", ())]
    if "status" in stage:
        en, ko, tone = STATUS[stage["status"]]
        badges.append({"label": word(data, en, ko), "tone": tone})
    if "role" in stage:
        en, ko, tone = ROLES[stage["role"]]
        badges.append({"label": word(data, en, ko), "tone": tone})
    review = stage.get("checkpoint", checkpoint)
    if review != checkpoint:
        label = word(data, "Human review", "사람 확인") if review else word(data, "No checkpoint", "확인 없음")
        badges.append({"label": label, "tone": "off"})
    return badges


def _path_parts(value):
    return re.findall(r"[^/\\]+[/\\]*|[/\\]+", value)


def _document_lines(value, width, where):
    """Keep paths intact on one line when possible, or break after separators."""
    lines = wrap(value, 14, width)
    if all(text_width(line, 14) <= width+.01 for line in lines):
        return lines
    lines, line = [], ""
    for part in _path_parts(value):
        if text_width(part, 14) > width+.01:
            raise WidthError(where+" has a path component too wide for the card; shorten the output name")
        if line and text_width(line+part, 14) > width+.01:
            lines.append(line)
            line = ""
        line += part
    return lines+[line]


def _stage_title_width(stage, theme):
    """Find the smallest usable identity column, including the icon gutter."""
    size = theme["name_size"]
    words = stage["label"].split()
    minimum = max(text_width(stage.get("stage_key", ""), theme["detail_size"]),
                  *(text_width(part, size, 600) for part in words))
    return 28+minimum


def _stage_columns(theme, width, stages, badges):
    widths = [[pill_width(theme, badge["label"], theme["chip_size"], reserve=True) for badge in row]
              for row in badges]
    badge_min = max((max(row, default=0) for row in widths), default=0)
    badge_full = max((sum(row)+theme["pill_gap"]*max(0, len(row)-1) for row in widths), default=0)
    title_min = max(_stage_title_width(stage, theme) for stage in stages)
    docs = [doc for stage in stages for doc in stage.get("documents", ())]
    doc_min = (19+max(min(max(text_width(w, 14) for w in doc.split()),
                          max(text_width(p, 14) for p in _path_parts(doc))) for doc in docs)) if docs else 0
    if docs:
        doc_min = max(126, doc_min)
    columns = 1+bool(docs)+bool(badge_min)
    usable = width-COLUMN_GAP*(columns-1)
    if title_min+doc_min+badge_min > usable:
        raise WidthError("groups[].stages: shorten a stage name, output path component or ID to fit the card")
    badge_room = min(usable-title_min-doc_min, max(badge_min, min(150, badge_full)))
    identity = (max(title_min, min(150, usable-badge_room-doc_min)) if docs else usable-badge_room)
    return identity, usable-identity-badge_room, badge_room


def _measure_stage(stage, where, theme, widths, badges):
    title_width, doc_width, badge_width = widths
    subtitle = stage.get("stage_key", "")
    title = fit_lines(stage["label"], theme["name_size"], title_width-28, 600, where=where+".label")
    documents = [_document_lines(value, doc_width-19, "{}.documents[{}]".format(where, i))
                 for i, value in enumerate(stage.get("documents", ()))]
    chips = measure_blocks([{"type": "chips", "items": badges}], theme, badge_width,
                           where=where+".badges") if badges else None
    identity_height = 20*len(title)+17*bool(subtitle)
    height = max(52, 12+max(identity_height, OUTPUT_LEADING*sum(map(len, documents)), chips.height if chips else 0))
    icon = stage.get("icon") or STAGE_ICONS.get(subtitle) or ROLE_ICONS.get(stage.get("role"))
    if not icon and (subtitle or stage.get("tone")):
        icon = "box"
    return StageCard(stage, where, icon, title, subtitle, documents, chips, height)


def _stage_groups(data, theme, card_width, checkpoint):
    stages = [stage for group in data["groups"] for stage in group["stages"]]
    badges = [_stage_badges(data, stage, checkpoint) for stage in stages]
    widths = _stage_columns(theme, card_width-2*PANEL_INSET, stages, badges)
    chips = iter(badges)
    groups = []
    for i, group in enumerate(data["groups"]):
        where = "groups[{}]".format(i)
        en, ko, tone = CADENCE[group["cadence"]]
        label = word(data, en, ko)
        badge = pill_width(theme, label, theme["chip_size"], 600, reserve=True)
        title = fit_lines(group["label"], theme["name_size"], card_width-badge-10, 600, where=where+".label")
        cards = [_measure_stage(stage, "{}.stages[{}]".format(where, j), theme, widths, next(chips))
                 for j, stage in enumerate(group["stages"])]
        groups.append(StageGroup(where, title, (label, tone), cards))
    return groups, widths


def _stage_pages(groups, room):
    """Use the fewest balanced pieces of each group that fit the slide."""
    chunks = []
    for group in groups:
        count = len(group.stages)
        for parts in range(math.ceil(count/MAX_PAGE_STAGES), count+1):
            size, extra = divmod(count, parts)
            pieces, start = [], 0
            for i in range(parts):
                end = start+size+(i < extra)
                pieces.append(replace(group, stages=group.stages[start:end]))
                start = end
            if all(piece.height <= room for piece in pieces):
                chunks.extend(pieces)
                break
        else:
            card = max(group.stages, key=lambda item: item.height)
            raise LayoutError(card.where+" is too tall for a slide; shorten the group or limit the card's outputs")
    pages, page = [], []
    used_height = used_stages = 0
    for group in chunks:
        count = len(group.stages)
        if page and (used_stages+count > MAX_PAGE_STAGES or used_height+GROUP_GAP+group.height > room):
            pages.append(page)
            page, used_height, used_stages = [], 0, 0
        used_height += group.height+(GROUP_GAP if page else 0)
        used_stages += count
        page.append(group)
    return pages+[page]


def _stage_card(canvas, box, card, widths, accent):
    t = canvas.theme
    canvas.card(box, id=card.stage["id"], key=accent)
    x, cy = box.left+PANEL_INSET, box.center[1]
    identity_height = 20*len(card.title)+17*bool(card.subtitle)
    title_y = cy-identity_height/2+10
    if card.icon:
        canvas.badge(card.icon, x, title_y-ICON_SIZE/2, card.stage.get("tone", "gray"), size=ICON_SIZE)
    for i, text in enumerate(card.title):
        canvas.text(x+28, title_y+20*i, text, size=t["name_size"], weight=600, where=card.where+".label")
    if card.subtitle:
        canvas.text(x+28, title_y+20*len(card.title)-1, card.subtitle,
                    size=t["detail_size"], fill=t["sub"], where=card.where+".stage_key")
    x += widths[0]+COLUMN_GAP
    y = cy-OUTPUT_LEADING*(sum(map(len, card.documents))-1)/2
    for lines in card.documents:
        canvas.icon("file", x, y-7, 14, stroke=t["sub"])
        for line in lines:
            canvas.text(x+19, y, line, size=14, where=card.where+".documents")
            y += OUTPUT_LEADING
    if card.badges:
        right = box.right-PANEL_INSET
        top = cy-card.badges.height/2
        draw_blocks(canvas, Rect(right-widths[2], top, right, top+card.badges.height), card.badges)


def _legend(data, theme, width, groups):
    count = sum(len(group.stages) for group in groups)
    files = any(card.documents for group in groups for card in group.stages)
    legend = connector_legend(data, ["key"] if count > 1 else (),
                              {"key": word(data, "Stage order", "단계 순서")},
                              extra=[("file", word(data, "Output", "산출물"))] if files else ())
    return wrap_legend(data, theme, width, legend.items, wrap_labels=legend.wrap_labels, source_on_last=True)


def _legend_sample(canvas, x, y, kind):
    if kind != "file":
        return canvas.legend_wire(x, y, kind)
    t = canvas.theme
    canvas.icon("file", x+(t["legend_sample"]-15)/2, y-7.5, 15, stroke=t["on_background"], layer="labels")
    return x+t["legend_sample"]+t["legend_label_gap"]


def _stage_footer(theme, rows):
    return 22+footer_bottom(theme)+(len(rows)-1)*theme["legend_row_gap"]


def _stage_paint(data, theme, font, width, groups, widths, rail, rows, keys):
    margin, top = theme["margin"], theme["content_top"]
    card_left, rail_center = rail
    right = width-margin
    bottom = top+sum(group.height for group in groups)+GROUP_GAP*(len(groups)-1)
    height = page_height(theme) if theme["name"] == "stage" and theme["page"] else bottom+_stage_footer(theme, rows)
    canvas = Canvas(data, theme, width, height, font)
    previous, link_no = None, 0
    for group in groups:
        canvas.panel(Rect(margin, top, right, top+group.height))
        cy = top+24
        for i, text in enumerate(group.title):
            canvas.text(card_left, cy+20*i, text, size=theme["name_size"], weight=600,
                        fill=theme["on_background"], where=group.where+".label")
        name_width = text_width(group.title[0], theme["name_size"], 600)
        label, tone = group.cadence
        canvas.pill(card_left+name_width+10, cy, label, tone, size=theme["chip_size"], weight=600, height=21)
        y = top+group.header
        for card in group.stages:
            box = Rect(card_left, y, right-PANEL_INSET, y+card.height)
            number = card.stage["number"]
            side, cy = number_width(number), box.center[1]
            badge_top, badge_left = cy-side/2, rail_center-side/2
            key = card.stage["id"] in keys
            if previous is not None:
                link_no += 1
                canvas.wire("next-{}".format(link_no), ((rail_center, previous), (rail_center, badge_top)),
                            "key", start=False, layer="under")
            canvas.number(badge_left, badge_top, number, tone="key" if key else None)
            _stage_card(canvas, box, card, widths, key)
            previous = cy+side/2
            y = box.bottom+ROW_GAP
        top += group.height+GROUP_GAP
    canvas.footer(bottom+22, rows=rows, sample=_legend_sample, source_on_last=True)
    return canvas


def project_stages(data, findings, theme, font, *, pages=False):
    _validate(data, findings)
    if failed(findings):
        return None
    data = flow_header(data, "calendar")
    stages = [stage for group in data["groups"] for stage in group["stages"]]
    keys = accent_cards(stages, findings, "stages")
    if failed(findings):
        return None
    checkpoint = data.get("checkpoint", all(stage.get("checkpoint") for stage in stages))
    if checkpoint:
        label = word(data, "Human review at each stage", "단계마다 사람 확인")
        tag = data.get("tag")
        data = dict(data, tag=tag+" · "+label if tag and tag != label else label)

    def build(width, t):
        margin = t["margin"]
        side = max(number_width(stage["number"]) for stage in stages)
        rail = margin+side+30, margin+PANEL_INSET+side/2
        t = dict(t, source=t["on_background"])
        groups, widths = _stage_groups(data, t, width-margin-rail[0]-PANEL_INSET, checkpoint)
        budget = readable_header(data, t, width, "88 / 88" if pages else "")
        rows = _legend(data, budget, width, groups)
        if not pages:
            return _stage_paint(data, budget, font, width, groups, widths, rail, rows, keys)
        room = page_height(t)-budget["content_top"]-_stage_footer(budget, rows)
        series = _stage_pages(groups, room)
        canvases = []
        for i, page in enumerate(series, 1):
            page_theme = readable_header(data, t, width, "{} / {}".format(i, len(series)))
            rows = _legend(data, page_theme, width, page)
            canvas = _stage_paint(data, page_theme, font, width, page, widths, rail, rows, keys)
            canvases.append(canvas)
        return canvases

    return fit_plan(build, theme, name_size=16, pages=pages)
