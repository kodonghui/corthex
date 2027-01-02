"""Exercise the local reference workflow with images made by the tests."""

import base64
import csv
import hashlib
import importlib.util
import json
import os
import re
import runpy
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
from unittest import mock
from urllib.parse import unquote, urlsplit

from _common import ROOT

UXUI = ROOT / "plugins/corthex/skills/corthex-uxui"
SCRIPT = UXUI / "scripts/references.py"
INTERACTION = UXUI / "scripts/interaction-check.py"
CATALOG = UXUI / "references/reference-sites.csv"
HEADERS = (
    "site_id", "name", "url", "ranks", "look_for", "sort_by", "access", "cost",
    "terms", "terms_url", "checked_at", "start_pages",
)
EARLY = "2026-01-01T09:00:00+09:00"
LATE = "2026-01-02T01:00:00Z"


def png(shade, width=320, height=320):
    def chunk(kind, data):
        payload = kind + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress((b"\x00" + bytes([shade]) * width) * height))
            + chunk(b"IEND", b""))


def load_script():
    spec = importlib.util.spec_from_file_location("design_references", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReferenceWorkflowTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.record_dir = self.root / "record"
        self.record_dir.mkdir()
        (self.record_dir / "images").mkdir()
        self.record_path = self.record_dir / "references.json"

    def run_cli(self, *arguments, expected=0, io_encoding="utf-8"):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, arguments)], check=False,
            capture_output=True, encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": io_encoding},
        )
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, out)
        self.assertIn("cannot verify", result.stdout.splitlines()[0])
        return out

    def test_piped_output_is_utf8_under_a_legacy_code_page(self):
        output = self.run_cli("sites", "--kind", "mobile", "--all", io_encoding="cp949")
        self.assertIn("1. Page Flows (http) — https://", output)

    def write(self, record):
        self.record_path.write_text(json.dumps(record), encoding="utf-8")

    def read(self):
        return json.loads(self.record_path.read_text(encoding="utf-8"))

    def check(self, record, step, expected=0):
        self.write(record)
        before = self.record_path.read_bytes()
        output = self.run_cli("check", self.record_dir, "--step", step, expected=expected)
        self.assertEqual(self.record_path.read_bytes(), before, "check must only read")
        return output

    def record(self, mode="pick"):
        record = {
            "schema_version": 1,
            "record_id": "record-a",
            "project": "workspace",
            "screen": "inbox",
            "mode": mode,
            "brief": {
                "actor_task": "Reviewer opens the pending queue",
                "enjoy": "The reviewer enjoys finding the next request when the queue loads oldest first.",
                "first_read": "Oldest request",
                "emphasis": "Put its age at the start of the row",
                "primary_action": "Open request",
                "data": "40 requests, some with long names",
                "states": "Loaded and empty",
                "mood": "Quiet",
                "assets": "No photos",
                "widths": "390 and 1440 CSS pixels",
            },
            "sources": [],
            "boards": [],
            "pick": {},
            "candidates": [],
        }
        if mode == "inherit":
            record["pick"]["decision_link"] = "DEC-001"
        elif mode == "none":
            record["retry"] = {"queries": ["library loans queue"], "reason": "Required state absent"}
            record["pick"] = {"words": "Use the current parts", "by": "user", "place": "Review", "at": LATE}
        else:
            for i in range(1, 9 if mode != "named" else 2):
                file = f"images/source-{i}.png"
                (self.record_dir / file).write_bytes(png(i))
                record["sources"].append({
                    "id": f"source-{i}", "name": f"Screen <{i}>",
                    "url": f"https://example.com/screen-{i}", "found_via": f"index-{(i % 2) + 1}",
                    "file": file, "seen": "image", "observed": "The header stays put & visible",
                    "where": "Above the first row",
                    "fit": dict.fromkeys(("data", "assets", "states", "width"), "Fits"),
                    "show": mode != "named", "reason": "No compact state",
                })
            record["pick"] = {"words": "Use source 1", "by": "user", "place": "Review", "at": LATE,
                              "source_ids": ["source-1"]}
            if mode == "delegated":
                record["pick"].update(by="agent", words="Please choose", reason="The density fits")
            record["candidates"] = [self.candidate("source-1")]
        if mode in ("inherit", "none"):
            record["candidates"] = [{
                "id": "current-parts", "version": "v1", "enjoy_seen_version": "v1",
                "enjoy_seen": "Loaded queue: the oldest request is the first row.",
            }]
        return record

    def candidate(self, source, ident="draft"):
        file = f"images/{ident}.png"
        image = png(70 + len(ident))
        (self.record_dir / file).write_bytes(image)
        return {
            "id": ident, "version": "v1", "look_source": source,
            "enjoy_seen": "Loaded queue: the oldest request is the first row.",
            "enjoy_seen_version": "v1",
            "carried": [
                {"what": "Gap", "from": "16px", "kind": "measured", "token": "row-gap", "to": "16px"},
            ],
            "compares": [
                {"version": "v1", "file": file, "sha256": hashlib.sha256(image).hexdigest(),
                 "source_width": 390, "our_width": 390, "source_state": "loaded", "our_state": "loaded",
                 "differences": [], "fixed": [], "kept": []},
            ],
        }

    def make_pick(self, record, numbers=(1,), round_number=1):
        self.write(record)
        self.run_cli("board", self.record_dir, "--chrome", self.root / "no-browser")
        record = self.read()
        record["boards"][-1].update(made_at=EARLY, message=f"turn-{round_number}")
        record["pick"].update(round=round_number, reply_to=f"turn-{round_number}", numbers=list(numbers),
                              source_ids=[f"source-{n}" for n in numbers])
        return record

    def test_mode_table_accepts_the_five_routes(self):
        for mode in ("pick", "named", "delegated", "inherit", "none"):
            with self.subTest(mode=mode):
                record = self.record(mode)
                if mode == "pick":
                    record = self.make_pick(record)
                self.check(record, "show")
                self.check(record, "build")
                result = self.check(record, "done")
                if mode in ("pick", "named", "delegated"):
                    self.assertIn("pending", result.lower())

    def test_mode_table_requires_the_evidence_for_each_route(self):
        cases = (
            ("pick", "pick", "words", "build"),
            ("named", "pick", "source_ids", "build"),
            ("delegated", "pick", "reason", "build"),
            ("delegated", "pick", "place", "build"),
            ("inherit", "pick", "decision_link", "build"),
            ("none", "retry", "queries", "show"),
            ("none", "pick", "at", "build"),
        )
        for mode, group, field, step in cases:
            with self.subTest(mode=mode, field=field):
                record = self.record(mode)
                if mode == "pick":
                    record = self.make_pick(record)
                del record[group][field]
                self.check(record, step, expected=1)

    def test_none_accepts_an_unavailable_step_with_user_permission(self):
        record = self.record("none")
        record["retry"] = {"queries": [], "reason": "", "unavailable": "This session cannot attach images."}
        self.check(record, "show")
        self.check(record, "build")
        self.check(record, "done")

    def test_none_unavailable_still_requires_user_permission(self):
        for field in ("words", "place", "at"):
            with self.subTest(field=field):
                record = self.record("none")
                record["retry"] = {"queries": [], "unavailable": "This session cannot capture images."}
                del record["pick"][field]
                self.check(record, "show")
                self.check(record, "build", expected=1)

    def test_none_requires_either_retry_queries_or_unavailability(self):
        record = self.record("none")
        record["retry"] = {"queries": [], "reason": "", "unavailable": " "}
        self.check(record, "show", expected=1)
        self.check(record, "build", expected=1)

    def test_named_and_delegated_still_need_images_for_build(self):
        for mode in ("named", "delegated"):
            with self.subTest(mode=mode):
                record = self.record(mode)
                record["sources"][0]["seen"] = "link"
                self.check(record, "build", expected=1)

    def test_a_user_can_name_a_local_original_and_separate_helper(self):
        record = self.record("named")
        record["sources"][0]["url"] = ""
        record["sources"].append({"id": "helper", "seen": "text"})
        record["candidates"][0]["helper_source"] = "helper"
        self.check(record, "build")
        record["candidates"][0]["helper_source"] = "missing"
        self.check(record, "build", expected=1)

    def test_each_mode_requires_enjoy_at_show_or_build(self):
        for mode in ("pick", "named", "delegated", "inherit", "none"):
            record = self.record(mode)
            if mode == "pick":
                record = self.make_pick(record)
            full_brief = record["brief"]
            for stage0 in (False, True):
                with self.subTest(mode=mode, stage0=stage0):
                    record["stage0"] = stage0
                    fields = ("actor_task", "enjoy") if stage0 else full_brief
                    record["brief"] = {key: full_brief[key] for key in fields}
                    self.check(record, "build")
                    for value in (None, "", " \t", []):
                        with self.subTest(value=value):
                            if value is None:
                                del record["brief"]["enjoy"]
                            else:
                                record["brief"]["enjoy"] = value
                            if mode in ("inherit", "none"):
                                self.check(record, "show")
                                step = "build"
                            else:
                                step = "show"
                            result = self.check(record, step, expected=1)
                            self.assertIn("enjoy", result)
                            self.assertIn("who enjoys what and when", result)

    def test_done_requires_enjoy_seen_for_each_candidate(self):
        picked = self.make_pick(self.record(), numbers=(1, 3))
        picked["candidates"].append(self.candidate("source-3", ident="other"))
        without_original = self.record("none")
        for record in (picked, without_original):
            candidate = record["candidates"][-1]
            self.check(record, "done")
            for value in (None, "", " \t", []):
                with self.subTest(mode=record["mode"], value=value):
                    if value is None:
                        del candidate["enjoy_seen"]
                    else:
                        candidate["enjoy_seen"] = value
                    self.check(record, "build")
                    result = self.check(record, "done", expected=1)
                    self.assertIn(f"Candidate {len(record['candidates'])} needs enjoy_seen", result)
                    self.assertIn("location and state", result)

    def test_done_needs_render_evidence_even_without_an_original(self):
        for mode in ("inherit", "none"):
            with self.subTest(mode=mode):
                record = self.record(mode)
                self.check(record, "done")
                record["candidates"] = []
                self.check(record, "build")
                result = self.check(record, "done", expected=1)
                self.assertIn("candidate with enjoy_seen", result)

    def test_done_requires_current_evidence_even_without_an_original(self):
        for mode in ("inherit", "none"):
            with self.subTest(mode=mode):
                record = self.record(mode)
                candidate = record["candidates"][0]
                self.check(record, "done")
                candidate["version"] = "v2"
                result = self.check(record, "done", expected=1)
                self.assertIn("enjoy_seen_version", result)
                candidate["enjoy_seen_version"] = "v2"
                self.check(record, "done")

    def test_done_rejects_adapted_candidates_in_modes_without_originals(self):
        for mode in ("inherit", "none"):
            with self.subTest(mode=mode):
                record = self.record(mode)
                current = record["candidates"][0]
                earlier = self.candidate("source-1", ident="earlier")
                for rows in ([earlier], [earlier, current]):
                    with self.subTest(candidate_count=len(rows)):
                        record["candidates"] = rows
                        result = self.check(record, "done", expected=1)
                        self.assertIn("current candidates without look_source", result)
                record["candidates"] = [current]
                self.check(record, "done")

    def test_done_accepts_current_variants_within_an_inherited_direction(self):
        record = self.record("inherit")
        variant = {
            "id": "compact", "version": "v2", "enjoy_seen_version": "v2",
            "enjoy_seen": "Loaded queue: the oldest request leads the compact list.",
        }
        record["candidates"].append(variant)
        self.check(record, "done")
        evidence = variant["enjoy_seen"]
        variant["enjoy_seen"] = ""
        self.assertIn("Candidate 2 needs enjoy_seen", self.check(record, "done", expected=1))
        variant["enjoy_seen"] = evidence
        variant["id"] = record["candidates"][0]["id"]
        self.assertIn("need distinct IDs", self.check(record, "done", expected=1))
        del variant["id"]
        self.assertIn("need distinct IDs", self.check(record, "done", expected=1))

    def test_stage_zero_needs_only_actor_task_and_enjoy(self):
        record = self.record()
        full_brief = record["brief"]
        record["brief"] = {key: full_brief[key] for key in ("actor_task", "enjoy")}
        self.check(record, "show", expected=1)
        record["stage0"] = True
        record = self.make_pick(record)
        self.check(record, "show")
        del record["candidates"][0]["carried"][0]["token"]
        self.check(record, "done")
        record.update(stage0=False, brief=full_brief)
        self.assertIn("needs token", self.check(record, "done", expected=1))
        record["candidates"][0]["carried"][0]["token"] = "none"
        self.check(record, "done")

    def test_reply_to_an_old_or_unidentified_round_cannot_build(self):
        first = self.make_pick(self.record())
        self.check(first, "build")
        second = self.make_pick(first, round_number=2)
        self.check(second, "build")
        second["pick"]["round"] = first["pick"]["round"]
        self.check(second, "build", expected=1)
        second["pick"]["round"] = 2
        second["pick"]["reply_to"] = first["pick"]["reply_to"]
        self.check(second, "build", expected=1)
        second["pick"]["reply_to"] = ""
        self.check(second, "build", expected=1)
        second["pick"].update(reply_to="turn-2", at="2026-01-01T08:59:00+09:00")
        self.check(second, "build", expected=1)

    def test_choice_numbers_and_main_originals_match_one_to_one(self):
        record = self.make_pick(self.record(), numbers=(1, 3))
        record["candidates"].append(self.candidate("source-3", ident="other"))
        self.check(record, "build")
        for bad in ([1, 1], [1, 9], [1, "3"], [True, 3], [1, 2, 3, 4]):
            with self.subTest(numbers=bad):
                record["pick"]["numbers"] = bad
                self.check(record, "build", expected=1)
        record["pick"]["numbers"] = [1, 3]
        record["pick"]["source_ids"] = ["source-1", "source-2"]
        self.check(record, "build", expected=1)
        record["pick"]["source_ids"] = ["source-1", "source-3"]
        for look_source in ("source-1", "source-2", ""):
            with self.subTest(look_source=look_source):
                record["candidates"][1]["look_source"] = look_source
                self.check(record, "build", expected=1)
        record["candidates"][1]["look_source"] = "source-3"
        record["boards"][0]["items"][2]["number"] = 1
        self.check(record, "build", expected=1)

    def test_replaced_original_requires_a_new_board_and_reply(self):
        record = self.make_pick(self.record())
        source = self.record_dir / record["sources"][0]["file"]
        source.write_bytes(png(15))
        self.check(record, "build", expected=1)
        self.check(self.make_pick(record, round_number=2), "build")

    def test_show_checks_fit_reasons_image_headers_and_duplicate_content(self):
        record = self.record()
        source = record["sources"][0]
        file = self.record_dir / source["file"]
        for data in (b"", b"\x89PNG\r\n\x1a\n", png(20, width=319), png(2)):
            with self.subTest(data=data[:12]):
                file.write_bytes(data)
                self.check(record, "show", expected=1)
        file.unlink()
        self.check(record, "show", expected=1)
        source["file"] = "../outside.png"
        (self.root / "outside.png").write_bytes(png(1))
        self.check(record, "show", expected=1)
        source["file"] = "images/source-1.png"
        file.write_bytes(png(1))
        source["fit"]["states"] = ""
        self.check(record, "show", expected=1)
        source["fit"]["states"] = "Fits"
        record["sources"] = record["sources"][:1]
        self.check(record, "show", expected=1)
        record.update(shortlist_reason="Only one fits", one_place_reason="Other examples lacked the state")
        self.check(self.make_pick(record), "show")
        page = (self.record_dir / "board-1.html").read_text(encoding="utf-8")
        self.assertIn("<h1>1 / 1</h1>", page)

    def test_board_embeds_escaped_images_and_keeps_each_round(self):
        record = self.record()
        record["sources"][0]["direct_competitor"] = True
        record["sources"][0]["reason"] = "No view for <small> groups"
        record = self.make_pick(record)
        first = self.record_dir / "board-1.html"
        page = first.read_text(encoding="utf-8")
        self.assertIn("data:image/png;base64,", page)
        self.assertIn("Screen &lt;1&gt;", page)
        self.assertIn("header stays put &amp; visible", page)
        self.assertIn("https://example.com/screen-1", page)
        self.assertIn("<title>1 / 2</title>", page)
        self.assertIn("<h1>1 / 2</h1>", page)
        self.assertIn(">2 / 2</", page)
        self.assertIn("No view for &lt;small&gt; groups", page)
        self.assertTrue(record["sources"][0]["direct_competitor"])
        for label in ("Originals", "Data:", "Assets:", "States:", "Width:", "Gaps:", "Direct competitor"):
            self.assertNotIn(label, page)
        self.assertIn("name=\"viewport\"", page)
        self.assertNotIn("src=\"http", page)
        record = self.make_pick(record, round_number=2)
        self.assertEqual(first.read_text(encoding="utf-8"), page)
        self.assertEqual(record["boards"][0]["items"][0]["source_id"], "source-1")
        self.assertTrue((self.record_dir / "board-2.html").is_file())

    def test_show_requires_a_board_with_all_numbered_copies(self):
        record = self.record()
        with self.subTest(missing="board"):
            self.assertIn("board", self.check(record, "show", expected=1).lower())
        self.write(record)
        result = self.run_cli("board", self.record_dir, "--chrome", self.root / "no-browser")
        self.assertIn("Attach these images in order", result)
        record = self.read()
        board = record["boards"][0]
        self.assertEqual(board["visual_type"], "copies")
        files = board["visuals"]
        self.assertEqual([entry["numbers"] for entry in files], [[n] for n in range(1, 9)])
        for index, entry in enumerate(files, 1):
            self.assertTrue(Path(entry["file"]).name.startswith(f"{index}-"))
            self.assertEqual((self.record_dir / entry["file"]).read_bytes(),
                             (self.record_dir / record["sources"][index - 1]["file"]).read_bytes())
        self.check(record, "show")
        files[-1]["numbers"] = [7]
        self.check(record, "show", expected=1)
        files[-1]["numbers"] = [8]
        path = self.record_dir / files[-1]["file"]
        path.write_bytes(png(100))
        self.check(record, "show", expected=1)
        path.unlink()
        self.check(record, "show", expected=1)

    def test_swapped_originals_are_rejected_even_when_the_pick_is_unaffected(self):
        record = self.record()
        record["candidates"][0]["look_source"] = "source-3"
        record = self.make_pick(record, numbers=(3,))
        board = record["boards"][0]
        board["visual_type"] = "png"
        board["visuals"] = []
        for page, name in enumerate(("board-1.png", "board-1-2.png")):
            data = png(100 + page, 1280, 640)
            (self.record_dir / name).write_bytes(data)
            board["visuals"].append({"file": name, "sha256": hashlib.sha256(data).hexdigest(),
                                     "numbers": list(range(4 * page + 1, 4 * page + 5))})
        self.check(record, "done")
        first, second = board["items"][:2]
        for field in ("source_id", "sha256"):
            first[field], second[field] = second[field], first[field]
        for step in ("show", "build", "done"):
            with self.subTest(step=step):
                self.assertIn("order", self.check(record, step, expected=1))
        self.assertIn("order", self.run_cli("compare", self.record_dir, "--candidate", "draft", expected=1))

    def test_png_pages_cover_each_number_and_match_saved_hashes(self):
        module = load_script()
        browser = mock.Mock()
        viewed = []
        screenshots = []

        def call(method, params=None):
            if method == "Page.navigate":
                location = urlsplit(params["url"])
                self.assertEqual(location.scheme, "file")
                self.assertEqual(location.netloc, "")
                path = Path(unquote(location.path.lstrip("/") if os.name == "nt" else location.path))
                payload = path.read_text(encoding="utf-8")
                self.assertNotIn('src="http', payload)
                self.assertIn(f"<h1>{len(viewed) + 1} / 2</h1>", payload)
                self.assertNotIn("Originals", payload)
                self.assertNotIn("direct competitor", payload)
                self.assertIn("font-size: 56px", payload)
                numbers = [int(n) for n in re.findall(r'data-number="([0-9]+)"', payload)]
                if 1 in numbers:
                    self.assertIn('class="preview cropped"', payload)
                    self.assertEqual(payload.count("Top of capture"), 1)
                viewed.append(numbers)
            if method == "Emulation.setDeviceMetricsOverride":
                self.assertEqual(params["deviceScaleFactor"], 2)
            if method == "Page.captureScreenshot":
                self.assertEqual(params["clip"]["height"], 610)
                screenshots.append(png(100 + len(screenshots), 1280, 1220))
                return {"data": base64.b64encode(screenshots[-1]).decode("ascii")}
            return {}

        browser.call.side_effect = call
        browser.take.return_value = [{}]
        browser.evaluate.side_effect = lambda _expression: {"numbers": viewed[-1], "height": 610}
        api = {"find_browser": mock.Mock(return_value="browser"), "Browser": mock.Mock(return_value=browser),
               "MeasureError": RuntimeError}
        record = self.record()
        record["sources"].pop()
        record["sources"][0]["direct_competitor"] = True
        record["shortlist_reason"] = "Only seven fit"
        (self.record_dir / "images/source-1.png").write_bytes(png(1, 320, 890))
        (self.record_dir / "images/source-2.png").write_bytes(png(2, 390, 844))
        self.write(record)
        with mock.patch.object(module, "load_browser_driver", return_value=api), redirect_stdout(StringIO()):
            self.assertEqual(module.main(["board", str(self.record_dir), "--chrome-arg=--no-sandbox",
                                          "--chrome-arg=--disable-dev-shm-usage"]), 0)
        self.assertEqual(api["Browser"].call_args.args[1], ())
        self.assertEqual(api["Browser"].call_args.args[2], ["--no-sandbox", "--disable-dev-shm-usage"])
        browser.close.assert_called_once()
        self.assertEqual(viewed, [[1, 2, 3, 4], [5, 6, 7]])
        record = self.read()
        board = record["boards"][0]
        self.assertEqual(board["visual_type"], "png")
        attachments = board["visuals"]
        self.assertEqual([entry["file"] for entry in attachments], ["board-1.png", "board-1-2.png"])
        self.check(record, "show")
        self.assertEqual((self.record_dir / "board-1.png").read_bytes(), screenshots[0])
        attachments[-1]["numbers"] = [5, 7]
        self.check(record, "show", expected=1)
        attachments[0]["numbers"], attachments[-1]["numbers"] = [1, 2, 3], [4, 5, 6, 7]
        self.check(record, "show", expected=1)
        attachments[0]["numbers"], attachments[-1]["numbers"] = [1, 2, 3, 4], [5, 6, 7]
        (self.record_dir / "board-1-2.png").write_bytes(png(99, 1280, 1220))
        self.check(record, "show", expected=1)
        (self.record_dir / "board-1-2.png").write_bytes(screenshots[0])
        attachments[-1]["sha256"] = attachments[0]["sha256"]
        self.check(record, "show", expected=1)

    def test_a_render_error_leaves_numbered_copies_and_no_partial_png_pages(self):
        module = load_script()
        browser = mock.Mock()
        api = {"find_browser": mock.Mock(return_value="browser"), "Browser": mock.Mock(return_value=browser),
               "MeasureError": RuntimeError}
        self.write(self.record())
        output = StringIO()
        with mock.patch.object(module, "load_browser_driver", return_value=api), redirect_stdout(output):
            with mock.patch.object(module, "render_board_pages", side_effect=RuntimeError("capture failed")):
                self.assertEqual(module.main(["board", str(self.record_dir)]), 0)
        browser.close.assert_called_once()
        self.assertEqual(list(self.record_dir.glob("board-*.png")), [])
        self.assertIn("Using numbered copies", output.getvalue())
        self.assertIn("--chrome-arg=--no-sandbox", output.getvalue())
        self.check(self.read(), "show")

    def test_board_does_not_accept_flags_that_change_its_network_boundary(self):
        self.write(self.record())
        self.run_cli("board", self.record_dir, "--chrome-arg=--proxy-server=https://example.com",
                     expected=2)
        self.assertEqual(self.read()["boards"], [])

    def test_chromium_that_cannot_open_local_files_uses_numbered_copies(self):
        module = load_script()
        browser = mock.Mock()
        browser.call.side_effect = lambda method, params: (
            {"errorText": "Local file navigation is disabled"} if method == "Page.navigate" else {}
        )
        api = {"find_browser": mock.Mock(return_value="browser"), "Browser": mock.Mock(return_value=browser),
               "MeasureError": RuntimeError}
        self.write(self.record())
        output = StringIO()
        with mock.patch.object(module, "load_browser_driver", return_value=api), redirect_stdout(output):
            self.assertEqual(module.main(["board", str(self.record_dir)]), 0)
        browser.close.assert_called_once()
        self.assertIn("Using numbered copies", output.getvalue())
        self.assertEqual(self.read()["boards"][0]["visual_type"], "copies")
        self.check(self.read(), "show")

    def test_board_does_not_open_a_network_file_url_in_chromium(self):
        module = load_script()
        api = {"find_browser": mock.Mock(return_value="browser"), "Browser": mock.Mock(),
               "MeasureError": RuntimeError}
        self.write(self.record())
        output = StringIO()
        with mock.patch.object(module, "load_browser_driver", return_value=api), redirect_stdout(output):
            with mock.patch.object(Path, "as_uri", return_value="file://example.test/share/board.html"):
                self.assertEqual(module.main(["board", str(self.record_dir)]), 0)
        api["Browser"].assert_not_called()
        self.assertIn("Using numbered copies", output.getvalue())
        self.assertEqual(self.read()["boards"][0]["visual_type"], "copies")
        self.check(self.read(), "show")

    def test_installed_chromium_renders_attachable_pngs(self):
        chromium = runpy.run_path(str(INTERACTION))["find_browser"]()
        if chromium is None:
            if os.environ.get("CORTHEX_TESTS_NEED_BROWSER") == "1":
                self.fail("CI requires a Chromium browser")
            self.skipTest("no Chromium browser on PATH or in CHROME_PATH")
        record = self.record()
        for number, row in enumerate(record["sources"], 1):
            (self.record_dir / row["file"]).write_bytes(png(number, 1440, 900))
        self.write(record)
        self.run_cli("board", self.record_dir, "--chrome", chromium)
        record = self.read()
        self.assertEqual(record["boards"][0]["visual_type"], "png")
        for name in ("board-1.png", "board-1-2.png"):
            image = (self.record_dir / name).read_bytes()
            width, height = struct.unpack_from(">II", image, 16)
            self.assertEqual(width, 1280)
            self.assertLess(height, 1280)
        self.check(record, "show")

    def test_compare_and_done_reject_old_or_changed_candidate_captures(self):
        record = self.record("named")
        self.check(record, "done")
        before = self.record_path.read_bytes()
        self.run_cli("compare", self.record_dir, "--candidate", "draft")
        self.assertEqual(self.record_path.read_bytes(), before)
        pages = list(self.record_dir.glob("compare-*.html"))
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0].read_text(encoding="utf-8").count("data:image/png;base64,"), 2)
        candidate = record["candidates"][0]
        comparison = candidate["compares"][0]
        candidate["version"] = "v2"
        self.check(record, "done", expected=1)
        self.run_cli("compare", self.record_dir, "--candidate", "draft", expected=1)
        comparison["version"] = "v2"
        candidate["enjoy_seen_version"] = "v2"
        path = self.record_dir / comparison["file"]
        path.write_bytes(png(100))
        self.check(record, "done", expected=1)
        comparison["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.check(record, "done")

    def test_compare_and_done_reject_a_copy_of_the_chosen_original(self):
        record = self.record("named")
        source = self.record_dir / record["sources"][0]["file"]
        comparison = record["candidates"][0]["compares"][0]
        candidate = self.record_dir / comparison["file"]
        candidate.write_bytes(source.read_bytes())
        comparison["sha256"] = hashlib.sha256(candidate.read_bytes()).hexdigest()
        self.assertIn("identical", self.check(record, "done", expected=1))
        self.assertIn("identical", self.run_cli("compare", self.record_dir, "--candidate", "draft", expected=1))

    def test_a_revised_candidate_gets_a_new_comparison_without_losing_review_history(self):
        record = self.record("named")
        candidate = record["candidates"][0]
        first = candidate["compares"][0]
        self.check(record, "done")
        self.run_cli("compare", self.record_dir, "--candidate", "draft")
        candidate["version"] = "v3"
        candidate["compares"] = [dict(first, version=f"v{number}") for number in range(1, 4)]
        candidate["answer"] = {"version": "v3", "value": "revise", "words": "Tighter rows", "at": LATE}
        self.assertIn("enjoy_seen_version", self.check(record, "done", expected=1))
        candidate["enjoy_seen_version"] = "v3"
        self.check(record, "done")
        self.run_cli("compare", self.record_dir, "--candidate", "draft")
        candidate["review_history"] = [{"compares": candidate["compares"], "answer": candidate.pop("answer")}]
        candidate["version"] = "v4"
        candidate["compares"] = [dict(first, version="v4")]
        candidate["enjoy_seen_version"] = "v4"
        self.assertIn("response pending", self.check(record, "done"))
        self.run_cli("compare", self.record_dir, "--candidate", "draft")
        self.assertEqual(len(list(self.record_dir.glob("compare-*.html"))), 3)
        self.assertEqual(len(self.read()["candidates"][0]["review_history"][0]["compares"]), 3)

    def test_done_requires_transfer_and_matching_comparison_evidence(self):
        record = self.record("named")
        candidate = record["candidates"][0]
        carried = candidate["carried"]
        candidate["carried"] = []
        self.check(record, "done", expected=1)
        candidate["carried"] = carried
        compare = candidate["compares"][0]
        for value in ([], [compare] * 4):
            candidate["compares"] = value
            self.check(record, "done", expected=1)
        candidate["compares"] = [compare]
        compare["our_width"] = 1440
        self.check(record, "done", expected=1)
        del compare["our_width"]
        self.check(record, "done", expected=1)
        compare["our_width"] = "unknown"
        self.assertIn("unknown", self.check(record, "done"))
        del compare["differences"]
        self.check(record, "done", expected=1)

    def test_new_puts_gitignore_only_in_a_new_dedicated_directory(self):
        self.run_cli("new", "--project", "workspace", "--screen", "inbox", "--dir", self.root)
        self.assertFalse((self.root / ".gitignore").exists())
        records = sorted(self.root.glob("*/references.json"))
        self.assertEqual(len(records), 1)
        first_record = records[0]
        first_id = json.loads(first_record.read_text(encoding="utf-8"))["record_id"]
        self.assertTrue((first_record.parent / "images").is_dir())
        record = json.loads(first_record.read_text(encoding="utf-8"))
        self.assertEqual(record["retry"]["unavailable"], "")
        self.assertIn("enjoy", record["brief"])
        self.assertEqual(record["brief"]["enjoy"], "")
        self.assertEqual((first_record.parent / ".gitignore").read_text(encoding="utf-8"), "*\n")
        before = first_record.read_bytes()
        output = self.run_cli("new", "--project", "workspace", "--screen", "inbox", "--dir", self.root)
        self.assertEqual(first_record.read_bytes(), before)
        self.assertEqual(len(list(self.root.glob("*/references.json"))), 2)
        self.assertNotIn(first_id, output)

    def test_new_preserves_existing_gitignore_and_uses_an_unused_path(self):
        requested = self.root / "custom"
        output = self.run_cli("new", "--project", "workspace", "--screen", "inbox", "--dir", requested)
        self.assertTrue((requested / ".gitignore").is_file())
        first_id = json.loads((requested / "references.json").read_text(encoding="utf-8"))["record_id"]
        self.assertIn(first_id, output)
        (requested / ".gitignore").write_text("keep\n", encoding="utf-8")
        self.run_cli("new", "--project", "workspace", "--screen", "inbox", "--dir", requested)
        self.assertEqual((requested / ".gitignore").read_text(encoding="utf-8"), "keep\n")
        self.assertEqual(len(list(requested.glob("*/references.json"))), 1)
        self.assertFalse((requested / "images/.gitignore").exists())

    def test_invocation_errors_and_broken_records_get_distinct_exit_codes(self):
        self.run_cli("check", self.record_dir, "--step", "unknown", expected=2)
        self.record_path.write_text("{bad json", encoding="utf-8")
        self.run_cli("check", self.record_dir, "--step", "show", expected=1)
        self.write({"schema_version": True})
        self.run_cli("check", self.record_dir, "--step", "show", expected=1)


class ReferenceCatalogTest(unittest.TestCase):
    def test_rechecked_public_sources_lead_each_kind(self):
        sites = load_script().load_sites(CATALOG)
        expected = {
            "mobile": ("pageflows", "wwit"),
            "webapp": ("saasui", "githubdocs", "linear"),
            "landing-b2b": ("saaslanding", "opl"),
            "landing-consumer": ("httpster", "opl"),
            "commerce": ("pageflows", "wwit"),
            "community": ("pageflows", "googleplay"),
            "ai": ("saasui", "vercelai"),
            "public-korea": ("wwit", "krds"),
            "graphic": ("bpo", "pitch"),
            "system": ("componentgallery", "krds", "material"),
            "motion": ("navbar", "componentgallery"),
        }
        start_pages = {
            "mobile": "https://pageflows.com/user-flow/",
            "webapp": "https://www.saasui.design/pattern/table",
            "landing-b2b": "https://saaslandingpage.com/pricing/",
            "landing-consumer": "https://httpster.net/type/online-store/",
            "commerce": "https://pageflows.com/ios/screens/checkout/",
            "community": "https://pageflows.com/ios/screens/feed/",
            "ai": "https://www.saasui.design/pattern/chat",
            "public-korea": "https://wwit.design/pattern/signin",
            "graphic": "https://bpando.org/packaging/",
            "system": "https://component.gallery/components/accordion/",
            "motion": "https://www.navbar.gallery/type/mega-menu",
        }
        for kind, first_sites in expected.items():
            with self.subTest(kind=kind):
                actual = sorted((ident for ident, row in sites.items() if kind in row["ranks"]),
                                key=lambda ident: sites[ident]["ranks"][kind])
                self.assertEqual(tuple(actual[:len(first_sites)]), first_sites)
                primary = sites[actual[0]]
                self.assertEqual(primary["ranks"][kind], 1)
                self.assertEqual(primary["start_pages"][kind], start_pages[kind])
                self.assertEqual(primary["access"], "http")
                self.assertEqual(primary["checked_at"], "2027-01-02")
                self.assertTrue(primary["cost"].startswith("Free"), primary["cost"])
        for ident in ("shopifyshop", "discord", "deckgallery", "landbook", "lapa"):
            self.assertEqual(sites[ident]["access"], "person")
        for ident in ("material", "pitch"):
            self.assertEqual(sites[ident]["access"], "browser")

    def test_guide_requires_inline_images_after_the_show_check(self):
        guide = (UXUI / "references/design-references.md").read_text(encoding="utf-8")
        step = next(line for line in guide.splitlines() if "run `board DIR`" in line)
        self.assertLess(step.index("`check DIR --step show`"), step.index("directly in the conversation"))
        self.assertLess(step.index("directly in the conversation"), step.index("stop before sketching"))
        self.assertIn("one at a time with its number and a one-line description", step)
        search = guide.split("## Find and show", 1)[1].split("### No suitable original", 1)[0]
        self.assertIn("cannot search, capture or attach images", search)
        self.assertIn("the mode needs that step", search)
        self.assertIn("ask for an original or permission to proceed without one, and wait", search)
        self.assertIn("Ask for a viewable capture if it cannot be opened", guide)
        self.assertIn("The user agrees after a retry finds no fit or a required step is unavailable", guide)

    def test_public_catalog_has_the_expected_fields_kinds_and_no_private_links(self):
        module = load_script()
        catalog = module.load_sites(CATALOG)
        with CATALOG.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(tuple(reader.fieldnames), HEADERS)
            rows = list(reader)
        self.assertEqual(len(catalog), len(rows))
        kinds = {rank.split("=")[0] for row in rows for rank in row["ranks"].split()}
        self.assertEqual(kinds, {"mobile", "webapp", "landing-b2b", "landing-consumer", "commerce",
                                 "community", "ai", "public-korea", "graphic", "system", "motion"})
        public = [CATALOG, UXUI / "references/design-references.md", SCRIPT]
        for path in public:
            with self.subTest(path=path):
                self.assertNotRegex(path.read_text(encoding="utf-8").lower(),
                                    r"notion\.(so|site)/|orca_session_id:|localhost|127\.0\.0\.1")

    def test_csv_rejects_bad_columns_duplicate_ids_and_malformed_ranks(self):
        module = load_script()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sites.csv"
            current = date.today().isoformat()
            row = ("first", "First", "https://example.com", "mobile=1", "Lists", "", "http", "",
                   "", "", current, "")
            cases = ((HEADERS[:-1], [row]), (HEADERS, [row[:-1]]), (HEADERS, [row, row]),
                     (HEADERS, [row[:3] + ("mobile=0",) + row[4:]]),
                     (HEADERS, [row[:-1] + ("webapp=https://example.com",)]),
                     (HEADERS, [row[:-1] + ("mobile=file:///path",)]),
                     (HEADERS, [row[:-1] + ("mobile=https://example.com mobile=https://example.org",)]))
            for headers, rows in cases:
                with self.subTest(headers=headers, rows=rows):
                    with path.open("w", encoding="utf-8", newline="") as stream:
                        writer = csv.writer(stream)
                        writer.writerow(headers)
                        writer.writerows(rows)
                    with self.assertRaises(ValueError):
                        module.load_sites(path)

    def test_start_pages_precede_ranked_sites_and_preserve_filters_and_staleness(self):
        module = load_script()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sites.csv"
            today = date.today()
            old = (today - timedelta(days=91)).isoformat()
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(HEADERS)
                writer.writerows((
                    ("last", "Third site", "https://example.com/third", "mobile=3", "C", "", "person",
                     "", "", "", today.isoformat(), ""),
                    ("second", "Second site", "https://example.com/second", "mobile=2", "B", "", "browser",
                     "", "", "", today.isoformat(), "mobile=https://example.com/examples"),
                    ("first", "First site", "https://example.com/first", "mobile=1", "A", "", "http",
                     "", "", "", old, "mobile=https://example.com/start?tab=one&group=two"),
                ))
            with mock.patch.object(module, "SITE_TABLE", path):
                output = StringIO()
                with redirect_stdout(output):
                    self.assertEqual(module.main(["sites", "--kind", "mobile", "--all"]), 0)
                lines = output.getvalue()
                self.assertLess(lines.index("https://example.com/start?tab=one&group=two"),
                                lines.index("1. First site"))
                self.assertLess(lines.index("1. First site"), lines.index("2. Second site"))
                self.assertLess(lines.index("Second site"), lines.index("Third site"))
                self.assertIn("2. Second site (browser) — https://example.com/examples", lines)
                self.assertIn(old, lines)
                self.assertIn("stale", lines)
                output = StringIO()
                with redirect_stdout(output):
                    self.assertEqual(module.main(["sites", "--kind", "mobile"]), 0)
                self.assertNotIn("Third site", output.getvalue())


class ReferenceImageHeaderTest(unittest.TestCase):
    def test_jpeg_and_webp_header_dimensions(self):
        module = load_script()
        frame = struct.pack(">BHHB", 8, 320, 400, 1) + b"\x01\x11\x00"
        jpeg = b"\xff\xd8\xff\xc0" + struct.pack(">H", len(frame) + 2) + frame
        low_bits = (400 - 1) | ((320 - 1) << 14)
        webp_lossless = b"\x2f" + struct.pack("<I", low_bits)
        webp_lossy = b"\x00\x00\x00\x9d\x01\x2a" + struct.pack("<HH", 400, 320)
        webp_canvas = b"\x00" * 4 + (400 - 1).to_bytes(3, "little") + (320 - 1).to_bytes(3, "little")
        self.assertEqual(module.jpeg_dimensions(jpeg), (400, 320))
        with self.assertRaises(ValueError):
            module.jpeg_dimensions(jpeg[:-1])
        for kind, header in [(b"VP8L", webp_lossless), (b"VP8 ", webp_lossy), (b"VP8X", webp_canvas)]:
            with self.subTest(kind=kind):
                chunk = kind + struct.pack("<I", len(header)) + header + b"\x00" * (len(header) % 2)
                webp = b"RIFF" + struct.pack("<I", 4 + len(chunk)) + b"WEBP" + chunk
                self.assertEqual(module.webp_dimensions(webp), (400, 320))
                with self.assertRaises(ValueError):
                    module.webp_dimensions(webp[:-1])


if __name__ == "__main__":
    unittest.main()
