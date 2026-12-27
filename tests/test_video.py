"""The independent video production contract, including document-first approval."""

import datetime
import unittest

from _common import PLUGINS, load_json, read_text, section, split_frontmatter

SKILLS = PLUGINS / "corthex" / "skills"
VIDEO = SKILLS / "corthex-video"
REFS = VIDEO / "references"
PRESENT = SKILLS / "corthex-present"
STAGE = PRESENT / "references" / "presentation.md"
UXUI = SKILLS / "corthex-uxui"


def cells(line):
    return [cell.strip() for cell in line.strip("|").split("|")]


class VideoContractTest(unittest.TestCase):
    def test_video_is_routed_to_a_production_skill_not_a_stage(self):
        entry = section(read_text(SKILLS / "corthex" / "SKILL.md"), "## 4. Route to a stage")
        rows = [cells(line) for line in entry.splitlines() if line.startswith("|")]
        video_rows = [row for row in rows if row[2] == "`corthex-video`"]
        self.assertEqual(len(video_rows), 1)
        self.assertEqual(video_rows[0][0], "—")
        self.assertTrue(video_rows[0][1].startswith("Video or MP4 production"))
        self.assertIn("at any stage or on its own", video_rows[0][1])
        self.assertIn(["`presentation`", "Presentation", "`corthex-present`"], rows)
        contract = read_text(SKILLS / "corthex" / "references" / "stage-contract.md")
        self.assertNotIn("corthex-video", contract)
        self.assertTrue((VIDEO / "scripts" / "media-check.py").is_file())
        self.assertFalse((UXUI / "scripts" / "media-check.py").exists())
        self.assertFalse((UXUI / "references" / "video.md").exists())
        self.assertTrue((UXUI / "scripts" / "page-check.js").is_file())
        self.assertTrue((UXUI / "scripts" / "interaction-check.py").is_file())

    def test_descriptions_separate_deliverable_owners(self):
        names = ("corthex-present", "corthex-uxui", "corthex-video", "corthex-diagram")
        for name in names[:-1]:
            with self.subTest(skill=name):
                desc = split_frontmatter(read_text(SKILLS / name / "SKILL.md"))[0]["description"]
                use, not_for = desc.split("Not for ", 1)
                self.assertTrue(use.startswith("Use when "))
                if name == "corthex-present":
                    self.assertIn("Marp slides or an interactive HTML deck", use)
                for other in names:
                    if other != name:
                        self.assertIn(other, not_for)
        uxui = read_text(UXUI / "SKILL.md")
        self.assertIn("Not for video or MP4 — use corthex-video", uxui)
        self.assertNotIn("build each scene in HTML", uxui)
        self.assertNotIn("loudness", uxui)
        diagram = SKILLS / "corthex-diagram"
        description = split_frontmatter(read_text(diagram / "SKILL.md"))[0]["description"]
        self.assertTrue(description.startswith("Use when "))
        self.assertIn("Generate checked SVG from JSON", description)
        guide = read_text(diagram / "references" / "choose.md")
        for name in names[:-1]:
            self.assertIn(name, guide)

    def test_document_agreement_precedes_any_generation_or_render(self):
        skill = read_text(VIDEO / "SKILL.md")
        rules = section(skill, "## Required production rules")
        first = rules[rules.index("1. **Write the scene document first.") : rules.index("2. **Plan")]
        self.assertIn("chapter number, title, intended content and duration", first)
        self.assertIn("title → spoken sentence → screen", first)
        self.assertIn("what moves, where and how", first)
        self.assertIn("each cut's duration, and any number and its source", first)
        self.assertIn("project records location (else the profile's records location)", first)
        self.assertIn("Have the user agree", first)
        self.assertIn("before generating assets, video or rendering anything", first)
        self.assertIn("before gate A", first)
        self.assertIn("a delegated stage checkpoint alone does not substitute", first)
        self.assertIn("not video gates A–C", first)
        self.assertIn("Make generation calls (free or paid) only after gate A", rules)
        self.assertIn("five-column SCENE table", first)

        workflow = read_text(REFS / "workflow.md")
        self.assertIn("before any generation call (free or paid)", workflow)
        doc = section(workflow, "## First approval")
        steps = [line for line in doc.splitlines() if line[:2] in ("1.", "2.", "3.", "4.")]
        self.assertEqual(len(steps), 4)
        self.assertIn("Whole storyboard first", steps[0])
        self.assertIn("matching approved SCENE ID", steps[0])
        self.assertIn("title → spoken sentence → screen", steps[1])
        self.assertIn("numbers/units with titled sources", steps[1])
        for phrase in ("cut sequence", "what moves where and how", "each cut's duration"):
            self.assertIn(phrase, steps[2])
        self.assertIn("Do not generate any asset, video or render anything before that agreement", steps[3])
        self.assertIn("before gate A", steps[3])
        self.assertIn(["Chapter (SCENE ID for a talk)", "Title", "Intended content", "Duration"],
                      [cells(line) for line in doc.splitlines() if line.startswith("|")])

        checklist = section(read_text(REFS / "checklist.md"), "## 1. Gates")
        gates = [line for line in checklist.splitlines() if line.startswith("- ")]
        self.assertIn("No asset generation, video generation or rendering before this agreement", gates[0])
        self.assertIn("title → spoken sentence → screen", gates[0])
        self.assertIn("each chapter links to its SCENE ID", gates[0])
        for letter in ("A", "B", "C"):
            self.assertTrue(any(line.startswith("- Gate %s:" % letter) for line in gates[1:]))

    def test_no_pictorial_code_scene_or_unapproved_fallback(self):
        rules = section(read_text(VIDEO / "SKILL.md"), "## Required production rules")
        self.assertIn("Scene imagery comes from generated imagery, filmed footage or actual screen recordings", rules)
        self.assertIn("Do not draw characters, backgrounds or pictorial scenes with code shapes", rules)
        self.assertIn("The only code-scene exception is when the form itself is the message", rules)
        self.assertIn("explicit approval at gate A", rules)
        self.assertIn("Stop if generation is unavailable", rules)
        self.assertIn("Do not fall back to code-drawn imagery, an unapproved provider", rules)
        self.assertIn("Resume only on the approved choice", rules)
        compose = read_text(REFS / "compose.md")
        self.assertIn("A code scene is never a fallback for an unavailable generator", compose)
        providers = read_text(REFS / "providers.md")
        self.assertIn("If generation is unavailable, follow the stop rule", providers)
        self.assertIn("Never automate a prohibited interaction", providers)

    def test_overlays_use_exact_sources_and_actual_product_evidence(self):
        rules = section(read_text(VIDEO / "SKILL.md"), "## Required production rules")
        self.assertIn("Add text, numbers, logos and captions as separate overlays in the composition stage", rules)
        self.assertIn("not by asking a generation model to draw them into the picture", rules)
        self.assertIn("Render Korean with an actual font", rules)
        self.assertIn("Use only sourced values and authorized logos", rules)
        self.assertIn("Show an actual screen recording of the approved working product", rules)
        self.assertIn("Do not redraw the product's UI, data, results or client reviews", rules)
        korean = read_text(REFS / "korean-text.md")
        for requirement in ("word-break: keep-all", "overflow-wrap: break-word", "UTF-8 SRT",
                            "WebVTT", "OCR can help but cannot pass the glyph check by itself"):
            self.assertIn(requirement, korean)

    def test_presentation_handoff_keeps_the_scene_contract(self):
        stage = read_text(STAGE)
        slots = [cells(line) for line in stage.splitlines() if line.startswith("|")][:8]
        self.assertEqual([row[0] for row in slots[2:]],
                         ["Inputs", "Outputs", "Human view", "Sync", "Human checkpoints", "Trace IDs"])
        template = section(stage, "## Output template")
        rows = [cells(line) for line in template.splitlines() if line.startswith("|")]
        self.assertEqual(rows[0], ["ID", "Message", "On screen", "Narration", "Time"])
        self.assertTrue(all(len(row) == 5 for row in rows))
        video = section(stage, "### Video")
        for requirement in ("Hand the approved inputs to `corthex-video`",
                            "approved script revision, unchanged five-column SCENE table",
                            "target aspect ratio, resolution/playback environment", "Authorized actual product recordings",
                            "chapter number with SCENE ID, title, intended content, duration",
                            "title → spoken sentence → screen", "No assets, video generation or rendering before that agreement",
                            "not new columns or trace IDs", "full-length rehearsal"):
            self.assertIn(requirement, video)

    def test_final_narration_follows_picture_lock_and_line_agreement(self):
        workflow = read_text(REFS / "workflow.md")
        steps = section(workflow, "## 0–8: what moves the work forward")
        rows = {cells(line)[0]: cells(line) for line in steps.splitlines() if line.startswith("|")}
        self.assertIn("scratch narration timed from the agreed lines or read aloud, not the final voice",
                      rows["4. Animatic"][1])
        self.assertIn("scratch narration and approved sound", rows["6. Edit"][1])
        self.assertIn("lock the picture, then return the lines to `corthex-present`", rows["6. Edit"][3])
        self.assertIn("final narration made from the lines agreed after picture lock", rows["7. Compose"][1])
        self.assertIn("recorded agreement to the locked picture and its lines predates final narration", rows["7. Compose"][3])
        for requirement in ("For standalone video, do that check here with the user",
                            "the user's personal agreement on the final picture and its lines",
                            "record `storyboard_agreed`", "before making final narration audio or rendering the final video",
                            "do not generate paid scratch narration", "does not replace the first scene-document approval or gates A–C"):
            self.assertIn(requirement, section(read_text(VIDEO / "SKILL.md"), "## Picture lock and final narration"))
        compose = section(read_text(REFS / "compose.md"), "## 3. Sound and delivery")
        self.assertIn("Make the final narration last, from the lines agreed after the picture is locked", compose)
        self.assertIn("with no paid scratch narration", compose)
        self.assertIn("renew the agreement and remake the affected scene's audio", compose)
        checks = section(read_text(REFS / "checklist.md"), "## 1. Gates")
        self.assertIn("after picture lock and before final narration or the final video", checks.lower())
        self.assertIn("Compare the final voice files' words and lengths", checks)

    def test_provider_snapshot_is_dated_not_permission_to_call(self):
        for name in ("providers.md", "rights-and-cost.md"):
            text = read_text(REFS / name)
            current = None
            count = 0
            for line in text.splitlines():
                if not line.startswith("|"):
                    current = None
                    continue
                row = cells(line)
                if row[-1] == "Checked (KST)":
                    current = len(row)
                elif current is not None and not row[0].startswith("---"):
                    self.assertEqual(len(row), current)
                    self.assertTrue(all(row))
                    datetime.date.fromisoformat(row[-1])
                    self.assertIn("https://", line)
                    count += 1
            self.assertGreaterEqual(count, 10)
        providers = read_text(REFS / "providers.md")
        self.assertIn("before production", providers)
        self.assertIn("Do not start a generation to test credentials or availability without gate A", providers)
        self.assertIn("Do not select ended services", providers)
        self.assertIn("Gemini Developer API", providers)
        self.assertIn("Aside where configured", providers)

    def test_local_audio_example_preserves_the_delivery_sample_rate(self):
        compose = section(read_text(REFS / "compose.md"), "## 3. Sound and delivery")
        self.assertIn("ebur128=peak=true", compose)
        normalize = next(line for line in compose.splitlines()
                         if line.startswith("ffmpeg ") and "loudnorm=" in line)
        self.assertIn("-ar 48000", normalize)
        self.assertIn("-c:v copy", normalize)
        self.assertIn("Re-run the measurement", compose)

    def test_manifest_records_pending_approvals_and_sourced_composition(self):
        manifest = load_json(REFS / "manifest.example.json")
        self.assertEqual(manifest["scene_document"], {"location": None, "revision": None, "agreement": None})
        self.assertEqual(manifest["approvals"],
                         {"production_plan_A": None, "selected_assets_B": None, "full_playback_C": None})
        self.assertIsNone(manifest["budget"]["approved_ceiling"])
        self.assertEqual(manifest["budget"]["charged"], 0)
        self.assertEqual(manifest["authorized_transfers"], [])
        shot = manifest["shots"][0]
        self.assertTrue(shot["id"].startswith(shot["scene"] + "/"))
        self.assertIsNone(shot["chosen"]["sha256"])
        self.assertIn("sha256", shot["candidate_record_fields"])
        self.assertIn("source_title_and_reference", manifest["overlay_record_fields"])
        self.assertIn("rights", shot["candidate_record_fields"])
        self.assertIn("charged_cost", shot["candidate_record_fields"])
        self.assertIn("non_secret_task_id", shot["candidate_record_fields"])
        self.assertIsNone(manifest["deliverables"]["mp4_path"])


if __name__ == "__main__":
    unittest.main()
