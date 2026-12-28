"""Shared card blocks, including the sample used for the browser previews."""
from copy import deepcopy
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SVG

from figurekit.blocks import draw_blocks, draw_card, measure_blocks, measure_card, validate_blocks, validate_card
from figurekit.draw import Canvas, label_space
from figurekit.icons import ICONS
from figurekit.route import Link, Port, Rect, route
from figurekit.spec import LayoutError, WidthError, failed, privacy
from figurekit.theme import THEMES


SAMPLE = {
    "title": "NEXUS v3 구성 요소", "summary": "요청을 확인하고 한 번에 하나씩 저장합니다",
    "caption": "요청의 입구와 저장소, 그 사이에서 쓰는 카드 블록.",
    "lang": "ko", "tag": "서울 서버", "icon": "server", "badge": "Node 24",
    "source": "출처: corthex-nexus 80a5cdd, server/src",
}


def card(id, label, icon, tone, *blocks, **fields):
    return dict(id=id, label=label, icon=icon, tone=tone, blocks=list(blocks), **fields)


def values(*rows):
    return {"type": "values", "items": [{"label": label, "value": value} for label, value in rows]}


def sample_cards():
    """The architecture reference and the ERD provide the sample content."""
    callers = [
        card("browser", "소유자 브라우저", "user", "orange",
             {"type": "list", "items": ["그림 보기", "댓글과 확인"]}, role="person"),
        card("hub", "CORTHEX hub", "upload", "green",
             {"type": "list", "items": ["스냅숏 보내기", "8 MiB까지"]}, role="automatic"),
        card("connector", "Claude 커넥터", "link", "violet",
             {"type": "list", "items": ["지금 보는 그림", "핀 남기기"]}, role="ai"),
    ]
    edge = card("edge", "Cloudflare", "cloud", "orange", {"type": "parts", "items": [
        {"id": "login", "label": "소유자 로그인", "icon": "user", "chips": [{"label": "Access", "tone": "key"}]},
        {"id": "api", "label": "에이전트 API", "icon": "upload", "chips": [{"label": "Tunnel", "tone": "file"}]},
        {"id": "address", "label": "커넥터 주소", "icon": "link", "chips": [{"label": "Tunnel", "tone": "file"}]},
    ]})
    admission = card("admission", "입장 확인", "shield", "blue", {"type": "parts", "items": [
        {"id": "owner", "label": "소유자", "description": "로그인 토큰 서명", "sub": "gate.js"},
        {"id": "agent", "label": "에이전트", "description": "자격 증명 한 쌍", "sub": "credentials.js"},
        {"id": "connector", "label": "커넥터", "description": "Bearer 토큰", "sub": "connector-credentials.js"},
    ]}, sub="admission.js")
    engine = card("engine", "그림 엔진", "shapes", "violet", {"type": "chips", "items": [
        {"label": label, "tone": "info"}
        for label in ("DDD", "ERD", "유저 플로우", "사이트맵", "목업", "화면 상태", "항목 표", "통합 문서")
    ]}, sub="drawing.js")
    writes = card("writes", "쓰기 큐", "queue", "orange",
                  {"type": "choice", "active": "running", "items": [
                      {"id": "waiting", "label": "대기"}, {"id": "running", "label": "실행 중"},
                      {"id": "committing", "label": "커밋"},
                  ]}, values(("동시에 실행", "1개"), ("저장 단위", "트랜잭션")),
                  {"type": "note", "icon": "clock", "text": "앞선 쓰기가 끝나면 다음 쓰기를 실행"},
                  sub="writes.js", key=True)
    store = card("store", "SQLite 저장소", "db", "blue",
                 {"type": "heading", "label": "스냅숏 열"},
                 {"type": "rows", "items": [
                     {"id": "id", "label": "id", "keys": ["PK"], "detail": "INTEGER"},
                     {"id": "project", "label": "project_id", "keys": ["FK"], "detail": "TEXT", "key": True},
                     {"label": "commit_sha", "detail": "TEXT"},
                 ]},
                 values(("테이블", "29개"), ("연결", "1개"), ("파일 권한", "서버 계정만")),
                 {"type": "heading", "label": "여기에 남는 것"},
                 {"type": "tiles", "items": [{"icon": icon, "label": label} for icon, label in (
                     ("shapes", "그림"), ("comment", "댓글"), ("check", "확인"), ("queue", "할 일"),
                 )]}, sub="/data", key=True)
    backup = card("backup", "매일 백업", "download", "green",
                  values(("기본 시각", "03:00 UTC"), ("다시 시도", "15분 뒤 한 번")),
                  {"type": "progress", "label": "복사 진행률 예시", "value": "75%", "fraction": .75},
                  sub="backups.js")
    return callers, edge, admission, engine, writes, store, backup


def sample_svg(mode, font=""):
    t = THEMES[mode]
    width, card_w = 1040, 224
    columns = [t["margin"] + 352*i for i in range(3)]
    callers, edge, admission, engine, writes, store, backup = sample_cards()
    data = [*callers, edge, admission, engine, writes, store, backup]
    findings = []
    privacy(dict(SAMPLE, cards=data), findings)
    for i, obj in enumerate(data):
        validate_card(obj, findings, "cards[{}]".format(i))
    if findings:
        raise ValueError(findings)
    layouts = {obj["id"]: measure_card(obj, t, card_w, lang=SAMPLE["lang"]) for obj in data}
    rects = {}

    def place(obj, col, y):
        id, x = obj["id"], columns[col]
        h = layouts[id].height
        rects[id] = Rect(x, y, x+card_w, y+h)
        return y+h

    top = t["content_top"]
    y = top
    for caller in callers:
        y = place(caller, 0, y) + 11
    top_end = max(y-11, place(edge, 1, top), place(admission, 2, top))
    bottom_top = top_end + 34
    engine_end = place(engine, 0, bottom_top)
    bottom = max(place(backup, 0, engine_end+11), place(writes, 1, bottom_top), place(store, 2, bottom_top))

    def port(id, direction, part=None):
        return Port(id, (direction,), layouts[id].ports[part] if part else None)

    links = []
    for caller, inlet, outlet in zip(callers, ("login", "api", "address"), ("owner", "agent", "connector")):
        id = caller["id"]
        links.append(Link("in-"+id, port(id, "right"), port("edge", "left", inlet)))
        links.append(Link("out-"+id, port("edge", "right", inlet), port("admission", "left", outlet)))
    target = port("store", "left", "project")
    links.append(Link("write", Port("writes", ("right",), target.offset), target, label_space(t, "저장")))
    bounds = {id: layouts[id].outer(rect) for id, rect in rects.items()}
    routed = route(bounds, links, bounds=Rect(30, top-12, width-30, bottom+15),
                   radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"])
    canvas = Canvas(SAMPLE, t, width, bottom+t["footer_space"], font)
    for obj in data:
        id = obj["id"]
        outer, ports = draw_card(canvas, rects[id], obj, layouts[id])
        if outer != bounds[id] or ports != {key: outer.top+y for key, y in layouts[id].ports.items()}:
            raise LayoutError("the painted ports must agree with the routed layout")
    for link in links:
        wire = routed[link.id]
        kind = "write" if link.id == "write" else "pass"
        canvas.wire(link.id, wire.points, kind)
        if wire.label is not None:
            canvas.wire_label(link.id, wire.label, "저장", kind)
    canvas.footer(bottom+33, [("write", "쓰기"), ("pass", "요청 전달")])
    return canvas.svg()


class BlockTest(unittest.TestCase):
    def test_sample_renders_every_block_and_checks_all_wires_in_both_themes(self):
        for mode in THEMES:
            with self.subTest(theme=mode):
                source = sample_svg(mode)
                self.assertEqual(source, sample_svg(mode))
                findings, _, count, complete = diagram_check.svg_check(source)
                self.assertEqual((findings, count, complete), ([], 7, True))
                root = ET.fromstring(source)
                texts = {el.text for el in root.iter(SVG+"text")}
                self.assertTrue({"댓글과 확인", "Access", "gate.js", "ERD", "실행 중",
                                 "트랜잭션", "스냅숏 열", "할 일", "project_id", "75%"} <= texts)
                self.assertEqual(sum("data-diagram-id" in el.attrib for el in root.iter(SVG+"rect")), 9)

    def test_minimum_width_and_height_for_changed_content(self):
        _, _, admission, engine, writes, store, _ = sample_cards()
        scenarios = [admission, engine, writes, store,
                     card("english", "Review queue", "list", "gray",
                          {"type": "note", "icon": "clock", "text": "Only one write runs at a time."})]
        fewer, more = deepcopy(store), deepcopy(store)
        tiles = next(block for block in fewer["blocks"] if block["type"] == "tiles")
        tiles["items"] = tiles["items"][:2]
        tiles = next(block for block in more["blocks"] if block["type"] == "tiles")
        tiles["items"] *= 2
        for mode, theme in THEMES.items():
            for obj in (*scenarios, fewer, more):
                with self.subTest(mode=mode, card=obj["id"]):
                    minimum = measure_card(obj, theme, lang="ko")
                    wider = measure_card(obj, theme, minimum.width+50, lang="ko")
                    self.assertEqual(minimum.width, wider.min_width)
                    self.assertGreaterEqual(minimum.height, wider.height)
                    with self.assertRaises(WidthError):
                        measure_card(obj, theme, minimum.width-1, lang="ko")
            self.assertLess(measure_card(fewer, theme, 224).height, measure_card(store, theme, 224).height)
            self.assertGreater(measure_card(more, theme, 224).height, measure_card(store, theme, 224).height)

    def test_wraps_korean_at_spaces_and_reports_excess_lines(self):
        t = THEMES["board"]
        note = {"type": "note", "icon": "clock", "text": "앞선 쓰기가 끝나면 다음 쓰기를 실행"}
        layout = measure_blocks([note], t, 155)
        canvas = Canvas(SAMPLE, t, 960, 260)
        draw_blocks(canvas, Rect(56, 128, 211, 128+layout.height), layout)
        lines = [e.text for e in ET.fromstring(canvas.svg()).iter(SVG+"text")
                 if float(e.get("y")) >= 128 and e.get("fill") == t["sub"]]
        self.assertEqual(len(lines), 2)
        self.assertEqual(" ".join(lines), note["text"])
        for value in ("아주긴한글단어" * 20, note["text"] * 10):
            with self.subTest(value=value[:10]):
                with self.assertRaisesRegex(WidthError, r"blocks\[0\]\.text .*2 lines"):
                    measure_blocks([dict(note, text=value)], t, 155)
        with self.assertRaisesRegex(LayoutError, "drawing rectangle"):
            draw_blocks(canvas, Rect(56, 128, 200, 128+layout.height), layout)

    def test_chips_wrap_between_and_within_pills(self):
        t = THEMES["board"]
        block = {"type": "chips", "items": [{"label": "긴 이름을 쓰는 알약"}, {"label": "ERD"}, {"label": "DDD"}]}
        narrow = measure_blocks([block], t, 93)
        wide = measure_blocks([block], t, 240)
        self.assertGreater(narrow.height, wide.height)
        canvas = Canvas(SAMPLE, t, 960, 260)
        draw_blocks(canvas, Rect(56, 128, 149, 128+narrow.height), narrow)
        root = ET.fromstring(canvas.svg())
        text = [e.text for e in root.iter(SVG+"text") if float(e.get("y")) >= 128]
        self.assertEqual(" ".join(text), "긴 이름을 쓰는 알약 ERD DDD")

    def test_multiline_row_values_fit_at_the_measured_minimum(self):
        theme = THEMES["board"]
        row = {"type": "rows", "items": [{"id": "state", "label": "현재 상태", "keys": ["PK"],
                                         "values": [{"label": "사용자 확인을 기다리는 중", "tone": "warn"}]}]}
        minimum = measure_blocks([row], theme)
        wider = measure_blocks([row], theme, minimum.width+100)
        self.assertGreater(minimum.height, wider.height)
        canvas = Canvas(SAMPLE, theme, 960, 300)
        ports = draw_blocks(canvas, Rect(56, 128, 56+minimum.width, 128+minimum.height), minimum)
        self.assertEqual(ports, {"state": 128+minimum.height/2})
        root = ET.fromstring(canvas.svg())
        parts = [e.text for e in root.iter(SVG+"text") if e.get("fill") == theme["pill"]["warn"][1]]
        self.assertEqual(len(parts), 2)
        self.assertEqual(" ".join(parts), "사용자 확인을 기다리는 중")

    def test_plain_rows_follow_the_content_inset_and_keyed_rows_keep_the_gutter(self):
        theme = THEMES["board"]
        for keyed in (True, False):
            first = {"label": "First"}
            if keyed:
                first["keys"] = ["PK"]
            layout = measure_blocks([{"type": "rows", "items": [first, {"label": "Second"}]}], theme, 200)
            canvas = Canvas(SAMPLE, theme, 960, 300)
            draw_blocks(canvas, Rect(56, 128, 256, 128+layout.height), layout)
            root = ET.fromstring(canvas.svg())
            label = next(e for e in root.iter(SVG+"text") if e.text == "Second")
            rule = next(root.iter(SVG+"line"))
            dots = [e for e in root.iter(SVG+"circle") if e.get("r") == "2"]
            self.assertEqual(float(label.get("x")), 104 if keyed else 56)
            self.assertEqual((float(rule.get("x1")), float(rule.get("x2"))),
                             (70, 242) if keyed else (56, 256))
            self.assertEqual(len(dots), int(keyed))

    def test_nested_ports_are_measured_against_the_drawn_halo(self):
        obj = card("work", "Work", "window", "gray", {"type": "parts", "items": [
            {"id": "input", "label": "Incoming requests", "description": "Check the request."},
        ]}, {"type": "rows", "items": [
            {"label": "Untargeted row"}, {"id": "saved", "label": "Save status", "values": [
                {"label": "Ready", "tone": "ok"},
            ]},
        ]}, key=True)
        for theme in THEMES.values():
            layout = measure_card(obj, theme, 225)
            canvas = Canvas(SAMPLE, theme, 960, 600)
            rect = Rect(60, 228, 285, 228+layout.height)
            outer, ports = draw_card(canvas, rect, obj, layout)
            self.assertEqual(outer, layout.outer(rect))
            self.assertEqual(outer.top, rect.top-theme["key_radius"])
            self.assertEqual(set(ports), {"input", "saved"})
            self.assertLess(ports["input"], ports["saved"])
            root = ET.fromstring(canvas.svg())
            row = next(e for e in root.iter(SVG+"text") if e.text == "Save status")
            self.assertAlmostEqual(float(row.get("y"))-theme["body_size"]*.355, ports["saved"], places=3)

    def test_rejects_malformed_blocks_and_unknown_or_duplicate_port_ids(self):
        cases = (
            ([{"type": [], "items": []}], "T1", "blocks[0].type"),
            ([{"type": "note", "icon": "unknown", "text": "Note"}], "T1", "blocks[0].icon"),
            ([{"type": "choice", "items": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
               "active": "missing"}], "T2", "blocks[0].active"),
            ([{"type": "progress", "label": "Ready", "value": "yes", "fraction": True}], "T1", ".fraction"),
            ([{"type": "progress", "label": "Ready", "value": "yes", "fraction": float("nan")}], "T1", ".fraction"),
            ([{"type": "parts", "items": [{"label": "Missing ID"}]}], "T1", "items[0].id"),
            ([{"type": "parts", "items": [{"id": "same", "label": "Part"}]},
              {"type": "rows", "items": [{"id": "same", "label": "Row"}]}], "T2", "row and part ports"),
            ([{"type": "rows", "items": [{"label": "Row", "keys": ["PK", "PK"]}]}], "T2", "items[0].keys"),
            ([{"type": "rows", "items": [{"label": "Row", "detail": "TEXT", "values": [
                {"label": "A"},
              ]}]}], "T1", "detail text or value pills"),
        )
        for blocks, code, where in cases:
            with self.subTest(where=where):
                findings = []
                validate_blocks(blocks, findings)
                self.assertTrue(failed(findings))
                self.assertTrue(any(c == code and where in message for c, _, message in findings), findings)

    def test_card_schema_can_include_form_fields(self):
        findings = []
        obj = dict(id="item", label="Work", col=0, lane="work")
        validate_card(obj, findings, required={"col": lambda n: n == 0}, optional={"lane": str})
        self.assertEqual(findings, [])

    def test_new_icons_are_distinct_svg_line_drawings(self):
        added = ("play stop gear calendar target star heart smile meh frown lock key mail phone window home "
                 "list table chart branch merge upload download refresh alert info plus minus arrow-right "
                 "book tag globe terminal idea").split()
        self.assertEqual(len({ICONS[name] for name in added}), len(added))
        canvas = Canvas(SAMPLE, THEMES["stage"], 960, 400)
        for i, name in enumerate(added):
            canvas.icon(name, 56+24*i, 240, 24)
        root = ET.fromstring(canvas.svg())
        icons = [g for g in root.iter(SVG+"g") if g.get("aria-hidden") == "true"]
        self.assertEqual(len(icons), len(added))
        for icon in icons:
            self.assertEqual(icon.get("fill"), "none")
            self.assertEqual(icon.get("data-diagram-decoration"), "true")
            self.assertTrue(all(child.tag in {SVG+tag for tag in ("path", "circle", "rect", "ellipse")}
                                for child in icon))
