"""Exercise the video tools without Blender or FFmpeg."""
import ast
import copy
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

VIDEO = Path(__file__).resolve().parents[1] / "plugins/corthex/skills/corthex-video"
SCRIPTS = VIDEO / "scripts"
STARTER = VIDEO / "assets/starter-3d"


class VideoScriptsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def write(self, name, data):
        path = self.folder / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def cli(self, script, code, *args):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / script), *map(str, args), "--json"],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
        return json.loads(result.stdout)

    def timeline(self):
        return {
            "video": "VID-1", "storyboard": "r1", "fps": "30/1", "size": [1080, 1920],
            "frames": 120, "inputs": {"rig": "2"},
            "shots": [
                {"id": "S01", "frames": [0, 60], "route": "3d", "stage": "final",
                 "source": "render/S01", "uses": {"rig": "2"}},
                {"id": "S02", "frames": [60, 120], "route": "3d", "stage": "proxy",
                 "source": "render/S02", "uses": {"rig": "2"}},
            ],
            "events": [{"id": "E01", "shot": "S01", "frame": 30, "timing": "exact",
                        "what": "The switch closes"}],
            "ending": {"shot": "S02", "frames": [66, 120], "state": "The lamp remains lit"},
            "sounds": [{"id": "A01", "event": "E01", "frame": 60, "distance_m": 343,
                        "what": "Click heard at a distance"}],
        }

    def check(self, data, code=0, *args):
        return self.cli("timeline-check.py", code, self.write("timeline.json", data), *args)

    def messages(self, result, level):
        return "\n".join(item["msg"] for item in result["checks"] if item["level"] == level)

    def test_starter_example_and_python_syntax(self):
        ast.parse((STARTER / "scene.py").read_text(encoding="utf-8"), feature_version=(3, 8))
        result = self.cli("timeline-check.py", 0, STARTER / "timeline.example.json")
        self.assertGreater(result["endingSeconds"], 2)

    def test_timeline_format_and_final_checks(self):
        data = self.timeline()
        data["fps"] = "30000/1001"
        data["overlays"] = [{"id": "T01", "frames": [70, 100], "text": "Lit", "lang": "en"}]
        result = self.check(data)
        self.assertAlmostEqual(result["endingSeconds"], 54 * 1001 / 30000)
        self.assertIn("S02", self.messages(result, "warn"))
        self.assertIn("T01", self.messages(result, "warn"))
        self.assertIn("S02", self.messages(self.check(data, 1, "--final"), "error"))
        data["fps"] = "30/0"
        self.assertIn("fps", self.messages(self.check(data, 1), "error"))

    def test_gap_and_undeclared_overlap_between_shots(self):
        for start, finding in ((61, "gap"), (59, "overlap")):
            with self.subTest(start=start):
                data = self.timeline()
                data["shots"][1]["frames"][0] = start
                message = self.messages(self.check(data, 1), "error")
                self.assertIn(finding, message.lower())
                self.assertIn("S02", message)

    def test_declared_transition_allows_only_the_named_overlap(self):
        data = self.timeline()
        data["shots"][1]["frames"][0] = 54
        data["shots"][0]["transition"] = {"type": "dissolve", "frames": 6}
        self.check(data)
        data["shots"][0]["transition"]["frames"] = 5
        self.assertIn("transition", self.messages(self.check(data, 1), "error").lower())

    def test_missing_or_outside_ending(self):
        data = self.timeline()
        ending = data.pop("ending")
        self.assertIn("ending", self.messages(self.check(data, 1), "error").lower())
        data["ending"] = ending
        ending["frames"][1] += 1
        self.assertIn("ending", self.messages(self.check(data, 1), "error").lower())

    def test_stale_input_and_stale_cache_name_each_shot(self):
        data = self.timeline()
        data["inputs"]["baked"] = {"version": "1", "made_with": {"rig": "1"}}
        data["shots"][0]["uses"] = {"baked": "1"}
        data["shots"][1]["uses"] = {"rig": "1", "baked": "1"}
        errors = self.messages(self.check(data, 1), "error")
        self.assertIn("S01", errors)
        self.assertIn("S02", errors)
        self.assertIn("baked", errors)
        data["inputs"]["baked"]["made_with"]["rig"] = "2"
        errors = self.messages(self.check(data, 1), "error")
        self.assertIn("S02", errors)
        self.assertNotIn("S01", errors)
        data["shots"][1]["uses"]["rig"] = "2"
        self.check(data)

    def test_distant_sound_and_unknown_event(self):
        data = self.timeline()
        self.check(data)
        data["sounds"][0]["frame"] = 62
        self.assertIn("A01", self.messages(self.check(data, 1), "error"))
        data["sounds"][0]["event"] = "E99"
        self.assertIn("E99", self.messages(self.check(data, 1), "error"))

    def test_exact_event_on_hybrid_foreground(self):
        data = self.timeline()
        shot = data["shots"][0]
        shot["route"] = "hybrid"
        self.assertIn("layers", self.messages(self.check(data, 1), "error"))
        shot["layers"] = [
            {"id": "L1", "route": "3d", "stage": "final"},
            {"id": "L2", "route": "generation", "stage": "proxy"},
        ]
        event = data["events"][0]
        event["layer"] = "L1"
        self.check(data)
        event["layer"] = "L2"
        self.assertIn("L2", self.messages(self.check(data, 1), "error"))

    def test_final_hybrid_needs_final_layers(self):
        data = self.timeline()
        data["shots"][1]["stage"] = "final"
        shot = data["shots"][0]
        shot["route"] = "hybrid"
        shot["layers"] = [{"id": "L1", "route": "3d", "stage": "final"},
                          {"id": "L2", "route": "generation", "stage": "proxy"}]
        data["events"][0]["layer"] = "L1"
        for stage in ("proxy", "placeholder", None):
            with self.subTest(stage=stage):
                if stage is None:
                    del shot["layers"][1]["stage"]
                else:
                    shot["layers"][1]["stage"] = stage
                self.check(data)
                errors = self.messages(self.check(data, 1, "--final"), "error")
                self.assertIn("S01 layer L2", errors)
        shot["layers"][1]["stage"] = "final"
        self.check(data, 0, "--final")

    def test_order_events_and_window(self):
        data = self.timeline()
        data["events"][0].update(timing="order", window=[30, 45])
        data["events"].append({"id": "E02", "shot": "S01", "frame": 45, "timing": "order",
                               "what": "Lamp glows", "window": [29, 55]})
        self.check(data)
        data["events"][1]["frame"] = 29
        self.assertIn("order", self.messages(self.check(data, 1), "error"))
        data["events"][1]["frame"] = 55
        self.assertIn("window", self.messages(self.check(data, 1), "error"))

    def test_source_interval_and_different_frame_rate(self):
        data = self.timeline()
        data["fps"] = 24
        data["sounds"] = []
        shot = data["shots"][0]
        shot["route"] = "capture"
        shot["media"] = {"id": "REC-1", "fps": "30/1", "frames": [300, 375], "speed": 1}
        first = self.messages(self.check(data), "info")
        shot["media"]["frames"] = [0, 75]
        second = self.messages(self.check(data), "info")
        self.assertIn("[300, 375)", first)
        self.assertIn("[0, 75)", second)
        shot["media"]["frames"] = [0, 60]
        self.assertIn("REC-1", self.messages(self.check(data, 1), "error"))
        shot["media"] = {"id": "REC-1", "seconds": [10, 15], "speed": 2}
        self.check(data)

    def test_agreement_checks_picture_and_line_changes(self):
        data = self.timeline()
        data["lines"] = [{"id": "N01", "shot": "S02", "text": "The lamp is still lit."}]
        agreed = self.write("agreed.json", data)
        self.check(data, 0, "--against", agreed)
        changed = copy.deepcopy(data)
        changed["shots"][0]["source"] = "render/S01/r2"
        errors = self.messages(self.check(changed, 1, "--against", agreed), "error")
        self.assertIn("Shot S01 changed in source", errors)
        self.assertNotIn("S02", errors)
        changed = copy.deepcopy(data)
        changed["lines"][0]["text"] = "The lamp lights the wall."
        errors = self.messages(self.check(changed, 1, "--against", agreed), "error")
        self.assertIn("Shot S02 changed in lines", errors)
        self.assertNotIn("S01", errors)
        changed["ending"]["frames"][0] += 1
        self.assertIn("ending changed", self.messages(self.check(changed, 1, "--against", agreed), "error"))

    def test_agreement_compares_layer_content_and_ignores_stage(self):
        data = self.timeline()
        shot = data["shots"][0]
        shot["route"] = "hybrid"
        layer = {"id": "L1", "route": "capture", "stage": "proxy",
                 "media": {"id": "REC-1", "fps": 30, "frames": [30, 90], "speed": 1}}
        background = {"id": "L2", "route": "generation", "stage": "final"}
        shot["layers"] = [layer, background]
        data["events"][0]["layer"] = "L1"
        agreed = self.write("agreed.json", data)

        layer["stage"] = "final"
        self.check(data, 0, "--against", agreed)

        edits = {
            "media": [dict(layer, media=dict(layer["media"], frames=[60, 120])), background],
            "route": [dict(layer, route="3d"), background],
            "uses": [dict(layer, uses={"rig": "2"}), background],
            "addition": [layer, background, {"id": "L3", "route": "3d", "stage": "final"}],
            "removal": [layer],
        }
        for change, layers in edits.items():
            with self.subTest(change=change):
                shot["layers"] = layers
                errors = self.messages(self.check(data, 1, "--against", agreed), "error")
                self.assertIn("Shot S01 changed in layers", errors)

    def test_agreement_rejects_same_length_source_replacements(self):
        data = self.timeline()
        data.update(fps=24, frames=720, events=[], sounds=[])
        data["ending"]["frames"] = [672, 720]
        cuts = [([0, 240], [300, 600]), ([240, 720], [1050, 1650])]
        for shot, (output, source) in zip(data["shots"], cuts):
            shot.update(frames=output, route="capture",
                        media={"id": "REC-1", "fps": 30, "frames": source, "speed": 1})
        agreed = self.write("agreed.json", data)
        self.check(data, 0, "--against", agreed)
        for shot, source in zip(data["shots"], ([0, 300], [300, 900])):
            shot["media"]["frames"] = source
        self.check(data)
        errors = self.messages(self.check(data, 1, "--against", agreed), "error")
        self.assertIn("Shot S01 changed in media", errors)
        self.assertIn("Shot S02 changed in media", errors)

    def layout(self, percent):
        frame = {
            "position_m": [2.0, -8.0, 3.0], "rotation_quaternion_wxyz": [1.0, 0.0, 0.0, 0.0],
            "lens_mm": 45.0, "sensor_mm": [36.0, 24.0], "sensor_fit": "VERTICAL",
            "type": "ORTHO", "ortho_scale": 6.0, "shift": [0.0, 0.0],
            "clip_m": [0.1, 100.0], "focus_distance_m": 8.0, "dof_enabled": False,
            "focus_object": None, "major_objects_top_left_px_and_depth_m": {
                "Plate": [300 * percent / 100, 600 * percent / 100, 8.0],
            },
        }
        return {"frame_start": 1, "frame_end": 32, "frame_step": 1, "fps": 30, "fps_base": 1.0,
                "pixel_aspect": [1, 1], "resolution_xy": [1080, 1920],
                "resolution_percentage": percent, "frames": {
                    str(index): copy.deepcopy(frame) for index in range(1, 33)
                }}

    def check_layout(self, proxy, full, code, *args):
        return self.cli("timeline-check.py", code, "--layout", self.write("proxy.json", proxy),
                        self.write("full.json", full), *args)

    def test_half_resolution_with_one_frame_of_camera_drift(self):
        proxy, full = self.layout(50), self.layout(100)
        self.check_layout(proxy, full, 0)
        proxy["frames"]["31"]["position_m"][0] += 0.025
        errors = self.messages(self.check_layout(proxy, full, 1), "error")
        self.assertIn("31", errors)
        self.assertIn("position_m.0", errors)

    def test_aspect_crop_and_projected_point_tolerance(self):
        proxy, full = self.layout(50), self.layout(100)
        point = proxy["frames"]["31"]["major_objects_top_left_px_and_depth_m"]["Plate"]
        point[0] += 0.04  # 0.08 px at full size
        self.check_layout(proxy, full, 0)
        self.check_layout(proxy, full, 1, "--pixel-tol", 0.05)
        proxy["resolution_xy"] = [1080, 1080]
        proxy["crop"] = {"bounds": [0.0, 0.0, 1.0, 0.5], "crop_to_border": True}
        errors = self.messages(self.check_layout(proxy, full, 1), "error")
        self.assertIn("aspect", errors)
        self.assertIn("crop", errors)

    def test_estimate_median_and_limits(self):
        probes = [
            {"width": 100, "height": 100, "seconds": 2, "bytes": 100},
            {"width": 100, "height": 100, "seconds": 4, "bytes": 200},
            {"width": 100, "height": 100, "seconds": 23, "bytes": 999},
            {"width": 200, "height": 200, "seconds": 7, "bytes": 500},
        ]
        args = [self.write("probes.json", probes), "--size", "300x300", "--frames", 2, "--fixed", 1]
        report = self.cli("render-estimate.py", 0, *args, "--max-seconds", 25, "--max-bytes", 2000)
        self.assertEqual(report["seconds"], 25)
        self.assertEqual(report["bytes"], 2000)
        self.assertEqual(report["probeCount"], 4)
        self.assertIn("time", self.messages(self.cli("render-estimate.py", 1, *args,
                                                     "--max-seconds", 24), "error"))
        self.assertIn("disk", self.messages(self.cli("render-estimate.py", 1, *args,
                                                     "--max-bytes", 1999), "error"))
        reserve = shutil.disk_usage(self.folder).total
        report = self.cli("render-estimate.py", 1, *args, "--out", self.folder, "--reserve", reserve)
        self.assertIn("reserve", self.messages(report, "error"))

    def test_unreadable_input_and_invalid_probes(self):
        broken = self.folder / "broken.json"
        broken.write_bytes(b'{"broken":\xff}')
        for path in (broken, self.folder / "missing.json"):
            for script, extra in (("timeline-check.py", ()),
                                  ("render-estimate.py", ("--size", "1x1", "--frames", 1))):
                with self.subTest(path=path, script=script):
                    self.assertIn("Could not read", self.cli(script, 2, path, *extra)["error"])
        invalid = self.write("invalid.json", [{"width": True, "seconds": -1, "bytes": 0}])
        self.cli("render-estimate.py", 2, invalid, "--size", "1x1", "--frames", 1)


class SoundTargetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("media_check", SCRIPTS / "media-check.py")
        cls.media = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.media)

    def measure(self, target, integrated, peak, short_term=None, duration=10, extra=()):
        source = {"duration": duration, "video": None, "audio": {"sampleRate": 48000},
                  "audioStreams": 1}
        rows = "" if short_term is None else (
            "[Parsed_ebur128_0 @ 0x42] t: 2.999979 TARGET:-23 LUFS M: -18 S: %s I: -22 LUFS\n"
            % short_term
        )
        if rows:
            rows *= 30
        log = (rows + "Summary:\n I: %s LUFS\n LRA: 0.0 LU\n Peak: %s dBFS\n"
               % (integrated, peak)).encode("ascii")
        with patch.object(self.media, "probe", return_value=source), \
                patch.object(self.media, "run", return_value=subprocess.CompletedProcess([], 0, b"", log)), \
                patch.object(self.media, "find_program", return_value="tool"), \
                patch("sys.stdout", new_callable=io.StringIO) as out:
            code = self.media.main(["clip.wav", "--target", target, "--json", *extra])
        return code, json.loads(out.getvalue())

    def test_unknown_platform_limits_are_not_judged(self):
        for target in ("online", "social"):
            code, report = self.measure(target, -20, -2)
            self.assertEqual(code, 0)
            self.assertTrue(any("not judged" in check["msg"] for check in report["checks"]))
        code, _ = self.measure("social", -20, -0.1, extra=("--lufs", "-16", "--tp", "-1"))
        self.assertEqual(code, 1)

    def test_online_and_social_warn_at_broadcast_reference_extremes(self):
        cases = [
            (-35, -2, {"loudness": "target device"}),
            (-20, 2, {"true-peak": "distort after conversion"}),
            (-20, -2, {}),
            (-26, -1, {}),
        ]
        for target in ("online", "social"):
            for integrated, peak, expected in cases:
                with self.subTest(target=target, integrated=integrated, peak=peak):
                    code, report = self.measure(target, integrated, peak)
                    self.assertEqual(code, 0)
                    warnings = {check["check"]: check["msg"] for check in report["checks"]
                                if check["level"] == "warn"}
                    self.assertEqual(warnings.keys(), expected.keys())
                    for key, phrase in expected.items():
                        self.assertIn("broadcast", warnings[key])
                        self.assertIn(phrase, warnings[key])

    def test_manual_limits_override_only_their_own_warning(self):
        cases = [
            (("--lufs", "-35"), ["true-peak"]),
            (("--tp", "2"), ["loudness"]),
            (("--lufs", "-35", "--tp", "2"), []),
        ]
        for target in ("online", "social"):
            for extra, expected in cases:
                with self.subTest(target=target, extra=extra):
                    code, report = self.measure(target, -35, 2, extra=extra)
                    self.assertEqual(code, 0)
                    self.assertEqual([check["check"] for check in report["checks"]
                                      if check["level"] == "warn"], expected)

    def test_none_measures_without_broadcast_reference_warnings(self):
        code, report = self.measure("none", -35, 2)
        self.assertEqual(code, 0)
        self.assertEqual(report["counts"]["warn"], 0)
        self.assertEqual(report["loudness"]["integrated"], -35)
        self.assertEqual(report["loudness"]["truePeak"], 2)

    def test_ebu_integrated_and_maximum_short_term(self):
        code, _ = self.measure("ebu", -22.7, -2.0, -18.2)
        self.assertEqual(code, 1)
        code, report = self.measure("ebu", -23.2, -2.0, -17.8)
        self.assertEqual(code, 0)
        self.assertEqual(report["loudness"]["maxShortTerm"], -17.8)
        code, report = self.measure("ebu", -23.0, -2.0, -17.7)
        self.assertEqual(code, 1)
        self.assertTrue(any(check["check"] == "short-term-loudness" for check in report["checks"]))
        code, report = self.measure("ebu", -23.0, -2.0, duration=2)
        self.assertEqual(code, 0)
        self.assertIsNone(report["loudness"]["maxShortTerm"])

    def test_atsc_true_peak(self):
        code, report = self.measure("atsc", -24.0, -1.4)
        self.assertEqual(code, 1)
        self.assertEqual(report["loudness"]["target"]["truePeakMax"], -2)
        code, _ = self.measure("atsc", -24.0, -1.5)
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
