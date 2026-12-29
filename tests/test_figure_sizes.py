"""Check documented minimums, representative counts and long labels for all form figures."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from test_diagram_review import SKILL, asset, diagram_check, figure, minimums, published_views
from figurekit import table
from figurekit.theme import THEMES


EXAMPLES = {}
for path in sorted((SKILL / "assets").glob("*.json")):
    data = json.loads(path.read_text(encoding="utf-8"))
    if "form" in data:
        EXAMPLES[data["form"]] = data

LONG_NAMES = {
    "en": "Review pending document changes together",
    "ko": "변경 사항을 검토하고 문서 승인 기록 남기기",
}

ITEMS = {
    "architecture": ("cards",), "deployment": ("cards",), "data-flow": ("cards",), "class": ("cards",),
    "erd": ("tables",), "context": ("actors",), "flowchart": ("nodes",), "state": ("states",),
    "user-flow": ("screens",), "swimlane": ("lanes",), "stages": ("groups", "stages"),
    "sequence": ("messages",), "gantt": ("rows",), "journey": ("stages",), "wbs": ("groups", "tasks"),
    "route": ("stations",), "layers": ("nodes",), "matrix": ("groups", "rows"), "sitemap": ("screens",),
    "mindmap": ("branches",), "event-storming": ("contexts", "cards"), "before-after": ("rows",),
}

# A route needs two main stations. A sequence still has a sender and a receiver.
def single(form, example):
    data = deepcopy(example)
    if form == "route":
        data["stations"] = [data["stations"][0], data["stations"][-1]]
        data["lines"][0]["stations"] = [station["id"] for station in data["stations"]]
    elif form == "swimlane":
        for field in ("lanes", "stages", "steps"):
            data[field] = data[field][:1]
        data["links"] = []
    else:
        field, *nested = ITEMS[form]
        data[field] = data[field][:1]
        if nested:
            first = data[field][0]
            first[nested[0]] = first[nested[0]][:1]
        if form in ("architecture", "deployment", "data-flow", "class", "erd", "flowchart",
                    "layers", "user-flow"):
            data["links"] = []
        if form == "state":
            data["transitions"] = []
        if form == "journey":
            for row in data["rows"]:
                row["cells"] = row["cells"][:1]
        if form == "layers":
            data["layers"] = data["layers"][:1]
    return data


def renamed(value, rename, keys):
    """Copy IDs in records and references while preserving labels and values."""
    if isinstance(value, list):
        return [renamed(item, rename, keys) for item in value]
    if isinstance(value, dict):
        result = {}
        for key, val in value.items():
            if key in keys and isinstance(val, str):
                head, sep, part = val.partition(".")
                result[key] = rename.get(head, head) + sep + part
            elif key in keys and isinstance(val, list) and all(isinstance(item, str) for item in val):
                result[key] = [rename.get(item, item) for item in val]
            elif key not in ("path", "key", "accent") or key == "path" and val != "key":
                result[key] = renamed(val, rename, keys)
        return result
    return value


def double_graph(data, field, rows, **extras):
    fields = (field, "links", *extras)
    ids = {item["id"] for key in fields for item in data.get(key, ()) if "id" in item}
    names = {id: id + "-more" for id in ids}
    clone = renamed({key: data.get(key, []) for key in fields}, names,
                    {"id", "from", "to", "scope", "parent", "align", "below", "folder"})
    for item in clone[field]:
        item["row"] += rows
    for key in fields:
        data[key] = data.get(key, []) + clone[key]


def continue_flow(data, items, links, start, labels, *, edge=None, **fields):
    """Give an existing branch or spine additional steps in order."""
    target = edge and edge["to"]
    initial = len(data[items])
    for i, label in enumerate(labels, initial + 1):
        id = "next-{}".format(i)
        data[items].append(dict(fields, id=id, label=label))
        link = {"id": "continue-{}".format(i), "from": start, "to": id}
        if items == "screens":
            active = next(item for item in data[items] if item["id"] == start)
            active.setdefault("buttons", []).append({"id": "forward", "label": "다음 화면"})
            link["from"] += ".forward"
        if edge:
            edge["to"] = id
            link = dict(edge, id="continue-{}".format(i), **{"from": id, "to": target})
            edge = link
        data[links].append(link)
        start = id


def large_case(form):
    data = deepcopy(EXAMPLES[form])
    if form == "architecture":
        # Four ordered tiers with a different kind of content at each tier.
        labels = ("브라우저", "명령줄", "작업자", "관리 화면", "입장 확인", "세션 조회", "실행 큐", "상태 API",
                  "요청 처리", "문서 저장", "작업 실행", "기록 조회", "요청 기록", "문서 색인", "작업 결과", "상태 기록")
        data["panels"] = [{"id": "zone-{}".format(i), "label": label}
                          for i, label in enumerate(("요청 화면", "도구", "권한", "라우팅", "처리", "실행", "데이터", "기록"))]
        data.pop("legend", None)
        data["cards"] = [{"id": "unit-{}".format(i), "label": label, "row": i//4, "col": i%4,
                          "scope": "zone-{}".format(i//2),
                          "role": "system", "icon": ("window", "shield", "server", "db")[i//4]}
                         for i, label in enumerate(labels)]
        data["links"] = [{"id": "exchange-{}".format(i), "from": "unit-{}".format(i),
                          "to": "unit-{}".format(i+4), "kind": "pass"} for i in range(12)]
        data["links"].extend({"id": "check-{}".format(i), "from": "unit-{}".format(i),
                              "to": "unit-{}".format(i+1), "kind": "read", "label": "상태 확인"}
                             for i in range(0, 16, 2))
        data.update(title="서비스 요청 처리", summary="네 화면에서 시작한 요청의 처리와 저장")
    elif form in ("class", "data-flow", "deployment", "erd"):
        field = "tables" if form == "erd" else "cards"
        double_graph(data, field, max(c["row"]+c.get("span", (1, 1))[1] for c in data[field])+1,
                     **({"panels": []} if form in ("data-flow", "deployment") else {}))
        if form == "data-flow":
            for number, card in enumerate((item for item in data["cards"] if "number" in item), 1):
                card["number"] = number
    elif form == "context":
        actors = {flow["actor"] for flow in data["flows"] if flow["direction"] == "in"}
        for actor in data["actors"]:
            if actor["id"] not in actors:
                data["flows"].append({"id": actor["id"] + "-ack", "actor": actor["id"],
                                      "direction": "in", "label": "결과 확인"})
            if len(data["flows"]) == 11:
                break
    elif form == "flowchart":
        edge = next(link for link in data["links"] if link["to"] == "done")
        continue_flow(data, "nodes", "links", "launch",
                      ("프로세스 번호 확인", "작업 내용 표시", "진행 기록 저장", "상태 조회", "중복 요청 확인",
                       "실행 상태 알림", "처리 결과 확인", "완료 기록 보관", "실행 시간 정리", "결과 반환"), edge=edge)
    elif form == "state":
        for i, label in enumerate(("기록됨", "검증 대기", "검증 완료", "공유됨", "보관됨"), 3):
            start = "reflected" if i == 3 else "state-{}".format(i-1)
            id = "state-{}".format(i)
            data["states"].append({"id": id, "label": label, "value": id, "col": 2, "row": i})
            data["transitions"].append({"id": "transition-{}".format(i), "from": start, "to": id, "event": "처리 완료"})
    elif form == "user-flow":
        continue_flow(data, "screens", "links", "confirmed", ("기록 확인", "변경 항목 비교", "공유 기록 보기",
                      "문서 목록으로 이동", "다음 프로젝트 선택", "프로젝트 요약 보기"))
    elif form == "swimlane":
        data["lanes"].extend([
            {"id": "maintainer", "label": "저장소 관리자", "sub": "출시 승인", "role": "person", "icon": "shield"},
            {"id": "release", "label": "릴리스 작업자", "sub": "변경 기록", "role": "automatic", "icon": "tag"},
        ])
        data["stages"].extend([{"id": "publish", "label": "출시"}, {"id": "record", "label": "기록"}])
        data["steps"].extend([
            {"id": "publish", "stage": "publish", "lane": "maintainer", "label": "출시 승인",
             "sub": "배포 버전 확인"},
            {"id": "announce", "stage": "publish", "lane": "release", "label": "릴리스 태그"},
            {"id": "record", "stage": "record", "lane": "release", "label": "변경 기록 저장"},
        ])
        data["links"].extend([{"id": "after-merge", "from": "merge", "to": "publish"},
                              {"id": "after-approval", "from": "publish", "to": "announce"},
                              {"id": "after-tag", "from": "announce", "to": "record"}])
    elif form == "stages":
        for copy in ("extension", "followup"):
            for group in deepcopy(EXAMPLES[form]["groups"]):
                group["id"] += "-" + copy
                group["label"] += " · " + ("확장" if copy == "extension" else "후속")
                for stage in group["stages"]:
                    stage["id"] += "-" + copy
                    stage["number"] += 16 if copy == "extension" else 32
                    stage.pop("accent", None)
                data["groups"].append(group)
    elif form == "journey":
        stages = {item["id"]: item["id"] + "-more" for item in data["stages"]}
        data["stages"] += renamed(data["stages"], stages, {"id"})
        for row in data["rows"]:
            row["cells"] += renamed(row["cells"], stages, {"stage"})
        data["emotions"] += renamed(data["emotions"], stages, {"stage"})
    elif form == "route":
        main = data["lines"][0]["stations"]
        for i, label in enumerate(("청크 정리", "근거 확인", "문서 확인", "답변 구성", "출처 표시"), 1):
            id = "process-{}".format(i)
            main.insert(-1, id)
            data["stations"].append({"id": id, "label": label, "sub": "검색 결과", "kind": "proc"})
        old_branch_nodes = {id for line in data["lines"][1:] for id in line["stations"]}
        data["stations"] = [station for station in data["stations"] if station["id"] not in old_branch_nodes]
        data["lines"] = data["lines"][:1]
        for i, (first, last) in enumerate(((0, 3), (4, 7), (8, 11))):
            ids = ["branch-{}-{}".format(i, j) for j in range(5)]
            data["stations"].extend({"id": id, "label": label, "sub": "대체 경로", "kind": "proc"}
                                    for id, label in zip(ids, ("후보", "확인", "집계", "정리", "반환")))
            data["lines"].append({"id": "branch-{}".format(i), "kind": "branch", "stations": ids,
                                  "from": main[first], "to": main[last]})
    elif form == "layers":
        data["layers"] = [{"id": "tier-{}".format(row), "label": label, "sub": "요청 처리"}
                          for row, label in enumerate(("화면", "서버", "서비스", "기록", "보관"))]
        data["nodes"] = [
            {"id": "cell-{}-{}".format(row, col), "label": label, "sub": "service.py", "kind": "proc",
             "layer": layer["id"], "role": "요청 처리", "actor_role": "system"}
            for row, layer in enumerate(data["layers"])
            for col, label in enumerate(("접수", "검사", "처리", "정리", "확인"))
        ]
        shifts = ((0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 3), (3, 3))
        data["links"] = [{"from": "cell-{}-{}".format(row+1, col), "to": "cell-{}-{}".format(row, col+1),
                          "kind": "main", "note": "결과 반환", "n": index}
                         for index, (row, col) in enumerate(shifts, 1)]
    elif form == "matrix":
        for label, suffix in (("보관", "archive"), ("검토", "review")):
            for group in deepcopy(EXAMPLES[form]["groups"]):
                group["title"] += " · "+label
                for row in group["rows"]:
                    row["item"]["id"] += "-"+suffix
                data["groups"].append(group)
                data["counts"].append({"label": group["title"], "n": len(group["rows"])})
    elif form == "sitemap":
        names = {item["id"]: item["id"]+"-more" for item in data["screens"]}
        replicas = renamed(data["screens"], names, {"id", "parent"})
        for item in replicas:
            item["path"] = "/archive" + item["path"]
        data["screens"] += replicas
    elif form == "sequence":
        fields = ("messages", "phases", "activations", "notes")
        names = {m["id"]: m["id"] + "-more" for m in (*data["messages"], *data["notes"])}
        for field in fields:
            data[field] += renamed(data[field], names, {"id", "from", "to", "at"})
    elif form == "gantt":
        names = {row["id"]: row["id"] + "-more" for row in data["rows"]}
        names.update({bar["id"]: bar["id"]+"-more" for row in data["rows"] for bar in row["bars"]})
        data["rows"] += renamed(data["rows"], names, {"id"})
    elif form == "wbs":
        names = {task["id"]: task["id"]+"-more" for group in data["groups"] for task in group["tasks"]}
        names.update({group["id"]: group["id"] + "-more" for group in data["groups"]})
        data["groups"] += renamed(data["groups"], names, {"id", "depends"})
    elif form in ("mindmap", "event-storming", "before-after"):
        field = ITEMS[form][0]
        names = {item["id"]: item["id"]+"-more" for item in data[field]}
        if form == "event-storming":
            names.update({card["id"]: card["id"] + "-more" for ctx in data[field] for card in ctx["cards"]})
        data[field] += renamed(data[field], names, {"id"})
    else:
        raise ValueError(form)
    return data


def long_names(form, data, language):
    result = deepcopy(data)
    result["lang"] = language
    # Exercise the primary item and its heading together.
    field, *nested = ITEMS[form]
    for item in result[field]:
        item["title" if form == "matrix" else "label"] = LONG_NAMES[language]
        if nested:
            node = item[nested[0]][0]
            (node["item"] if form == "matrix" else node)["label"] = LONG_NAMES[language]
    return result


def large_stepped(data):
    coords = [(x, y) for y in (16, 50, 84) for x in ((14, 38, 62, 86) if y != 50 else (86, 62, 38, 14))]
    keys = ["step-{}".format(i) for i in range(1, 13)]
    data["size"] = {"stage_width": 1200, "stage_height": 500}
    data["nodes"] = [{"id": key, "label": "단계 {}".format(i), "kind": "proc", "x": x, "y": y}
                     for i, (key, (x, y)) in enumerate(zip(keys, coords), 1)]
    data["links"] = [{"id": after, "from": before, "to": after} for before, after in zip(keys, keys[1:])]
    data["steps"] = [{"title": "접수", "kind": "setup", "note": "첫 단계에서 요청을 접수합니다.", "show": keys[:1]}]
    data["steps"].extend({"title": "단계 {}".format(i), "kind": "recap" if i == 12 else "solution",
                          "note": "요청을 다음 단계로 전달합니다.", "add": [after],
                          "changes": ["+ 요청 전달"], "flows": [{"via": [before, after]}]}
                         for i, (before, after) in enumerate(zip(keys, keys[1:]), 2))
    return data


def large_concept(data):
    coords = [(x, y) for y in (15, 39, 63, 87) for x in (12, 31, 50, 69, 88)]
    keys = ["n{}".format(i) for i in range(1, 21)]
    data["nodes"] = [{"id": key, "x": x, "y": y} for key, (x, y) in zip(keys, coords)]
    data["links"] = {"L0": [list(pair) for pair in zip(keys, keys[1:])]}
    data["frames"] = [{"title": "노드 {} 확인".format(i), "note": "탐색 범위를 넓힙니다.",
                       "layer": "L0", "current": key, "visited": keys[:i-1]}
                      for i, key in enumerate(keys[:8], 1)]
    return data


class FigureSizesTest(unittest.TestCase):
    def test_form_sizes_and_long_names(self):
        self.assertEqual(len(EXAMPLES), 22)
        self.assertEqual((len(LONG_NAMES["ko"]), len(LONG_NAMES["en"])), (24, 40))
        for form, data in sorted(minimums().items()):
            if form not in EXAMPLES:
                continue
            cases = {"small": single(form, data), "example": EXAMPLES[form], "large": large_case(form),
                     **{lang: long_names(form, data, lang) for lang in LONG_NAMES}}
            for size, spec in cases.items():
                for theme in THEMES:
                    with self.subTest(form=form, size=size, theme=theme):
                        findings, canvas = figure.evaluate(spec, theme)
                        self.assertEqual([item for item in findings if item[0] != "T15"], [])
                        if findings:
                            self.assertIn(form, ("wbs", "stages"))
                            self.assertEqual(theme, "stage")
                        checked, _, _, complete = diagram_check.svg_check(canvas.svg())
                        self.assertEqual((checked, complete), ([], True))

    def test_narrative_minimums_examples_and_largest_series(self):
        cases = (("stepped", "request-path", large_stepped, 12),
                 ("concept", "hnsw-search", large_concept, 9))
        for form, name, expand, largest_view_count in cases:
            for size, data in (("minimum", minimums()[form]), ("example", asset(name)),
                               ("large", expand(minimums()[form]))):
                for theme in THEMES:
                    with self.subTest(form=form, size=size, theme=theme):
                        findings, views = published_views(name, data, theme)
                        self.assertEqual(findings, [])
                        self.assertTrue(views)
                        if size == "large":
                            self.assertEqual(len(views), largest_view_count)
                        for svg in views:
                            checked, _, _, complete = diagram_check.svg_check(svg)
                            self.assertEqual((checked, complete), ([], True))

    def test_swimlane_fills_all_six_lanes_and_seven_columns(self):
        data = large_case("swimlane")
        data["steps"], data["links"] = [], []
        for lane in data["lanes"]:
            previous = None
            for stage in data["stages"]:
                id = "{}-{}".format(lane["id"], stage["id"])
                data["steps"].append({"id": id, "lane": lane["id"], "stage": stage["id"], "label": stage["label"]})
                if previous:
                    data["links"].append({"id": "handoff-"+id, "from": previous, "to": id})
                previous = id
        self.assertEqual(len(data["steps"]), 42)
        for theme in THEMES:
            with self.subTest(theme=theme):
                findings, canvas = figure.evaluate(data, theme)
                self.assertEqual(findings, [])
                findings, _, edges, complete = diagram_check.svg_check(canvas.svg())
                self.assertEqual((findings, edges, complete), ([], 36, True))

    def test_dense_swimlane_retries_share_the_same_routing_budget(self):
        data = single("swimlane", minimums()["swimlane"])
        data["lanes"] = [{"id": "lane-{}".format(row), "label": "검토자 {}".format(row+1), "role": "person"}
                         for row in range(8)]
        data["stages"] = [{"id": "stage-{}".format(col), "label": "단계 {}".format(col+1)} for col in range(7)]
        data["steps"] = [{"id": "step-{}-{}".format(row, col), "label": "검토 {}-{}".format(row+1, col+1),
                          "lane": lane["id"], "stage": stage["id"]}
                         for row, lane in enumerate(data["lanes"]) for col, stage in enumerate(data["stages"])]
        data["links"] = [{"id": "handoff-{}-{}".format(row, col), "from": "step-{}-{}".format(row, col),
                          "to": "step-{}-{}".format(7-row if col == 0 else row, col+1)}
                         for col in range(5) for row in range(8)]
        with patch.object(table, "route", wraps=table.route) as traced:
            findings, canvas = figure.evaluate(data, "board")
        self.assertGreater(traced.call_count, 1)
        budgets = [call.kwargs["budget"] for call in traced.call_args_list]
        self.assertTrue(all(budget is budgets[0] for budget in budgets))
        self.assertLessEqual(budgets[0].used, budgets[0].limit)
        if canvas is None:
            self.assertTrue(any("links[" in msg and "steps" in msg and "separate swimlane" in msg
                                for _, _, msg in findings), findings)
        else:
            self.assertEqual(findings, [])
            self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])
