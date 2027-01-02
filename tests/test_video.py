"""The video route, document and production contracts."""

import datetime
import json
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
        for phrase in ("Video/MP4", "Blender", "capture", "motion graphics", "hybrid", "any stage or standalone"):
            self.assertIn(phrase, video_rows[0][1])
        self.assertIn(["`presentation`", "Presentation", "`corthex-present`"], rows)
        self.assertNotIn("corthex-video", read_text(SKILLS / "corthex" / "references" / "stage-contract.md"))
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
                use, exclusions = desc.split("Not for ", 1)
                self.assertTrue(use.startswith("Use when "))
                for other in names:
                    if other != name:
                        self.assertIn(other, exclusions)
                if name == "corthex-present":
                    self.assertIn("Marp slides or an interactive HTML deck", use)
                if name == "corthex-video":
                    for phrase in (
                        "3D", "Blender", "product introduction", "screen recording", "motion graphics",
                        "3D 영상 만들어 줘", "제품 소개 영상", "홍보 영상", "릴스", "영상 편집해 줘",
                    ):
                        self.assertIn(phrase, use)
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
        start = skill.index("Start by stating the chosen route and why in one sentence, then draft the text-only scene document")
        self.assertLess(start, skill.index("## Choose by shot or layer"))
        stages = section(skill, "## Work through four stages")
        for step, title in enumerate(("Story", "Rough cut", "Production", "Finishing"), start=1):
            self.assertIn(f"{step}. **{title}.**", stages)
        story = next(line for line in stages.splitlines() if line.startswith("1. **Story.**"))
        self.assertIn("purpose and destination", story)
        self.assertIn("before making assets, generating video or rendering even a preview", stages)

        workflow = read_text(REFS / "workflow.md")
        doc = section(workflow, "## 1. Story")
        self.assertIn("the project's records location", doc)
        self.assertIn("otherwise the profile's configured records location", doc)
        self.assertIn("the user's personal agreement to the same revision and scope", doc)
        self.assertIn("A delegated stage checkpoint alone does not substitute", doc)
        steps = [line for line in doc.splitlines() if line[:2] in ("1.", "2.", "3.", "4.")]
        self.assertEqual(len(steps), 4)
        for phrase in ("first line", "why the video is being made and where it will be used", "test or practice video",
                       "as an assumption", "same agreement as the rest of the document"):
            self.assertIn(phrase, steps[0])
        for phrase in ("Follow that line with the **whole storyboard**", "matching approved SCENE ID", "title → spoken sentence → screen",
                       "cut sequence", "what moves where and how", "each cut's duration", "numbers/units with titled sources"):
            self.assertIn(phrase, steps[1])
        self.assertIn("last state", steps[2])
        self.assertIn("how long viewers can see it", steps[2])
        self.assertIn("Do not make assets, generate video or render anything before that agreement", steps[3])
        self.assertIn(["Chapter (SCENE ID for a talk)", "Title", "Intended content", "Duration"],
                      [cells(line) for line in doc.splitlines() if line.startswith("|")])
        rough = section(workflow, "## 2. Rough cut")
        self.assertIn("Play the cut muted", rough)
        self.assertIn("[Share the rough cut](checklist.md#6-review-record) and continue when it passes", rough)
        self.assertIn("[Share it for review](checklist.md#6-review-record)", section(workflow, "## 4. Finishing"))
        record = section(read_text(REFS / "checklist.md"), "## 6. Review record")
        self.assertIn("When sharing a rough cut or a final file, include the first line of its agreed scene document", record)

    def test_unavailable_generation_only_pauses_the_affected_route(self):
        rules = section(read_text(VIDEO / "SKILL.md"), "## Rules at execution")
        self.assertIn("pause that dependency and continue independent authorized work", rules)
        generation = section(read_text(REFS / "shots-and-prompts.md"), "## When blocked")
        self.assertIn("Do not switch to another provider, an alternative route or a code-drawn substitute without approval",
                      generation)
        self.assertIn("Never work around safety, access or regional restrictions", generation)
        self.assertIn("Resume only on the approved choice", generation)
        self.assertIn("Never automate a prohibited interaction", read_text(REFS / "providers.md"))
        self.assertIn("Local Blender can complete this route without a generation service", read_text(REFS / "route-3d.md"))

    def test_shot_routes_cover_each_layer_and_its_checks(self):
        skill = section(read_text(VIDEO / "SKILL.md"), "## Choose by shot or layer")
        routes = {
            "Capture": "route-capture.md",
            "3D": "route-3d.md",
            "Motion graphics": "route-motion-graphics.md",
            "Generation": "shots-and-prompts.md",
            "Hybrid": "compose.md",
        }
        headings = ("When to choose it", "Sequence and deliverables", "Pass criteria",
                    "Cost and time", "Common defects and fixes", "When blocked")
        for route, filename in routes.items():
            with self.subTest(route=route):
                self.assertIn(f"[{route}](references/{filename})", skill)
                text = read_text(REFS / filename)
                if route == "Hybrid":
                    text = section(text, "## Hybrid route")
                level = "###" if route == "Hybrid" else "##"
                positions = [text.index(f"\n{level} {heading}\n") for heading in headings]
                self.assertEqual(positions, sorted(positions))
        self.assertIn("a background that does not perform the exact event", read_text(REFS / routes["Generation"]))
        self.assertIn("every used layer and the composite are final", read_text(REFS / routes["Hybrid"]))
        self.assertIn("Exact events cannot be on a generation shot or generation layer", read_text(REFS / "timeline.md"))

    def test_overlays_use_exact_sources_and_actual_product_evidence(self):
        compose = section(read_text(REFS / "compose.md"), "## Exact overlays")
        self.assertIn("Add exact text, numbers, units, authorized logos and captions as separate editable overlays", compose)
        self.assertIn("Draw them from the titled source and approved copy", compose)
        self.assertIn("Add them in composition after generation", compose)
        capture = read_text(REFS / "route-capture.md")
        self.assertIn("Show an actual screen recording of the working software for its product evidence", capture)
        self.assertIn("Do not redraw the product UI, data, results or reviews", capture)
        self.assertIn("make the actual recording in the rough cut stage", capture)
        self.assertIn("Pause the affected claim and the whole cut's pass while it depends on that claim", capture)
        korean = read_text(REFS / "korean-text.md")
        for requirement in ("real licensed local font", "word-break: keep-all", "overflow-wrap: break-word",
                            "UTF-8 SRT", "WebVTT", "OCR can help but cannot pass the glyph check by itself"):
            self.assertIn(requirement, korean)

    def test_presentation_handoff_keeps_the_scene_contract(self):
        stage = read_text(STAGE)
        slots = [cells(line) for line in stage.splitlines() if line.startswith("|")][:8]
        self.assertEqual([row[0] for row in slots[2:]],
                         ["Inputs", "Outputs", "Human view", "Sync", "Human checkpoints", "Trace IDs"])
        rows = [cells(line) for line in section(stage, "## Output template").splitlines() if line.startswith("|")]
        self.assertEqual(rows[0], ["ID", "Message", "On screen", "Narration", "Time"])
        self.assertTrue(all(len(row) == 5 for row in rows))
        handoff = section(stage, "### Video")
        for requirement in ("Hand the approved inputs to `corthex-video`",
                            "approved script revision, unchanged five-column SCENE table",
                            "target aspect ratio, resolution/playback environment", "Authorized actual product recordings",
                            "chapter number with SCENE ID, title, intended content, duration",
                            "title → spoken sentence → screen", "No assets, video generation or rendering before that agreement",
                            "existing columns and trace IDs", "Agreed 3D or motion graphics",
                            "final captures and lines", "approved timeline hash", "full-length rehearsal"):
            self.assertIn(requirement, handoff)

    def test_final_narration_follows_picture_lock_and_line_agreement(self):
        workflow = read_text(REFS / "workflow.md")
        rough = section(workflow, "## 2. Rough cut")
        self.assertIn("Read the proposed lines aloud or estimate their timing without paid scratch narration", rough)
        production = section(workflow, "## 3. Production")
        self.assertLess(production.index("actual words, numbers, logos and captions"),
                        production.index("the user's personal agreement to the locked picture"))
        self.assertIn("with edited or newly recorded speech, or any presentation video", production)
        self.assertIn("before final narration or final video rendering", production)
        self.assertIn("even if the lines stayed the same or a presentation video has no speech", production)
        self.assertIn("send the captures and lines at picture lock to `corthex-present`", production)
        finishing = section(workflow, "## 4. Finishing")
        self.assertIn("Before final recording and again before final rendering", finishing)
        self.assertIn("`timeline-check.py --against`", finishing)
        self.assertIn("Agree on changed scenes again and remake affected audio", finishing)
        self.assertIn("must watch and listen through the entire final file and approve that file", finishing)
        self.assertIn("Compare any final voice's words and lengths", read_text(REFS / "checklist.md"))

    def test_provider_snapshot_is_dated_not_permission_to_call(self):
        providers = read_text(REFS / "providers.md")
        rows = [cells(line) for line in providers.splitlines() if line.startswith("|")]
        self.assertEqual(rows[0][-1], "Checked (KST)")
        self.assertTrue(rows[2:])
        for row in rows[2:]:
            self.assertEqual(len(row), len(rows[0]))
            self.assertTrue(all(row))
            datetime.date.fromisoformat(row[-1])
            self.assertIn("https://", " ".join(row))
        self.assertIn("before production", providers)
        self.assertIn("without making an unapproved test call", providers)
        self.assertIn("Skip retired endpoints", providers)
        self.assertIn("Google Gemini Developer API", providers)
        self.assertIn("the user's authorized browser route", providers)
        scope = section(read_text(REFS / "rights-and-cost.md"), "## Before calling or sending")
        self.assertIn("Immediately before a free or paid generation call or external transfer", scope)
        self.assertIn("the actual file versions and hashes, destination and provider", scope)
        self.assertIn("already charged amounts, the maximum exposure for jobs in progress, and the maximum charge of the next request", scope)
        self.assertIn("Poll a queued job by its existing non-secret ID before retrying", scope)
        self.assertIn("`approval_recorded` with `operation: upload`", scope)
        self.assertIn("`upload_started` for the same target and version only at actual upload start", scope)

    def test_local_audio_example_preserves_the_delivery_sample_rate(self):
        compose = section(read_text(REFS / "compose.md"), "## Sound")
        self.assertIn("ebur128=peak=true", compose)
        normalize = next(line for line in compose.splitlines()
                         if line.startswith("'<ffmpeg>'") and "loudnorm=" in line)
        self.assertIn("-ar 48000", normalize)
        self.assertIn("-c:v copy", normalize)
        self.assertIn("Re-run the measurement", compose)
        self.assertIn("event time + distance / 343 m/s", compose)
        self.assertIn("a direct attack, the material's decaying resonance", compose)

    def test_lamp_examples_share_the_storyboard_revision(self):
        manifest = load_json(REFS / "manifest.example.json")
        starter = load_json(VIDEO / "assets" / "starter-3d" / "timeline.example.json")
        timeline_block = read_text(REFS / "timeline.md").split("```json\n", 1)[1].split("\n```", 1)[0]
        guide = json.loads(timeline_block)
        for example in (starter, guide):
            self.assertEqual(example["video"], manifest["video"])
            self.assertEqual(example["storyboard"], manifest["storyboard"])

    def test_manifest_records_pending_approvals_and_sourced_composition(self):
        manifest = load_json(REFS / "manifest.example.json")
        self.assertEqual(manifest["storyboard"], manifest["scene_document"]["revision"])
        approvals = manifest["approvals"]
        self.assertEqual(approvals["conditional"], [])
        for key in ("scene_document", "picture_and_lines", "final_playback"):
            with self.subTest(approval=key):
                self.assertEqual(approvals[key]["status"], "pending")
                self.assertIsNone(approvals[key]["record"])
                self.assertIn("decision_at", approvals[key])
        self.assertIn("withdrawn", manifest["approval_statuses"])
        self.assertIn("not_applicable", manifest["approval_statuses"])
        self.assertEqual(approvals["picture_and_lines"]["agreed_timeline"], {"path": None, "sha256": None})
        self.assertIsNone(approvals["final_playback"]["mp4_sha256"])
        self.assertIsNone(manifest["agreed_edit_list"]["sha256"])
        self.assertIsNone(manifest["budget"]["approved_ceiling"])
        self.assertEqual(manifest["budget"]["charged"], 0)
        self.assertEqual(manifest["authorized_transfers"], [])
        for key in ("sha256", "rights", "charged_cost", "non_secret_task_id"):
            self.assertIn(key, manifest["candidate_record_fields"])
        self.assertIn("source_title_and_reference", manifest["overlay_record_fields"])
        self.assertIsNone(manifest["deliverables"]["mp4_path"])
        for container in (manifest, manifest["shots"][0], manifest["composition"]):
            self.assertFalse({"fps", "frames", "edit_in_seconds", "source_in_seconds"} & container.keys())
        finishing = section(read_text(REFS / "workflow.md"), "## 4. Finishing")
        self.assertIn("Replacing the file requires a new playback check and approval", finishing)
        self.assertIn("picture and sound on both sides of each cut come from the agreed source IDs, versions and spans",
                      read_text(REFS / "checklist.md"))


if __name__ == "__main__":
    unittest.main()
