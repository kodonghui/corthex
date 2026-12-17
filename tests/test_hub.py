"""Checks the corthex-nexus plugin: the hub script, its page and the push client."""

import http.server
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock
from pathlib import Path

from _common import PLUGINS, read_text, section

SKILL = PLUGINS / "corthex-nexus" / "skills" / "corthex-hub"
SCRIPT = SKILL / "scripts" / "hub.py"
TEMPLATE = SKILL / "assets" / "hub.html"
CORE = PLUGINS / "corthex" / "skills"
CONTRACT = CORE / "corthex" / "references" / "stage-contract.md"
NOW = "2026-01-12T10:00:00+09:00"
FENCE = re.compile(r"^(`{3,})[\w-]*\s*$")

# Where each stage skill's output template is written: (path, skill, reference, block).
TEMPLATES = (
    ("docs/01-domain/domain.md", "corthex-discover", "01-domain", 0),
    ("docs/02-prd/requirements.md", "corthex-define", "02-prd", 0),
    ("docs/03-user-flow/FL-001.md", "corthex-define", "03-user-flow", 0),
    ("docs/04-functional-spec/spec.md", "corthex-define", "04-functional-spec", 0),
    ("db/schema.sql", "corthex-contract", "05-erd", 0),
    ("api/openapi.yaml", "corthex-contract", "06-api", 0),
    ("docs/07-sitemap/sitemap.yaml", "corthex-screen", "07-sitemap", 0),
    ("docs/08-screens/SCR-002.md", "corthex-screen", "08-screen-states", 0),
    ("docs/10-wbs/wbs.md", "corthex-build", "10-wbs", 0),
    ("docs/12-qa/test-plan.md", "corthex-build", "12-qa", 0),
    ("docs/12-qa/bugs/BUG-001.md", "corthex-build", "12-qa", 1),
    ("docs/13-presentation/script.md", "corthex-present", "13-presentation", 0),
)


def load_script():
    spec = importlib.util.spec_from_file_location("corthex_hub", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


hub = load_script()


def output_blocks(skill, stage):
    """The fenced blocks under "## Output template" in a stage's reference file."""
    # This helper also feeds legacy fixtures with the current templates.
    aliases = {"02-brief": "brief", "02-policies": "policies", "08-screen-states": "screen-spec"}
    reference = aliases.get(stage, hub.STAGE_ALIASES.get(stage, stage))
    text = read_text(CORE / skill / "references" / (reference + ".md"))
    lines = text[text.index("## Output template"):].splitlines()
    blocks = []
    index = 0
    while index < len(lines):
        match = FENCE.match(lines[index])
        if not match:
            index += 1
            continue
        end = next(i for i in range(index + 1, len(lines)) if lines[i].strip() == match.group(1))
        blocks.append("\n".join(lines[index + 1:end]) + "\n")
        index = end + 1
    return blocks


def contract_rows():
    rows = {}
    for line in read_text(CONTRACT).splitlines():
        match = re.match(r"^\| [0-9]+ \| `([a-z-]+)` \|", line)
        if match:
            rows[match.group(1)] = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return rows


class HubCase(unittest.TestCase):
    """A home folder and a project repository in a temporary folder."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name).resolve()
        self.home = self.base / "home"
        self.repo = self.base / "work" / "acme-shop"
        (self.home / ".corthex").mkdir(parents=True)
        self.repo.mkdir(parents=True)
        self.record_home_patch = mock.patch.object(hub.companion("records"), "guard_home", return_value=self.home)
        self.record_home_patch.start()
        self.addCleanup(self.record_home_patch.stop)

    def tearDown(self):
        self.record_home_patch.stop()
        self.tmp.cleanup()

    def write(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
        path.write_text(text, encoding="utf-8")

    def project(self, **fields):
        settings = {"name": "acme-shop", "title": "Acme Shop", "team": True}
        settings.update(fields)
        self.write(self.repo / ".corthex" / "project.json", settings)

    def register(self, **entry):
        project = {"name": "acme-shop", "path": str(self.repo)}
        project.update(entry)
        self.write(self.home / ".corthex" / "projects.json", {"projects": [project]})

    def snapshot(self, extra=None):
        ((_, project, reason),) = hub.select_projects(self.home, [], self.repo, extra)
        self.assertIsNotNone(project, reason)
        return hub.make_snapshot(project, hub.load_status(self.home, project.name), NOW, home=self.home)

    def items(self, snapshot):
        return {item["id"]: item for item in snapshot["items"]}

    def found(self, snapshot, rule):
        return [check for check in snapshot["checks"] if check["rule"] == rule]

    def refs(self, snapshot, rule):
        return sorted(ref for check in self.found(snapshot, rule) for ref in check.get("refs", ()))


class StageTableTest(unittest.TestCase):
    def test_stages_match_the_contract(self):
        rows = contract_rows()
        prefixes = dict(hub.KINDS)
        self.assertEqual(list(hub.STAGE_KEYS), list(rows))
        self.assertEqual(len(rows), 15)
        for key, name, default, kinds, _ in hub.STAGES:
            with self.subTest(stage=key):
                order, _, stage, _, creates, source = rows[key]
                self.assertEqual(int(order), hub.STAGE_ORDER[key])
                self.assertEqual(name, stage)
                listed = re.findall(r"\b[A-Z]{2,}\b", creates) if not creates.startswith("none") else []
                if key == "wireframe":
                    listed = ["SCR"]
                self.assertEqual([prefixes[kind] for kind in kinds], listed)
                paths = re.findall(r"`([^`]+)`", source)
                if key == "requirements":
                    self.assertEqual(paths, [default, hub.POLICY_SOURCE])
                elif key == "wireframe":
                    self.assertEqual(paths[:2], [default, hub.SCREEN_SOURCE])
                else:
                    self.assertEqual(default, paths[0] if paths else None)
        self.assertIn("DEC", read_text(CONTRACT))

    def test_kinds_match_the_contract(self):
        line = next(line for line in read_text(CONTRACT).splitlines() if "with these keys:" in line)
        self.assertEqual(list(hub.KIND_NAMES), re.findall(r"`([a-z][a-z_]*)`", line.split("with these keys:")[1]))


class IdFormatTest(unittest.TestCase):
    def test_ids_are_found_only_as_whole_words(self):
        ids = hub.IdFormat({})
        text = "REQ-001, XREQ-002, REQ-003a, REQ-1234567, SPEC-4이며 (TC-12)"
        self.assertEqual([found[0] for found in ids.find(text)], ["REQ-001", "SPEC-4", "TC-12"])

    def test_project_prefixes(self):
        ids = hub.IdFormat({"spec": {"prefix": ["AUTH", "CHAT"], "digits": 3}, "requirement": "FR", "flow": "FR"})
        self.assertEqual(ids.kind("AUTH-001"), "spec")
        self.assertEqual(ids.kind("FR-01"), "requirement")
        self.assertIsNone(ids.kind("REQ-001"))
        self.assertEqual(ids.clashes, [("FR", "requirement", "flow")])
        self.assertEqual(ids.whole("SCR-002#empty"), ("SCR-002", "screen", "empty"))
        self.assertIsNone(ids.whole("SCR-002 empty"))

    def test_brief_prefixes_keep_existing_project_assignments(self):
        self.assertIsNone(hub.IdFormat({}).kind("GOAL-001"))
        ids = hub.IdFormat({"task": "GOAL", "goal": "OUTCOME"}, include_brief=True)
        self.assertEqual(ids.whole("GOAL-001"), ("GOAL-001", "task", None))
        self.assertEqual(ids.whole("OUTCOME-001"), ("OUTCOME-001", "goal", None))
        self.assertEqual(ids.whole("METRIC-001"), ("METRIC-001", "metric", None))
        self.assertEqual(hub.IdFormat({"task": "GOAL"}, include_brief=True).clashes, [])

    def test_id_column_keeps_the_first_matching_header(self):
        self.assertEqual(hub.id_column(["번호", "id", "name"]), 0)
        self.assertEqual(hub.id_column(["번호", "name"]), 0)
        self.assertEqual(hub.id_column(["번호", "name", "goal id"]), 0)
        self.assertEqual(hub.id_column(["requirement id", "번호", "name"]), 0)
        self.assertEqual(hub.id_column(["id", "goal id", "name"]), 0)

    def test_hyphenated_prefixes_and_longest_match(self):
        ids = hub.IdFormat({"policy": {"prefix": ["POL-ROLE", "POL-FORM", "POL-1"], "digits": 2},
                            "requirement": "POL"})
        text = "POL-ROLE-01, POL-FORM-02, POL-1-03, POL-04"
        self.assertEqual([(i, k) for i, k, _ in ids.find(text)],
                         [("POL-ROLE-01", "policy"), ("POL-FORM-02", "policy"),
                          ("POL-1-03", "policy"), ("POL-04", "requirement")])
        self.assertEqual(ids.kind("POL-ROLE-01"), "policy")
        self.assertEqual(ids.whole("POL-ROLE-01"), ("POL-ROLE-01", "policy", None))
        self.assertEqual(ids.lead("POL-FORM-02 A form rule")[-1], "A form rule")
        self.assertEqual(sorted(["POL-ROLE-10", "POL-ROLE-2", "POL-FORM-11"], key=hub.id_key),
                         ["POL-FORM-11", "POL-ROLE-2", "POL-ROLE-10"])


class PolicyTest(HubCase):
    def setUp(self):
        super().setUp()
        source = Path(__file__).parent / "fixtures" / "policies"
        for path in source.rglob("*"):
            if path.is_file():
                self.write(self.repo / path.relative_to(source), read_text(path))
        self.policy_file = self.repo / hub.LEGACY_LAYOUT.policy_source
        self.req_file = self.repo / "docs/02-prd/requirements.md"
        self.spec_file = self.repo / "docs/04-functional-spec/spec.md"
        self.tc_file = self.repo / "docs/12-qa/test-plan.md"

    def test_default_policy_file_and_clean_links(self):
        snapshot = self.snapshot()
        self.assertEqual(snapshot["summary"]["items"], 10)
        self.assertEqual(snapshot["summary"]["kinds"]["policy"], 5)
        self.assertEqual(snapshot["summary"]["checks"], {"error": 0, "warn": 1, "info": 1})
        self.assertEqual(snapshot["stages"]["02-prd"]["files"], 2)
        self.assertEqual(snapshot["stages"]["02-prd"]["items"], 6)
        items = self.items(snapshot)
        self.assertIn("POL-001", items["REQ-001"]["links"])
        self.assertIn("POL-001", items["SPEC-001"]["links"])
        self.assertIn("POL-001", items["TC-001"]["links"])
        self.assertEqual(items["POL-002"]["title"], "Only the addressed invitee may accept.")
        self.assertIn("DEC-001", items["POL-002"]["links"])
        self.assertEqual(items["POL-004"]["status"], "open")

    def test_warnings_require_actual_users_and_detect_open_and_removed(self):
        # The policy still claims that the REQ/SPEC use it, but neither does.
        self.write(self.req_file, read_text(self.req_file).replace("POL-002", "POL-004"))
        self.write(self.spec_file, read_text(self.spec_file).replace("POL-002", "POL-005"))
        self.write(self.tc_file, read_text(self.tc_file).replace("SPEC-001, POL-001", "SPEC-001, POL-001, POL-005", 1))
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "policy-unused"), ["POL-002"])
        self.assertEqual(self.refs(snapshot, "policy-inactive-ref"),
                         ["POL-004", "POL-005", "POL-005", "REQ-001", "SPEC-001", "TC-001"])
        self.assertEqual(snapshot["summary"]["checks"]["warn"], 5)
        # An inactive consumer is not a use of an active policy.
        self.write(self.req_file, read_text(self.req_file).replace("active | POL-001", "removed | POL-001"))
        self.assertNotIn("REQ-001", self.refs(self.snapshot(), "policy-inactive-ref"))

    def test_existing_project_without_policies_does_not_gain_a_kind_or_warning(self):
        self.policy_file.unlink()
        snapshot = self.snapshot()
        self.assertEqual(snapshot["summary"]["items"], 5)
        self.assertEqual(snapshot["summary"]["checks"], {"error": 0, "warn": 1, "info": 1})
        self.assertNotIn("POL", snapshot["ids"])
        self.assertEqual(snapshot["stages"]["02-prd"]["files"], 1)
        self.assertNotIn("POL-001", self.items(snapshot)["REQ-001"].get("links", ()))

    def test_policy_setting_and_area_prefixes(self):
        for path in (self.policy_file, self.req_file, self.spec_file, self.tc_file):
            text = read_text(path)
            for n in range(1, 6):
                prefix = "POL-ROLE" if n % 2 else "POL-FORM"
                text = text.replace("POL-%03d" % n, "%s-%02d" % (prefix, n))
            self.write(path, text)
        custom = self.repo / "rules" / "invitations.md"
        self.write(custom, read_text(self.policy_file))
        self.policy_file.unlink()
        self.project(ids={"policy": {"prefix": ["POL-ROLE", "POL-FORM"], "digits": 2}},
                     stages={"02-prd": {"source": "docs/02-prd/requirements.md", "policies": "rules/invitations.md"}})
        snapshot = self.snapshot()
        self.assertEqual(snapshot["summary"]["checks"], {"error": 0, "warn": 1, "info": 1})
        items = self.items(snapshot)
        self.assertTrue(items["POL-ROLE-01"]["where"].startswith("rules/invitations.md:"))
        self.assertIn("POL-FORM-02", items["REQ-001"]["links"])
        self.assertEqual(snapshot["summary"]["kinds"]["policy"], 5)
        self.write(custom, read_text(custom) + "\n~~~mermaid\nstateDiagram-v2\n  Issued --> Expired: POL-ROLE-05, POL-FORM-99\n~~~\n")
        self.assertEqual(self.refs(self.snapshot(), "policy-figure-ref"), ["POL-FORM-99", "POL-ROLE-05"])
        self.write(custom, read_text(custom).replace("POL-ROLE-03", "POL-ROLE-003"))
        self.assertEqual(self.refs(self.snapshot(), "id-format"), ["POL-ROLE-003"])

    def test_primary_folder_does_not_scan_policy_twice(self):
        self.project(stages={"02-prd": {"source": "docs/02-prd/"}})
        snapshot = self.snapshot()
        self.assertEqual(snapshot["stages"]["02-prd"]["files"], 3)
        self.assertEqual(snapshot["summary"]["items"], 10)
        self.assertFalse(self.found(snapshot, "duplicate-id"))

    def test_policy_alone_does_not_establish_that_requirements_were_read(self):
        self.req_file.unlink()
        # A genuine undefined policy still warns; the unseen REQ is not a gap
        # that the hub can establish from policy text.
        self.write(self.spec_file, read_text(self.spec_file).replace("POL-002", "POL-999"))
        self.write(self.repo / "rules" / "policies.md", read_text(self.policy_file))
        (self.repo / "empty").mkdir()
        for stages in ({}, {"02-prd": {"human": "notion", "link": "https://example.invalid/requirements"}},
                       {"02-prd": {"source": "rules/", "policies": "rules/policies.md"}},
                       {"02-prd": {"source": "empty/"}}):
            with self.subTest(stages=stages):
                self.project(stages=stages)
                snapshot = self.snapshot()
                stage = snapshot["stages"]["02-prd"]
                self.assertFalse(stage.get("read"))
                self.assertEqual(stage["items"], 5)
                self.assertEqual(stage["files"], 1)
                self.assertEqual(self.refs(snapshot, "unknown-ref"), ["POL-999"])
        # A real requirements source brings its usual unknown-ID check back.
        self.write(self.req_file, "# Requirements\n")
        self.project()
        self.assertEqual(self.refs(self.snapshot(), "unknown-ref"), ["POL-999", "REQ-001"])

    def test_conventional_policy_file_inside_custom_primary_source(self):
        self.policy_file.unlink()
        policy = Path(__file__).parent / "fixtures/policies/docs/02-prd/policies.md"
        self.write(self.repo / "planning/requirements.md", read_text(self.req_file))
        for name in ("policies.md", "rules/policies.md"):
            with self.subTest(name=name):
                path = self.repo / "planning" / name
                self.write(path, read_text(policy))
                self.project(stages={"02-prd": {"source": "planning/"}})
                snapshot = self.snapshot()
                self.assertTrue(snapshot["stages"]["02-prd"]["read"])
                self.assertEqual(snapshot["stages"]["02-prd"]["files"], 2)
                self.assertEqual(snapshot["summary"]["kinds"]["policy"], 5)
                self.assertEqual(self.items(snapshot)["POL-001"]["where"], "planning/" + name + ":5")
                self.assertFalse(self.found(snapshot, "duplicate-id"))
                path.unlink()

    def test_conventional_policy_file_inside_aliased_source(self):
        shared = self.base / "shared"
        self.write(shared / "planning/requirements.md", read_text(self.req_file))
        self.write(shared / "planning/policies.md", read_text(self.policy_file))
        self.policy_file.unlink()
        self.project(repos={"shared": "https://github.com/example/shared"},
                     stages={"02-prd": {"source": "shared:planning/"}})
        snapshot = self.snapshot(extra={"shared": str(shared)})
        self.assertEqual(snapshot["summary"]["kinds"]["policy"], 5)
        self.assertEqual(self.items(snapshot)["POL-001"]["where"], "shared:planning/policies.md:5")
        self.assertFalse(self.found(snapshot, "duplicate-id"))

    def test_policy_table_with_unconfigured_nonstandard_name_warns(self):
        self.write(self.repo / "planning/custom.md", read_text(self.policy_file))
        self.policy_file.unlink()
        self.project(stages={"02-prd": {"source": "planning/"}})
        snapshot = self.snapshot()
        self.assertNotIn("policy", snapshot["summary"]["kinds"])
        messages = [warning["message"] for warning in self.found(snapshot, "policy-fields")]
        self.assertTrue(messages)
        self.assertTrue(all("set stages.02-prd.policies" in message for message in messages))
        self.project(stages={"02-prd": {"source": "planning/", "policies": "planning/custom.md"}})
        self.assertEqual(self.snapshot()["summary"]["kinds"]["policy"], 5)

    def test_brief_path_is_metadata_only_and_does_not_create_ids(self):
        source = {"source": "docs/02-prd/requirements.md"}
        self.project(stages={"02-prd": source})
        before = self.snapshot()
        self.write(self.repo / "planning" / "brief.md", "# Product brief\n\nA reference to REQ-999 is not an item.\n")
        self.project(stages={"02-prd": dict(source, brief="planning/brief.md")})
        self.assertEqual(self.snapshot(), before)
        self.project(stages={"02-prd": dict(source, brief="no-copy-yet.md")})
        self.assertEqual(self.snapshot(), before)

    def test_policy_template_and_missing_fields(self):
        (template,) = output_blocks("corthex-define", "02-policies")
        self.write(self.policy_file, template)
        snapshot = self.snapshot()
        self.assertEqual(snapshot["summary"]["kinds"]["policy"], 3)
        self.assertFalse(self.found(snapshot, "duplicate-id"))
        self.assertFalse(self.found(snapshot, "policy-fields"))
        self.assertFalse(self.found(snapshot, "policy-figure-ref"))
        self.assertTrue(any("still pending" in c["message"] for c in self.found(snapshot, "policy-unused")))
        self.write(self.policy_file, template.replace("CTX-001 | DEC-004 |", "CTX-001 | |", 1))
        self.assertEqual(self.refs(self.snapshot(), "policy-fields"), ["POL-001"])
        self.write(self.policy_file, template.replace("| POL-001 |", "| |", 1))
        self.assertEqual(len(self.found(self.snapshot(), "policy-fields")), 1)

    def test_struck_policy_row_is_ignored_but_live_row_without_id_warns(self):
        text = read_text(self.policy_file)
        row = next(line for line in text.splitlines() if line.startswith("| POL-005 |"))
        struck = "| " + " | ".join("~~" + cell.strip() + "~~" for cell in row.strip("|").split("|")) + " |"
        self.write(self.policy_file, text.replace(row, struck))
        snapshot = self.snapshot()
        self.assertNotIn("POL-005", self.items(snapshot))
        self.assertFalse(self.found(snapshot, "policy-fields"))
        self.write(self.policy_file, text.replace(row, row.replace("POL-005", "")))
        self.assertEqual(len(self.found(self.snapshot(), "policy-fields")), 1)

    def test_policy_status_with_annotations_uses_the_leading_word(self):
        text = read_text(self.policy_file)
        self.write(self.policy_file, text.replace("active |", "Active (since 2026-01-05) |")
                   .replace("| open |", "| open — question 2 |").replace("| removed |", "| removed, decision recorded |"))
        self.write(self.req_file, read_text(self.req_file).replace("POL-002", "POL-004"))
        self.write(self.spec_file, read_text(self.spec_file).replace("POL-002", "POL-005"))
        self.write(self.tc_file, read_text(self.tc_file).replace("SPEC-001, POL-001", "SPEC-001, POL-001, POL-005", 1))
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "policy-unused"), ["POL-002"])
        self.assertEqual(self.refs(snapshot, "policy-inactive-ref"),
                         ["POL-004", "POL-005", "POL-005", "REQ-001", "SPEC-001", "TC-001"])

    def test_policy_reason_and_test_only_use(self):
        self.write(self.req_file, read_text(self.req_file).replace(", POL-002", ""))
        self.write(self.spec_file, read_text(self.spec_file).replace(", POL-002", ""))
        self.write(self.tc_file, read_text(self.tc_file).replace("SPEC-001, POL-001", "SPEC-001, POL-001, POL-002", 1))
        self.assertEqual(self.refs(self.snapshot(), "policy-unused"), ["POL-002"])
        text = read_text(self.policy_file)
        self.write(self.policy_file, text.replace("none: manual operating rule", "none"))
        self.assertEqual(self.refs(self.snapshot(), "policy-unused"), ["POL-002", "POL-003"])
        self.write(self.policy_file, text.replace("none: manual operating rule", "Manual operating rule"))
        self.assertEqual(self.refs(self.snapshot(), "policy-unused"), ["POL-002"])
        self.write(self.policy_file, text.replace("REQ-001, SPEC-001 | Other invitee rejected",
                                                "none: manual identity check | Other invitee rejected"))
        self.assertFalse(self.found(self.snapshot(), "policy-unused"))

    def test_pending_used_by_remains_a_warning_until_replaced(self):
        text = read_text(self.policy_file)
        self.write(self.policy_file, text.replace("none: manual operating rule", "pending: add the operator rule")
                   .replace("REQ-001, SPEC-001 | Other invitee rejected",
                            "Pending: reflect the rule in REQ-001 | Other invitee rejected"))
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "policy-unused"), ["POL-002", "POL-003"])
        self.assertTrue(all("still pending" in c["message"] for c in self.found(snapshot, "policy-unused")))
        self.write(self.policy_file, text)
        self.assertFalse(self.found(self.snapshot(), "policy-unused"))

    def test_policy_figures_do_not_define_items_or_supply_downstream_coverage(self):
        self.write(self.req_file, read_text(self.req_file).replace(", POL-002", ""))
        self.write(self.spec_file, read_text(self.spec_file).replace(", POL-002", ""))
        text = read_text(self.policy_file)
        figures = """
## REQ-001 Context only, not a requirement definition

```mermaid
stateDiagram-v2
    Issued --> Accepted: POL-001, POL-002
    Issued --> Expired: POL-005, POL-099
```

~~~markdown
## POL-099 Fake rule
| ID | Policy | Context | Source | Status | Used by |
| --- | --- | --- | --- | --- | --- |
| POL-088 | Example only | CTX-001 | DEC-001 | active | REQ-001 |
~~~
"""
        self.write(self.policy_file, text + figures)
        snapshot = self.snapshot()
        self.assertEqual(snapshot["summary"]["kinds"]["policy"], 5)
        self.assertNotIn("POL-002", self.items(snapshot)["REQ-001"]["links"])
        self.assertEqual(self.refs(snapshot, "policy-unused"), ["POL-002"])
        self.assertEqual(self.refs(snapshot, "policy-figure-ref"), ["POL-005", "POL-099"])
        self.assertNotIn("POL-099", self.refs(snapshot, "unknown-ref"))
        self.assertNotIn("POL-088", self.refs(snapshot, "unknown-ref"))
        self.assertFalse(self.found(snapshot, "duplicate-id"))
        self.assertFalse(self.found(snapshot, "policy-fields"))
        self.write(self.policy_file, text + figures.replace("POL-005, POL-099", "POL-001"))
        self.assertFalse(self.found(self.snapshot(), "policy-figure-ref"))

    def test_policy_source_in_another_checkout(self):
        shared = self.base / "shared"
        self.write(shared / "policies.md", read_text(self.policy_file))
        self.policy_file.unlink()
        self.project(repos={"shared": "https://github.com/example/shared"},
                     stages={"02-prd": {"source": "docs/02-prd/requirements.md", "policies": "shared:policies.md"}})
        snapshot = self.snapshot(extra={"shared": str(shared)})
        self.assertTrue(self.items(snapshot)["POL-001"]["where"].startswith("shared:policies.md:"))
        self.assertEqual(snapshot["summary"]["kinds"]["policy"], 5)

    def test_policy_source_obeys_stage_skip_and_rejects_outside_path(self):
        self.project(stages={"02-prd": {"skip": True, "policies": "missing.md"}})
        self.assertNotIn("policy", self.snapshot()["summary"]["kinds"])
        self.project(stages={"02-prd": {"policies": "../outside.md"}})
        self.assertTrue(self.found(self.snapshot(), "source-outside"))


class TemplateTest(HubCase):
    """The hub reads what the stage skills' own templates write."""

    def setUp(self):
        super().setUp()
        for path, skill, stage, block in TEMPLATES:
            blocks = output_blocks(skill, stage)
            self.write(self.repo / path, blocks[block])
        self.project()

    def test_domain_template_keeps_nested_mermaid_and_later_sections(self):
        (domain,) = output_blocks("corthex-discover", "01-domain")
        lines = domain.splitlines()
        start = lines.index("```mermaid")
        end = lines.index("```", start + 1)
        self.assertGreater(end, start + 1, "the nested diagram has content")
        self.assertGreater(lines.index("## 6. Hotspots"), end)
        self.assertGreater(lines.index("## 7. Glossary"), end)
        self.assertIn("| TERM-002 | Payment |", domain)
        self.assertIn("- Aggregate rules:\n  - Order:", domain)
        self.assertIn("| Customer, Store staff | not needed |", domain)
        self.assertIn("Step 7-b Context view", domain)
        self.assertNotIn("````", domain, "the outer fence is removed, not copied into the document")

    def test_every_template_defines_its_items(self):
        expected = {
            "CTX-001": ("context", "01-domain", "Ordering"),
            "CTX-002": ("context", "01-domain", "Payment"),
            "TERM-001": ("term", "01-domain", "Order"),
            "TERM-002": ("term", "01-domain", "Payment"),
            "REQ-001": ("requirement", "02-prd", None),
            "REQ-002": ("requirement", "02-prd", None),
            "REQ-003": ("requirement", "02-prd", None),
            "FL-001": ("flow", "03-user-flow", "Place an order"),
            "SPEC-001": ("spec", "04-functional-spec", "Place order"),
            "TBL-001": ("table", "05-erd", "orders"),
            "API-001": ("api", "06-api", "POST /orders"),
            "SCR-001": ("screen", "07-sitemap", "Home"),
            "SCR-002": ("screen", "07-sitemap", "Order detail"),
            "TASK-001": ("task", "10-wbs", "Prepare contract pack"),
            "TASK-002": ("task", "10-wbs", "Integrate contract pack"),
            "TASK-003": ("task", "10-wbs", "Create order endpoint"),
            "TASK-004": ("task", "10-wbs", "Integrate wave 1"),
            "TC-001": ("test", "12-qa", "Order with a failing payment"),
            "TC-002": ("test", "12-qa", "Open another account's order"),
            "BUG-001": ("bug", "12-qa", "Cancel button stays enabled after payment"),
            "SCENE-001": ("scene", "13-presentation", "Ordering takes three taps"),
        }
        items = self.items(self.snapshot())
        self.assertEqual(set(items), set(expected))
        for ident, (kind, stage, title) in expected.items():
            with self.subTest(item=ident):
                self.assertEqual((items[ident]["kind"], items[ident]["stage"]), (kind, stage))
                if title:
                    self.assertEqual(items[ident]["title"], title)
        self.assertEqual(items["REQ-003"]["type"], "non-functional")
        self.assertEqual(items["REQ-001"]["priority"], "Must")
        self.assertEqual(items["SPEC-001"]["status"], "active")

    def test_wbs_template_keeps_task_progress(self):
        item = self.items(self.snapshot())["TASK-003"]
        self.assertEqual(item["status"], "Not started")
        self.assertTrue({"API-001", "SPEC-001", "TASK-001", "TASK-002"} <= set(item["links"]))

    def test_links_follow_the_templates(self):
        items = self.items(self.snapshot())
        expected = {
            "CTX-001": {"CTX-002"},
            "CTX-002": {"CTX-001"},
            "TERM-001": {"CTX-001"},
            "TERM-002": {"CTX-002"},
            "FL-001": {"REQ-001", "REQ-002", "REQ-004"},
            "SPEC-001": {"REQ-001", "REQ-002", "FL-001", "API-001"},
            "TBL-001": {"CTX-001", "SPEC-001", "SPEC-002", "TERM-001"},
            "API-001": {"SPEC-001"},
            "SCR-001": {"FL-001", "FL-002"},
            "TASK-001": {"SPEC-001", "API-001", "TBL-001"},
            "TASK-002": {"SPEC-001", "API-001", "TBL-001", "TASK-001"},
            "TASK-003": {"SPEC-001", "API-001", "TBL-001", "TASK-001", "TASK-002"},
            "TASK-004": {"SPEC-001", "API-001", "TBL-001", "TASK-003"},
            "TC-001": {"FL-001", "SPEC-001", "API-001"},
            "TC-002": {"FL-002", "API-002", "SCR-002"},
            "BUG-001": {"TC-004", "SCR-002", "SPEC-005", "API-001"},
            "SCENE-001": {"FL-001"},
        }
        for ident, links in expected.items():
            with self.subTest(item=ident):
                self.assertEqual(set(items[ident].get("links", ())), links)
        screen = items["SCR-002"]
        self.assertEqual(screen["parent"], "SCR-001")
        self.assertEqual(screen["screen_doc"], "docs/08-screens/SCR-002.md:1")
        self.assertEqual(screen["states"], ["error", "loading", "normal", "permission", "stale"])
        self.assertEqual(screen.get("status"), "active", "the YAML lifecycle status must not be replaced by a screen-state table header")
        self.assertEqual(items["FL-001"]["where"], "docs/03-user-flow/FL-001.md:1")

    def test_checks_on_the_templates(self):
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "unknown-ref"), ["API-002", "API-003", "FL-002", "REQ-004", "SPEC-002", "SPEC-005", "TC-004"])
        self.assertEqual(self.refs(snapshot, "screen-without-states"), ["SCR-001"])
        self.assertEqual(snapshot["summary"]["checks"], {"error": 0, "warn": 8, "info": 2})
        stages = snapshot["stages"]
        self.assertEqual(stages["01-domain"]["copied"]["newest"], "2026-01-12T10:00+09:00", "the board's read time")
        self.assertTrue(stages["02-prd"]["default_source"])
        self.assertEqual((stages["02-prd"]["files"], stages["02-prd"]["items"]), (1, 3))
        self.assertEqual(stages["08-screen-states"]["items"], 1)
        self.assertEqual(stages["09-mockup"]["source_state"], "missing")
        self.assertNotIn("read", stages["09-mockup"])
        self.assertEqual(stages["11-development"]["source_state"], "none")
        self.assertTrue(stages["12-qa"]["default_source"])
        self.assertEqual((stages["12-qa"]["files"], stages["12-qa"]["items"]), (2, 3))

    def test_qa_statuses_and_bug_file_keep_the_existing_snapshot_fields(self):
        before = self.snapshot()
        path = self.repo / "docs/12-qa/test-plan.md"
        rows, summary = read_text(path).split("\n\n", 1)
        rows += (
            "\n| TC-005 | Failing check | FL-001, SPEC-001 | e2e | gate | Open checkout | Checkout opens | fail | Staging on abc1234. Checkout did not open |"
            "\n| TC-006 | Blocked check | FL-001, SPEC-001 | device | gate | Open checkout | Checkout opens | blocked | Device lab on abc1234. No test device available |"
            "\n| TC-007 | Waived check | FL-001, SPEC-001 | manual | | Open help | Help fits a narrow screen | waived | Planned for staging on abc1234. User decision DEC-001 |"
        )
        self.write(path, rows + "\n\n" + summary)
        self.write(self.repo / "docs/12-qa/runs/R01.md",
                   "# QA run R01\n\n| Run row | Test case | Bug |\n| --- | --- | --- |\n"
                   "| R01 | TC-005 | BUG-001 |\n\nChecked TC-001 and BUG-001.\n")
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertEqual(snapshot["checks"], before["checks"])
        self.assertEqual((snapshot["stages"]["12-qa"]["files"], snapshot["stages"]["12-qa"]["items"]), (2, 6))
        self.assertEqual([items[ident]["status"] for ident in ("TC-001", "TC-005", "TC-006", "TC-002", "TC-007")],
                         ["pass", "fail", "blocked", "not run", "waived"])
        bug = items["BUG-001"]
        self.assertEqual((bug["status"], bug["priority"], bug["where"]), ("fixed", "P1", "docs/12-qa/bugs/BUG-001.md:1"))
        self.assertTrue({"severity", "found_in", "defect_type", "cause_stage"}.isdisjoint(bug))
        self.assertTrue({"gate", "runs_as", "run_evidence"}.isdisjoint(items["TC-001"]))

    def test_default_qa_ignores_other_table_bearing_reports(self):
        before = self.snapshot()
        self.write(self.repo / "docs/12-qa/test-report.md",
                   "| ID | Case | Status |\n| --- | --- | --- |\n"
                   "| TC-001 | Report copy | fail |\n\n## BUG-001 Report copy\n")
        after = self.snapshot()
        self.assertFalse(self.found(after, "duplicate-id"))
        self.assertEqual(after["checks"], before["checks"])
        self.assertEqual(after["items"], before["items"])
        self.assertEqual(after["stages"]["12-qa"]["files"], 2)

    def test_default_qa_keeps_run_evidence_out_of_the_file_budget(self):
        before = self.snapshot()
        runs = self.repo / "docs/12-qa/runs"
        runs.mkdir()
        for number in range(hub.MAX_FILES + 1):
            (runs / ("evidence-%03d.txt" % number)).write_text("Log mentions TC-001.\n", encoding="utf-8")
        after = self.snapshot()
        self.assertEqual(after["checks"], before["checks"])
        self.assertEqual(after["items"], before["items"])
        stage = after["stages"]["12-qa"]
        self.assertEqual(stage["files"], 2)
        self.assertNotIn("skipped", stage)

    def test_qa_still_reads_an_explicit_legacy_plan_with_inline_bugs(self):
        self.project(stages={"12-qa": {"source": "docs/12-qa/test-plan.md"}})
        self.write(self.repo / "docs/12-qa/test-plan.md",
                   "| ID | Case | From | Last result |\n| --- | --- | --- | --- |\n"
                   "| TC-001 | Order with a failing payment | FL-001 | pass on staging |\n\n"
                   "## BUG-001 Inline bug\n\nFrom: TC-001\n")
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertEqual(items["TC-001"]["title"], "Order with a failing payment")
        self.assertEqual(items["TC-001"]["links"], ["FL-001"])
        self.assertEqual(items["BUG-001"]["title"], "Inline bug")
        self.assertEqual(items["BUG-001"]["links"], ["TC-001"])
        self.assertEqual(snapshot["stages"]["12-qa"]["files"], 1)

    def test_explicit_qa_folder_can_read_a_plan_with_a_project_specific_name(self):
        self.project(stages={"12-qa": {"source": "docs/12-qa/"}})
        self.write(self.repo / "docs/12-qa/feature-plan.md",
                   "| ID | Case | From | Last result |\n| --- | --- | --- | --- |\n"
                   "| TC-005 | Check order details | FL-001 | pass on staging |\n")
        item = self.items(self.snapshot())["TC-005"]
        self.assertEqual(item["where"], "docs/12-qa/feature-plan.md:3")

    def test_explicit_qa_folder_reads_no_item_from_a_verification_runbook(self):
        # A project that names the whole folder as its source has the runbook read too, so a runbook mentions
        # trace IDs in sentences only, as verify-runbook.md says.
        self.project(stages={"12-qa": {"source": "docs/12-qa/"}})
        before = self.snapshot()
        reference = read_text(CORE / "corthex-build" / "references" / "verify-runbook.md")
        names = [row.split("|")[1].strip() for row in section(reference, "## Sections").splitlines()
                 if row.startswith("| ")][2:]
        self.assertEqual(len(names), 5)
        self.write(self.repo / "docs/12-qa/verify/README.md", "# Verification runbook\n\n" + "".join(
            "## %s\n\nThis step serves TC-001 on the screen SCR-002, which FL-001 walks.\n\n" % name for name in names))
        after = self.snapshot()
        self.assertEqual(after["items"], before["items"])
        self.assertEqual(after["checks"], before["checks"])
        self.assertEqual(after["stages"]["12-qa"]["files"], before["stages"]["12-qa"]["files"] + 1)

    def test_requirement_rules(self):
        path = self.repo / "docs/02-prd/requirements.md"
        text = read_text(path).rstrip("\n")
        self.write(path, text + "\n| REQ-004 | The system shall keep an address book. | functional | Must | CTX-001 | Review | active |"
                   "\n| REQ-005 | The system shall export orders. | functional | | none | Review | active |\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-004"])
        self.assertEqual(self.refs(snapshot, "req-without-priority"), ["REQ-005"])
        self.assertNotIn("REQ-004", self.refs(snapshot, "unknown-ref"))


# The same schema as the ERD Editor MCP server 1.1.0 writes it for each database, with the line
# of each table ID.
# A column comment of `customers` names SPEC-003 and one of `orders` names TBL-001 and SPEC-004;
# `shipments` has no ID, so its SPEC-005 links from nothing.
ERD_EXPORTS = {
    "mysql": ("""\
CREATE TABLE customers
(
  id    BIGINT       NOT NULL AUTO_INCREMENT COMMENT 'Customer id',
  email VARCHAR(255) NOT NULL COMMENT 'Sign-in email; see SPEC-003',
  PRIMARY KEY (id)
) COMMENT 'TBL-001 customers (CTX-001) <- SPEC-001';

CREATE TABLE orders
(
  id          BIGINT NOT NULL AUTO_INCREMENT,
  customer_id BIGINT NOT NULL COMMENT 'TBL-001 buyer -- see SPEC-004',
  PRIMARY KEY (id)
) COMMENT 'TBL-002 orders (CTX-001) <- SPEC-001, SPEC-002';

CREATE TABLE shipments
(
  id    BIGINT NOT NULL AUTO_INCREMENT,
  label TEXT   NOT NULL COMMENT 'Printed for SPEC-005',
  PRIMARY KEY (id)
);

ALTER TABLE orders
  ADD CONSTRAINT FK_customers_TO_orders
    FOREIGN KEY (customer_id)
    REFERENCES customers (id)
    ON DELETE RESTRICT;
""", 6, 13),
    "postgresql": ("""\
CREATE TABLE "customers"
(
  id    BIGINT       NOT NULL GENERATED ALWAYS AS IDENTITY,
  email VARCHAR(255) NOT NULL UNIQUE,
  PRIMARY KEY (id)
);

COMMENT ON TABLE "customers" IS 'TBL-001 customers (CTX-001) <- SPEC-001';

COMMENT ON COLUMN "customers".email IS 'Sign-in email; see SPEC-003';

CREATE TABLE orders
(
  id          BIGINT NOT NULL GENERATED ALWAYS AS IDENTITY,
  customer_id BIGINT NOT NULL,
  PRIMARY KEY (id)
);

COMMENT ON TABLE orders IS 'TBL-002 orders (CTX-001)
<- SPEC-001, SPEC-002';

COMMENT ON COLUMN orders.customer_id IS 'TBL-001 buyer''s id -- see SPEC-004';

CREATE TABLE shipments
(
  id    BIGINT NOT NULL GENERATED ALWAYS AS IDENTITY,
  label TEXT   NOT NULL,
  PRIMARY KEY (id)
);

COMMENT ON COLUMN shipments.label IS 'Printed for SPEC-005';
""", 8, 19),
    "oracle": ("""\
CREATE TABLE customers
(
  id    NUMBER(19)    NOT NULL,
  email VARCHAR2(255) NOT NULL,
  CONSTRAINT PK_customers PRIMARY KEY (id)
);

CREATE SEQUENCE SEQ_customers
START WITH 1
INCREMENT BY 1;

CREATE OR REPLACE TRIGGER SEQ_TRG_customers
BEFORE INSERT ON customers
REFERENCING NEW AS NEW FOR EACH ROW
BEGIN
  SELECT SEQ_customers.NEXTVAL
  INTO :NEW.id
  FROM DUAL;
END;
/

COMMENT ON TABLE customers IS 'TBL-001 customers (CTX-001) <- SPEC-001';

COMMENT ON COLUMN customers.email IS 'Sign-in email; see SPEC-003';

CREATE TABLE orders
(
  id          NUMBER(19) NOT NULL,
  customer_id NUMBER(19) NOT NULL,
  CONSTRAINT PK_orders PRIMARY KEY (id)
);

COMMENT ON TABLE orders IS 'TBL-002 orders (CTX-001) <- SPEC-001, SPEC-002';

COMMENT ON COLUMN orders.customer_id IS 'TBL-001 buyer -- see SPEC-004';

CREATE TABLE shipments
(
  id    NUMBER(19)    NOT NULL,
  label VARCHAR2(255) NOT NULL,
  CONSTRAINT PK_shipments PRIMARY KEY (id)
);

COMMENT ON COLUMN shipments.label IS 'Printed for SPEC-005';
""", 22, 33),
    "sql server": ("""\
CREATE TABLE [customers]
(
  [id]    bigint       NOT NULL IDENTITY(1,1),
  [email] varchar(255) NOT NULL,
  CONSTRAINT [PK_customers] PRIMARY KEY ([id])
)
GO

EXECUTE sys.sp_addextendedproperty 'MS_Description',
  N'TBL-001 customers (CTX-001) <- SPEC-001', 'schema', 'dbo', 'table', 'customers'
GO

EXECUTE sys.sp_addextendedproperty 'MS_Description',
  N'Sign-in email; see SPEC-003', 'schema', 'dbo', 'table', 'customers', 'column', 'email'
GO

CREATE TABLE [orders]
(
  [id]          bigint NOT NULL IDENTITY(1,1),
  [customer_id] bigint NOT NULL,
  CONSTRAINT [PK_orders] PRIMARY KEY ([id])
)
GO

EXEC sp_addextendedproperty @name = N'MS_Description', @value = N'TBL-002 orders (CTX-001) <- SPEC-001, SPEC-002',
  @level0type = N'SCHEMA', @level0name = N'dbo', @level1type = N'TABLE', @level1name = N'orders';

EXEC sp_addextendedproperty @name = N'MS_Description', @value = N'TBL-001 buyer -- see SPEC-004',
  @level0type = N'SCHEMA', @level0name = N'dbo', @level1type = N'TABLE', @level1name = N'orders',
  @level2type = N'COLUMN', @level2name = N'customer_id';

CREATE TABLE [shipments]
(
  [id]    bigint NOT NULL IDENTITY(1,1),
  [label] text   NOT NULL,
  CONSTRAINT [PK_shipments] PRIMARY KEY ([id])
)
GO

EXECUTE sys.sp_addextendedproperty 'MS_Description',
  N'Printed for SPEC-005', 'schema', 'dbo', 'table', 'shipments', 'column', 'label'
GO
""", 10, 25),
    "snowflake and databricks": ("""\
CREATE TABLE customers
(
  id    NUMBER  NOT NULL COMMENT 'Customer id',
  email VARCHAR NOT NULL COMMENT 'Sign-in email; see SPEC-003',
  CONSTRAINT PK_customers PRIMARY KEY (id)
)
COMMENT = 'TBL-001 customers (CTX-001) <- SPEC-001';

CREATE TABLE orders
(
  id          BIGINT NOT NULL,
  customer_id BIGINT NOT NULL COMMENT 'TBL-001 buyer -- see SPEC-004'
)
USING DELTA
COMMENT 'TBL-002 orders (CTX-001) <- SPEC-001, SPEC-002';

CREATE TABLE shipments
(
  id    NUMBER  NOT NULL,
  label VARCHAR NOT NULL COMMENT 'Printed for SPEC-005'
);
""", 7, 15),
    "sqlite": ("""\
-- TBL-001 customers (CTX-001) <- SPEC-001
CREATE TABLE customers
(
  -- Sign-in email; see SPEC-003
  email TEXT    NOT NULL,
  id    INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT
);

-- TBL-002 orders (CTX-001) <- SPEC-001, SPEC-002
CREATE TABLE orders
(
  -- TBL-001 buyer's id -- see SPEC-004
  customer_id INTEGER NOT NULL,
  id          INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
  FOREIGN KEY (customer_id) REFERENCES customers (id)
);

CREATE TABLE shipments
(
  -- Printed for SPEC-005
  label TEXT    NOT NULL,
  id    INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT
);
""", 1, 9),
}


class SpecApiTest(HubCase):
    def setUp(self):
        super().setUp()
        self.spec = self.repo / "docs/spec/spec.md"
        self.api = self.repo / "api/openapi.yaml"
        self.settings = {"stages": {"functional-spec": {"source": "docs/spec/"},
                                    "api": {"source": "api/"}}}
        self.project(**self.settings)
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "runs-in: API-101")])
        self.write(self.api, "openapi: 3.1.0\npaths:\n  /orders:\n    post:\n      x-corthex:\n"
                   "        spec: SPEC-101\n        also:\n          - 'SPEC-102'\n        id: \"API-101\"\n")

    def write_spec(self, rows, column="API", tail=""):
        table = "| ID | Name | Status" + (" | " + column if column else "") + " |\n"
        table += "| --- | --- | ---" + (" | ---" if column else "") + " |\n"
        for row in rows:
            ident, value = row[:2]
            status = row[2] if len(row) > 2 else "active"
            table += "| %s | Order behaviour | %s%s |\n" % (ident, status, " | " + value if column else "")
        self.write(self.spec, table + tail)

    def contract_json(self, *markers):
        self.api.unlink(missing_ok=True)
        self.write(self.api.with_suffix(".json"), {"openapi": "3.1.0", "paths": {
            "/example/%d" % n: {"query": {"x-corthex": marker}} for n, marker in enumerate(markers)}})

    def relationships(self):
        return [row["args"] for row in self.found(self.snapshot(), "spec-api-mismatch")]

    def evidence(self):
        return [row["args"] for row in self.found(self.snapshot(), "spec-api-incomplete")]

    def test_comparison_detects_each_direction_even_with_navigation_links(self):
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [])
        tail = ("\nIn the request examples SPEC-102 uses API-101.\n\n"
                "| SPEC | Case | API |\n| --- | --- | --- |\n| SPEC-102 | Created | API-101#201 |\n"
                "\n<!--\n| ID | Name | API |\n| --- | --- | --- |\n| SPEC-102 | Note | runs-in: API-101 |\n-->\n")
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "none: local")], tail=tail)
        self.assertEqual(self.relationships(), [{"spec": "SPEC-102", "operation": "API-101",
                                                 "left": "missing", "right": "runs-in", "reason": "missing-spec"}])
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "runs-in: API-101")])
        self.contract_json({"id": "API-101", "spec": "SPEC-101", "notes": ["SPEC-102 demo@example.invalid"]})
        self.assertEqual(self.relationships(), [{"spec": "SPEC-102", "operation": "API-101",
                                                 "left": "runs-in", "right": "missing", "reason": "missing-api"}])
        self.assertNotIn("demo@example.invalid", json.dumps(self.relationships()))
        self.write_spec([("SPEC-101", "runs-in: API-101"), ("SPEC-102", "none: local")])
        self.assertEqual([row["reason"] for row in self.relationships()], ["role"])

    def test_untyped_export_compares_membership_and_pending_stays_unconfirmed(self):
        self.write_spec([("SPEC-101", "API-101"), ("SPEC-102", "API-101")], column="API ID")
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "untyped", "count": 2,
                                            "ids": ["SPEC-101", "SPEC-102"]}])
        self.write_spec([("SPEC-101", "pending: choose endpoint"), ("SPEC-102", "")])
        self.assertEqual(self.relationships(), [])
        self.assertIn({"id": "SPEC-102", "reason": "invalid"}, self.evidence())
        self.assertIn({"stage": "functional-spec", "reason": "pending", "count": 1, "ids": ["SPEC-101"]},
                      self.evidence())

    def test_reason_punctuation_keeps_pending_and_none_distinct(self):
        self.write_spec([("SPEC-101", "pending: choose endpoint; pending review"),
                         ("SPEC-102", "none: local formatting; none of it reaches the server")])
        self.assertEqual([row["reason"] for row in self.evidence()], ["pending"])
        self.assertEqual([row["reason"] for row in self.relationships()], ["missing-spec"])
        for reason in ("none: local; calls nothing, see API-101 docs",
                       "none: delegated to SPEC-201, which calls API-101",
                       "none: SPEC-201 (which calls API-101) owns it",
                       "none: see API-101 docs; this page never calls it but API-102 is shown",
                       "none: reference helper retry_calls API-101",
                       "none: client calls are batched by API-101"):
            self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", reason)])
            self.assertEqual(self.evidence(), [])
            self.assertEqual([row["reason"] for row in self.relationships()], ["missing-spec"])
        self.write_spec([("SPEC-101", "none: local formatting; calls: API-101"),
                         ("SPEC-102", "runs-in: API-101")])
        self.assertEqual(self.evidence(), [{"id": "SPEC-101", "reason": "invalid"}])
        for value in ("none: local; runs-in API-101", "pending: local; Calls: API-101", "pending: ; see notes",
                      "none: calls: API-101", "none: local; calls API-101, API-102", "none: local; runs-in API-101.",
                      "none: local, calls: API-101", "none: see API-101 (calls: API-101)",
                      "none: local, runs-in API-101", "none: local (calls API-101)", "pending: local calls API-101",
                      "none: local; calls the API-101", "pending: calls our API-101", "none: local; calls\xa0API-101",
                      "none: local, calls the API-101", "none: local (calls the API-101)", "pending: local calls our API-101",
                      "none: local; calls&nbsp;API-101", "none: local; **calls** API-101", "none: local; `calls` API-101",
                      "none: local; calls<br>API-101", "none: local; runs‑in: API-101", "none: local; calls both API-101",
                      "none: local; <b>c</b>alls API-101",
                      "none: local; <kbd>calls</kbd> API-101", "none: local; ca<wbr>lls API-101",
                      "none: local; ca&shy;lls API-101", "none: local [calls][action] API-101",
                      "none: local <abbr>calls</abbr> API-101", "none: local; <s>calls</s> API-101",
                      "none: local <q>calls</q> API-101", "none: local [calls] API-101",
                      "none: local [calls]: API-101", 'none: local [calls](x "t (y)") API-101',
                      "none: local ca\u2060lls API-101", "none: local ca\ufefflls API-101",
                      "none: see [docs][calls API-101]", "none: see [docs](calls API-101)",
                      "none: local `<!-- calls API-101 -->`", "none: local `<a calls API-101>`",
                      "none: local<b>calls API-101</b>", "none: see [docs](x)calls API-101",
                      "none: local`calls API-101`", "none: local**calls** API-101",
                      "none: local calls： API-101", "none: local runs－in： API-101",
                      "none: local calls﹕ API-101", "none: local calls∶ API-101",
                      "none: local runs﹘in: API-101", "none: local runs⁃in: API-101",
                      "none: local calls꞉ API-101", "none: local calls˸ API-101",
                      r"none: local\*\*calls\*\* API-101", "none: local&#96;calls API-101&#96;",
                      "none: local&#42;&#42;calls&#42;&#42; API-101",
                      "none: local; runs\\-in: API-101", "none: SPEC-101 which calls API-101",
                      "none: local; calls (API-101)", "none: local; &lt;calls API-101&gt;",
                      "none: local; \\<calls API-101\\>", "none: local; `<calls API-101>`",
                      "none: local, which calls API-101; unlike SPEC-201",
                      "none: " + ("a@" + "b.test ") * 10 + "calls API-101"):
            with self.subTest(value=value):
                self.write_spec([("SPEC-101", value), ("SPEC-102", "runs-in: API-101")])
                self.assertEqual(self.evidence(), [{"id": "SPEC-101", "reason": "invalid"}])
        embedded = "none: local; ca<!---->lls API-101"
        self.write_spec([("SPEC-101", embedded), ("SPEC-102", "runs-in: API-101")])
        self.assertEqual([row["reason"] for row in self.evidence()], ["unsupported"])
        self.spec.unlink()
        self.write(self.spec.with_suffix(".csv"), "ID,Name,API\nSPEC-101,Order," + embedded + "\n"
                   "SPEC-102,Audit,runs-in: API-101\n")
        self.assertEqual(self.evidence(), [{"id": "SPEC-101", "reason": "invalid"}])

    def test_literal_markup_in_delimited_reason_still_carries_visible_roles(self):
        self.spec.unlink()
        for extension, separator in ((".csv", ","), (".tsv", "\t")):
            path = self.spec.with_suffix(extension)
            for value in ("none: local <!-- calls API-101 -->", "pending: <!-- runs-in API-101 --> choose",
                          "none: local; <a calls API-101>", "none: see [docs][calls API-101]",
                          "none: see [docs](calls API-101)", 'none: see [docs](https://example.invalid "calls API-101")',
                          "none: local<!-- note -->calls API-101", "none: local~~calls API-101~~"):
                with self.subTest(extension=extension, value=value):
                    quoted = '"' + value.replace('"', '""') + '"'
                    rows = (("ID", "Name", "API"), ("SPEC-101", "Order", quoted),
                            ("SPEC-102", "Audit", "runs-in: API-101"))
                    self.write(path, "\n".join(separator.join(row) for row in rows) + "\n")
                    self.assertEqual(self.evidence(), [{"id": "SPEC-101", "reason": "invalid"}])
            for owner in ("[SPEC-201](spec.md)", "<em>SPEC-201</em>"):
                with self.subTest(extension=extension, owner=owner):
                    rows = (("ID", "Name", "API"), ("SPEC-101", "Order", "calls: API-101"),
                            ("SPEC-102", "Audit", '"none: ' + owner + ', which calls API-101"'))
                    self.write(path, "\n".join(separator.join(row) for row in rows) + "\n")
                    self.assertEqual(self.evidence(), [])
                    self.assertEqual([warning["spec"] for warning in self.relationships()], ["SPEC-102"])
            path.unlink()

    def test_compatibility_column_follows_the_explicit_spec_id(self):
        self.spec.unlink()
        for suffix, separator in ((".csv", ","), (".tsv", "\t"), (".md", "|")):
            path = self.spec.with_suffix(suffix)
            for primary in ("ID", "SPEC ID"):
                with self.subTest(suffix=suffix, primary=primary):
                    rows = [("Name", primary, "API ID"), ("Order", "SPEC-101", "API-101"),
                            ("Audit", "SPEC-102", "API-101")]
                    if suffix == ".md":
                        rows.insert(1, ("---", "---", "---"))
                        self.write(path, "\n".join("|" + separator.join(row) + "|" for row in rows) + "\n")
                    else:
                        self.write(path, "\n".join(separator.join(row) for row in rows) + "\n")
                    self.assertTrue({"SPEC-101", "SPEC-102"} <= self.items(self.snapshot()).keys())
                    self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "untyped",
                                                        "count": 2, "ids": ["SPEC-101", "SPEC-102"]}])
                    self.assertFalse(self.relationships())
            path.unlink()

    def test_reference_tables_do_not_redefine_the_spec(self):
        for upstream in ("REQ", "API"):
            with self.subTest(upstream=upstream):
                reference = ("\n| %s ID | Name | SPEC ID |\n| --- | --- | --- |\n"
                             "| %s-101 | Trace | SPEC-101 |\n" % (upstream, upstream))
                self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "runs-in: API-101")], tail=reference)
                self.assertFalse(self.refs(self.snapshot(), "duplicate-id"))
                self.assertEqual(self.evidence(), [])

    def test_empty_compatibility_cells_only_need_evidence_for_a_declared_link(self):
        self.write_spec([("SPEC-101", "API-101"), ("SPEC-102", ""),
                         ("SPEC-103", "-"), ("SPEC-104", "none"), ("SPEC-105", "없음")], column="API ID")
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "untyped", "count": 2,
                                            "ids": ["SPEC-101", "SPEC-102"]}])
        self.contract_json({"id": "API-101", "spec": "SPEC-101", "also": ["SPEC-104", "SPEC-105"]})
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "untyped", "count": 3,
                                            "ids": ["SPEC-101", "SPEC-104", "SPEC-105"]}])

    def test_no_column_requires_a_direct_declared_contract_link(self):
        self.write_spec([("SPEC-101", ""), ("SPEC-102", ""), ("SPEC-103", "")], column="",
                        tail="\n| SPEC | Case | API |\n| --- | --- | --- |\n| SPEC-103 | Check | API-101 |\n")
        self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "no-api-column", "count": 2,
                                            "ids": ["SPEC-101", "SPEC-102"]}])
        self.api.unlink()
        self.assertEqual(self.evidence(), [])

    def test_team_setting_and_unread_source_are_independent(self):
        self.contract_json({"id": "API-101", "spec": ["SPEC-101", "SPEC-102"]},
                           {"id": "API-102", "spec": ["SPEC-102"]})
        for team in (True, False, "true", None):
            with self.subTest(team=team):
                self.project(team=team, **self.settings)
                if team is None:
                    path = self.repo / ".corthex/project.json"
                    settings = json.loads(path.read_text(encoding="utf-8"))
                    del settings["team"]
                    self.write(path, settings)
                owners = [row for row in self.evidence() if row["reason"] == "owner-required"]
                self.assertEqual(len(owners), 2 if team is True else 0)
                untyped = [row for row in self.evidence() if row["reason"] == "untyped"]
                self.assertEqual(len(untyped), 0 if team is True else 1)
        self.project(**self.settings)
        self.spec.unlink()
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [{"id": "API-101", "reason": "owner-required"},
                                           {"id": "API-102", "reason": "owner-required"},
                                           {"stage": "functional-spec", "reason": "source-unread"}])

    def test_invalid_array_and_inactive_owner_do_not_emit_pair_warnings(self):
        self.write_spec([("SPEC-101", "calls: API-101", "removed"), ("SPEC-102", "runs-in: API-101")])
        self.contract_json({"id": "API-101", "spec": "SPEC-101"},
                           {"id": "API-102", "spec": ["SPEC-102", " SPEC-102 ", "other"]})
        self.assertEqual(self.evidence(), [{"id": "API-101", "reason": "inactive-owner"},
                                           {"id": "API-102", "reason": "invalid"},
                                           {"id": "API-102", "reason": "owner-required"}])
        self.assertEqual([row["spec"] for row in self.relationships()], ["SPEC-102"])
        self.contract_json({"id": "API-101", "spec": "SPEC-101", "also": ["SPEC-102"], "status": "deferred"})
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [])

    def test_flow_yaml_and_csv_or_tsv_read_the_same_relationships(self):
        self.write(self.api, "openapi: 3.1.0\npaths:\n  /orders:\n    query:\n"
                   "      x-corthex: {spec: 'SPEC-101', id: API-101, also: [\"SPEC-102\"], scope: 'quoted,# text'} # End\n"
                   "      description: |\n        x-corthex: {id: API-101, spec: SPEC-102}\n"
                   "  /returns:\n    post:\n      x-corthex:\n        id: API-102\n        spec: SPEC-101\n"
                   "        also: []\ncomponents:\n  x-corthex: {id: API-103, spec: SPEC-102}\n")
        self.spec.unlink()
        for ext, separator in ((".csv", ","), (".tsv", "\t")):
            with self.subTest(ext=ext):
                copy = self.spec.with_suffix(ext)
                rows = [("ID", "Name", "API"), ("SPEC-101", "Order", '"calls: API-101, API-102"'),
                        ("SPEC-102", "Audit", "runs-in: API-101")]
                self.write(copy, "\n".join(separator.join(row) for row in rows) + "\n")
                self.assertEqual(self.relationships(), [])
                self.assertEqual(self.evidence(), [])
                self.assertEqual(self.items(self.snapshot())["API-101"]["title"], "QUERY /orders")
                copy.unlink()

    def test_malformed_source_is_unconfirmed_and_compact_duplicate_is_an_error(self):
        self.write(self.api, "paths:\n  /orders:\n    post:\n      x-corthex:\n        id: API-101\n"
                   "        spec: SPEC-101\n        spec: SPEC-102\n        also: *other\n")
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.evidence(), [{"stage": "api", "reason": "unsupported", "count": 1, "ids": ["API-101"]}])
        self.contract_json({"id": "API-101", "spec": "SPEC-101"}, {"id": "API-101", "spec": "SPEC-102"})
        self.assertEqual(self.relationships(), [])
        self.assertEqual(self.refs(self.snapshot(), "duplicate-id"), ["API-101"])

    def test_old_exports_keep_comment_and_indent_navigation_without_role_evidence(self):
        self.write(self.spec, "| ID | Name | Status | API |\n| --- | --- | --- | --- |\n"
                   "| SPEC-101 | Order <!-- reviewed --> | active | calls: API-101 |\n"
                   "| SPEC-102 | Audit | active | runs-in: API-101 |\n"
                   "    | SPEC-103 | Stock | active | calls: API-101 |\n\n"
                   "## SPEC-104 Legacy note <!-- reference -->\n"
                   "<!--\n## SPEC-105 Stale note\n-->\n")
        snap = self.snapshot()
        self.assertTrue({"SPEC-101", "SPEC-102", "SPEC-103", "SPEC-104"} <= self.items(snap).keys())
        self.assertNotIn("SPEC-105", self.items(snap))
        self.assertNotIn("SPEC-105", self.refs(snap, "unknown-ref"))
        self.assertIn("API-101", self.items(snap)["SPEC-101"]["links"])
        self.assertEqual(self.relationships(), [])

    def test_inline_comment_openers_and_indents_preserve_definitions(self):
        self.write(self.spec, "| ID | Name | API |\n| --- | --- | --- |\n"
                   "| SPEC-101 | Render the <!-- marker | calls: API-101 |\n"
                   "| SPEC-102 | Later row | runs-in: API-101 |\n"
                   "    | SPEC-102 | Second definition | none: local |\n")
        snap = self.snapshot()
        self.assertTrue({"SPEC-101", "SPEC-102"} <= self.items(snap).keys())
        self.assertEqual(self.refs(snap, "duplicate-id"), ["SPEC-102"])
        self.assertFalse(self.found(snap, "spec-api-mismatch"))

    def test_specs_after_comment_and_fence_are_visible_without_role_evidence(self):
        self.write(self.spec, "| ID | Name | API |\n| --- | --- | --- |\n"
                   "| SPEC-101 | Render the <!-- marker | calls: API-101 |\n\n"
                   "\x60\x60\x60html\n<!-- note -->\n\x60\x60\x60\n\n"
                   "| ID | Name | API |\n| --- | --- | --- |\n"
                   "| SPEC-102 | Later row | runs-in: API-101 |\n\n"
                   "## SPEC-103 Later heading\n\n"
                   "- <!--\n"
                   "    | ID | Name | API |\n    | --- | --- | --- |\n"
                   "    | SPEC-102 | Stale row | calls: API-101 |\n"
                   "    | SPEC-105 | Hidden row | calls: API-101 |\n"
                   "  -->\n")
        snap = self.snapshot()
        self.assertTrue({"SPEC-101", "SPEC-102", "SPEC-103"} <= self.items(snap).keys())
        self.assertNotIn("SPEC-105", self.items(snap))
        self.assertFalse(self.found(snap, "duplicate-id"))
        self.assertFalse(self.found(snap, "spec-api-mismatch"))
        self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "unsupported",
                                            "count": 1, "ids": ["SPEC-101"]}])

    def test_unclosed_list_comment_keeps_later_navigation_without_role_evidence(self):
        for opener, padding in (("- <!-- Old links", "  "), ("- Old links\n  <!-- Retired", "  "),
                                ("- Old links\n    <!-- Retired", "    "), ("- Old links\ncontinued\n  <!-- Retired", "  "),
                                ("-\n  <!-- Retired", "  "), ("1.\n   <!-- Retired", "   "),
                                ("-  \n  <!-- Retired", "  "), ("-\t\n  <!-- Retired", "  "),
                                ("- Old links\n<b>more</b> text\n  <!-- Retired", "  "),
                                ("- Old links\n#12 follow-up\n  <!-- Retired", "  "),
                                ("- Old links\n<https://example.invalid> text\n  <!-- Retired", "  "),
                                ("- Old links\n\x60\x60\x60example\x60\x60\x60 text\n  <!-- Retired", "  "),
                                ("- Old links\n| note |\n  <!-- Retired", "  "),
                                ("- Old links\n<!-x text\n  <!-- Retired", "  "),
                                ("- Old links\n      more\ncontinued\n  <!-- Retired", "  "),
                                ("- <b>Old</b> links\ncontinued\n  <!-- Retired", "  ")):
            with self.subTest(opener=opener):
                hidden = ["| ID | Name | API |", "| --- | --- | --- |", "| SPEC-109 | Retired | calls: API-101 |"]
                self.write(self.spec, opener + "\n\n" + "\n".join(padding + row for row in hidden) + "\n\n"
                           "| ID | Name | API |\n| --- | --- | --- |\n"
                           "| SPEC-101 | Order | calls: API-101 |\n"
                           "| SPEC-102 | Audit | runs-in: API-101 |\n")
                snap = self.snapshot()
                self.assertTrue({"SPEC-101", "SPEC-102"} <= self.items(snap).keys())
                self.assertNotIn("SPEC-109", self.items(snap))
                self.assertNotIn("SPEC-109", self.refs(snap, "unknown-ref"))
                self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "unsupported",
                                                    "count": 2, "ids": ["SPEC-101", "SPEC-102"]}])
                self.assertEqual(self.relationships(), [])
        self.write_spec([("SPEC-101", "runs-in: API-101"), ("SPEC-102", "runs-in: API-101")])
        table = self.spec.read_text(encoding="utf-8")
        for delimiter in ("-->", "`-->`", "See <!-- note --> here.", r"See \<!-- note --> here.",
                          "See [note](<!-- note -->) here."):
            self.write(self.spec, "- <!-- Old links\n\n" + delimiter + "\n\n" + table)
            self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "unsupported",
                                                "count": 2, "ids": ["SPEC-101", "SPEC-102"]}])
            self.assertEqual(self.relationships(), [])
        for delimiter in ("<!-- Closed note -->", "<!-- Closed note\n-->"):
            self.write(self.spec, "- <!-- Old links\n\n" + delimiter + "\n\n" + table)
            self.assertEqual(self.evidence(), [])
            self.assertEqual([warning["spec"] for warning in self.relationships()], ["SPEC-101"])

    def test_fences_and_thematic_breaks_do_not_change_html_comment_scope(self):
        visible = ("| ID | Name | API |\n| --- | --- | --- |\n| SPEC-101 | Order | calls: API-101 |\n"
                   "| SPEC-102 | Audit | runs-in: API-101 |\n")
        hidden = "  <!--\n| ID | Name | API |\n| --- | --- | --- |\n| SPEC-109 | Retired | calls: API-101 |\n-->\n\n"
        for preceding in ("* * *\n\n" + hidden, "- - -\n\n" + hidden,
                          "\x60\x60\x60\x60markdown\n\x60\x60\x60\n<!--\n\x60\x60\x60\x60\n\n",
                          "~~~markdown\n\x60\x60\x60\n<!--\n~~~\n\n"):
            with self.subTest(preceding=preceding):
                self.write(self.spec, preceding + visible)
                snap = self.snapshot()
                self.assertTrue({"SPEC-101", "SPEC-102"} <= self.items(snap).keys())
                self.assertNotIn("SPEC-109", self.items(snap))
                self.assertNotIn("SPEC-109", self.refs(snap, "unknown-ref"))
                self.assertEqual(self.evidence(), [])
                self.assertEqual(self.relationships(), [])

    def test_quoted_and_inline_comment_text_does_not_hide_the_main_table(self):
        for previous in ("> <!-- older links\n", "Old links <!-- retired\n\n"):
            with self.subTest(previous=previous):
                self.write(self.spec, previous + "| ID | Name | API |\n| --- | --- | --- |\n"
                           "| SPEC-101 | Order | runs-in: API-101 |\n"
                           "| SPEC-102 | Audit | runs-in: API-101 |\n")
                self.assertEqual(self.evidence(), [])
                self.assertEqual([warning["spec"] for warning in self.relationships()], ["SPEC-101"])

    def test_closed_block_comments_keep_visible_navigation_after_the_delimiter(self):
        for note in ("<!-- old SPEC-109 -->", "<!-- old\nSPEC-109 -->"):
            with self.subTest(note=note):
                self.write(self.spec, "## SPEC-101 Order\n" + note + " Uses API-101 <!-- old API-109 -->\n")
                snap = self.snapshot()
                self.assertEqual(self.items(snap)["SPEC-101"]["links"], ["API-101"])
                self.assertFalse({"SPEC-109", "API-109"} & set(self.refs(snap, "unknown-ref")))

    def test_block_comment_inside_table_keeps_later_rows_navigable(self):
        table = "| ID | Name | API |\n| --- | --- | --- |\n| SPEC-101 | Order | calls: API-101 |\n"
        later_row = "| SPEC-102 | Audit | calls: API-101 |\n"
        for note in ("<!-- note -->\n", "<!--\n- old note\n-->\n",
                     "<!-- First note -->\n<!-- Second note -->\n", "<!-- First note -->\n<!--\nSecond note\n-->\n"):
            for before, pad in (("", ""), ("1.  Specs\n", "    "), ("1.  Specs\n", "\t")):
                with self.subTest(note=note, before=before, pad=pad):
                    self.write(self.spec, before + "".join(pad + line for line in
                                                          (table + note + later_row).splitlines(True)))
                    self.assertEqual(self.items(self.snapshot())["SPEC-102"]["links"], ["API-101"])
                    self.assertFalse(self.relationships())
        for block in ("    | SPEC-109 | Example | calls: API-101 |\n",
                      "~~~\n~~~\n| SPEC-109 | Example | calls: API-101 |\n"):
            for before in ("<!-- sample -->\n", "~~~markdown\n~~~\n"):
                self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "runs-in: API-101")],
                                tail=before + block)
                self.assertNotIn("SPEC-109", self.items(self.snapshot()))

    def test_list_comments_end_the_enclosing_table(self):
        for note, padding in (("- <!-- note -->\n", "  "), ("1. <!-- note -->\n", "   "),
                              ("- <!-- First note -->\n  <!-- Second note -->\n", "  ")):
            for margin in ("", padding):
                with self.subTest(note=note, margin=margin):
                    self.write_spec([("SPEC-101", "calls: API-101")], tail=note + margin +
                                    "| SPEC-109 | List text | calls: API-101 |\n")
                    self.assertNotIn("SPEC-109", self.items(self.snapshot()))
        for opener, padding, later in (("- Specs\n", "  ", "-"), ("1.  Specs\n", "    ", "  -")):
            with self.subTest(opener=opener):
                self.write(self.spec, opener + "\n" + padding + "| ID | Name | API |\n" + padding +
                           "| --- | --- | --- |\n" + padding + "| SPEC-101 | Order | calls: API-101 |\n" +
                           padding + "<!-- unfinished\n" + later + " <!-- new block -->\n" + padding +
                           "| SPEC-109 | List text | calls: API-101 |\n")
                snap = self.snapshot()
                self.assertIn("SPEC-101", self.items(snap))
                self.assertNotIn("SPEC-109", self.items(snap))

    def test_unclosed_root_comment_keeps_navigation_and_leaves_roles_unconfirmed(self):
        self.write(self.spec, "  <!-- Unfinished note\n\n| ID | Name | API |\n| --- | --- | --- |\n"
                   "| SPEC-101 | Order | runs-in: API-101 |\n")
        snap = self.snapshot()
        self.assertEqual(self.items(snap)["SPEC-101"]["links"], ["API-101"])
        self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "unsupported", "count": 1,
                                            "ids": ["SPEC-101"]}])
        self.assertEqual(self.relationships(), [])

    def test_a_later_ambiguous_fence_keeps_earlier_table_evidence(self):
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "none: local")],
                        tail="\n1. \x60\x60\x60json\n   {}\n   \x60\x60\x60\n")
        body = self.spec.read_text(encoding="utf-8")
        self.write(self.spec, "~~~markdown\n\x60\x60\x60\n~~~\n\n" + body)
        self.assertEqual([row["reason"] for row in self.relationships()], ["missing-spec"])

    def test_visible_evidence_after_list_code_and_inline_backticks(self):
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "none: local")])
        body = self.spec.read_text(encoding="utf-8")
        for prefix in ("- \x60\x60\x60test\x60\x60\x60 must pass\n\n- Example\n  \x60\x60\x60json\n  {}\n\n",
                       "10. Example\n    \x60\x60\x60json\n    {}\n    \x60\x60\x60\n\n",
                       "~~~markdown\n\x60\x60\x60\n    \x60\x60\x60\n~~~\n\n",
                       "~~~markdown\n- \x60\x60\x60js\n~~~\n\n",
                       "    - \x60\x60\x60js\n\n", "- item\n      - \x60\x60\x60js\n\n",
                       "Intro\n\n    \x60\x60\x60\n    x\n    \x60\x60\x60\n\n"):
            with self.subTest(prefix=prefix):
                self.write(self.spec, prefix + body)
                self.assertEqual([row["reason"] for row in self.relationships()], ["missing-spec"])

    def test_list_table_body_does_not_extend_a_list_paragraph(self):
        self.write(self.spec, "- Checklist\n  | ID | Name | API |\n  | --- | --- | --- |\n"
                   "  | SPEC-101 | Order | calls: API-101 |\nNotes follow.\n  ~~~\n"
                   "| ID | Name | API |\n| --- | --- | --- |\n| SPEC-109 | Example | calls: API-101 |\n~~~\n")
        self.assertIn("SPEC-101", self.items(self.snapshot()))
        self.assertNotIn("SPEC-109", self.items(self.snapshot()))
        self.assertFalse(self.relationships())

    def test_lazy_table_in_list_or_quote_can_navigate_without_confirming_roles(self):
        self.write_spec([("SPEC-101", "runs-in: API-101"), ("SPEC-102", "runs-in: API-101")])
        body = self.spec.read_text(encoding="utf-8")
        for prefix in ("- item\n", "> quote\n", "> quote\ncontinued\n", "- item\ncontinued\n",
                       "> - item\n", "- > quote\n", "> quote\n<span>\n"):
            with self.subTest(prefix=prefix):
                self.write(self.spec, prefix + body)
                self.assertTrue({"SPEC-101", "SPEC-102"} <= self.items(self.snapshot()).keys())
                self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": "unsupported",
                                                    "count": 2, "ids": ["SPEC-101", "SPEC-102"]}])
                self.assertFalse(self.relationships())

    def test_indented_code_after_a_list_marker_keeps_following_visible_rows(self):
        self.write(self.spec, "-     \x60\x60\x60\n\n"
                   "  | ID | Name | API |\n  | --- | --- | --- |\n  | SPEC-101 | Order | calls: API-101 |\n")
        self.assertIn("SPEC-101", self.items(self.snapshot()))
        self.assertNotIn("SPEC-101", [row.get("id") for row in self.evidence()])

    def test_raw_html_content_is_not_relationship_evidence(self):
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "none: local")])
        body = self.spec.read_text(encoding="utf-8")
        literal = ("| ID | Name | API |\n| --- | --- | --- |\n| SPEC-109 | Old | calls: API-101 |\n")
        examples = ["<%s>\n%s</%s>\n\n" % (tag, literal, tag) for tag in ("script", "pre", "style", "textarea")]
        examples.extend(("- <pre>\n" + "\n".join("  " + line for line in literal.splitlines()) + "\n  </pre>\n\n",
                         "- Note\n  <pre>\n  sample\n- Next\n\n",
                         "<div>\n\x60\x60\x60\n</div>\n\n",
                         "<pre>\n<!--\n</pre>\n\n" + literal + "\n-->\n\n",
                         "<div>\n<!--\n</div>\n\n" + literal + "\n-->\n\n",
                         "<pre>\n`<!--`\n</pre>\n\n" + literal + "\n-->\n\n",
                         "<div>`<!--`</div>\n\n" + literal + "\n-->\n\n",
                         "<pre>\n</pre >\n" + literal + "</pre>\n\n",
                         "<span>\n" + literal + "\n", "</span>\n" + literal + "\n",
                         '<a name="example">\n' + literal + "\n", "Intro\n\n</pre>\n"))
        for prefix in examples:
            with self.subTest(prefix=prefix):
                self.write(self.spec, prefix + body)
                self.assertEqual([row["spec"] for row in self.relationships()], ["SPEC-102"])

    def test_yaml_document_delimiters_and_block_text_keep_separate_links(self):
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-102", "runs-in: API-101")])
        contract = ("openapi: 3.1.0\npaths:\n  /orders:\n    post:\n      x-corthex:\n"
                    "        id: API-101\n        spec: SPEC-101\n        notes: |\n"
                    "          \tReferences SPEC-102.\n          id: API-102\n"
                    "      examples:\n        - !!str |\n          id: API-103\n"
                    "      description: &example |\n        id: API-104\n")
        self.write(self.api, "%YAML 1.2\n--- # OpenAPI\n" + contract + "...\n")
        snap = self.snapshot()
        self.assertNotIn("API-102", self.items(snap))
        self.assertNotIn("API-103", self.items(snap))
        self.assertNotIn("API-104", self.items(snap))
        self.assertIn("SPEC-102", self.items(snap)["API-101"]["links"])
        self.assertEqual([row["reason"] for row in self.relationships()], ["missing-api"])
        self.write(self.api, contract + "---\ninfo: another document\n")
        self.assertEqual(self.relationships(), [])
        self.assertEqual([row["reason"] for row in self.evidence()], ["unsupported"])
        for prefix in ("%YAML 1.2\n", "%YAML 1.2\n%YAML 1.2\n---\n"):
            self.write(self.api, prefix + contract)
            self.assertEqual(self.relationships(), [])
            self.assertEqual([row["reason"] for row in self.evidence()], ["unsupported"])

    def test_duplicate_json_key_keeps_items_but_not_roles(self):
        self.api.unlink()
        self.write(self.api.with_suffix(".json"),
                   '{"info":{"title":"Orders","title":"Other title"},'
                   '"paths":{"/orders":{"post":{"x-corthex":{"id":"API-101","spec":["SPEC-101"]}}}}}')
        snap = self.snapshot()
        self.assertEqual(self.items(snap)["API-101"]["links"], ["SPEC-101"])
        self.assertEqual(self.relationships(), [])
        self.assertEqual([row["reason"] for row in self.evidence()], ["unsupported"])

    def test_json_operation_id_keeps_navigation_when_its_marker_has_an_id(self):
        self.api.unlink()
        for marker_id in ("TBD", "API-101"):
            with self.subTest(marker_id=marker_id):
                marker = {"id": marker_id, "spec": "SPEC-101", "also": ["SPEC-102"]}
                self.write(self.api.with_suffix(".json"), {"paths": {"/orders": {"post": {
                    "id": "API-100", "x-corthex": marker,
                }}}})
                snap = self.snapshot()
                items = self.items(snap)
                self.assertEqual(items["API-100"]["title"], "POST /orders")
                if marker_id == "API-101":
                    self.assertEqual(items["API-101"]["parent"], "API-100")
                    self.assertEqual(items["API-101"]["links"], ["SPEC-101", "SPEC-102"])
                else:
                    self.assertEqual(items["API-100"]["links"], ["SPEC-101", "SPEC-102"])
                self.assertEqual(self.evidence(), [])
                self.assertEqual(self.relationships(), [])

    def test_yaml_repeated_id_keeps_the_first_definition_and_marks_it_unconfirmed(self):
        for repeated in ("API-101", "API-109"):
            for field in ("\n        id: API-101\n        spec: SPEC-101\n        id: %s",
                          " {id: API-101, spec: SPEC-101, id: %s}"):
                with self.subTest(repeated=repeated, field=field):
                    self.write(self.api, "id: API-100\npaths:\n  /orders:\n    post:\n      x-corthex:"
                               + field % repeated + "\n")
                    snap = self.snapshot()
                    items = self.items(snap)
                    self.assertNotIn("API-109", items)
                    self.assertIn("API-101", items)
                    self.assertEqual(self.refs(snap, "duplicate-id"), [])
                    self.assertEqual(self.evidence(), [{"id": "API-101", "reason": "invalid"}])
                    if field.startswith("\n"):
                        self.assertEqual(items["API-101"]["parent"], "API-100")

    def test_yaml_flow_marker_excludes_comment_ids_from_navigation(self):
        self.write(self.api, "paths:\n  /orders:\n    post:\n"
                   "      x-corthex: {id: API-101, spec: SPEC-101, also: [SPEC-102]} # was SPEC-109\n")
        snap = self.snapshot()
        self.assertEqual(self.items(snap)["API-101"]["links"], ["SPEC-101", "SPEC-102"])
        self.assertNotIn("SPEC-109", self.refs(snap, "unknown-ref"))

    def test_legacy_stage_exports_keep_navigation_with_current_relation_syntax(self):
        self.project(stages={"04-functional-spec": {"source": "docs/spec/spec.md"},
                             "06-api": {"source": "api/openapi.yaml"}})
        self.write(self.spec, "<!--\n| ID | Name | API |\n| --- | --- | --- |\n"
                   "| SPEC-101 | Older export | calls: API-101 |\n-->\n")
        self.write(self.api, "paths:\n  /orders:\n    post:\n"
                   "      x-corthex: {id: API-101, spec: SPEC-101}\n"
                   "      description: |\n        id: API-102\n        Mention SPEC-101\n")
        snap = self.snapshot()
        items = self.items(snap)
        self.assertEqual(items["SPEC-101"]["links"], ["API-101"])
        self.assertEqual(items["API-101"]["links"], ["SPEC-101"])
        self.assertEqual(items["API-102"]["links"], ["SPEC-101"])
        self.assertEqual(self.evidence(), [])
        self.assertEqual(self.relationships(), [])

    def test_unread_yaml_relationship_values_keep_navigation_fields(self):
        cases = (
            "        spec: SPEC-101\n          continued value\n",
            "        spec: SPEC-101\n        also:\n          - SPEC-102\n            continued value\n",
            "        ? spec\n        : SPEC-101\n",
        )
        for values in cases:
            with self.subTest(yaml=values):
                self.write(self.api, "paths:\n  /orders:\n    post:\n      x-corthex:\n"
                           "        id: API-101\n        priority: High\n        type: order\n" + values)
                item = self.items(self.snapshot())["API-101"]
                self.assertEqual(item["priority"], "High")
                self.assertEqual(item["type"], "order")
                self.assertEqual(self.relationships(), [])
                self.assertEqual([row["reason"] for row in self.evidence()], ["unsupported"])

    def test_large_declarations_are_checked_before_link_or_message_limits(self):
        ids = ["SPEC-%03d" % n for n in range(101, 163)]
        self.write_spec([(ids[0], "calls: API-101")] + [(ident, "runs-in: API-101") for ident in ids[1:]])
        self.contract_json({"id": "API-101", "spec": ids[0], "also": ids[1:-1]})
        self.assertEqual([row["spec"] for row in self.relationships()], [ids[-1]])
        for value, column, reason in (("pending: endpoint", "API", "pending"),
                                      ("API-101", "API ID", "untyped"), ("", "", "no-api-column")):
            with self.subTest(reason=reason):
                self.write_spec([(ident, value) for ident in reversed(ids[:23])], column=column)
                self.contract_json({"id": "API-101", "spec": ids[0], "also": ids[1:23]})
                self.assertEqual(self.evidence(), [{"stage": "functional-spec", "reason": reason,
                                                    "count": 23, "ids": ids[:20]}])

    def test_registration_and_fallback_paths_keep_their_distinct_states(self):
        self.project(stages={"domain": {"source": "docs/domain/"}})
        snap = self.snapshot()
        self.assertTrue(snap["stages"]["functional-spec"]["read"])
        self.assertEqual(snap["stages"]["functional-spec"]["items"], 2)
        for given, state in (({}, "none"), ({"source": "docs/missing.md"}, "missing"),
                             ({"skip": True}, "skipped")):
            with self.subTest(given=given):
                self.project(stages={"functional-spec": given, "api": {"source": "api/"}})
                snap = self.snapshot()
                self.assertEqual(snap["stages"]["functional-spec"]["source_state"], state)
                self.assertEqual(self.found(snap, "spec-api-mismatch"), [])


class ServerContractsTest(HubCase):
    """The same stage joins public, internal and job contracts in one scan."""

    write_spec = SpecApiTest.write_spec

    def setUp(self):
        super().setUp()
        self.spec = self.repo / "docs/spec/spec.md"
        self.api = self.repo / "api/openapi.yaml"
        self.settings = {"stages": {"functional-spec": {"source": "docs/spec/"},
                                    "api": {"source": "api/"}}}
        self.jobs = self.repo / "api/jobs.md"
        self.internal = self.repo / "api/stock.internal.yaml"
        self.project(ids={"internal_api": "IAPI", "job": "JOB"}, **self.settings)
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-201", "calls: IAPI-201"),
                         ("SPEC-202", "runs-in: IAPI-201"), ("SPEC-301", "job: JOB-301")])
        self.write(self.api, "paths:\n  /orders:\n    post:\n      x-corthex: {id: API-101, spec: SPEC-101}\n")
        self.write(self.internal, "paths:\n  /reserve:\n    put:\n      x-corthex:\n"
                   "        id: IAPI-201\n        spec: SPEC-201\n        also: [SPEC-202]\n"
                   "        caller: order-service\n        provider: stock-service\n"
                   "        startedBy: API-101\n        status: Draft\n")
        self.write_jobs("SPEC-301", "API-101")

    def write_jobs(self, specs, started):
        self.write(self.jobs, "| ID | Name | SPEC | Started by | Worker | Input | Retry | Status |\n"
                   "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
                   "| JOB-301 | Send receipt | %s | %s | | SPEC-999 | | active |\n" % (specs, started))

    def test_configured_jobs_and_internal_apis_enter_one_scan_and_keep_links(self):
        with mock.patch.object(hub, "read_stages", wraps=hub.read_stages) as scanned:
            snapshot = self.snapshot()
        self.assertEqual(scanned.call_count, 1)
        items = self.items(snapshot)
        self.assertEqual((snapshot["ids"]["IAPI"], snapshot["ids"]["JOB"]), ("internal_api", "job"))
        self.assertEqual(tuple(snapshot["stages"]), hub.STAGE_KEYS)
        self.assertEqual(items["IAPI-201"]["title"], "PUT /reserve")
        self.assertEqual(items["IAPI-201"]["status"], "Draft")
        self.assertEqual(set(items["IAPI-201"]["links"]), {"SPEC-201", "SPEC-202", "API-101"})
        self.assertEqual(items["JOB-301"]["links"], ["API-101", "SPEC-301"])
        self.assertNotIn("SPEC-999", self.refs(snapshot, "unknown-ref"))
        for rule in ("spec-api-mismatch", "spec-api-incomplete", "server-contract-gap", "server-id-unconfigured"):
            self.assertFalse(self.found(snapshot, rule), rule)

    def test_job_can_omit_http_columns_or_leave_them_empty(self):
        previous = self.snapshot()
        contents = read_text(self.jobs).splitlines()
        contents[0] += " Method | Path |"
        contents[1] += " --- | --- |"
        contents[2] += " | |"
        self.write(self.jobs, "\n".join(contents) + "\n")
        updated = self.snapshot()
        self.assertEqual(self.items(updated), self.items(previous))
        self.assertEqual(updated["checks"], previous["checks"])
        self.assertFalse(self.found(updated, "server-contract-gap"))
        self.write(self.jobs, "\n".join(contents).replace("| SPEC-301 | API-101 |", "| SPEC-301 | |") + "\n")
        self.assertEqual([row["args"] for row in self.found(self.snapshot(), "server-contract-gap")],
                         [{"id": "JOB-301", "field": "startedBy"}])

    def test_only_definition_candidates_report_unconfigured_kinds(self):
        self.project(**self.settings)
        snapshot = self.snapshot()
        self.assertNotIn("IAPI", snapshot["ids"])
        self.assertNotIn("JOB", snapshot["ids"])
        self.assertEqual(self.refs(snapshot, "server-id-unconfigured"), ["IAPI-201", "JOB-301"])
        for rule in ("spec-api-mismatch", "spec-api-incomplete", "unknown-ref"):
            self.assertFalse(self.found(snapshot, rule), rule)
        self.project(ids={"job": "JOB"}, **self.settings)
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "server-id-unconfigured"), ["IAPI-201"])
        self.assertIn("JOB-301", self.items(snapshot))

    def test_unconfigured_job_keeps_visible_spec_and_starter_references(self):
        self.project(ids={"internal_api": "IAPI"}, **self.settings)
        self.write_jobs("SPEC-998", "API-999")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "server-id-unconfigured"), ["JOB-301"])
        self.assertNotIn("JOB-301", self.items(snapshot))
        self.assertCountEqual(self.refs(snapshot, "unknown-ref"), ["SPEC-998", "API-999"])

    def test_a_starter_with_an_unconfigured_kind_waits_for_registration(self):
        internal = self.internal.read_text(encoding="utf-8")
        self.write(self.internal, internal.replace("startedBy: API-101", "startedBy: [API-101, JOB-301]"))
        self.write_jobs("SPEC-301", "IAPI-201")
        for settings, item, pending, retained in (
            ({"internal_api": "IAPI"}, "IAPI-201", "JOB-301", {"SPEC-201", "SPEC-202", "API-101"}),
            ({"job": "JOB"}, "JOB-301", "IAPI-201", {"SPEC-301"}),
        ):
            with self.subTest(settings=settings):
                self.project(ids=settings, **self.settings)
                snapshot = self.snapshot()
                self.assertEqual(self.refs(snapshot, "server-id-unconfigured"), [pending])
                self.assertFalse(self.found(snapshot, "server-contract-gap"))
                self.assertNotIn(pending, self.refs(snapshot, "unknown-ref"))
                self.assertEqual(set(self.items(snapshot)[item]["links"]), retained)

    def test_a_reference_alone_does_not_enable_or_announce_a_server_kind(self):
        self.project(**self.settings)
        self.internal.unlink()
        self.jobs.unlink()
        snapshot = self.snapshot()
        self.assertFalse(self.found(snapshot, "server-id-unconfigured"))
        self.assertFalse(self.found(snapshot, "spec-api-incomplete"))
        self.assertFalse({"IAPI-201", "JOB-301"} & set(self.refs(snapshot, "unknown-ref")))

    def test_job_trace_cells_use_the_visible_ids(self):
        self.write_jobs("[SPEC-301](../spec/spec.md#SPEC-999)", "`API-101`")
        snapshot = self.snapshot()
        self.assertEqual(self.items(snapshot)["JOB-301"]["links"], ["API-101", "SPEC-301"])
        self.assertFalse(self.found(snapshot, "server-contract-gap"))
        self.assertNotIn("SPEC-999", self.refs(snapshot, "unknown-ref"))

    def test_invalid_flow_internal_roles_keep_only_direct_spec_navigation(self):
        self.write(self.internal, "paths:\n  /reserve:\n    put:\n"
                   "      x-corthex: {id: IAPI-201, spec: [SPEC-201], also: [SPEC-202],"
                   " caller: SPEC-999, provider: stock-service, startedBy: API-101}\n")
        snapshot = self.snapshot()
        self.assertEqual(self.items(snapshot)["IAPI-201"]["links"], ["API-101", "SPEC-201", "SPEC-202"])
        self.assertNotIn("SPEC-999", self.refs(snapshot, "unknown-ref"))
        incomplete = self.found(snapshot, "spec-api-incomplete")
        self.assertTrue(any(row["args"] == {"id": "IAPI-201", "reason": "invalid"} for row in incomplete))
        self.assertFalse(self.found(snapshot, "spec-api-mismatch"))

    def test_a_missing_unconfigured_starter_still_gets_a_contract_gap(self):
        self.project(ids={"job": "JOB"}, **self.settings)
        self.internal.unlink()
        self.write_jobs("SPEC-301", "IAPI-299")
        snapshot = self.snapshot()
        self.assertFalse(self.found(snapshot, "server-id-unconfigured"))
        self.assertEqual([row["args"] for row in self.found(snapshot, "server-contract-gap")],
                         [{"id": "JOB-301", "field": "startedBy"}])

    def test_nondefining_job_rows_do_not_create_narrative_links(self):
        with self.jobs.open("a", encoding="utf-8") as source:
            source.write("\n<!--\n| JOB-304 | Stale receipt | SPEC-304 | API-101 | TBL-996 |\n-->\n"
                         "\n<!--\n| ID | Name | SPEC | Started by | Worker |\n"
                         "| --- | --- | --- | --- | --- |\n"
                         "| JOB-302 | Old receipt | SPEC-302 | API-101 | TBL-998 |\n-->\n")
        self.write(self.jobs.with_name("jobs.ko.md"),
                   "| 아이디 | Name | SPEC | Started by | Worker |\n| --- | --- | --- | --- | --- |\n"
                   "| JOB-301 | Receipt | SPEC-301 | API-101 | TBL-997 |\n"
                   "\n| ID | Name | SPEC | Started by |\n| --- | --- | --- | --- |\n"
                   "| JOB-302 | Receipt | SPEC-302 | API-101 |\n"
                   "| JOB-303 | Summarize receipts | SPEC-301 | API-101 |\n"
                   "| JOB-304 | Receipt | SPEC-304 | API-101 |\n"
                   "\n| 작업 | 엔드포인트 | 비고 |\n| --- | --- | --- |\n"
                   "| JOB-301 | API-101 | Retry SPEC-404 |\n")
        snapshot = self.snapshot()
        self.assertNotIn("JOB-302", self.items(snapshot))
        self.assertNotIn("JOB-304", self.items(snapshot))
        self.assertIn("JOB-303", self.items(snapshot))
        self.assertEqual(self.items(snapshot)["JOB-301"]["links"], ["API-101", "SPEC-301", "SPEC-404"])
        self.assertFalse({"JOB-302", "JOB-304", "TBL-996", "TBL-997", "TBL-998"}
                         & set(self.refs(snapshot, "unknown-ref")))
        self.assertIn("SPEC-404", self.refs(snapshot, "unknown-ref"))

    def test_reference_links_in_job_fields_use_the_visible_labels(self):
        self.write(self.jobs,
                   "| ID | Name | SPEC | Started by |\n| --- | --- | --- | --- |\n"
                   "| [JOB-301][job] | Send receipt | [SPEC-301][spec] | [API-101] |\n"
                   "\n[job]: ./jobs.md\n[spec]: ../spec/spec.md\n[API-101]: ./openapi.yaml\n")
        snapshot = self.snapshot()
        self.assertEqual(self.items(snapshot)["JOB-301"]["links"], ["API-101", "SPEC-301"])
        self.assertFalse(self.found(snapshot, "server-contract-gap"))

    def test_internal_flow_keeps_non_service_navigation_like_block_yaml(self):
        self.write(self.internal, "paths:\n  /reserve:\n    put:\n"
                   "      x-corthex: {id: IAPI-201, spec: SPEC-201, also: [SPEC-202],"
                   " caller: TBL-999, provider: stock-service, startedBy: API-101, scope: Reserve TBL-004}\n")
        item = self.items(self.snapshot())["IAPI-201"]
        self.assertIn("TBL-004", item["links"])
        self.assertNotIn("TBL-999", item["links"])

    def test_nested_service_fields_do_not_supply_navigation(self):
        self.write(self.internal, "paths:\n  /reserve:\n    put:\n      x-corthex:\n"
                   "        id: IAPI-201\n        spec: SPEC-201\n        also: [SPEC-202]\n"
                   "        caller:\n          service: TBL-998\n"
                   "        provider: stock-service\n"
                   "        startedBy:\n          event: JOB-999\n"
                   "        scope: Reserve TBL-004\n")
        snapshot = self.snapshot()
        self.assertEqual(set(self.items(snapshot)["IAPI-201"]["links"]), {"SPEC-201", "SPEC-202", "TBL-004"})
        self.assertFalse({"TBL-998", "JOB-999"} & set(self.refs(snapshot, "unknown-ref")))
        self.assertEqual([row["args"]["field"] for row in self.found(snapshot, "server-contract-gap")],
                         ["caller", "startedBy"])

    def test_job_prefix_in_an_ordinary_table_keeps_navigation(self):
        self.jobs.unlink()
        self.internal.unlink()
        notes = self.repo / "api/notes.md"
        examples = [
            "| Job | Endpoint | Notes |\n| --- | --- | --- |\n| JOB-12 | API-101 | Retried by SPEC-404 |\n",
            "| Job | SPEC | Notes |\n| --- | --- | --- |\n| JOB-12 | SPEC-404 | API-101 |\n",
            "| Job | Endpoint | Notes |\n| --- | --- | --- |\n"
            "| JOB-12 | API-101 | Retried by SPEC-404 <!-- check --> |\n",
            "- Jobs:\n\n    | Job | Endpoint | Notes |\n    | --- | --- | --- |\n"
            "    | JOB-12 | API-101 | Retried by SPEC-404 |\n",
        ]
        ordinary = examples[0]
        examples.extend(("<!--\n" + ordinary + "-->\n",
                         "\n".join("    " + line for line in ordinary.splitlines()) + "\n"))
        for settings in ({}, {"job": "JOB"}):
            for source in examples:
                with self.subTest(settings=settings, source=source):
                    self.project(ids=settings, **self.settings)
                    self.write(notes, source)
                    snapshot = self.snapshot()
                    self.assertIn("SPEC-404", self.refs(snapshot, "unknown-ref"))
                    self.assertFalse(self.found(snapshot, "server-id-unconfigured"))
                    self.assertNotIn("JOB-12", self.items(snapshot))

    def test_visible_job_with_an_inline_comment_leaves_evidence_unconfirmed(self):
        self.write_jobs("SPEC-301", "API-101")
        with self.jobs.open("r", encoding="utf-8") as source:
            document = source.read()
        self.write(self.jobs, document.replace("Send receipt", "Send <!-- confirm wording --> receipt"))
        for translated in (False, True):
            with self.subTest(translated=translated):
                if translated:
                    self.write(self.jobs.with_name("jobs.ko.md"), document)
                snapshot = self.snapshot()
                self.assertNotIn("JOB-301", self.items(snapshot))
                self.assertNotIn("JOB-301", self.refs(snapshot, "unknown-ref"))
                self.assertTrue(any(row["args"].get("reason") == "unsupported" and "JOB-301" in row["refs"]
                                    for row in self.found(snapshot, "spec-api-incomplete")))

    def test_only_readable_originals_can_establish_a_translation(self):
        document = self.jobs.read_text(encoding="utf-8")
        translated = self.jobs.with_name("jobs.ko.md")
        self.write(translated, document)
        read_text = hub.read_text
        with mock.patch.object(hub, "read_text", side_effect=lambda path: None if path == self.jobs else read_text(path)):
            self.project(ids={"internal_api": "IAPI"}, **self.settings)
            self.assertEqual(self.refs(self.snapshot(), "server-id-unconfigured"), ["JOB-301"])
            self.project(ids={"internal_api": "IAPI", "job": "JOB"}, **self.settings)
            self.write(translated, document.replace("Send receipt", "Send <!-- check --> receipt"))
            snapshot = self.snapshot()
            self.assertNotIn("JOB-301", self.items(snapshot))
            self.assertNotIn("JOB-301", self.refs(snapshot, "unknown-ref"))
            self.assertTrue(any(row["args"].get("reason") == "unsupported" and "JOB-301" in row["refs"]
                                for row in self.found(snapshot, "spec-api-incomplete")))

    def test_a_job_in_a_spec_reason_needs_the_role_syntax_to_supply_evidence(self):
        self.write_spec([("SPEC-401", "none: the nightly export job (API-101) is traced manually"),
                         ("SPEC-402", "none: follow-up job: nightly export"),
                         ("SPEC-403", "none: use job: JOB-301"),
                         ("SPEC-404", "none: a background job calls API-101 later"),
                         ("SPEC-405", "none: an import job runs-in API-101"),
                         ("SPEC-406", "none: calls job: JOB-301")])
        snapshot = self.snapshot()
        invalid = [row["args"]["id"] for row in self.found(snapshot, "spec-api-incomplete")
                   if row["args"]["reason"] == "invalid"]
        self.assertEqual(invalid, ["SPEC-403", "SPEC-404", "SPEC-405", "SPEC-406"])

    def test_an_ambiguous_job_definition_is_reported_without_confirming_it(self):
        jobs = self.jobs.read_text(encoding="utf-8")
        self.write(self.jobs, "- A draft note\n  continues here\n      ```markdown\n"
                   "      preview\n      ```\n\n" + jobs)
        snapshot = self.snapshot()
        self.assertNotIn("JOB-301", self.items(snapshot))
        self.assertNotIn("JOB-301", self.refs(snapshot, "unknown-ref"))
        self.assertTrue(any(row["args"].get("reason") == "unsupported" and "JOB-301" in row["refs"]
                            for row in self.found(snapshot, "spec-api-incomplete")))

    def test_public_api_ownership_ignores_service_metadata_shape(self):
        self.write_spec([("SPEC-101", "none: display only"), ("SPEC-301", "job: JOB-301")])
        for fields in (("        caller: >\n          folded caller\n"),
                       ("        provider: north\n        provider: south\n"),
                       ("        startedBy: API-101\n          - JOB-301\n")):
            with self.subTest(fields=fields):
                self.write(self.api, "paths:\n  /orders:\n    post:\n      x-corthex:\n"
                           "        id: API-101\n        spec: SPEC-101\n" + fields)
                snapshot = self.snapshot()
                self.assertIn("API-101", self.refs(snapshot, "spec-api-mismatch"))
                self.assertFalse(any("API-101" in row["refs"]
                                     for row in self.found(snapshot, "spec-api-incomplete")))

    def test_job_needs_its_own_spec_and_an_active_starter(self):
        self.write_jobs("", "JOB-301")
        snapshot = self.snapshot()
        self.assertEqual([row["args"] for row in self.found(snapshot, "server-contract-gap")],
                         [{"id": "JOB-301", "field": "spec"}, {"id": "JOB-301", "field": "startedBy"}])
        self.assertNotIn("JOB-301", self.refs(snapshot, "missing-upstream"))
        self.assertFalse(self.found(snapshot, "spec-api-mismatch"))
        self.write_jobs("SPEC-301", "schedule: SPEC-999")
        snapshot = self.snapshot()
        self.assertFalse(self.found(snapshot, "server-contract-gap"))
        self.assertEqual(self.items(snapshot)["JOB-301"]["links"], ["SPEC-301"])
        self.write_jobs("SPEC-301", "API-999")
        self.assertIn("API-999", self.refs(self.snapshot(), "unknown-ref"))

    def test_job_needs_an_active_spec_in_its_own_contract(self):
        self.write(self.spec, "| ID | Name | API | Status |\n| --- | --- | --- | --- |\n"
                   "| SPEC-301 | Old receipt | job: JOB-301 | deferred |\n")
        snapshot = self.snapshot()
        self.assertIn("JOB-301", self.refs(snapshot, "missing-upstream"))
        self.assertFalse(self.found(snapshot, "server-contract-gap"))
        self.assertEqual(self.items(snapshot)["JOB-301"]["links"], ["API-101", "SPEC-301"])

    def test_server_ids_use_the_configured_number_of_digits(self):
        self.project(ids={"internal_api": "IAPI", "job": {"prefix": "JOB", "digits": 2}},
                     **self.settings)
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "id-format"), ["JOB-301"])
        self.assertEqual(len(self.found(snapshot, "server-id-unconfigured")), 0)

    def test_internal_operation_checks_only_service_trace_fields(self):
        self.write(self.internal, "paths:\n  /reserve:\n    get:\n      x-corthex: {id: IAPI-201,"
                   " spec: SPEC-201, also: [SPEC-202], caller: stock, provider: stock, startedBy: 'event: JOB-999'}\n")
        snapshot = self.snapshot()
        self.assertEqual([row["args"] for row in self.found(snapshot, "server-contract-gap")],
                         [{"id": "IAPI-201", "field": "provider"}])
        self.assertNotIn("JOB-999", self.items(snapshot)["IAPI-201"]["links"])
        self.assertNotIn("JOB-999", self.refs(snapshot, "unknown-ref"))

    def test_configured_prefixes_keep_digit_rules_and_older_assignments(self):
        self.project(ids={"internal_api": "SERVICE-HTTP", "job": {"prefix": "JOB", "digits": 2}}, **self.settings)
        self.write_spec([("SPEC-101", "calls: API-101"), ("SPEC-201", "calls: SERVICE-HTTP-201"),
                         ("SPEC-202", "runs-in: SERVICE-HTTP-201"), ("SPEC-301", "job: JOB-31")])
        self.write(self.internal.with_suffix(".json"), {"paths": {"/reserve": {"put": {"id": "API-401", "x-corthex": {
            "id": "SERVICE-HTTP-201", "spec": "SPEC-201", "also": ["SPEC-202"],
            "caller": "Order service", "provider": "stock_service", "startedBy": ["API-101", "JOB-31"],
        }}}}})
        self.internal.unlink()
        self.write(self.jobs.with_suffix(".tsv"), "ID\tName\tSPEC\tStarted by\tStatus\nJOB-31\tReceipt\tSPEC-301\tAPI-101\tactive\n")
        self.jobs.unlink()
        snapshot = self.snapshot()
        self.assertEqual(self.items(snapshot)["SERVICE-HTTP-201"]["parent"], "API-401")
        self.assertIn("JOB-31", self.items(snapshot))
        for rule in ("id-format", "spec-api-mismatch", "server-contract-gap"):
            self.assertFalse(self.found(snapshot, rule))
        self.project(ids={"spec": {"prefix": ["SPEC", "JOB"]}, "job": "JOB"}, **self.settings)
        snapshot = self.snapshot()
        self.assertEqual(snapshot["ids"]["JOB"], "spec")
        self.assertEqual(len(self.found(snapshot, "id-config")), 1)
        self.assertNotIn("JOB-31", self.refs(snapshot, "server-id-unconfigured"))

    def test_unconfigured_notices_are_counted_once_without_code_or_translations(self):
        self.project(**self.settings)
        self.internal.unlink()
        self.jobs.unlink()
        ids = ["IAPI-%03d" % n for n in range(201, 224)]
        paths = {"paths": {"/reserve/%s" % ident: {"put": {"x-corthex": {"id": ident, "spec": "SPEC-201"}}}
                           for ident in reversed(ids)}}
        self.write(self.internal.with_suffix(".json"), paths)
        self.write(self.internal.with_suffix(".ko.json"), {"paths": {"/extra": {"get": {
            "x-corthex": {"id": "IAPI-999", "spec": "SPEC-201"}}}}})
        self.write(self.jobs, "Example JOB-999.\n\n<!--\n| ID | Name | SPEC |\n| --- | --- | --- |\n"
                   "| JOB-998 | Hidden | SPEC-201 |\n-->\n")
        self.write(self.repo / "api/duplicate.yaml",
                   "paths:\n  /repeat:\n    post:\n      x-corthex: {id: IAPI-201, spec: SPEC-201}\n")
        snapshot = self.snapshot()
        self.assertEqual([row["args"] for row in self.found(snapshot, "server-id-unconfigured")],
                         [{"count": 23, "ids": ids[:20]}])
        self.assertFalse(any(item["kind"] in {"internal_api", "job"} for item in snapshot["items"]))


class TaskProgressSourcesTest(HubCase):
    def test_existing_and_new_wbs_copies_keep_status_without_approving_the_stage(self):
        rows = [
            ("TASK-101", "Review reports", "In review"),
            ("TASK-102", "Retired draft", "removed"),
            ("TASK-103", "Later task", "deferred"),
            ("TASK-104", "Send report", "Done"),
        ]
        for ext, separator in ((".md", "|"), (".csv", ","), (".tsv", "\t")):
            with self.subTest(format=ext):
                lines = [("ID", "Name", "Status"), *rows]
                if ext == ".md":
                    lines.insert(1, ("---", "---", "---"))
                    self.write(self.repo / ("docs/wbs/wbs" + ext),
                               "\n".join("| " + " | ".join(row) + " |" for row in lines))
                else:
                    self.write(self.repo / ("docs/wbs/wbs" + ext),
                               "\n".join(separator.join(row) for row in lines))
                self.project(stages={"wbs": {"source": "docs/wbs/wbs" + ext, "truth": "human"}})
                snapshot = self.snapshot()
                self.assertEqual(snapshot["stages"]["wbs"]["state"], "unknown")
                items = self.items(snapshot)
                for ident, _, status in rows:
                    self.assertEqual(items[ident]["status"], status)
                self.assertEqual([ident for ident, item in items.items() if not hub.is_inactive(item)],
                                 ["TASK-101", "TASK-104"])
        self.write(self.repo / "docs/wbs/old.md", "| ID | Task | From | Touches | Owns | Depends on | Wave | Owner | Estimate | Done when |\n"
                   "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                   "| TASK-201 | Existing task | SPEC-001 | TBL-001 | none | none | 0 | backend | 1 day | Tested |\n")
        self.project(stages={"wbs": {"source": "docs/wbs/old.md", "truth": "source"}})
        snapshot = self.snapshot()
        self.assertEqual(snapshot["stages"]["wbs"]["truth"], "source")
        self.assertNotIn("status", self.items(snapshot)["TASK-201"])

    def test_plan_column_does_not_shift_status_or_links(self):
        headers = "ID | Task | From | Touches | Owns | Depends on | Wave | Owner | Estimate | Done when | Status"
        values = "TASK-401 | Verify export | SPEC-001 | API-001 | TBL-001 | TASK-400 | 1 | BE-A | 1 day | Tested | In review"
        path = self.repo / "docs/wbs/wbs.md"
        self.project(stages={"wbs": {"source": "docs/wbs/wbs.md", "truth": "source"}})
        self.write(path, f"| {headers} |\n|{' --- |' * 11}\n| {values} |\n")
        original = self.items(self.snapshot())["TASK-401"]
        self.write(path, f"| {headers} | Plan |\n|{' --- |' * 12}\n| {values} | 2027-01-05..2027-01-06 |\n")
        planned = self.items(self.snapshot())["TASK-401"]
        self.assertEqual(planned, original)
        self.assertEqual(planned["status"], "In review")

    def test_existing_task_board_needs_no_lifecycle_to_be_read(self):
        self.write(self.repo / "docs/wbs/legacy.csv",
                   "ID,Name,Status\nTASK-301,Plan export,Todo\nTASK-302,Old export,removed\n")
        self.project(stages={"wbs": {"source": "docs/wbs/legacy.csv", "truth": "human"}})
        snapshot = self.snapshot()
        self.assertEqual(snapshot["stages"]["wbs"]["state"], "unknown")
        items = self.items(snapshot)
        self.assertEqual(items["TASK-301"]["status"], "Todo")
        self.assertFalse(hub.is_inactive(items["TASK-301"]))
        self.assertTrue(hub.is_inactive(items["TASK-302"]))


class FormsTest(HubCase):
    def test_indented_feature_table_is_code_not_coverage(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
    | Feature | Name | Status |
    | --- | --- | --- |
    | checkout | Checkout | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Checkout | functional | Must | checkout |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_commented_header_cannot_claim_a_later_feature_row(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
<!-- old table
| Feature | Name | Status |
| --- | --- | --- |
| x | y | z | -->
| checkout | Checkout | deferred |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Checkout | functional | Must | checkout |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_commented_data_row_does_not_discard_the_rows_after_it(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| ordering | Ordering <!-- first release --> | in_progress |
| refunds | Refunds | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund <!-- note --> | functional | Must | refunds |
| REQ-002 | Partial refund | functional | Must | refunds |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_commented_separator_still_leaves_its_table_unread(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- | <!-- old -->
| refund | Refund | planned |

| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_translation_with_translated_headers_does_not_dispute_a_feature(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |

| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/02-prd/requirements.ko.md", """\
| 기능 | 이름 | 상태 |
| --- | --- | --- |
| refund | 환불 | 예정 |

| ID | 요구사항 | 유형 | 우선순위 | 기능 |
| --- | --- | --- | --- | --- |
| REQ-001 | 환불 | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])

    def test_long_feature_key_is_consistent_with_session_context(self):
        self.project(cycle="feature")
        key = "customer-account-settings-and-profile-editing"
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| %s | Profile | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Profile | functional | Must | %s |
""" % (key, key))
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])
        self.assertFalse(hub.NAME.fullmatch("checkout-"))

    def test_inline_code_comment_markers_do_not_hide_feature_assignments(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
Use `<!--` for notes and ``<!-- -->`` as an example.
<!-- `An actual comment` -->
| Feature | Name | Status |
| --- | --- | --- |
| refund | `<!--` | planned |
| checkout | Checkout | in_progress |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
| REQ-002 | Checkout | functional | Must | checkout |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-002"])
        self.assertEqual(hub.feature_comment_line("<!-- `hidden` --> visible", False), (False, True))
        self.assertEqual(hub.feature_comment_line(r"\` <!-- \`", False), (True, True))
        self.assertEqual(hub.feature_comment_line(r"\\`<!--`", False), (False, False))
        self.assertEqual(hub.feature_comment_line(r"\``a` <!-- `b`", False), (True, True))
        self.assertEqual(hub.feature_comment_line(r"\``<!--` x`", False), (False, False))
        self.assertEqual(hub.feature_comment_line("<!-->", False), (False, True))
        self.assertEqual(hub.feature_comment_line("<!--->", False), (False, True))
        self.assertEqual(hub.feature_comment_line("`x" * 10001, False), (False, True))
        self.assertEqual(hub.feature_comment_line("`x" * 10001 + "<!--", False), (True, True))

    def test_short_comments_and_long_literal_lines_preserve_later_features(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", "<!-->\n<!--->\n" + "`x" * 10001 + "\n" + """\
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])

    def test_fenced_examples_cannot_hide_commented_feature_rows(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
```a``` and ```b``` are commands
<!--
```c``` too
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
-->
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_indented_fences_keep_feature_coverage_conservative(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
    ```
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
    ```
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_shorter_or_different_fence_cannot_expose_example_rows(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
````markdown
```
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
~~~
````
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_escaped_backticks_do_not_hide_a_real_feature_comment(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", r"""
\` <!-- \`
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
-->
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_translated_requirement_feature_conflicts_keep_the_warning(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        head = "| Feature | Name | Status |\n| --- | --- | --- |\n| checkout | Checkout | planned |\n| search | Search | in_progress |\n"
        requirements = "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n"
        self.write(self.repo / "docs/02-prd/requirements.md", head + requirements + "| REQ-001 | Order | functional | Must | checkout |\n")
        translated = self.repo / "docs/02-prd/requirements.ko.md"
        self.write(translated, head + requirements + "| REQ-001 | 주문 | functional | Must | search |\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])
        self.write(translated, head + requirements + "| REQ-001 | 주문 | functional | Must | checkout |\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])

    def test_feature_statuses_do_not_cross_project_parts(self):
        self.project(cycle="feature", parts=["api", "web"], stages={"02-prd": {"source": "docs/02-prd/"}})
        self.write(self.repo / "docs/02-prd/api/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| search | API search | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | API search | functional | Must | search |
""")
        self.write(self.repo / "docs/02-prd/web/requirements.md", """\
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-002 | Web search | functional | Must | search |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-002"])

    def test_a_translation_of_a_requirement_an_index_also_lists_agrees_with_it(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        requirements = """\
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | %s |
"""
        listed = "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | Refund | planned |\n\n"
        self.write(self.repo / "docs/02-prd/requirements.md", listed + requirements % "refund")
        self.write(self.repo / "docs/02-prd/index.md", requirements % "refund")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])
        translated = self.repo / "docs/02-prd/requirements.ko.md"
        self.write(translated, requirements % "refund")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])
        self.write(translated, requirements % "ordering")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_source_written_with_extra_path_segments_still_finds_its_part(self):
        self.project(cycle="feature", parts=["api", "web"], stages={"02-prd": {"source": "./docs//02-prd/"}})
        self.write(self.repo / "docs/02-prd/web/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| search | Web search | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Web search | functional | Must | search |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])

    def test_a_literal_comment_marker_does_not_turn_code_into_requirements(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
Use `<!--` for notes.
```
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-099 | Example | functional | Must | checkout |
```
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Checkout | functional | Must | checkout |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        snapshot = self.snapshot()
        self.assertNotIn("REQ-099", self.items(snapshot))
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-001"])

    def test_unassigned_source_in_a_project_with_parts_stays_checked(self):
        self.project(cycle="feature", parts=["api", "web"])
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| checkout | Checkout | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Checkout | functional | Must | checkout |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_many_comments_do_not_hide_a_later_active_feature(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", "<!---->" * 100000 + "\n" + """\
| Feature | Name | Status |
| --- | --- | --- |
| checkout | Checkout | planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Checkout | functional | Must | checkout |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])

    def test_commented_feature_rows_do_not_hide_missing_spec_warnings(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
<!--
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
-->
| Feature | Name | Status |
| --- | --- | --- |
| checkout | Checkout | planned |
| delivery | Delivery | planned | <!-- review later -->
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
| REQ-002 | Checkout | functional | Must | checkout |
| REQ-003 | Delivery | functional | Must | delivery |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001", "REQ-003"])

    def test_feature_cycle_only_suppresses_unstarted_feature_warnings(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| `ordering` | Ordering | in_progress |
| `refunds` | Refunds | Planned |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Order | functional | Must | `ordering` |
| REQ-002 | Refund | functional | Must | `refunds` |
| REQ-003 | Unknown | functional | Must | `missing` |
| REQ-004 | Shared | functional | Must | `all` |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001", "REQ-003", "REQ-004"])
        self.project(cycle="project")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001", "REQ-002", "REQ-003", "REQ-004"])
        self.project(cycle="wrong")
        snap = self.snapshot()
        self.assertEqual(len(self.found(snap, "cycle-invalid")), 1)
        self.assertEqual(self.refs(snap, "req-without-spec"), ["REQ-001", "REQ-002", "REQ-003", "REQ-004"])

    def test_conflicting_feature_rows_do_not_hide_a_warning(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |
| refund | Refund | in_progress |
| ID | Requirement | Type | Priority | Feature |
| --- | --- | --- | --- | --- |
| REQ-001 | Refund | functional | Must | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_feature_requirements_can_come_from_a_csv_export(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        self.write(self.repo / "docs/02-prd/features.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | Refund | planned |\n")
        self.write(self.repo / "docs/02-prd/requirements.csv", "ID,Requirement,Type,Priority,Feature\nREQ-001,Refund,functional,Must,refund\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])

    def test_translated_feature_only_list_does_not_duplicate_planned_feature(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        head = "| Feature | Name | Status |\n| --- | --- | --- |\n"
        self.write(self.repo / "docs/02-prd/features.md", head + "| refund | Refund | planned |\n")
        translated = self.repo / "docs/02-prd/features.ko.md"
        self.write(translated, head + "| refund | 환불 | planned |\n")
        self.write(self.repo / "docs/02-prd/requirements.md", "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must | refund |\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), [])
        self.write(translated, head + "| refund | 환불 | in_progress |\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_translation_with_ids_and_stale_feature_keeps_ids_unique(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        head = "| Feature | Name | Status |\n| --- | --- | --- |\n"
        requirement = "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must | refund |\n"
        self.write(self.repo / "docs/02-prd/prd.md", head + "| refund | Refund | planned |\n" + requirement)
        self.write(self.repo / "docs/02-prd/prd.ko.md", head + "| refund | 환불 | in_progress |\n" + requirement)
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "duplicate-id"), [])
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-001"])

    def test_translation_only_feature_does_not_hide_requirement_warning(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        requirement = "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must | refund |\n"
        self.write(self.repo / "docs/02-prd/prd.md", requirement)
        self.write(self.repo / "docs/02-prd/prd.ko.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | 환불 | deferred |\n" + requirement)
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "duplicate-id"), [])
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-001"])
        self.write(self.repo / "docs/02-prd/prd.ko.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | 환불 | deferred |\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_feature_only_translation_compares_each_key_and_preserves_other_reads(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        head = "| Feature | Name | Status |\n| --- | --- | --- |\n"
        self.write(self.repo / "docs/02-prd/features.md", head + "| refund | Refund | planned |\n| checkout | Checkout | in_progress |\n")
        self.write(self.repo / "docs/02-prd/features.ko.md", head + "| refund | 환불 | planned |\n| checkout | 주문 | done |\n| extra | 추가 | deferred |\n\nSee SPEC-999.\n")
        self.write(self.repo / "docs/02-prd/requirements.md", "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must | refund |\n| REQ-002 | Extra | functional | Must | extra |\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-002"])
        self.assertEqual(snapshot["stages"]["02-prd"]["files"], 3)

    def test_skipped_translation_conflicts_with_feature_from_another_file(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        requirement = "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must | refund |\n"
        self.write(self.repo / "docs/02-prd/features.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | Refund | planned |\n")
        self.write(self.repo / "docs/02-prd/prd.md", requirement)
        self.write(self.repo / "docs/02-prd/prd.ko.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | 환불 | in_progress |\n" + requirement)
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "duplicate-id"), [])
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-001"])

    def test_translation_with_own_ids_keeps_its_own_feature(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        head = "| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n"
        self.write(self.repo / "docs/02-prd/prd.md", head + "| REQ-001 | Refund | functional | Must | refund |\n")
        self.write(self.repo / "docs/02-prd/prd.ko.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| extra | 추가 | deferred |\n" + head + "| REQ-002 | Extra | functional | Must | extra |\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_duplicate_definition_with_no_feature_still_warns(self):
        self.project(cycle="feature", stages={"02-prd": {"source": "docs/02-prd/"}})
        self.write(self.repo / "docs/02-prd/a.md", "| Feature | Name | Status |\n| --- | --- | --- |\n| refund | Refund | planned |\n| ID | Requirement | Type | Priority | Feature |\n| --- | --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must | refund |\n")
        self.write(self.repo / "docs/02-prd/b.md", "| ID | Requirement | Type | Priority |\n| --- | --- | --- | --- |\n| REQ-001 | Refund | functional | Must |\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_a_trace_row_does_not_assign_a_feature_to_a_heading_definition(self):
        self.project(cycle="feature")
        self.write(self.repo / "docs/02-prd/requirements.md", """\
| Feature | Name | Status |
| --- | --- | --- |
| refund | Refund | planned |

## REQ-001 Refund

| Type | functional |
| Priority | Must |

| ID | Feature |
| --- | --- |
| REQ-001 | refund |
""")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "# Spec\n")
        self.assertEqual(self.refs(self.snapshot(), "req-without-spec"), ["REQ-001"])

    def test_item_files_and_listings(self):
        self.project(ids={"requirement": {"prefix": "REQ", "digits": 2}}, stages={"02-prd": {"human": "notion", "source": "prd/", "truth": "human"}})
        self.write(self.repo / "prd/REQ-01.md", "---\nid: REQ-01\ntitle: Sign up\nexported_at: 2026-01-10T09:00\n---\n# REQ-01 Sign up (draft)\n\nLeads to ~~SPEC-009~~ SPEC-001.\n")
        self.write(self.repo / "prd/REQ-02 Sign in.md", "# REQ-02 Sign in\n\n| Status | Draft |\n| --- | --- |\n| Priority | Must |\n")
        self.write(self.repo / "prd/_index.md", "| ID | 요구사항 | 우선순위 |\n| --- | --- | --- |\n| REQ-01 | Sign up | Should |\n| REQ-02 | Sign in | Must |\n")
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertEqual(items["REQ-01"]["title"], "Sign up")
        self.assertEqual(items["REQ-01"]["where"], "prd/REQ-01.md:1")
        self.assertEqual(items["REQ-01"]["priority"], "Should", "a listing fills in missing fields")
        self.assertEqual(items["REQ-01"]["links"], ["SPEC-001"], "struck-through text is ignored")
        self.assertEqual((items["REQ-02"]["title"], items["REQ-02"]["priority"]), ("Sign in", "Must"))
        self.assertEqual(self.found(snapshot, "duplicate-id"), [])
        self.assertEqual(snapshot["stages"]["02-prd"]["copied"], {"oldest": "2026-01-10T09:00", "newest": "2026-01-10T09:00"})

    def test_duplicate_definitions(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "prd/", "truth": "source"}})
        self.write(self.repo / "prd/a.md", "## REQ-001 Sign up\n")
        self.write(self.repo / "prd/b.md", "## REQ-001 Sign up again\n")
        (check,) = self.found(self.snapshot(), "duplicate-id")
        self.assertEqual((check["level"], check["refs"]), ("error", ["REQ-001"]))
        self.assertEqual(check["args"]["places"], ["prd/a.md:1", "prd/b.md:1"])

    def test_id_formats_and_upstream_links(self):
        self.project(ids={"spec": {"prefix": ["AUTH", "CHAT"], "digits": 3}, "test": "TASK"}, stages={
            "02-prd": {"human": "notion", "source": "prd.md", "truth": "source"},
            "04-functional-spec": {"human": "notion", "source": "spec.md", "truth": "source"},
        })
        self.write(self.repo / "prd.md", "| ID | Requirement | Type | Priority |\n| --- | --- | --- | --- |\n| REQ-001 | Sign in | functional | Must |\n")
        self.write(self.repo / "spec.md", "| ID | Behaviour | From | Status |\n| --- | --- | --- | --- |\n"
                   "| AUTH-001 | Sign in | REQ-001 | active |\n| CHAT-01 | Ask a question | | active |\n| AUTH-002 | Old sign in | | removed |\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "id-format"), ["CHAT-01"])
        self.assertEqual(self.found(snapshot, "id-config")[0]["args"], {"prefix": "TASK", "kinds": ["task", "test"]})
        self.assertEqual(self.refs(snapshot, "missing-upstream"), ["CHAT-01"], "removed items are left out")
        self.assertEqual(self.found(snapshot, "req-without-spec"), [])

    def test_links_to_removed_or_undefined_items_do_not_count(self):
        self.project(stages={
            "02-prd": {"human": "notion", "source": "prd.md", "truth": "source"},
            "04-functional-spec": {"human": "notion", "source": "spec.md", "truth": "source"},
        })
        self.write(self.repo / "prd.md", "| ID | Requirement | Type | Priority | Status | Spec |\n| --- | --- | --- | --- | --- | --- |\n"
                   "| REQ-001 | Check out | functional | Must | active | |\n| REQ-002 | Old sign in | functional | Must | removed | |\n"
                   "| REQ-003 | Pay | functional | Must | active | SPEC-009 |\n| REQ-004 | Sign in | functional | Must | active | |\n")
        self.write(self.repo / "spec.md", "| ID | Behaviour | From | Status |\n| --- | --- | --- | --- |\n"
                   "| SPEC-001 | Old checkout | REQ-001 | removed |\n| SPEC-002 | Sign in again | REQ-002 | active |\n"
                   "| SPEC-003 | Sign in | REQ-004 | active |\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-001", "REQ-003"], "a removed or undefined spec covers nothing")
        self.assertEqual(self.refs(snapshot, "missing-upstream"), ["SPEC-002"], "a removed requirement is not an upstream")

    def test_deferred_items_are_passed_over_like_removed_ones(self):
        self.project(stages={
            "02-prd": {"human": "notion", "source": "prd.md", "truth": "source"},
            "04-functional-spec": {"human": "notion", "source": "spec.md", "truth": "source"},
        })
        self.write(self.repo / "prd.md", "| ID | Requirement | Type | Priority | Status |\n| --- | --- | --- | --- | --- |\n"
                   "| REQ-001 | Check out | functional | Must | deferred, look again 2027-03-02 |\n"
                   "| REQ-002 | Pay | functional | Must | active |\n| REQ-003 | Diary | functional | Must | 보류 |\n")
        self.write(self.repo / "spec.md", "| ID | Behaviour | From | Status |\n| --- | --- | --- | --- |\n"
                   "| SPEC-001 | Pay by card | REQ-002 | deferred |\n| SPEC-002 | Diary page | REQ-003 | active |\n"
                   "| SPEC-003 | Wallet | | postponed |\n")
        snapshot = self.snapshot()
        self.assertEqual(self.refs(snapshot, "req-without-spec"), ["REQ-002"], "a deferred spec covers nothing, a deferred requirement wants none")
        self.assertEqual(self.refs(snapshot, "missing-upstream"), ["SPEC-002"], "a deferred requirement is not an upstream, a deferred spec wants none")
        self.assertTrue(hub.DEFERRED.isdisjoint(hub.REMOVED), "a deferred item is not drawn as removed")

    def test_a_heading_without_an_id_closes_the_item(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "prd.md", "truth": "source"}})
        self.write(self.repo / "prd.md", "# Requirements\n\n## REQ-001 One\n\nLeads to SPEC-001.\n\n## References for SPEC-002\n\nAnd SPEC-003.\n\n"
                   "## REQ-002 Two\n\n### Notes on SPEC-004\n")
        items = self.items(self.snapshot())
        self.assertEqual(items["REQ-001"]["links"], ["SPEC-001"])
        self.assertEqual(items["REQ-002"]["links"], ["SPEC-004"], "a lower heading stays in the item")

    def test_fields_are_cleaned(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "prd.md", "truth": "human"}})
        self.write(self.repo / "prd.md", "| ID | Title | Status | Link |\n| --- | --- | --- | --- |\n"
                   "| REQ-001 | **Sign** [in](https://example.com/a) | - | https://someone:pw@example.com/req-1 |\n")
        item = self.items(self.snapshot())["REQ-001"]
        self.assertEqual(item["title"], "Sign in")
        self.assertNotIn("status", item)
        self.assertEqual(item["link"], "https://example.com/req-1")

    def test_screens(self):
        self.project(stages={
            "07-sitemap": {"human": "board", "source": "sitemap.yaml", "truth": "source"},
            "08-screen-states": {"human": "wireframes", "source": "screens/", "truth": "source"},
        })
        self.write(self.repo / "sitemap.yaml", "- id: SCR-001\n  name: Home\n- id: SCR-002\n  name: Cart\n")
        self.write(self.repo / "screens/SCR-001.md", "# SCR-001 Home\n\n| State | Shows |\n| --- | --- |\n| SCR-001#empty | A hint |\n")
        self.write(self.repo / "screens/SCR-009.md", "# SCR-009 Settings\n")
        self.write(self.repo / "screens/responses.md", "| Response | Shows |\n| --- | --- |\n| API-001#default | A retry button |\n")
        self.write(self.repo / "api/openapi.yaml", "paths:\n  /home:\n    get:\n      x-corthex:\n        id: API-001\n")
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertEqual(items["SCR-001"]["states"], ["empty"])
        self.assertNotIn("states", items["API-001"], "a response is not a screen state")
        self.assertEqual(self.refs(snapshot, "screen-not-in-sitemap"), ["SCR-009"])
        self.assertEqual(self.refs(snapshot, "screen-without-states"), ["SCR-002"])

    def test_yaml_comments(self):
        self.project(stages={"07-sitemap": {"human": "board", "source": "sitemap.yaml", "truth": "source"}})
        self.write(self.repo / "sitemap.yaml", "# Screens\n- id: SCR-001 # Home\n  name: Home # the first screen\n  status: \"live\" # since January\n")
        snapshot = self.snapshot()
        item = self.items(snapshot)["SCR-001"]
        self.assertEqual((item["title"], item["status"], item["where"]), ("Home", "live", "sitemap.yaml:2"))
        self.assertEqual(self.found(snapshot, "unknown-ref"), [])

    def test_json_definitions_keep_their_own_lines(self):
        self.project(stages={"07-sitemap": {"human": "board", "source": "sitemap.json", "truth": "source"}})
        self.write(self.repo / "sitemap.json", json.dumps({
            "intro": "Start at SCR-002.",
            "screens": [{"id": "SCR-001", "name": "Home"}, {"id": "SCR-002", "name": "Cart"}, {"id": "SCR-001", "name": "Home again"}],
        }, indent=1))
        snapshot = self.snapshot()
        self.assertEqual(self.items(snapshot)["SCR-002"]["where"], "sitemap.json:9", "the definition, not the earlier mention")
        (check,) = self.found(snapshot, "duplicate-id")
        self.assertEqual(check["args"]["places"], ["sitemap.json:5", "sitemap.json:13"])

    def test_large_table_fields(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "requirements.csv", "truth": "human"}})
        self.write(self.repo / "requirements.csv", "ID,Title,Notes\nREQ-001,Sign in,%s\n" % ("x" * 200000))
        self.assertEqual(self.items(self.snapshot())["REQ-001"]["title"], "Sign in")

    def test_table_records_over_several_lines(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "requirements.csv", "truth": "human"}})
        self.write(self.repo / "requirements.csv", 'ID,Title,Notes\nREQ-001,"Access is not\nallowed",See SPEC-001\nREQ-002,Sign in,"Two\nlines"\nREQ-003,Sign out,\n')
        items = self.items(self.snapshot())
        self.assertEqual(items["REQ-001"].get("title"), "Access is not allowed")
        self.assertEqual([items[ident]["where"] for ident in ("REQ-001", "REQ-002", "REQ-003")],
                         ["requirements.csv:2", "requirements.csv:4", "requirements.csv:6"], "the line each record starts on")

    def test_yaml_keys_in_any_order(self):
        self.project(stages={"07-sitemap": {"human": "board", "source": "sitemap.yaml", "truth": "source"}})
        self.write(self.repo / "sitemap.yaml", "- name: Home\n  flows: [FL-001]\n  children:\n    - name: Cart\n      id: SCR-002\n  id: SCR-001\n")
        items = self.items(self.snapshot())
        home, cart = items["SCR-001"], items["SCR-002"]
        self.assertEqual((home.get("title"), home.get("links"), home["where"]), ("Home", ["FL-001"], "sitemap.yaml:6"))
        self.assertEqual((cart.get("title"), cart.get("parent"), cart["where"]), ("Cart", "SCR-001", "sitemap.yaml:5"))

    def test_table_comments_as_erd_editor_writes_them(self):
        self.project(stages={"05-erd": {"human": "erd-editor", "source": "db/schema.sql", "truth": "human"}})
        for database, (sql, first, second) in ERD_EXPORTS.items():
            with self.subTest(database=database):
                self.write(self.repo / "db/schema.sql", sql)
                snapshot = self.snapshot()
                items = self.items(snapshot)
                self.assertEqual({ident: (item["kind"], item["title"], item["where"]) for ident, item in items.items()}, {
                    "TBL-001": ("table", "customers", "db/schema.sql:%d" % first),
                    "TBL-002": ("table", "orders", "db/schema.sql:%d" % second),
                })
                self.assertEqual(set(items["TBL-001"]["links"]), {"CTX-001", "SPEC-001", "SPEC-003"})
                self.assertEqual(set(items["TBL-002"]["links"]), {"CTX-001", "SPEC-001", "SPEC-002", "SPEC-004", "TBL-001"},
                                 "a column comment links from its own table, even one that starts with an ID")
                self.assertEqual(self.found(snapshot, "duplicate-id"), [])

    def test_sql_strings_and_trailing_comments(self):
        self.project(stages={"05-erd": {"human": "erd-editor", "source": "db/schema.sql", "truth": "source"}})
        self.write(self.repo / "db/schema.sql", "-- Schema for the shop; TBL-009 is planned.\n"
                   "-- TBL-001 customers (CTX-001) ← SPEC-001\n-- One row per account.\nCREATE TABLE IF NOT EXISTS customers (\n"
                   "  id   BIGINT PRIMARY KEY,\n  note TEXT DEFAULT '-- TBL-003 is a value; not a comment'\n);\n"
                   "CREATE INDEX customers_note ON customers (note); -- for SPEC-003\n\n"
                   "CREATE TABLE orders (id BIGINT PRIMARY KEY) ENGINE=InnoDB COMMENT='TBL-002 <- SPEC-002';\n")
        items = self.items(self.snapshot())
        self.assertEqual({ident: (item["title"], item["where"]) for ident, item in items.items()}, {
            "TBL-001": ("customers", "db/schema.sql:2"),
            "TBL-002": ("orders", "db/schema.sql:10"),
        }, "an ID in a string is not a definition, and a table comment without a name takes the table's")
        self.assertEqual(set(items["TBL-001"]["links"]), {"CTX-001", "SPEC-001", "SPEC-003", "TBL-003"})
        self.assertEqual(items["TBL-002"]["links"], ["SPEC-002"])

    def test_sql_backslashes_in_strings(self):
        self.project(stages={"05-erd": {"human": "erd-editor", "source": "db/", "truth": "source"}})
        # MySQL reads \' as a quote, and ERD Editor writes an apostrophe that way for Databricks.
        self.write(self.repo / "db/mysql.sql", "CREATE TABLE notes (body TEXT DEFAULT 'buyer\\'s account');\n"
                   "-- TBL-001 customers ← SPEC-001\nCREATE TABLE customers (id BIGINT PRIMARY KEY);\n")
        self.write(self.repo / "db/databricks.sql", "CREATE TABLE `orders`\n(\n  `id` BIGINT NOT NULL COMMENT 'buyer\\'s id, see SPEC-003'\n)\n"
                   "USING DELTA\nCOMMENT 'TBL-002 buyer\\'s orders <- SPEC-002';\n")
        # PostgreSQL reads the backslash as a character.
        self.write(self.repo / "db/postgres.sql", "CREATE TABLE files (path TEXT DEFAULT 'C:\\');\n"
                   "-- TBL-003 folders ← SPEC-004\nCREATE TABLE folders (path TEXT DEFAULT 'D:\\');\n")
        items = self.items(self.snapshot())
        self.assertEqual({ident: item["title"] for ident, item in items.items()},
                         {"TBL-001": "customers", "TBL-002": "buyer's orders", "TBL-003": "folders"})
        self.assertEqual(set(items["TBL-002"]["links"]), {"SPEC-002", "SPEC-003"})
        self.assertEqual(items["TBL-003"]["links"], ["SPEC-004"])

    def test_sql_server_batches_with_a_count(self):
        self.project(stages={"05-erd": {"human": "erd-editor", "source": "db/schema.sql", "truth": "source"}})
        self.write(self.repo / "db/schema.sql", "PRINT 'prelude'\nGO 2\n-- TBL-001 customers\nCREATE TABLE customers (id INT)\nGO\n"
                   "ALTER TABLE customers ADD note INT -- SPEC-002\nGO 3\n"
                   "EXECUTE sp_addextendedproperty 'MS_Description', N'TBL-002 orders', 'schema', 'dbo', 'table', 'orders'\nGO\n")
        items = self.items(self.snapshot())
        self.assertEqual(sorted(items), ["TBL-001", "TBL-002"])
        self.assertEqual(items["TBL-001"]["links"], ["SPEC-002"])

    def test_sql_tables_in_schemas(self):
        self.project(stages={"05-erd": {"human": "erd-editor", "source": "db/", "truth": "source"}})
        self.write(self.repo / "db/shop.sql", "-- TBL-001 sales orders\nCREATE TABLE sales.orders (\n  id INT\n);\n"
                   "-- TBL-002 archived orders\nCREATE TABLE archive.orders (\n  id INT -- kept for SPEC-004\n);\n"
                   "COMMENT ON COLUMN sales.orders.id IS 'SPEC-005';\nALTER TABLE orders ADD note INT; -- SPEC-006\n"
                   "-- TBL-003 customers\nCREATE TABLE crm.customers (id INT);\nALTER TABLE customers ADD note INT; -- SPEC-007\n")
        self.write(self.repo / "db/stock.sql", "-- TBL-004 items\nCREATE TABLE items (id INT);\n"
                   "-- TBL-005 archived items\nCREATE TABLE archive.items (\n  id INT -- kept for SPEC-008\n);\n")
        items = self.items(self.snapshot())
        self.assertEqual(items["TBL-001"]["links"], ["SPEC-005"])
        self.assertEqual(items["TBL-002"]["links"], ["SPEC-004"], "a name in two schemas links from neither table")
        self.assertEqual(items["TBL-003"]["links"], ["SPEC-007"], "a name without its schema means the only table of that name")
        self.assertEqual(items["TBL-005"]["links"], ["SPEC-008"])
        self.assertNotIn("links", items["TBL-004"], "a table created without a schema is a table of its own")


class SourcesTest(HubCase):
    def test_other_repository(self):
        design = self.base / "work" / "acme-design"
        self.write(design / "prd/requirements.md", "| ID | Requirement |\n| --- | --- |\n| REQ-001 | Sign in |\n")
        self.project(repos={"design": "https://github.com/example/acme-design.git"}, stages={"02-prd": {"human": "notion", "source": "design:prd/", "truth": "human"}})
        self.register(repos={"design": str(design)})
        snapshot = self.snapshot()
        self.assertEqual(self.items(snapshot)["REQ-001"]["where"], "design:prd/requirements.md:3")
        self.assertEqual(snapshot["stages"]["02-prd"]["repo"], "design")
        self.assertEqual(snapshot["repos"]["design"]["web"], "https://github.com/example/acme-design")

    def test_repository_without_a_checkout(self):
        self.project(repos={"design": "https://github.com/example/acme-design"}, stages={"02-prd": {"human": "notion", "source": "design:prd/", "truth": "human"}})
        snapshot = self.snapshot()
        self.assertEqual(snapshot["stages"]["02-prd"]["source_state"], "no-checkout")
        self.assertEqual(snapshot["repos"]["design"], {"checkout": False, "url": "https://github.com/example/acme-design", "web": "https://github.com/example/acme-design"})
        self.assertEqual(self.found(snapshot, "no-checkout")[0]["level"], "warn")

    def test_sources_that_need_a_fix(self):
        elsewhere = str(self.base / "elsewhere")
        self.project(stages={
            "01-domain": {"human": "miro", "source": "wiki:domain/", "truth": "human"},
            "02-prd": {"human": "notion", "source": elsewhere, "truth": "human"},
            "03-user-flow": {"human": "notion", "source": "../acme-design/flows/", "truth": "human"},
            "04-functional-spec": {"human": "notion", "source": "spec/", "truth": "human"},
            "05-erd": {"skip": True},
        })
        snapshot = self.snapshot()
        rules = {check["stage"]: (check["rule"], check["level"]) for check in snapshot["checks"] if check.get("stage") and check["rule"] not in ("picture-left-out", "picture-partial")}
        self.assertEqual(rules["01-domain"], ("unknown-alias", "error"))
        self.assertEqual(rules["02-prd"], ("source-invalid", "error"))
        self.assertEqual(rules["03-user-flow"], ("source-outside", "error"))
        self.assertEqual(rules["04-functional-spec"], ("source-missing", "warn"))
        self.assertEqual(snapshot["stages"]["02-prd"]["source"], "[absolute path]")
        self.assertEqual(snapshot["stages"]["05-erd"]["state"], "skipped")
        text = json.dumps(snapshot, ensure_ascii=False)
        for form in (str(self.base), json.dumps(str(self.base))[1:-1], self.base.as_posix()):
            self.assertNotIn(form, text)

    def test_an_entry_without_a_source_is_not_read(self):
        self.project(stages={"02-prd": {}, "03-user-flow": {"human": "notion"}})
        self.write(self.repo / "docs/02-prd/requirements.md", "## REQ-001 Sign in\n")
        self.write(self.repo / "docs/03-user-flow/FL-001.md", "# FL-001 Sign in\n")
        self.write(self.repo / "docs/04-functional-spec/spec.md", "## SPEC-001 Sign in\n")
        snapshot = self.snapshot()
        stages = snapshot["stages"]
        self.assertEqual(set(self.items(snapshot)), {"SPEC-001"}, "only the stage without an entry uses its default path")
        self.assertEqual([stages[key]["source_state"] for key in ("02-prd", "03-user-flow")], ["none", "none"])
        self.assertNotIn("default_source", stages["02-prd"])
        self.assertTrue(stages["04-functional-spec"]["default_source"])

    def test_skipped_files(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "prd/", "truth": "source"}})
        self.write(self.repo / "prd/requirements.md", "## REQ-001 Sign in\n")
        self.write(self.repo / "prd/api-keys.md", "## REQ-002 Hidden\n")
        self.write(self.repo / "prd/.drafts/notes.md", "## REQ-003 Hidden\n")
        self.write(self.repo / "prd/board.png", "not text")
        snapshot = self.snapshot()
        self.assertEqual(set(self.items(snapshot)), {"REQ-001"})
        self.assertEqual(snapshot["stages"]["02-prd"]["skipped"], {"secret": 1, "format": 1})
        self.assertEqual(self.found(snapshot, "files-skipped")[0]["args"]["reasons"], {"secret": 1})

    def test_translations_beside_their_originals_are_skipped(self):
        self.project(stages={
            "01-domain": {"human": "github", "source": "docs/01-domain/", "truth": "source"},
            "02-prd": {"human": "github", "source": "docs/02-prd/memory.ko.md", "truth": "source"},
        })
        self.write(self.repo / "docs/01-domain/memory.md", "## CTX-001 Capture\n")
        self.write(self.repo / "docs/01-domain/memory.ko.md", "## CTX-001 기록\n")
        self.write(self.repo / "docs/01-domain/hub.md", "## CTX-002 Hub\n")
        self.write(self.repo / "docs/01-domain/hub.pt-BR.md", "## CTX-002 Central\n")
        self.write(self.repo / "docs/01-domain/sync.zh-Hans.md", "## CTX-003 同步\n")
        self.write(self.repo / "docs/01-domain/plan.md", "## CTX-004 Plan\n")
        self.write(self.repo / "docs/01-domain/plan.v2.md", "## CTX-005 Plan again\n")
        self.write(self.repo / "docs/02-prd/memory.md", "## REQ-001 Record prompts\n")
        self.write(self.repo / "docs/02-prd/memory.ko.md", "## REQ-001 프롬프트 기록\n")
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertEqual((items["CTX-001"]["title"], items["CTX-001"]["where"]), ("Capture", "docs/01-domain/memory.md:1"))
        self.assertEqual(items["CTX-002"]["where"], "docs/01-domain/hub.md:1")
        self.assertEqual(items["CTX-003"]["where"], "docs/01-domain/sync.zh-Hans.md:1", "a translation without its original is read")
        self.assertIn("CTX-005", items, "v2 is not a language tag")
        self.assertEqual(items["REQ-001"]["where"], "docs/02-prd/memory.ko.md:1", "a source may name a translation")
        self.assertEqual(self.found(snapshot, "duplicate-id"), [])
        self.assertEqual(snapshot["stages"]["01-domain"]["files"], 5)
        self.assertEqual(snapshot["stages"]["01-domain"]["skipped"], {"translation": 2})
        self.assertEqual(self.found(snapshot, "files-skipped"), [], "translations are expected, not a finding")

    def test_a_file_with_ids_of_its_own_is_read(self):
        self.project(stages={"02-prd": {"human": "github", "source": "prd/", "truth": "source"}})
        self.write(self.repo / "prd/spec.md", "## REQ-001 Sign in\n")
        # Not a translation: the screens' requirements, in a file of their own.
        self.write(self.repo / "prd/spec.ui.md", "## REQ-002 Show the sign-in screen\n")
        self.write(self.repo / "prd/spec.ui.ko.md", "## REQ-002 로그인 화면 보이기\n")
        # A translation ahead of its original is read, and its shared IDs show as duplicates.
        self.write(self.repo / "prd/plan.md", "## REQ-003 Plan the release\n")
        self.write(self.repo / "prd/plan.ko.md", "## REQ-003 출시 계획\n## REQ-004 새 요구사항\n")
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertEqual(set(items), {"REQ-001", "REQ-002", "REQ-003", "REQ-004"})
        self.assertEqual(items["REQ-002"]["where"], "prd/spec.ui.md:1")
        self.assertEqual(items["REQ-003"]["where"], "prd/plan.md:1", "the original's definition comes first")
        self.assertEqual(items["REQ-004"]["where"], "prd/plan.ko.md:2")
        self.assertEqual(self.refs(snapshot, "duplicate-id"), ["REQ-003"])
        self.assertEqual(snapshot["stages"]["02-prd"]["files"], 4)
        self.assertEqual(snapshot["stages"]["02-prd"]["skipped"], {"translation": 1}, "spec.ui.ko.md translates spec.ui.md")

    def test_translation_names(self):
        present = {Path("docs") / name for name in ("spec.md", "spec.MD", "notes.txt", "a.b.md")}
        for name, expected in (
            ("spec.ko.md", "spec.md"), ("spec.pt-BR.md", "spec.md"), ("spec.zh-Hans.md", "spec.md"), ("spec.es-419.md", "spec.md"),
            ("spec.ko.MD", "spec.MD"), ("a.b.ko.md", "a.b.md"), ("notes.ko.txt", "notes.txt"), ("notes.ko.md", None),
            ("spec.v2.md", None), ("spec.old.md", None), ("spec.KO.md", None), ("ko.md", None), ("other.ko.md", None),
        ):
            with self.subTest(name=name):
                self.assertEqual(hub.original_of(Path("docs") / name, present), expected and Path("docs") / expected)

    def test_secret_folders_are_skipped(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "prd/", "truth": "source"}})
        self.write(self.repo / "prd/requirements.md", "## REQ-001 Sign in\n")
        self.write(self.repo / "prd/secrets/REQ-002.md", "# REQ-002 Hidden\n")
        self.write(self.repo / "prd/team/credentials/notes.md", "## REQ-003 Hidden\n")
        snapshot = self.snapshot()
        self.assertEqual(set(self.items(snapshot)), {"REQ-001"})
        self.assertEqual(snapshot["stages"]["02-prd"]["skipped"], {"secret": 2})

    def test_links_to_secret_files_are_skipped(self):
        self.project(stages={"02-prd": {"human": "notion", "source": "prd/", "truth": "source"}})
        self.write(self.repo / "prd/requirements.md", "## REQ-001 Sign in\n")
        self.write(self.repo / "secrets/REQ-002.md", "# REQ-002 Hidden\n")
        try:
            os.symlink(os.path.join("..", "secrets", "REQ-002.md"), str(self.repo / "prd/REQ-002.md"))
            os.symlink("loop.md", str(self.repo / "prd/loop.md"))
        except (OSError, NotImplementedError):
            self.skipTest("symbolic links are not available")
        snapshot = self.snapshot()
        self.assertEqual(set(self.items(snapshot)), {"REQ-001"})
        self.assertEqual(snapshot["stages"]["02-prd"]["skipped"], {"secret": 1, "unreadable": 1})

    def test_secrets_and_emails_are_redacted(self):
        key = "sk-" + "x" * 24
        address = "dev" + "@" + "corp.test"
        self.project(stages={"02-prd": {"human": "notion", "source": "prd.md", "truth": "source"}})
        self.write(self.repo / "prd.md", "## REQ-001 Ask %s with %s\n" % (address, key))
        text = json.dumps(self.snapshot())
        self.assertNotIn(key, text)
        self.assertNotIn(address, text)
        self.assertIn("Ask [redacted] with [redacted]", text)

    def test_links_that_hold_secrets_are_left_out(self):
        token = "ghp_" + "x" * 36
        address = "dev" + "%40" + "corp.test"
        # A word that ends in "sk" before a hyphen is not a key, in a title or in a page address.
        title = "Task" + "-management-and-reporting"
        page = "https://www.notion.so/acme/Task" + "-board-for-the-spring-release-" + "0123456789abcdef" * 2
        self.project(records={"kind": "notion", "location": "https://example.com/records?token=" + token},
                     stages={"02-prd": {"human": "notion", "source": "prd.md", "truth": "human", "link": "https://example.com/prd?owner=" + address}})
        self.write(self.repo / "prd.md", "| ID | Title | Link |\n| --- | --- | --- |\n"
                   "| REQ-001 | Sign in | https://example.com/req-1?token=%s |\n| REQ-002 | %s | %s |\n" % (token, title, page))
        snapshot = self.snapshot()
        items = self.items(snapshot)
        self.assertNotIn("link", items["REQ-001"])
        self.assertEqual((items["REQ-002"].get("title"), items["REQ-002"].get("link")), (title, page))
        self.assertEqual(snapshot["project"]["records"]["link"], "")
        self.assertNotIn("link", snapshot["stages"]["02-prd"])
        text = json.dumps(snapshot)
        self.assertNotIn(token, text)
        self.assertNotIn("corp.test", text)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_repository_state(self):
        self.project()
        def git(*args):
            subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                            "-c", "commit.gpgsign=false"] + list(args), check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        git("add", ".")
        git("commit", "-q", "-m", "start")
        git("remote", "add", "origin", "git" + "@github.com:example/acme-shop.git")
        info = self.snapshot()["repos"]["."]
        self.assertRegex(info["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual((info["branch"], info["dirty"], info["web"]), ("main", False, "https://github.com/example/acme-shop"))
        self.write(self.repo / "notes.md", "draft\n")
        self.assertTrue(self.snapshot()["repos"]["."]["dirty"])

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_reading_a_repository_runs_no_hook_and_writes_nothing(self):
        self.project()
        def git(*args):
            subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                            "-c", "commit.gpgsign=false"] + list(args), check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        git("add", ".")
        git("commit", "-q", "-m", "start")
        marker = self.base / "hook-ran"
        hook = self.base / "fsmonitor.sh"
        self.write(hook, "#!/bin/sh\necho ran > '%s'\nexit 1\n" % marker.as_posix())
        hook.chmod(0o755)
        git("config", "core.fsmonitor", hook.as_posix())
        settings = self.repo / ".corthex" / "project.json"
        os.utime(settings, (1000000000, 1000000000))  # makes `git status` want to refresh the index
        index = self.repo / ".git" / "index"
        before = (index.read_bytes(), index.stat().st_mtime_ns)
        self.assertIn("commit", hub.repo_info(self.repo))
        self.assertFalse(marker.exists(), "the repository's fsmonitor hook ran")
        self.assertEqual((index.read_bytes(), index.stat().st_mtime_ns), before, "the index was rewritten")

    def commit_all(self, root):
        for args in (["init", "-q", "-b", "main"], ["add", "."], ["commit", "-q", "-m", "start"]):
            subprocess.run(["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                            "-c", "commit.gpgsign=false"] + args, check=True, capture_output=True)

    def set_filter(self, root, name, marker):
        subprocess.run(["git", "-C", str(root), "config", "filter.%s.clean" % name, "echo ran > '%s'; cat" % marker.as_posix()],
                       check=True, capture_output=True)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_reading_a_repository_runs_no_clean_filter(self):
        self.project()
        self.write(self.repo / ".gitattributes", "* filter=probe\n")
        self.commit_all(self.repo)
        marker = self.base / "filter-ran"
        self.set_filter(self.repo, "probe", marker)
        os.utime(self.repo / ".corthex" / "project.json", (1000000000, 1000000000))  # makes Git compare the content
        info = hub.repo_info(self.repo)
        self.assertIn("commit", info)
        self.assertFalse(marker.exists(), "the repository's clean filter ran")
        self.assertNotIn("dirty", info, "Git can only tell by running the filter")

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_changes_are_found_when_no_file_uses_a_filter(self):
        # Git for Windows and `git lfs install` set a filter for every repository.
        self.project()
        self.commit_all(self.repo)
        marker = self.base / "filter-ran"
        self.set_filter(self.repo, "unused", marker)
        settings = self.repo / ".corthex" / "project.json"
        os.utime(settings, (1000000000, 1000000000))
        self.assertIs(hub.repo_info(self.repo)["dirty"], False)
        self.write(settings, settings.read_text(encoding="utf-8").replace("Acme", "Acne"))
        self.assertIs(hub.repo_info(self.repo)["dirty"], True)
        self.assertFalse(marker.exists())

    @unittest.skipIf(os.name == "nt", "the stand-in git is a shell script")
    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_git_never_comes_from_the_current_folder(self):
        real = os.path.dirname(shutil.which("git"))
        self.project()
        self.commit_all(self.repo)
        marker = self.base / "stand-in-ran"
        stand_in = self.repo / "git"
        self.write(stand_in, "#!/bin/sh\necho ran > '%s'\n" % marker.as_posix())
        stand_in.chmod(0o755)
        here, path = os.getcwd(), os.environ.get("PATH", "")
        os.chdir(str(self.repo))
        # A relative entry is the current folder, which Windows searches first anyway.
        os.environ["PATH"] = os.pathsep.join([".", real])
        try:
            info = hub.repo_info(self.repo)
        finally:
            os.chdir(here)
            os.environ["PATH"] = path
        self.assertFalse(marker.exists(), "a git from the current folder ran")
        self.assertIn("commit", info)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_reading_a_repository_does_not_enter_its_submodules(self):
        self.project()
        part = self.base / "work" / "parts"
        self.write(part / "notes.md", "draft\n")
        self.write(part / ".gitattributes", "* filter=probe\n")
        self.commit_all(part)
        self.commit_all(self.repo)
        subprocess.run(["git", "-C", str(self.repo), "-c", "protocol.file.allow=always", "submodule", "add", "-q", part.as_posix(), "parts"],
                       check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        "-c", "commit.gpgsign=false", "commit", "-q", "-m", "parts"], check=True, capture_output=True)
        marker = self.base / "filter-ran"
        self.set_filter(self.repo / "parts", "probe", marker)
        os.utime(self.repo / "parts" / "notes.md", (1000000000, 1000000000))
        self.assertIs(hub.repo_info(self.repo)["dirty"], False)
        self.assertFalse(marker.exists(), "the submodule's clean filter ran")


class StatusTest(HubCase):
    def test_recorded_progress_reaches_the_snapshot(self):
        self.project(stages={"erd": {"skip": True}})
        hub.record_status(self.home, "acme-shop", "requirements", "done", "PRD approved in the kickoff review", "2026-01-12",
                          "Write the user flows", [("warn", "SPEC-001 contradicts REQ-002 on refunds")], now=NOW)
        snapshot = self.snapshot()
        stage = snapshot["stages"]["requirements"]
        self.assertEqual((stage["state"], stage["checkpoint"], stage["checkpoint_date"]), ("done", "PRD approved in the kickoff review", "2026-01-12"))
        self.assertEqual((stage["next"], stage["updated"]), ("Write the user flows", NOW))
        (review,) = self.found(snapshot, "review")
        self.assertEqual((review["by"], review["level"], review["stage"], review["refs"], review["at"]), ("review", "warn", "requirements", ["REQ-002", "SPEC-001"], "2026-01-12"))
        self.assertEqual(snapshot["stages"]["user-flow"]["state"], "unknown")
        self.assertEqual(snapshot["stages"]["erd"]["state"], "skipped")
        self.assertEqual(snapshot["summary"]["states"], {"done": 1, "unknown": 13, "skipped": 1})

    def test_each_write_keeps_a_backup(self):
        path = hub.status_path(self.home, "acme-shop")
        hub.record_status(self.home, "acme-shop", "02-prd", "in_progress", now=NOW)
        first = read_text(path)
        hub.record_status(self.home, "acme-shop", "02-prd", checks=[("info", "check the glossary")], now=NOW)
        self.assertEqual(read_text(path.with_name(path.name + ".bak")), first)
        entry = hub.record_status(self.home, "acme-shop", "02-prd", clear_checks=True, now=NOW)
        self.assertEqual(entry, {"state": "in_progress", "updated": NOW})
        self.assertEqual(hub.record_status(self.home, "acme-shop", "02-prd", reset=True, now=NOW), {})
        self.assertEqual(hub.load_status(self.home, "acme-shop")["stages"], {})

    def test_bad_values_are_refused(self):
        for kwargs in ({"stage": "2-prd"}, {"state": "finished"}, {"date": "12/01/2026"}, {"checks": [("fatal", "x")]}, {"checks": [("warn", " ")]}, {"name": "Acme Shop"},
                       {"state": "done"}, {"state": "done", "checkpoint": "PRD approved"}, {"state": "done", "date": "2026-01-12"}):
            with self.subTest(**{key: str(value) for key, value in kwargs.items()}):
                args = {"name": "acme-shop", "stage": "02-prd"}
                args.update(kwargs)
                with self.assertRaises(ValueError):
                    hub.record_status(self.home, **args)
        self.assertFalse(hub.status_path(self.home, "acme-shop").exists())


class DoneTest(HubCase):
    def test_done_keeps_its_checkpoint(self):
        hub.record_status(self.home, "acme-shop", "02-prd", "done", "PRD approved in the kickoff review", "2026-01-12", now=NOW)
        entry = hub.record_status(self.home, "acme-shop", "02-prd", next_action="Write the user flows", now=NOW)
        self.assertEqual((entry["state"], entry["checkpoint_date"], entry["next"]), ("done", "2026-01-12", "Write the user flows"))
        with self.assertRaises(ValueError):
            hub.record_status(self.home, "acme-shop", "02-prd", checkpoint="", now=NOW)
        self.assertEqual(hub.load_status(self.home, "acme-shop")["stages"]["requirements"]["checkpoint"], "PRD approved in the kickoff review")


class FitTest(unittest.TestCase):
    def snapshot(self, items=0, checks=0, title="Acme Shop"):
        return {
            "project": {"name": "acme-shop", "title": title},
            "items": [{"id": "REQ-%d" % i, "title": "t" * 100} for i in range(items)],
            "checks": [hub.check("unknown-ref", "warn", "REQ-%d is mentioned but not defined: %s" % (i, "x" * 500)) for i in range(checks)],
            "summary": {"items": items},
            "truncated": False,
        }

    def size(self, snapshot):
        return len(hub.dump(snapshot, compact=True).encode("utf-8"))

    def test_checks_are_cut_after_items(self):
        result = hub.fit(self.snapshot(items=500, checks=6000))
        self.assertLessEqual(self.size(result), hub.MAX_SNAPSHOT_BYTES)
        notice = result["checks"][0]
        self.assertEqual((notice["rule"], result["truncated"], result["items"]), ("truncated", True, []))
        self.assertEqual((notice["args"]["shown"], notice["args"]["total"], notice["args"]["checks_total"]), (0, 500, 6000))
        self.assertEqual(notice["args"]["checks_shown"], len(result["checks"]) - 1)
        self.assertLessEqual(notice["args"]["checks_shown"], hub.MAX_CHECKS)

    def test_small_snapshots_are_kept_whole(self):
        snapshot = self.snapshot(items=10, checks=10)
        result = hub.fit(snapshot)
        self.assertEqual((result["truncated"], len(result["items"]), len(result["checks"])), (False, 10, 10))

    def test_settings_over_the_limit_are_refused(self):
        with self.assertRaises(ValueError):
            hub.fit(self.snapshot(title="t" * hub.MAX_SNAPSHOT_BYTES))


class PageTest(HubCase):
    def page_data(self, page):
        start = page.index('<script id="hub-data" type="application/json">') + len('<script id="hub-data" type="application/json">')
        return json.loads(page[start:page.index("</script>", start)])

    def test_template_is_self_contained(self):
        page = read_text(TEMPLATE)
        self.assertEqual(page.count(hub.PLACEHOLDER), 1)
        self.assertIn("default-src 'none'", page)
        self.assertNotRegex(page, r"(?i)\b(?:src|href|action)\s*=\s*[\"']?(?:https?:)?//")
        for word in ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
            self.assertNotIn(word, page)

    def test_page_data_cannot_close_its_script(self):
        title = "Shop </script><script>alert(1)</script> & <b>"
        self.project(title=title)
        self.register()
        path, snapshots, notes = hub.build_hub(self.home, now=NOW)
        page = read_text(path)
        self.assertEqual(page.count("</script>"), read_text(TEMPLATE).count("</script>"))
        data = self.page_data(page)
        self.assertEqual(data["projects"][0]["project"]["title"], title)
        self.assertEqual((data["schema"], data["origin"], data["lang"]), ("corthex-hub-page/0.3", "local", "en"))
        self.assertEqual(data["spaces"], {}, "a device page has no server discussion space")
        self.assertEqual((path, notes), (self.home / ".corthex" / "hub" / "index.html", []))

    def test_build_lists_projects_that_cannot_be_read(self):
        self.project()
        self.write(self.home / ".corthex" / "profile.json", {"language": "ko"})
        self.write(self.home / ".corthex" / "projects.json", {"projects": [{"name": "acme-shop", "path": str(self.repo)}, {"name": "blog", "path": str(self.base / "gone")}]})
        path, snapshots, notes = hub.build_hub(self.home, now=NOW)
        data = self.page_data(read_text(path))
        self.assertEqual([p["project"]["name"] for p in data["projects"]], ["acme-shop"])
        self.assertEqual(data["missing"], [{"name": "blog", "reason": "no snapshot"}])
        self.assertEqual(data["lang"], "ko")
        self.assertIn('<html lang="ko">', read_text(path))
        self.assertEqual(notes, ["blog: its folder is not on this machine"])
        self.assertTrue(hub.snapshot_path(self.home, "acme-shop").is_file())

    def test_a_project_is_read_only_under_its_registered_name(self):
        blog = self.base / "work" / "blog"
        self.write(blog / ".corthex" / "project.json", {"name": "blog", "title": "Blog"})
        self.project(name="blog")
        self.write(self.home / ".corthex" / "projects.json", {"projects": [{"name": "blog", "path": str(blog)}, {"name": "acme-shop", "path": str(self.repo)}]})
        path, snapshots, notes = hub.build_hub(self.home, now=NOW)
        self.assertEqual([s["project"]["title"] for s in snapshots], ["Blog"])
        self.assertEqual(self.page_data(read_text(path))["missing"], [{"name": "acme-shop", "reason": "no snapshot"}])
        self.assertEqual(notes, ["acme-shop: its .corthex/project.json names it blog, but ~/.corthex/projects.json registers it as acme-shop; use one name in both"])
        ((_, project, reason),) = hub.select_projects(self.home, [], self.repo)
        self.assertIsNone(project)
        self.assertIn("registers it as acme-shop", reason)

    def test_a_folder_cannot_take_a_registered_name(self):
        other = self.base / "work" / "acme-old"
        self.write(other / ".corthex" / "project.json", {"name": "acme-shop"})
        self.project()
        self.write(self.home / ".corthex" / "projects.json", {"projects": [{"name": "acme-shop", "path": str(other)}]})
        ((_, project, reason),) = hub.select_projects(self.home, [], self.repo)
        self.assertIsNone(project)
        self.assertIn("acme-shop is registered for another folder", reason)

    def test_a_registered_folder_may_be_spelled_another_way(self):
        variant = self.repo.parent / self.repo.name.upper()
        if not hub.is_dir(variant):
            self.skipTest("this file system tells letter cases apart")
        self.project()
        self.register(path=str(variant))
        ((_, project, reason),) = hub.select_projects(self.home, [], self.repo)
        self.assertIsNotNone(project, reason)

    def test_unregistered_snapshots_stay_off_the_page(self):
        self.project()
        self.register()
        old = self.snapshot()
        old["project"]["name"] = "old-shop"
        hub.save_snapshot(self.home, old)
        path, snapshots, notes = hub.build_hub(self.home, now=NOW)
        self.assertEqual([p["project"]["name"] for p in self.page_data(read_text(path))["projects"]], ["acme-shop"])
        self.assertEqual(len(notes), 1)
        self.assertTrue(notes[0].startswith("old-shop: left off the page"))
        self.assertTrue(hub.snapshot_path(self.home, "old-shop").is_file(), "the saved snapshot is kept")

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_page_script_parses(self):
        page = read_text(TEMPLATE)
        script = page[page.rindex("<script>") + len("<script>"):page.rindex("</script>")]
        path = self.base / "hub.js"
        self.write(path, script)
        result = subprocess.run(["node", "--check", str(path)], capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))


class Server(http.server.BaseHTTPRequestHandler):
    """A stand-in NEXUS server on this machine; the test sets `reply`."""

    received = []
    reply = (200, b'{"revision": 3}', {})

    def do_POST(self):
        self.answer()

    def do_DELETE(self):
        self.answer()

    def answer(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        headers = {name.lower(): value for name, value in self.headers.items()}
        type(self).received.append((self.command, self.path, headers, body))
        code, payload, headers = type(self).reply
        self.send_response(code)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


class PushTest(HubCase):
    def setUp(self):
        super().setUp()
        Server.received = []
        Server.reply = (200, b'{"revision": 3}', {})
        self.server = http.server.HTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.server.server_port
        self.project()
        self.register()
        hub.save_snapshot(self.home, self.snapshot())
        self.profile(push=["acme-shop"])
        self.env = {"CORTHEX_NEXUS_CLIENT_ID": "test-id", "CORTHEX_NEXUS_CLIENT_SECRET": "test-secret"}

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        super().tearDown()

    def profile(self, **nexus):
        settings = {"url": self.url}
        settings.update(nexus)
        self.write(self.home / ".corthex" / "profile.json", {"language": "en", "nexus": settings})

    def test_push_sends_each_listed_project(self):
        lines = hub.push(self.home, env=self.env)
        self.assertEqual(lines, ["acme-shop: sent, HTTP 200, revision 3"])
        ((method, path, headers, body),) = Server.received
        self.assertEqual((method, path), ("POST", "/api/snapshots"))
        self.assertEqual((headers["nexus-agent-client-id"], headers["nexus-agent-client-secret"]), ("test-id", "test-secret"))
        self.assertEqual(headers["content-type"], "application/json")
        self.assertEqual(json.loads(body.decode("utf-8")), json.loads(read_text(hub.snapshot_path(self.home, "acme-shop"))))

    def test_dry_run_sends_nothing(self):
        (line,) = hub.push(self.home, dry_run=True, env={})
        self.assertRegex(line, r"^acme-shop: would send \d+ bytes to http://127\.0\.0\.1:\d+/api/snapshots$")
        self.assertEqual(Server.received, [])

    def test_refused_settings(self):
        cases = [
            ({"names": ["blog"]}, "add blog to nexus.push"),
            ({"url": "http://nexus.example.com"}, "must start with https://"),
            ({"url": "https://user:pw@example.com"}, "environment variables"),
            ({"url": "https://nexus.example.com"}, "CORTHEX_NEXUS_CLIENT_ID"),
        ]
        for kwargs, message in cases:
            with self.subTest(message=message):
                with self.assertRaises(ValueError) as caught:
                    hub.push(self.home, env={}, **kwargs)
                self.assertIn(message, str(caught.exception))
        self.profile(push="acme-shop")
        with self.assertRaises(ValueError):
            hub.push(self.home, env=self.env)
        self.assertEqual(Server.received, [])

    def test_refused_token(self):
        for code, headers in ((302, {"Location": "https://example.com/login"}), (401, {}), (403, {})):
            with self.subTest(code=code):
                Server.reply = (code, b"", headers)
                with self.assertRaises(RuntimeError) as caught:
                    hub.push(self.home, env=self.env)
                self.assertIn("refused the service token (HTTP %d)" % code, str(caught.exception))
        Server.reply = (500, b"", {})
        with self.assertRaisesRegex(RuntimeError, "HTTP 500"):
            hub.push(self.home, env=self.env)

    def test_the_server_reason_is_shown(self):
        cases = (
            (409, "the server holds a newer snapshot of acme-shop, made at 2026-01-12T10:00:00+09:00; build it again and send that"),
            (403, "Cloudflare Access did not check this request; protect this Worker with Access first"),
            (413, "the snapshot is larger than 1048576 bytes"),
        )
        for code, reason in cases:
            with self.subTest(code=code):
                Server.reply = (code, json.dumps({"error": reason}).encode("utf-8"), {"Content-Type": "application/json"})
                with self.assertRaises(RuntimeError) as caught:
                    hub.push(self.home, env=self.env)
                self.assertEqual(str(caught.exception), "the server refused it (HTTP %d): %s" % (code, reason))
        Server.reply = (400, json.dumps({"error": "bad \x1b[2Jsnapshot\x07"}).encode("utf-8"), {})
        with self.assertRaises(RuntimeError) as caught:
            hub.push(self.home, env=self.env)
        self.assertEqual(str(caught.exception), "the server refused it (HTTP 400): bad [2Jsnapshot")

    def test_remove(self):
        self.profile(push=[])
        Server.reply = (200, b'{"name": "acme-shop", "removed": true}', {})
        self.assertEqual(hub.remove(self.home, ["acme-shop"], env=self.env), ["acme-shop: removed from the server"])
        ((method, path, headers, body),) = Server.received
        self.assertEqual((method, path, body), ("DELETE", "/api/snapshots/acme-shop", b""))
        self.assertEqual((headers["nexus-agent-client-id"], headers["nexus-agent-client-secret"]), ("test-id", "test-secret"))
        Server.reply = (404, b'{"error": "no such project"}', {"Content-Type": "application/json"})
        self.assertEqual(hub.remove(self.home, ["blog"], env=self.env), ["blog: not on the server"])
        Server.reply = (404, b"", {})
        with self.assertRaisesRegex(RuntimeError, "HTTP 404"):
            hub.remove(self.home, ["blog"], env=self.env)

    def test_remove_refusals_and_dry_run(self):
        (line,) = hub.remove(self.home, ["acme-shop"], dry_run=True, env={})
        self.assertEqual(line, "acme-shop: would remove it from %s" % self.url)
        cases = [
            ({"names": []}, "name the projects"),
            ({"names": ["../acme"]}, "../acme is not a project name"),
            ({"names": ["acme-shop"], "url": "https://nexus.example.com"}, "CORTHEX_NEXUS_CLIENT_ID"),
        ]
        for kwargs, message in cases:
            with self.subTest(message=message):
                with self.assertRaises(ValueError) as caught:
                    hub.remove(self.home, env={}, **kwargs)
                self.assertIn(message, str(caught.exception))
        self.assertEqual(Server.received, [])


class CommandLineTest(HubCase):
    def run_hub(self, *args):
        env = {key: value for key, value in os.environ.items() if not key.startswith(("CORTHEX_NEXUS_", "NEXUS_DEV_"))}
        env["PYTHONIOENCODING"] = "utf-8"
        result = subprocess.run([sys.executable, str(SCRIPT), "--home", str(self.home)] + list(args),
                                capture_output=True, cwd=str(self.base), env=env, timeout=60)
        return result.returncode, result.stdout.decode("utf-8"), result.stderr.decode("utf-8")

    def test_commands(self):
        self.project()
        self.register()
        self.assertEqual(self.run_hub("--version")[1].strip(), "corthex-nexus " + hub.VERSION)
        code, out, err = self.run_hub("status", "acme-shop", "02-prd", "--state", "in_progress", "--next", "Review REQ-001", "--check", "info", "Check REQ-001")
        self.assertEqual((code, out.strip()), (0, "acme-shop requirements: in_progress"), err)
        code, out, err = self.run_hub("snapshot", "--path", str(self.repo), "--print")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["stages"]["requirements"]["next"], "Review REQ-001")
        code, out, err = self.run_hub("build")
        self.assertEqual(code, 0, err)
        self.assertIn("acme-shop: 0 items, 0 errors, 1 warnings, 2 notes", out)
        self.assertTrue((self.home / ".corthex" / "hub" / "index.html").is_file())

    def test_errors_exit_with_one(self):
        code, out, err = self.run_hub("status", "acme-shop", "02-prd", "--date", "12/01/2026")
        self.assertEqual(code, 1)
        self.assertIn("the date must start with YYYY-MM-DD", err)
        # 0.4.0: a device with neither a profile nor a list of projects reads only the checkout's own project.
        for command in (["push"], ["remove", "acme-shop"]):
            code, out, err = self.run_hub(*command)
            self.assertEqual(code, 1)
            self.assertIn("no project in this checkout", out + err)
        self.write(self.home / ".corthex" / "profile.json", {})
        for command in (["push"], ["remove", "acme-shop"]):
            code, out, err = self.run_hub(*command)
            self.assertEqual(code, 1)
            self.assertIn("no project is listed" if command[0] == "push" else "no NEXUS address", out + err)
        code, out, err = self.run_hub("snapshot")
        self.assertEqual(code, 1)
        self.assertIn("no .corthex/project.json", err)

    def test_cli_fixture_cannot_inherit_a_real_server_or_credentials(self):
        from unittest import mock
        self.write(self.home / ".corthex" / "profile.json", {})
        with mock.patch.dict(os.environ, {"CORTHEX_NEXUS_URL": "http://127.0.0.1:1", "CORTHEX_NEXUS_CLIENT_ID": "synthetic-id", "CORTHEX_NEXUS_CLIENT_SECRET": "synthetic-secret"}):
            code, out, err = self.run_hub("remove", "acme-shop", "--json")
        self.assertEqual(code, 1)
        self.assertIn("no NEXUS address", json.loads(out)["failure"])
        self.assertNotIn("synthetic-secret", out + err)


if __name__ == "__main__":
    unittest.main()
