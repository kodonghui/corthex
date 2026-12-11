"""Exact 0.9.0 stage-key changes relative to the 0.8.1 runtime at fc1401c0fb.

Reverse these changes before applying the earlier normalizations to the
audited protocol pin. Any other byte change still fails. The two additional
snapshot modules have exact LF hashes.
"""
REVIEWED_STAGE_KEYS = {
    'hub.py': (
        (
            b'\n'
            b'VERSION = "0.9.0"\n'
            b'SCHEMA = "corthex-hub/0.4"\n'
            b'LEGACY_SCHEMA = "corthex-hub/0.2"\n'
            b'PAGE_SCHEMA = "corthex-hub-page/0.3"\n'
            b'TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "hub.html"\n',
            b'\n'
            b'VERSION = "0.8.1"\n'
            b'SCHEMA = "corthex-hub/0.2"\n'
            b'PAGE_SCHEMA = "corthex-hub-page/0.2"\n'
            b'TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "hub.html"\n'),
        (
            b'# tests/test_hub.py keeps this table equal to references/stage-contract.md.\n'
            b'LEGACY_STAGES = (\n'
            b'    ("01-domain", "Domain discovery", "docs/01-domain/", ("context", "term"), True),\n',
            b'# tests/test_hub.py keeps this table equal to references/stage-contract.md.\n'
            b'STAGES = (\n'
            b'    ("01-domain", "Domain discovery", "docs/01-domain/", ("context", "term"), True),\n'),
        (
            b')\n'
            b'LEGACY_STAGE_KEYS = tuple(stage[0] for stage in LEGACY_STAGES)\n'
            b'# Order is the position in this table, never parsed from a key.\n'
            b'STAGES = (\n'
            b'    ("brief", "Product brief", "docs/brief/brief.md", (), True),\n'
            b'    ("domain", "Domain discovery", "docs/domain/", ("context", "term"), True),\n'
            b'    ("requirements", "Requirements and policies", "docs/requirements/requirements.md", ("requirement", "policy"), True),\n'
            b'    ("user-flow", "User flow", "docs/user-flow/", ("flow",), True),\n'
            b'    ("service-flow", "Service flow", "docs/service-flow/", (), True),\n'
            b'    ("wireframe", "Wireframe", "docs/screens/sitemap.yaml", ("screen",), True),\n'
            b'    ("functional-spec", "Functional spec", "docs/spec/spec.md", ("spec",), True),\n'
            b'    ("erd", "ERD", "db/schema.sql", ("table",), True),\n'
            b'    ("api", "API", "api/openapi.yaml", ("api",), True),\n'
            b'    ("integration", "Integration", "docs/integration/integration.md", (), True),\n'
            b'    ("wbs", "WBS", "docs/wbs/wbs.md", ("task",), True),\n'
            b'    ("mockup", "Mockup", "design/base.tokens.json", (), False),\n'
            b'    ("development", "Development", None, (), False),\n'
            b'    ("qa", "QA", "docs/qa/", ("test", "bug"), True),\n'
            b'    ("presentation", "Presentation", "docs/presentation/script.md", ("scene",), True),\n'
            b')\n'
            b'STAGE_KEYS = tuple(stage[0] for stage in STAGES)\n'
            b'STAGE_ALIASES = {\n'
            b'    "01-domain": "domain",\n'
            b'    "02-prd": "requirements",\n'
            b'    "03-user-flow": "user-flow",\n'
            b'    "04-functional-spec": "functional-spec",\n'
            b'    "05-erd": "erd",\n'
            b'    "06-api": "api",\n'
            b'    "07-sitemap": "wireframe",\n'
            b'    "08-screen-states": "wireframe",\n'
            b'    "09-mockup": "mockup",\n'
            b'    "10-wbs": "wbs",\n'
            b'    "11-development": "development",\n'
            b'    "12-qa": "qa",\n'
            b'    "13-presentation": "presentation",\n'
            b'}\n'
            b'ALL_STAGE_KEYS = STAGE_KEYS + LEGACY_STAGE_KEYS\n'
            b'STAGE_ORDER = {key: number for number, key in enumerate(STAGE_KEYS, 1)}\n'
            b'POLICY_SOURCE = "docs/requirements/policies.md"\n'
            b'SCREEN_SOURCE = "docs/screens/"\n'
            b'\n'
            b'\n'
            b'def canonical_stage(key):\n'
            b'    return STAGE_ALIASES.get(key, key) if isinstance(key, str) and key in ALL_STAGE_KEYS else None\n'
            b'\n'
            b'\n'
            b'class StageLayout:\n'
            b'    """The old table remains a wire contract until all projects have migrated."""\n'
            b'\n'
            b'    def __init__(self, legacy):\n'
            b'        self.legacy = legacy\n'
            b'        self.stages = LEGACY_STAGES if legacy else STAGES\n'
            b'        self.keys = LEGACY_STAGE_KEYS if legacy else STAGE_KEYS\n'
            b'        self.defined_in = {kind: row[0] for row in self.stages for kind in row[3]}\n'
            b'        self.requirements = "02-prd" if legacy else "requirements"\n'
            b'        self.spec = "04-functional-spec" if legacy else "functional-spec"\n'
            b'        self.sitemap = "07-sitemap" if legacy else "wireframe"\n'
            b'        self.screen_docs = "08-screen-states" if legacy else "wireframe"\n'
            b'        self.qa = "12-qa" if legacy else "qa"\n'
            b'        self.policy_source = "docs/02-prd/policies.md" if legacy else POLICY_SOURCE\n'
            b'\n'
            b'    def sources(self):\n'
            b'        for row in self.stages:\n'
            b'            yield row, "source"\n'
            b'            if not self.legacy and row[0] == "wireframe":\n'
            b'                yield (row[0], row[1], SCREEN_SOURCE, (), True), "screens"\n'
            b'\n'
            b'\n'
            b'LEGACY_LAYOUT = StageLayout(True)\n'
            b'CURRENT_LAYOUT = StageLayout(False)\n'
            b'\n',
            b')\n'
            b'STAGE_KEYS = tuple(stage[0] for stage in STAGES)\n'
            b'# Screen state files describe the screens of the sitemap instead of new items.\n'
            b'SCREEN_STAGE = "08-screen-states"\n'
            b'POLICY_SOURCE = "docs/02-prd/policies.md"\n'
            b'\n'),
        (
            b'def companion(name):\n'
            b'    if name not in {"snapshot02", "snapshot03", "snapshot04", "domain", "erd", "sitemap", "records", "transport", "outbox", "commands", "ci", "publication_v2"}:\n'
            b'        raise ValueError("unknown hub companion")\n',
            b'def companion(name):\n'
            b'    if name not in {"snapshot02", "snapshot03", "domain", "erd", "sitemap", "records", "transport", "outbox", "commands", "ci", "publication_v2"}:\n'
            b'        raise ValueError("unknown hub companion")\n'),
        (
            b'def parse_picture(stage, documents, checks, helpers, part):\n'
            b'    helper = SimpleNamespace(**vars(helpers))\n'
            b'    helper.picture_stage = stage\n'
            b'    return companion({"domain": "domain", "erd": "erd", "wireframe": "sitemap"}[canonical_stage(stage)]).parse(documents, checks, helper, part)\n'
            b'\n',
            b'def parse_picture(stage, documents, checks, helpers, part):\n'
            b'    return companion({"01-domain":"domain", "05-erd":"erd", "07-sitemap":"sitemap"}[stage]).parse(documents, checks, helpers, part)\n'
            b'\n'),
        (
            b'\n'
            b'def unique_object(pairs):\n'
            b'    value = {}\n'
            b'    for key, item in pairs:\n'
            b'        if key in value:\n'
            b'            raise ValueError("duplicate JSON key")\n'
            b'        value[key] = item\n'
            b'    return value\n'
            b'\n'
            b'\n'
            b'def load_json(path):\n',
            b'\n'
            b'def load_json(path):\n'),
        (
            b'        with open(path, encoding="utf-8-sig") as handle:\n'
            b'            data = json.load(handle, object_pairs_hook=unique_object)\n'
            b'    except (OSError, ValueError, RecursionError):\n'
            b'        return None\n',
            b'        with open(path, encoding="utf-8-sig") as handle:\n'
            b'            data = json.load(handle)\n'
            b'    except (OSError, ValueError):\n'
            b'        return None\n'),
        (
            b'\n'
            b'    def __init__(self, stage, kinds, alias, rel, screen_definition=None):\n'
            b'        self.stage = stage\n'
            b'        self.kinds = kinds\n'
            b'        self.screen_definition = stage == "08-screen-states" if screen_definition is None else screen_definition\n'
            b'        self.alias = alias\n',
            b'\n'
            b'    def __init__(self, stage, kinds, alias, rel):\n'
            b'        self.stage = stage\n'
            b'        self.kinds = kinds\n'
            b'        self.alias = alias\n'),
        (
            b'\n'
            b'    def __init__(self, ids, layout=LEGACY_LAYOUT):\n'
            b'        self.ids = ids\n'
            b'        self.layout = layout\n'
            b'        self.screen_sitemap = set()\n'
            b'        self.defs = {}\n',
            b'\n'
            b'    def __init__(self, ids):\n'
            b'        self.ids = ids\n'
            b'        self.defs = {}\n'),
        (
            b'    def feature_row(self, src, row, header):\n'
            b'        if src.stage != self.layout.requirements or not header or not getattr(src, "feature_row_allowed", True):\n'
            b'            return\n',
            b'    def feature_row(self, src, row, header):\n'
            b'        if src.stage != "02-prd" or not header or not getattr(src, "feature_row_allowed", True):\n'
            b'            return\n'),
        (
            b'            strong = not src.listing\n'
            b'            if kind == "screen":\n'
            b'                self.screen_sitemap.add(ident)\n'
            b'        elif kind == "screen" and src.screen_definition:\n'
            b'            strong = False\n',
            b'            strong = not src.listing\n'
            b'        elif kind == "screen" and src.stage == SCREEN_STAGE:\n'
            b'            strong = False\n'),
        (
            b'            if "policy" not in self.ids.kind_of.values():\n'
            b'                message += "; set stages.%s.policies to the policy file or configure ids.policy" % src.stage\n'
            b'            self.policy_issues.append(check("policy-fields", "warn",\n',
            b'            if "policy" not in self.ids.kind_of.values():\n'
            b'                message += "; set stages.02-prd.policies to the policy file or configure ids.policy"\n'
            b'            self.policy_issues.append(check("policy-fields", "warn",\n'),
        (
            b'            self.link(subject, ident)\n'
            b'            if kind == "screen" and src.screen_definition:\n'
            b'                state = STATE.match(text, end)\n',
            b'            self.link(subject, ident)\n'
            b'            if kind == "screen" and src.stage == SCREEN_STAGE:\n'
            b'                state = STATE.match(text, end)\n'),
        (
            b'        # Only screens have states; `API-001#default` names a response.\n'
            b'        if state and src.screen_definition and self.ids.kind(ident) == "screen":\n'
            b'            self.states.setdefault(ident, set()).add(state)\n',
            b'        # Only screens have states; `API-001#default` names a response.\n'
            b'        if state and src.stage == SCREEN_STAGE and self.ids.kind(ident) == "screen":\n'
            b'            self.states.setdefault(ident, set()).add(state)\n'),
        (
            b'    # Refuse feature assignments from that file rather than trusting code rows.\n'
            b'    feature_ambiguous = src.stage == scan.layout.requirements and any(\n'
            b'        (FENCE.match(line) and not re.match(r"^ {0,3}(?:`{3,}|~{3,})", line))\n',
            b'    # Refuse feature assignments from that file rather than trusting code rows.\n'
            b'    feature_ambiguous = src.stage == "02-prd" and any(\n'
            b'        (FENCE.match(line) and not re.match(r"^ {0,3}(?:`{3,}|~{3,})", line))\n'),
        (
            b'\n'
            b'def source_files(target, root, skipped, qa_default=False, extensions=TEXT):\n'
            b'    """The text files of a stage source, in a stable order, counting what is skipped."""\n',
            b'\n'
            b'def source_files(target, root, skipped, qa_default=False):\n'
            b'    """The text files of a stage source, in a stable order, counting what is skipped."""\n'),
        (
            b'            real = path.resolve()\n'
            b'            if path.suffix.lower() not in extensions:\n'
            b'                reason = "format"\n',
            b'            real = path.resolve()\n'
            b'            if path.suffix.lower() not in TEXT:\n'
            b'                reason = "format"\n'),
        (
            b'\n'
            b'def policy_source(project, layout=LEGACY_LAYOUT):\n'
            b'    """The policy output of stage 02. Its default is optional for old projects."""\n'
            b'    stages = project.settings.get("stages")\n'
            b'    given = stages.get(layout.requirements) if isinstance(stages, dict) else None\n'
            b'    if isinstance(given, dict):\n',
            b'\n'
            b'def policy_source(project):\n'
            b'    """The policy output of stage 02. Its default is optional for old projects."""\n'
            b'    stages = project.settings.get("stages")\n'
            b'    given = stages.get("02-prd") if isinstance(stages, dict) else None\n'
            b'    if isinstance(given, dict):\n'),
        (
            b'            return given["policies"]\n'
            b'    if is_file(project.root / layout.policy_source):\n'
            b'        return layout.policy_source\n'
            b'    # A custom primary file or folder can already contain the conventional\n',
            b'            return given["policies"]\n'
            b'    if is_file(project.root / POLICY_SOURCE):\n'
            b'        return POLICY_SOURCE\n'
            b'    # A custom primary file or folder can already contain the conventional\n'),
        (
            b'    if isinstance(primary, str) and primary.strip():\n'
            b'        alias, root, target, state = locate(primary.strip(), project, [], layout.requirements)\n'
            b'        if state == "found":\n',
            b'    if isinstance(primary, str) and primary.strip():\n'
            b'        alias, root, target, state = locate(primary.strip(), project, [], "02-prd")\n'
            b'        if state == "found":\n'),
        (
            b'        return\n'
            b'    key = scan.layout.requirements\n'
            b'    if not isinstance(source, str) or not source.strip():\n'
            b'        problems.append(check("source-invalid", "error", "%s: policies must name a relative file" % key, stage=key))\n'
            b'        return\n',
            b'        return\n'
            b'    key = "02-prd"\n'
            b'    if not isinstance(source, str) or not source.strip():\n'
            b'        problems.append(check("source-invalid", "error", "02-prd: policies must name a relative file", stage=key))\n'
            b'        return\n'),
        (
            b'    if state == "missing":\n'
            b'        problems.append(check("source-missing", "warn", "%s: the policy source %s does not exist" % (key, source), stage=key,\n'
            b'                              args={"stage": key, "source": shown_source(source)}))\n',
            b'    if state == "missing":\n'
            b'        problems.append(check("source-missing", "warn", "02-prd: the policy source %s does not exist" % source, stage=key,\n'
            b'                              args={"stage": key, "source": shown_source(source)}))\n'),
        (
            b'    if not is_file(target):\n'
            b'        problems.append(check("source-invalid", "error", "%s: policies must name a file" % key, stage=key))\n'
            b'        return\n',
            b'    if not is_file(target):\n'
            b'        problems.append(check("source-invalid", "error", "02-prd: policies must name a file", stage=key))\n'
            b'        return\n'),
        (
            b'        reasons = ", ".join("%d %s" % (count, reason) for reason, count in sorted(skipped.items()))\n'
            b'        problems.append(check("files-skipped", "info", "%s: policy file not read (%s)" % (key, reasons), stage=key,\n'
            b'                              args={"stage": key, "count": sum(skipped.values()), "reasons": skipped}))\n',
            b'        reasons = ", ".join("%d %s" % (count, reason) for reason, count in sorted(skipped.items()))\n'
            b'        problems.append(check("files-skipped", "info", "02-prd: policy file not read (%s)" % reasons, stage=key,\n'
            b'                              args={"stage": key, "count": sum(skipped.values()), "reasons": skipped}))\n'),
        (
            b'    stages = {}\n'
            b'    layout = scan.layout\n'
            b'    prd_files = set()\n',
            b'    stages = {}\n'
            b'    prd_files = set()\n'),
        (
            b'    if isinstance(policy, str) and policy.strip():\n'
            b'        _, _, policy_target, _ = locate(policy.strip(), project, [], layout.requirements)\n'
            b'    settings = project.settings.get("stages")\n'
            b'    settings = settings if isinstance(settings, dict) else {}\n'
            b'    for (key, name, default, kinds, readable), source_field in layout.sources():\n'
            b'        given = settings.get(key) if isinstance(settings.get(key), dict) else None\n',
            b'    if isinstance(policy, str) and policy.strip():\n'
            b'        _, _, policy_target, _ = locate(policy.strip(), project, [], "02-prd")\n'
            b'    settings = project.settings.get("stages")\n'
            b'    settings = settings if isinstance(settings, dict) else {}\n'
            b'    for key, name, default, kinds, readable in STAGES:\n'
            b'        given = settings.get(key) if isinstance(settings.get(key), dict) else None\n'),
        (
            b'                stage["note"] = note\n'
            b'        if source_field == "screens":\n'
            b'            # Same stage, different source role: do not let a screen document claim a second SCR.\n'
            b'            stage = {}\n'
            b'            stages[key]["screen_source"] = stage\n'
            b'        else:\n'
            b'            stages[key] = stage\n'
            b'        if given and given.get("skip") is True:\n',
            b'                stage["note"] = note\n'
            b'        stages[key] = stage\n'
            b'        if given and given.get("skip") is True:\n'),
        (
            b'        # an empty one, is read from its own `source` or not at all.\n'
            b'        source = given.get(source_field) if given is not None else default\n'
            b'        if not isinstance(source, str) or not source.strip():\n',
            b'        # an empty one, is read from its own `source` or not at all.\n'
            b'        source = given.get("source") if given is not None else default\n'
            b'        if not isinstance(source, str) or not source.strip():\n'),
        (
            b'        stage["source"] = one_line(shown_source(source.strip()), 200)\n'
            b'        if source_field == "screens":\n'
            b'            stages[key]["screens"] = stage["source"]\n'
            b'        if given is None:\n',
            b'        stage["source"] = one_line(shown_source(source.strip()), 200)\n'
            b'        if given is None:\n'),
        (
            b'        skipped = {}\n'
            b'        extensions = TEXT\n'
            b'        screen_definition = key == layout.screen_docs if layout.legacy else source_field == "screens"\n'
            b'        if not layout.legacy and key == layout.sitemap:\n'
            b'            extensions = MARKDOWN if screen_definition else YAML\n'
            b'        files = source_files(target, root, skipped, qa_default=key == layout.qa and given is None, extensions=extensions)\n'
            b'        if key == layout.requirements:\n'
            b'            prd_files.update(path.resolve() for path in files)\n',
            b'        skipped = {}\n'
            b'        files = source_files(target, root, skipped, qa_default=key == "12-qa" and given is None)\n'
            b'        if key == "02-prd":\n'
            b'            prd_files.update(path.resolve() for path in files)\n'),
        (
            b'        originals = {path: original_of(path, present) for path in files}\n'
            b'        policy_files = {path for path in files if key == layout.requirements and\n'
            b'                        (path.resolve() == policy_target or\n',
            b'        originals = {path: original_of(path, present) for path in files}\n'
            b'        policy_files = {path for path in files if key == "02-prd" and\n'
            b'                        (path.resolve() == policy_target or\n'),
        (
            b'                scan.policy_read = True\n'
            b'            src = Source(key, file_kinds, alias, rel, screen_definition)\n'
            b'            if key == layout.requirements and scan.feature_parts:\n'
            b'                src.feature_part = companion("snapshot02").part_of(rel, target.relative_to(root).as_posix(), scan.feature_parts)\n',
            b'                scan.policy_read = True\n'
            b'            src = Source(key, file_kinds, alias, rel)\n'
            b'            if key == "02-prd" and scan.feature_parts:\n'
            b'                src.feature_part = companion("snapshot02").part_of(rel, target.relative_to(root).as_posix(), scan.feature_parts)\n'),
        (
            b'            if original and original in defined:\n'
            b'                candidate = Scan(scan.ids, layout)\n'
            b'                scan_file(candidate, src, text)\n',
            b'            if original and original in defined:\n'
            b'                candidate = Scan(scan.ids)\n'
            b'                scan_file(candidate, src, text)\n'),
        (
            b'                else:\n'
            b'                    src = Source(key, file_kinds, alias, rel, screen_definition)\n'
            b'                    if key == layout.requirements and scan.feature_parts:\n'
            b'                        src.feature_part = companion("snapshot02").part_of(rel, target.relative_to(root).as_posix(), scan.feature_parts)\n',
            b'                else:\n'
            b'                    src = Source(key, file_kinds, alias, rel)\n'
            b'                    if key == "02-prd" and scan.feature_parts:\n'
            b'                        src.feature_part = companion("snapshot02").part_of(rel, target.relative_to(root).as_posix(), scan.feature_parts)\n'),
        (
            b'                problems.append(check("files-skipped", "info", "%s: files not read (%d): %s" % (key, total, reasons), stage=key, args={"stage": key, "count": total, "reasons": noted}))\n'
            b'    read_policy_source(project, scan, problems, stages[layout.requirements], prd_files, policy)\n'
            b'    for key, times in scan.copied.items():\n',
            b'                problems.append(check("files-skipped", "info", "%s: files not read (%d): %s" % (key, total, reasons), stage=key, args={"stage": key, "count": total, "reasons": noted}))\n'
            b'    read_policy_source(project, scan, problems, stages["02-prd"], prd_files, policy)\n'
            b'    for key, times in scan.copied.items():\n'),
        (
            b'        kind = scan.ids.kind(ident)\n'
            b'        stage = scan.layout.defined_in.get(kind)\n'
            b'        if ident in items or (stage not in scanned and not (kind == "policy" and scan.policy_read)):\n',
            b'        kind = scan.ids.kind(ident)\n'
            b'        stage = DEFINED_IN.get(kind)\n'
            b'        if ident in items or (stage not in scanned and not (kind == "policy" and scan.policy_read)):\n'),
        (
            b'            continue\n'
            b'        if (kind == "screen" and scan.layout.sitemap in scanned and\n'
            b'                (item["stage"] == scan.layout.screen_docs if scan.layout.legacy else ident not in scan.screen_sitemap)):\n'
            b'            found.append(check("screen-not-in-sitemap", "warn", "%s has a screen definition but is not in the sitemap" % ident, [ident], scan.layout.screen_docs, {"id": ident}))\n'
            b'        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items]\n',
            b'            continue\n'
            b'        if kind == "screen" and item["stage"] == SCREEN_STAGE and "07-sitemap" in scanned:\n'
            b'            found.append(check("screen-not-in-sitemap", "warn", "%s has a screen definition but is not in the sitemap" % ident, [ident], SCREEN_STAGE, {"id": ident}))\n'
            b'        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items]\n'),
        (
            b'    found.extend(format_checks(scan, items))\n'
            b'    screen_source = stages[scan.layout.screen_docs] if scan.layout.legacy else stages["wireframe"].get("screen_source", {})\n'
            b'    if screen_source.get("read") and screen_source.get("files"):\n'
            b'        bare = [i for i, item in items.items() if item["kind"] == "screen" and "screen_doc" not in item and not is_inactive(item)]\n',
            b'    found.extend(format_checks(scan, items))\n'
            b'    if SCREEN_STAGE in scanned:\n'
            b'        bare = [i for i, item in items.items() if item["kind"] == "screen" and "screen_doc" not in item and not is_inactive(item)]\n'),
        (
            b'            bare.sort(key=id_key)\n'
            b'            found.append(check("screen-without-states", "info", "Screens without a screen definition yet (%d): %s" % (len(bare), ", ".join(bare[:20])), bare, scan.layout.screen_docs, {"count": len(bare), "ids": bare[:20]}))\n'
            b'    return found\n',
            b'            bare.sort(key=id_key)\n'
            b'            found.append(check("screen-without-states", "info", "Screens without a screen definition yet (%d): %s" % (len(bare), ", ".join(bare[:20])), bare, SCREEN_STAGE, {"count": len(bare), "ids": bare[:20]}))\n'
            b'    return found\n'),
        (
            b'            found.append(check("policy-figure-ref", "warn", "Policy figure names %s, a policy that is %s: %s" %\n'
            b'                               (ident, reason, ", ".join(places)), [ident], scan.layout.requirements))\n'
            b'    return found\n',
            b'            found.append(check("policy-figure-ref", "warn", "Policy figure names %s, a policy that is %s: %s" %\n'
            b'                               (ident, reason, ", ".join(places)), [ident], "02-prd"))\n'
            b'    return found\n'),
        (
            b'    in_scope = [r for r in requirements if not is_inactive(r) and norm(r.get("type", "")) not in OUT_OF_SCOPE]\n'
            b'    if scan.layout.spec in scanned:\n'
            b'        for req in in_scope:\n',
            b'    in_scope = [r for r in requirements if not is_inactive(r) and norm(r.get("type", "")) not in OUT_OF_SCOPE]\n'
            b'    if "04-functional-spec" in scanned:\n'
            b'        for req in in_scope:\n'),
        (
            b'            message = "%s is a %sMust requirement with no spec row" % (req["id"], "" if unknown else "functional ")\n'
            b'            found.append(check("req-without-spec", "warn", message + (" (its type is not set)" if unknown else ""), [req["id"]], scan.layout.spec, {"id": req["id"], "type_unknown": unknown}))\n'
            b'    if any(r.get("priority") for r in requirements):\n',
            b'            message = "%s is a %sMust requirement with no spec row" % (req["id"], "" if unknown else "functional ")\n'
            b'            found.append(check("req-without-spec", "warn", message + (" (its type is not set)" if unknown else ""), [req["id"]], "04-functional-spec", {"id": req["id"], "type_unknown": unknown}))\n'
            b'    if any(r.get("priority") for r in requirements):\n'),
        (
            b'        if bare:\n'
            b'            found.append(check("req-without-priority", "info", "Requirements without a priority (%d): %s" % (len(bare), ", ".join(bare[:20])), bare, scan.layout.requirements, {"count": len(bare), "ids": bare[:20]}))\n'
            b'    return found\n',
            b'        if bare:\n'
            b'            found.append(check("req-without-priority", "info", "Requirements without a priority (%d): %s" % (len(bare), ", ".join(bare[:20])), bare, "02-prd", {"count": len(bare), "ids": bare[:20]}))\n'
            b'    return found\n'),
        (
            b'            sample = "%s-%s" % (next(p for p, k in scan.ids.kind_of.items() if k == kind), "0" * digits)\n'
            b'            found.append(check("id-format", "info", "IDs not in the format %s (%d): %s" % (sample, len(odd), ", ".join(odd[:20])), odd, scan.layout.defined_in.get(kind), {"kind": kind, "format": sample, "count": len(odd), "ids": odd[:20]}))\n'
            b'    return found\n',
            b'            sample = "%s-%s" % (next(p for p, k in scan.ids.kind_of.items() if k == kind), "0" * digits)\n'
            b'            found.append(check("id-format", "info", "IDs not in the format %s (%d): %s" % (sample, len(odd), ", ".join(odd[:20])), odd, DEFINED_IN.get(kind), {"kind": kind, "format": sample, "count": len(odd), "ids": odd[:20]}))\n'
            b'    return found\n'),
        (
            b'    found = []\n'
            b'    recorded = status.get("stages", {}) if isinstance(status, dict) else {}\n'
            b'    if isinstance(recorded, dict) and set(recorded) - set(ALL_STAGE_KEYS):\n'
            b'        found.append(check("records-invalid", "warn", "device status file: unknown stage key",\n'
            b'                           args={"source": "device status file"}))\n'
            b'    for key, stage in stages.items():\n',
            b'    found = []\n'
            b'    for key, stage in stages.items():\n'),
        (
            b'def stage_order(item):\n'
            b'    keys = LEGACY_STAGE_KEYS if item["stage"] in LEGACY_STAGE_KEYS else STAGE_KEYS\n'
            b'    return (keys.index(item["stage"]) if item["stage"] in keys else 99,) + id_key(item["id"])\n'
            b'\n'
            b'MIGRATE_FIRST = "legacy stage keys are still present; use the per-project stage migration before writing new-key records"\n'
            b'MIXED_LAYOUT = "old and new stage layouts differ; finish the per-project stage migration and fetch the default branch"\n'
            b'\n'
            b'\n'
            b'def layout_hint(data):\n'
            b'    """Recognize the two layouts without interpreting or changing any stage record."""\n'
            b'    stages = data.get("stages") if isinstance(data, dict) else None\n'
            b'    if not isinstance(stages, dict):\n'
            b'        return None\n'
            b'    old = any(key in LEGACY_STAGE_KEYS for key in stages)\n'
            b'    new = any(key in STAGE_KEYS for key in stages)\n'
            b'    if old and new:\n'
            b'        raise ValueError(MIXED_LAYOUT)\n'
            b'    return LEGACY_LAYOUT if old else CURRENT_LAYOUT if new else None\n'
            b'\n'
            b'\n'
            b'def source_layout(project):\n'
            b'    """Unconfigured stages retain old default paths when those are the existing sources."""\n'
            b'    hint = layout_hint(project.settings)\n'
            b'    if hint is not None:\n'
            b'        return hint\n'
            b'    old_paths = {row[2] for row in LEGACY_STAGES if row[2]}\n'
            b'    new_paths = {row[2] for row in STAGES if row[2]} | {SCREEN_SOURCE}\n'
            b'    old = any((project.root / name).exists() for name in old_paths - new_paths)\n'
            b'    new = any((project.root / name).exists() for name in new_paths - old_paths)\n'
            b'    if old and new:\n'
            b'        raise ValueError(MIXED_LAYOUT)\n'
            b'    return LEGACY_LAYOUT if old else CURRENT_LAYOUT if new else None\n'
            b'\n'
            b'\n'
            b'def tree_json(tree, rel):\n'
            b'    if tree is None or rel not in tree.files:\n'
            b'        return None\n'
            b'    try:\n'
            b'        data = json.loads(tree.read(rel), object_pairs_hook=unique_object)\n'
            b'        return data if isinstance(data, dict) else None\n'
            b'    except (TypeError, ValueError, RecursionError):\n'
            b'        return None\n'
            b'\n'
            b'\n'
            b'def snapshot_layout(project, status, tree):\n'
            b'    """Keep an old snapshot old, including its approval scopes and defaults.\n'
            b'\n'
            b"    The default commit's repository records outrank the device's status file,\n"
            b'    just as in 0.2/0.3. A partially migrated project is refused instead of\n'
            b'    losing (or silently combining) an approval. No files are modified.\n'
            b'    """\n'
            b'    hints = [layout_hint(project.settings)]\n'
            b'    hints.append(layout_hint(tree_json(tree, ".corthex/project.json")))\n'
            b'    records = companion("snapshot02")\n'
            b'    parts = records.parts_of(project.settings, [], SimpleNamespace(check=check))\n'
            b'    paths = [".corthex/stages/" + part + ".json" for part in parts] if parts else [".corthex/stages.json"]\n'
            b'    present = [path for path in paths if tree is not None and path in tree.files]\n'
            b'    # An orphaned global/part record from a partial migration must not be\n'
            b'    # silently lost even if a different record file is authoritative now.\n'
            b'    if tree is not None:\n'
            b'        candidates = (path for path in tree.files if path == ".corthex/stages.json" or\n'
            b'                      re.fullmatch(r"\\.corthex/stages/[^/]+\\.json", path))\n'
            b'        hints.extend(layout_hint(tree_json(tree, path)) for path in candidates)\n'
            b'    if not present:\n'
            b'        hints.append(layout_hint(status))\n'
            b'    known = {hint for hint in hints if hint is not None}\n'
            b'    if len(known) > 1:\n'
            b'        raise ValueError(MIXED_LAYOUT)\n'
            b'    # Unversioned projects with no evidence of either layout remain legacy.\n'
            b'    # Registration of a new project explicitly uses the current stage keys.\n'
            b'    return next(iter(known)) if known else source_layout(project) or LEGACY_LAYOUT\n'
            b'\n'
            b'\n'
            b'def make_snapshot(project, status=None, now=None, home=None, schema=None, *, offered=None, negotiate=False, first=False):\n'
            b'    """Scan in the project\'s own layout; negotiate before sending any snapshot."""\n'
            b'    settings = project.settings\n'
            b'    repos = repos_of(project)\n'
            b'    tree_default = companion("snapshot02").default_tree(project, {"repos": repos}, SimpleNamespace(**globals()))\n'
            b'    layout = snapshot_layout(project, status, tree_default[0])\n'
            b'    formats = companion("snapshot03")\n'
            b'    if negotiate:\n'
            b'        schema = formats.choose(None if first else offered) if layout.legacy else companion("snapshot04").choose(offered)\n'
            b'    elif schema is None:\n'
            b'        schema = LEGACY_SCHEMA if layout.legacy else SCHEMA\n'
            b'    if layout.legacy and schema not in (LEGACY_SCHEMA, formats.NEW):\n'
            b'        raise ValueError("legacy projects use snapshot 0.2 or 0.3 until migrated")\n'
            b'    if not layout.legacy and schema != SCHEMA:\n'
            b'        raise ValueError("new-key projects require snapshot corthex-hub/0.4; no downgrade is possible")\n'
            b'    configured = settings.get("ids")\n'
            b'    policy = policy_source(project, layout)\n'
            b'    ids = IdFormat(configured, include_policy=policy is not None or\n'
            b'                   (isinstance(configured, dict) and "policy" in configured))\n'
            b'    scan = Scan(ids, layout)\n'
            b'    cycle = settings.get("cycle")\n',
            b'def stage_order(item):\n'
            b'    return (STAGE_KEYS.index(item["stage"]) if item["stage"] in STAGE_KEYS else 99,) + id_key(item["id"])\n'
            b'\n'
            b'\n'
            b'def make_snapshot(project, status=None, now=None, home=None, schema=SCHEMA):\n'
            b'    """The snapshot of one project: settings, repositories, stages, items and checks, in 0.2 or in 0.3 (snapshot03)."""\n'
            b'    settings = project.settings\n'
            b'    configured = settings.get("ids")\n'
            b'    policy = policy_source(project)\n'
            b'    ids = IdFormat(configured, include_policy=policy is not None or\n'
            b'                   (isinstance(configured, dict) and "policy" in configured))\n'
            b'    scan = Scan(ids)\n'
            b'    cycle = settings.get("cycle")\n'),
        (
            b'    for key, stage in stages.items():\n'
            b'        if stage.get("read") or (key == layout.requirements and scan.policy_read):\n'
            b'            stage["items"] = sum(1 for item in items.values() if item["stage"] == key)\n'
            b'    if layout.legacy:\n'
            b'        if stages[layout.screen_docs].get("read"):\n'
            b'            stages[layout.screen_docs]["items"] = len(scan.screen_docs)\n'
            b'    else:\n'
            b'        for key, stage in stages.items():\n'
            b'            stage["order"] = STAGE_ORDER[key]\n'
            b'        screen_source = stages["wireframe"]["screen_source"]\n'
            b'        if screen_source.get("read"):\n'
            b'            screen_source["items"] = len(scan.screen_docs)\n'
            b'            stages["wireframe"]["items"] = sum(1 for item in items.values() if item["stage"] == "wireframe")\n'
            b'    checks = problems + item_checks(scan, items, stages) + apply_status(stages, status, ids)\n'
            b'    checks.sort(key=lambda c: (LEVELS.index(c["level"]), layout.keys.index(c["stage"]) if c.get("stage") in layout.keys else 99))\n'
            b'    ordered = sorted(items.values(), key=lambda item: (layout.keys.index(item["stage"]) if item["stage"] in layout.keys else 99,)\n'
            b'                     + id_key(item["id"]))\n'
            b'    records = settings.get("records") if isinstance(settings.get("records"), dict) else {}\n',
            b'    for key, stage in stages.items():\n'
            b'        if stage.get("read") or (key == "02-prd" and scan.policy_read):\n'
            b'            stage["items"] = sum(1 for item in items.values() if item["stage"] == key)\n'
            b'    if stages[SCREEN_STAGE].get("read"):\n'
            b'        stages[SCREEN_STAGE]["items"] = len(scan.screen_docs)\n'
            b'    checks = problems + item_checks(scan, items, stages) + apply_status(stages, status, ids)\n'
            b'    checks.sort(key=lambda c: (LEVELS.index(c["level"]), STAGE_KEYS.index(c["stage"]) if c.get("stage") in STAGE_KEYS else 99))\n'
            b'    ordered = sorted(items.values(), key=stage_order)\n'
            b'    records = settings.get("records") if isinstance(settings.get("records"), dict) else {}\n'),
        (
            b'        "ids": dict(sorted(ids.kind_of.items())),\n'
            b'        "repos": repos,\n'
            b'        "stages": stages,\n',
            b'        "ids": dict(sorted(ids.kind_of.items())),\n'
            b'        "repos": repos_of(project),\n'
            b'        "stages": stages,\n'),
        (
            b'    # 0.6.0: corthex-hub/0.3 adds the sources of stages 03, 08 and 09 and has a larger budget (snapshot03).\n'
            b'    limit = formats.budget(formats.NEW if schema == SCHEMA else schema, MAX_SNAPSHOT_BYTES)\n'
            b'    snapshot = companion("snapshot02").augment(snapshot, project, home, dict(globals(), MAX_SNAPSHOT_BYTES=limit),\n'
            b'                                               parse_picture, tree_default=tree_default)\n'
            b'    return fit(snapshot, limit)\n',
            b'    # 0.6.0: corthex-hub/0.3 adds the sources of stages 03, 08 and 09 and has a larger budget (snapshot03).\n'
            b'    limit = companion("snapshot03").budget(schema, MAX_SNAPSHOT_BYTES)\n'
            b'    snapshot = companion("snapshot02").augment(snapshot, project, home, dict(globals(), MAX_SNAPSHOT_BYTES=limit), parse_picture)\n'
            b'    return fit(snapshot, limit)\n'),
        (
            b'def load_status(home, name):\n'
            b'    path = status_path(home, name)\n'
            b'    data = load_json(path)\n'
            b'    if os.path.lexists(str(path)) and (not isinstance(data, dict) or data.get("project") != name or\n'
            b'                                       not isinstance(data.get("stages"), dict)):\n'
            b'        raise ValueError("existing device status file is invalid; preserve and repair it before reading or writing")\n'
            b'    return data or {"project": name, "stages": {}}\n'
            b'\n',
            b'def load_status(home, name):\n'
            b'    return load_json(status_path(home, name)) or {"project": name, "stages": {}}\n'
            b'\n'),
        (
            b'        data = load_json(path)\n'
            b'        if data and data.get("schema") in ("corthex-hub/0.1", LEGACY_SCHEMA, "corthex-hub/0.3", SCHEMA) and isinstance(data.get("project"), dict):\n'
            b'            name = data["project"].get("name")\n',
            b'        data = load_json(path)\n'
            b'        if data and data.get("schema") in ("corthex-hub/0.1", SCHEMA, "corthex-hub/0.3") and isinstance(data.get("project"), dict):\n'
            b'            name = data["project"].get("name")\n'),
        (
            b'        raise ValueError("the project name must be lowercase letters, digits and hyphens")\n'
            b'    if stage in ("07-sitemap", "08-screen-states"):\n'
            b'        raise ValueError("write the merged stage with the explicit wireframe key; old screen keys name different approval scopes")\n'
            b'    stage = canonical_stage(stage)\n'
            b'    if stage is None:\n'
            b'        raise ValueError("unknown stage; use one of %s" % ", ".join(STAGE_KEYS))\n'
            b'    if state is not None and state not in STATES:\n',
            b'        raise ValueError("the project name must be lowercase letters, digits and hyphens")\n'
            b'    if stage not in STAGE_KEYS:\n'
            b'        raise ValueError("unknown stage %s; use one of %s" % (stage, ", ".join(STAGE_KEYS)))\n'
            b'    if state is not None and state not in STATES:\n'),
        (
            b'    if not isinstance(stages, dict):\n'
            b'        raise ValueError("the existing status file is invalid; preserve and repair it before writing")\n'
            b'    if set(stages) - set(ALL_STAGE_KEYS):\n'
            b'        raise ValueError("the existing status file contains unknown stages; preserve and repair it before writing")\n'
            b'    if set(stages).intersection(LEGACY_STAGE_KEYS):\n'
            b'        raise ValueError(MIGRATE_FIRST)\n'
            b'    if reset:\n',
            b'    if not isinstance(stages, dict):\n'
            b'        stages = data["stages"] = {}\n'
            b'    if reset:\n'),
        (
            b'        raise ValueError("no snapshot for %s yet; run `hub.py snapshot` or `hub.py build` first" % ", ".join(missing))\n'
            b'    if not dry_run and any(stored[name].get("schema") == SCHEMA for name in chosen):\n'
            b'        raise ValueError("new-key projects need the negotiated push command; no unnegotiated snapshot was sent")\n'
            b'    token = service_token(env, local, dry_run)\n',
            b'        raise ValueError("no snapshot for %s yet; run `hub.py snapshot` or `hub.py build` first" % ", ".join(missing))\n'
            b'    token = service_token(env, local, dry_run)\n'),
        (
            b'        raise ValueError(selected[2])\n'
            b'    if args.stage in ("07-sitemap", "08-screen-states"):\n'
            b'        raise ValueError("write the merged stage with the explicit wireframe key; old screen keys name different approval scopes")\n'
            b'    args.stage = canonical_stage(args.stage)\n'
            b'    writer = companion("records")\n',
            b'        raise ValueError(selected[2])\n'
            b'    writer = companion("records")\n'),
        (
            b'    snap.add_argument("--print", action="store_true", help="print the snapshot instead of saving it")\n'
            b'    snap.add_argument("--format", choices=(LEGACY_SCHEMA, "corthex-hub/0.3", SCHEMA),\n'
            b'                      help="default: 0.2 for a legacy project, 0.4 for a new-key project; push negotiates the format")\n'
            b'\n',
            b'    snap.add_argument("--print", action="store_true", help="print the snapshot instead of saving it")\n'
            b'    snap.add_argument("--format", choices=(SCHEMA, "corthex-hub/0.3"), default=SCHEMA,\n'
            b'                      help="the snapshot format (default: %(default)s); a push picks it from the server\'s answer")\n'
            b'\n'),
        (
            b'    stat.add_argument("project")\n'
            b'    stat.add_argument("stage", choices=ALL_STAGE_KEYS)\n'
            b'    stat.add_argument("--state", choices=STATES)\n',
            b'    stat.add_argument("project")\n'
            b'    stat.add_argument("stage", choices=STAGE_KEYS)\n'
            b'    stat.add_argument("--state", choices=STATES)\n'),
    ),
    'commands.py': (
        (
            b'SESSION_REQUIRED = WRITES | {"claim", "release"}\n'
            b'PICTURE_STAGES = ("domain", "erd", "wireframe")\n'
            b'LEGACY_PICTURE_STAGES = ("01-domain", "05-erd", "07-sitemap")\n'
            b'# Keep legacy command-line keys readable during the migration.\n'
            b'LEGACY_STAGE_KEYS = ("01-domain", "02-prd", "03-user-flow", "04-functional-spec", "05-erd", "06-api", "07-sitemap",\n'
            b'              "08-screen-states", "09-mockup", "10-wbs", "11-development", "12-qa", "13-presentation")\n'
            b'STAGE_KEYS = ("brief", "domain", "requirements", "user-flow", "service-flow", "wireframe", "functional-spec", "erd", "api", "integration", "wbs", "mockup", "development", "qa", "presentation")\n'
            b'ALL_STAGE_KEYS = STAGE_KEYS + LEGACY_STAGE_KEYS\n'
            b'ASKS = ("answer", "recommended", "checkpoint")\n',
            b'SESSION_REQUIRED = WRITES | {"claim", "release"}\n'
            b'PICTURE_STAGES = ("01-domain", "05-erd", "07-sitemap")\n'
            b"# 0.3.0: a comment takes any of the 13 stages, and the agent's comment or reply says what it asks of the user.\n"
            b'STAGE_KEYS = ("01-domain", "02-prd", "03-user-flow", "04-functional-spec", "05-erd", "06-api", "07-sitemap",\n'
            b'              "08-screen-states", "09-mockup", "10-wbs", "11-development", "12-qa", "13-presentation")\n'
            b'ASKS = ("answer", "recommended", "checkpoint")\n'),
        (
            b'\n'
            b'def route_stage(stage, command, checkout, h):\n'
            b'    """Use the source layout, not a guessed approval scope, when a checkout is known."""\n'
            b'    if checkout is None:\n'
            b'        return stage\n'
            b'    layout = h.source_layout(checkout)\n'
            b'    if layout is h.CURRENT_LAYOUT:\n'
            b'        return h.canonical_stage(stage)\n'
            b'    if layout is h.LEGACY_LAYOUT and stage in h.STAGE_KEYS:\n'
            b'        old = [key for key, current in h.STAGE_ALIASES.items() if current == stage]\n'
            b'        if command == "propose":\n'
            b'            old = [key for key in old if key in LEGACY_PICTURE_STAGES]\n'
            b'        if len(old) != 1:\n'
            b'            raise CommandLine("this stage has no single equivalent in the old project; use its exact old key or migrate first")\n'
            b'        return old[0]\n'
            b'    return stage\n'
            b'\n'
            b'\n'
            b'def source_path(args, project, h):\n',
            b'\n'
            b'def source_path(args, project, h):\n'),
        (
            b'    entry = stages.get(stage) if isinstance(stages, dict) else None\n'
            b'    stage_rows = h.LEGACY_STAGES if stage in h.LEGACY_STAGE_KEYS else h.STAGES\n'
            b'    source = entry.get("source") if isinstance(entry, dict) else next(row[2] for row in stage_rows if row[0] == stage)\n'
            b'    if isinstance(entry, dict) and entry.get("skip") is True:\n',
            b'    entry = stages.get(stage) if isinstance(stages, dict) else None\n'
            b'    source = entry.get("source") if isinstance(entry, dict) else next(row[2] for row in h.STAGES if row[0] == stage)\n'
            b'    if isinstance(entry, dict) and entry.get("skip") is True:\n'),
        (
            b'\n'
            b'def note_server_formats(home, url, offered, h):\n'
            b'    formats = offered.get("formats") if isinstance(offered, dict) else None\n'
            b'    v3 = isinstance(formats, list) and any(name in formats for name in ("corthex-hub/0.3", "corthex-hub/0.4"))\n'
            b'    h.companion("records").remember_server(home, url, v3, h)\n'
            b'\n'
            b'\n'
            b'def push_job(args, home, env, h, client_factory=None):\n',
            b'\n'
            b'def push_job(args, home, env, h, client_factory=None):\n'),
        (
            b'    if args.dry_run:\n'
            b'        try:\n'
            b'            snapshot = h.make_snapshot(project, h.load_status(home, own), home=home)\n'
            b'        except ValueError as error:\n'
            b'            return outcome("push", own, {"outcome": "refused", "failure": str(error)})\n'
            b'        h.save_snapshot(home, snapshot)\n',
            b'    if args.dry_run:\n'
            b'        snapshot = h.make_snapshot(project, h.load_status(home, own), home=home)\n'
            b'        h.save_snapshot(home, snapshot)\n'),
        (
            b"    # NEXUS v3: status builds a checkpoint's link offline from this device's record of the server.\n"
            b'    note_server_formats(home, url, answer, h)\n'
            b'    try:\n'
            b'        snapshot = h.make_snapshot(project, h.load_status(home, own), home=home, offered=answer, negotiate=True)\n'
            b'    except ValueError as error:\n'
            b'        return outcome("push", own, {"outcome": "refused", "failure": str(error)})\n'
            b'    h.save_snapshot(home, snapshot)\n',
            b"    # NEXUS v3: status builds a checkpoint's link offline from this device's record of the server.\n"
            b'    h.companion("records").remember_server(home, url, formats.choose(answer) == formats.NEW, h)\n'
            b'    snapshot = h.make_snapshot(project, h.load_status(home, own), home=home, schema=formats.choose(answer))\n'
            b'    h.save_snapshot(home, snapshot)\n'),
        (
            b'        found = shown.get("answer") if shown["outcome"] == "done" else None\n'
            b'    if (not isinstance(found, dict) or found.get("stage") not in ALL_STAGE_KEYS or not isinstance(found.get("part"), str) or\n'
            b'            len(found["part"]) > 100 or not PART.fullmatch(found["part"])):\n',
            b'        found = shown.get("answer") if shown["outcome"] == "done" else None\n'
            b'    if (not isinstance(found, dict) or found.get("stage") not in STAGE_KEYS or not isinstance(found.get("part"), str) or\n'
            b'            len(found["part"]) > 100 or not PART.fullmatch(found["part"])):\n'),
        (
            b'    checkout = None\n'
            b'    if command in ("comment", "propose"):\n'
            b'        checkout, reason = project_checkout(names[0], home, h, place)\n'
            b'        if command == "propose" and args.source_file and checkout is None:\n'
            b'            raise CommandLine("--source-file needs the project\'s checkout on this device, to check the file\'s path: " + reason)\n'
            b'        args = argparse.Namespace(**vars(args))\n'
            b'        args.stage = route_stage(args.stage, command, checkout, h)\n'
            b'    request = write_request(args, names[0], home, env, h, place.url, checkout) if command in WRITES else None\n',
            b'    checkout = None\n'
            b'    if command == "propose" and args.source_file:\n'
            b'        checkout, reason = project_checkout(names[0], home, h, place)\n'
            b'        if checkout is None:\n'
            b'            raise CommandLine("--source-file needs the project\'s checkout on this device, to check the file\'s path: " + reason)\n'
            b'    request = write_request(args, names[0], home, env, h, place.url, checkout) if command in WRITES else None\n'),
        (
            b'                    rows.append(outcome(command, name, {"outcome": "refused", "failure": setup_failure}, remarks=remarks)); continue\n'
            b'                try:\n'
            b'                    snapshot = h.make_snapshot(project, h.load_status(home, name), home=home)\n'
            b'                except ValueError as error:\n'
            b'                    rows.append(outcome(command, name, {"outcome": "refused", "failure": str(error)}, remarks=remarks)); continue\n'
            b'                h.save_snapshot(home, snapshot)\n',
            b'                    rows.append(outcome(command, name, {"outcome": "refused", "failure": setup_failure}, remarks=remarks)); continue\n'
            b'                snapshot = h.make_snapshot(project, h.load_status(home, name), home=home)\n'
            b'                h.save_snapshot(home, snapshot)\n'),
        (
            b'                    else:\n'
            b'                        # First pushes in the current layout require an explicit 0.4 advertisement in the\n'
            b'                        # project_not_found Problem Details; legacy first pushes keep their old 0.2 contract.\n'
            b'                        first = held["outcome"] != "done"\n'
            b'                        offered = problem if first else held.get("answer")\n'
            b'                        if not first or isinstance(problem.get("formats"), list):\n'
            b'                            note_server_formats(home, place.url, offered, h)\n'
            b'                        try:\n'
            b'                            snapshot = h.make_snapshot(project, h.load_status(home, name), home=home,\n'
            b'                                                       offered=offered, negotiate=True, first=first)\n'
            b'                        except ValueError as error:\n'
            b'                            value = {"outcome": "refused", "failure": str(error)}\n'
            b'                        else:\n'
            b'                            h.save_snapshot(home, snapshot)\n'
            b'                            failure = commit_replacement(snapshot, held.get("answer") or {}, project, args.replace_held, h)\n'
            b'                            if failure:\n'
            b'                                value = {"outcome": "refused", "failure": failure}\n'
            b'                            else:\n'
            b'                                lease.renew()\n'
            b'                                value = client.call("POST", "/api/snapshots", snapshot)\n'
            b'                elif command == "remove":\n',
            b'                    else:\n'
            b'                        # 0.6.0: the newest format that the server lists; a first push has no answer to read, so 0.2.\n'
            b'                        if held["outcome"] == "done":\n'
            b'                            formats = h.companion("snapshot03")\n'
            b"                            # NEXUS v3: status builds a checkpoint's link offline from this device's record of the server.\n"
            b'                            h.companion("records").remember_server(home, place.url, formats.choose(held.get("answer")) == formats.NEW, h)\n'
            b'                        snapshot =h.make_snapshot(project, h.load_status(home, name), home=home,\n'
            b'                                                   schema=h.companion("snapshot03").choose(held.get("answer")))\n'
            b'                        h.save_snapshot(home, snapshot)\n'
            b'                        failure = commit_replacement(snapshot, held.get("answer") or {}, project, args.replace_held, h)\n'
            b'                        if failure:\n'
            b'                            value = {"outcome": "refused", "failure": failure}\n'
            b'                        else:\n'
            b'                            lease.renew()\n'
            b'                            value = client.call("POST", "/api/snapshots", snapshot)\n'
            b'                elif command == "remove":\n'),
        (
            b'            parser.add_argument("--part", default="")\n'
            b'            parser.add_argument("--stage", required=True, choices=ALL_STAGE_KEYS if name == "comment" else PICTURE_STAGES + LEGACY_PICTURE_STAGES)\n'
            b'            parser.add_argument("--item", action="append" if name == "propose" else "store", required=name == "propose")\n',
            b'            parser.add_argument("--part", default="")\n'
            b'            parser.add_argument("--stage", required=True, choices=STAGE_KEYS if name == "comment" else PICTURE_STAGES)\n'
            b'            parser.add_argument("--item", action="append" if name == "propose" else "store", required=name == "propose")\n'),
    ),
    'domain.py': (
        (
            b'def partial(checks, h, file, line, why, part):\n'
            b'    row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + why, stage=getattr(h, "picture_stage", "01-domain"))\n'
            b'    if part:\n',
            b'def partial(checks, h, file, line, why, part):\n'
            b'    row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + why, stage="01-domain")\n'
            b'    if part:\n'),
        (
            b'        if count <= self.LIMIT:\n'
            b'            row = self.h.check(rule, "warn", where + ": " + message, refs, getattr(self.h, "picture_stage", "01-domain"))\n'
            b'            if self.part:\n',
            b'        if count <= self.LIMIT:\n'
            b'            row = self.h.check(rule, "warn", where + ": " + message, refs, "01-domain")\n'
            b'            if self.part:\n'),
        (
            b'                if len(candidates) != 1:\n'
            b'                    warning = h.check("board-term-missing", "warn", name + " has " + ("multiple" if candidates else "no") + " glossary terms", [context] if context else [], getattr(h, "picture_stage", "01-domain"), {"name": name, "context": context})\n'
            b'                    if part:\n',
            b'                if len(candidates) != 1:\n'
            b'                    warning = h.check("board-term-missing", "warn", name + " has " + ("multiple" if candidates else "no") + " glossary terms", [context] if context else [], "01-domain", {"name": name, "context": context})\n'
            b'                    if part:\n'),
    ),
    'erd.py': (
        (
            b'    def issue(file, line, detail):\n'
            b'        row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + detail, stage=getattr(h, "picture_stage", "05-erd"))\n'
            b'        if part:\n',
            b'    def issue(file, line, detail):\n'
            b'        row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + detail, stage="05-erd")\n'
            b'        if part:\n'),
    ),
    'records.py': (
        (
            b'\n'
            b'def valid_legacy(stage, value, h):\n'
            b'    return isinstance(value, str) and h.STAGE_ALIASES.get(value) == stage\n'
            b'\n'
            b'\n'
            b'def wireframe_pass(checkpoints):\n'
            b'    """A legacy sitemap pass alone is not an approval of the merged scope."""\n'
            b'    return (any("legacy" not in cp for cp in checkpoints) or\n'
            b'            {"07-sitemap", "08-screen-states"} <= {cp["legacy"] for cp in checkpoints if "legacy" in cp})\n'
            b'\n'
            b'\n'
            b'def guard_home():\n',
            b'\n'
            b'def guard_home():\n'),
        (
            b'    settings = project.settings\n'
            b'    if h.source_layout(project) is h.LEGACY_LAYOUT:\n'
            b'        raise ValueError(h.MIGRATE_FIRST)\n'
            b'    args = SimpleNamespace(**vars(args))\n'
            b'    if args.stage in ("07-sitemap", "08-screen-states"):\n'
            b'        raise ValueError("write the merged stage with the explicit wireframe key; old screen keys name different approval scopes")\n'
            b'    args.stage = h.canonical_stage(args.stage)\n'
            b'    if args.stage is None:\n'
            b'        raise ValueError("unknown stage")\n'
            b'    raw_parts = settings.get("parts")\n',
            b'    settings = project.settings\n'
            b'    raw_parts = settings.get("parts")\n'),
        (
            b'    target = folder / (part + ".json") if part else global_file\n'
            b'    # Keep a project in one layout, including records in other declared parts.\n'
            b'    for other in [global_file] + [folder / (p + ".json") for p in parts]:\n'
            b'        if other == target or not other.is_file():\n'
            b'            continue\n'
            b'        if (other.is_symlink() or folder.is_symlink() or\n'
            b'                not h.inside(other.resolve(), project.root.resolve())):\n'
            b'            raise ValueError("repository records must not follow a symbolic link")\n'
            b'        other_data = h.load_json(other)\n'
            b'        if other_data is None:\n'
            b'            raise ValueError("existing repository records are invalid; preserve and repair them before writing")\n'
            b'        if h.layout_hint(other_data) is h.LEGACY_LAYOUT:\n'
            b'            raise ValueError(h.MIGRATE_FIRST)\n'
            b'    if not h.inside(target.resolve(), project.root.resolve()):\n',
            b'    target = folder / (part + ".json") if part else global_file\n'
            b'    if not h.inside(target.resolve(), project.root.resolve()):\n'),
        (
            b'    stages = data["stages"]\n'
            b'    if set(stages) - set(h.ALL_STAGE_KEYS):\n'
            b'        raise ValueError("the existing file contains unknown stages; preserve and repair it before writing")\n'
            b'    if set(stages).intersection(h.LEGACY_STAGE_KEYS):\n'
            b'        raise ValueError(h.MIGRATE_FIRST)\n'
            b'    old = stages.get(args.stage, {})\n',
            b'    stages = data["stages"]\n'
            b'    old = stages.get(args.stage, {})\n'),
        (
            b'                    ("where" in cp and not safe_link(cp["where"], h, home)) or\n'
            b'                    ("nexus" in cp and (not isinstance(cp["nexus"], str) or not re.fullmatch(CHECKPOINT, cp["nexus"]))) or\n'
            b'                    ("legacy" in cp and not valid_legacy(args.stage, cp["legacy"], h))):\n'
            b'                raise ValueError("the existing checkpoint list is invalid; preserve and repair it before writing")\n'
            b'        if state == "done" and args.stage == "wireframe" and not wireframe_pass(checkpoints):\n'
            b'            raise ValueError("a wireframe pass needs both old screen checkpoints or a new pass")\n'
            b'        if getattr(args, "next") is None and not isinstance(old.get("next", ""), str):\n',
            b'                    ("where" in cp and not safe_link(cp["where"], h, home)) or\n'
            b'                    ("nexus" in cp and (not isinstance(cp["nexus"], str) or not re.fullmatch(CHECKPOINT, cp["nexus"])))):\n'
            b'                raise ValueError("the existing checkpoint list is invalid; preserve and repair it before writing")\n'
            b'        if getattr(args, "next") is None and not isinstance(old.get("next", ""), str):\n'),
        (
            b'    ordered["stages"] = {key: stages[key] for key in h.STAGE_KEYS if key in stages}\n'
            b'    h.companion("outbox").atomic(target, ordered)\n',
            b'    ordered["stages"] = {key: stages[key] for key in h.STAGE_KEYS if key in stages}\n'
            b'    unknown = set(stages) - set(h.STAGE_KEYS)\n'
            b'    if unknown:\n'
            b'        raise ValueError("the existing file contains unknown stages; preserve and repair it before writing")\n'
            b'    h.companion("outbox").atomic(target, ordered)\n'),
    ),
    'sitemap.py': (
        (
            b'    def issue(file, line, message):\n'
            b'        row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + message, stage=getattr(h, "picture_stage", "07-sitemap"))\n'
            b'        if part:\n',
            b'    def issue(file, line, message):\n'
            b'        row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + message, stage="07-sitemap")\n'
            b'        if part:\n'),
    ),
    'snapshot02.py': (
        (
            b'EXTENSIONS = {"01-domain": {".md", ".markdown"}, "05-erd": {".sql"}, "07-sitemap": {".yaml", ".yml"}}\n'
            b'EXTENSIONS.update({"domain": EXTENSIONS["01-domain"], "erd": EXTENSIONS["05-erd"],\n'
            b'                   "wireframe": EXTENSIONS["07-sitemap"]})\n'
            b'DEFAULT_ASK_BEFORE = ["external messages", "deploys", "payments", "deletions", "publishing"]\n',
            b'EXTENSIONS = {"01-domain": {".md", ".markdown"}, "05-erd": {".sql"}, "07-sitemap": {".yaml", ".yml"}}\n'
            b'DEFAULT_ASK_BEFORE = ["external messages", "deploys", "payments", "deletions", "publishing"]\n'),
        (
            b'\n'
            b'def read_record(text, project, part, rel, checks, h, keys=None):\n'
            b'    try:\n'
            b'        data = json.loads(text, object_pairs_hook=h.unique_object)\n'
            b'    except (ValueError, TypeError, RecursionError):\n'
            b'        data = None\n',
            b'\n'
            b'def read_record(text, project, part, rel, checks, h):\n'
            b'    try:\n'
            b'        data = json.loads(text)\n'
            b'    except (ValueError, TypeError):\n'
            b'        data = None\n'),
        (
            b'        return {}\n'
            b'    keys = h.LEGACY_STAGE_KEYS if keys is None else keys\n'
            b'    result = {}\n'
            b'    for stage, raw in data["stages"].items():\n'
            b'        if stage not in h.ALL_STAGE_KEYS:\n'
            b'            record_check(checks, h, rel, "unknown stage key", part=part)\n'
            b'            continue\n'
            b'        if stage not in keys:\n'
            b'            raise ValueError(h.MIXED_LAYOUT)\n'
            b'        if (not isinstance(raw, dict) or raw.get("state") not in h.STATES or\n',
            b'        return {}\n'
            b'    result = {}\n'
            b'    for stage, raw in data["stages"].items():\n'
            b'        if stage not in h.STAGE_KEYS:\n'
            b'            record_check(checks, h, rel, "unknown stage key", part=part)\n'
            b'            continue\n'
            b'        if (not isinstance(raw, dict) or raw.get("state") not in h.STATES or\n'),
        (
            b'            if not isinstance(cp, dict):\n'
            b'                record_check(checks, h, rel, "checkpoint must be an object", stage, part)\n'
            b'                continue\n',
            b'            if not isinstance(cp, dict):\n'
            b'                continue\n'),
        (
            b'                row["nexus"] = cp["nexus"]\n'
            b'            if "legacy" in cp:\n'
            b'                if stage not in h.STAGE_KEYS or not h.companion("records").valid_legacy(stage, cp["legacy"], h):\n'
            b'                    record_check(checks, h, rel, "invalid legacy checkpoint key", stage, part)\n'
            b'                    continue\n'
            b'                row["legacy"] = cp["legacy"]\n'
            b'            checkpoints.append(row)\n',
            b'                row["nexus"] = cp["nexus"]\n'
            b'            checkpoints.append(row)\n'),
        (
            b'            record_check(checks, h, rel, "done needs a checkpoint and its date", stage, part)\n'
            b'        if state == "done" and stage == "wireframe" and not h.companion("records").wireframe_pass(checkpoints):\n'
            b'            state = "in_progress"\n'
            b'            record_check(checks, h, rel, "a wireframe pass needs both old screen checkpoints or a new pass", stage, part)\n'
            b'        row = {"state": state, "checkpoints": checkpoints, "next": h.one_line(raw.get("next"), 300)}\n',
            b'            record_check(checks, h, rel, "done needs a checkpoint and its date", stage, part)\n'
            b'        row = {"state": state, "checkpoints": checkpoints, "next": h.one_line(raw.get("next"), 300)}\n'),
        (
            b'    for part, rel in present:\n'
            b'        for key, record in read_record(tree.read(rel), project.name, part, rel, checks, h, snapshot["stages"]).items():\n'
            b'            if parts:\n',
            b'    for part, rel in present:\n'
            b'        for key, record in read_record(tree.read(rel), project.name, part, rel, checks, h).items():\n'
            b'            if parts:\n'),
        (
            b'                    snapshot["stages"][key].update(checkpoint=last["approved"], checkpoint_date=last["date"])\n'
            b'def augment(snapshot, project, home, api, parse_picture, tree_default=None):\n'
            b'    h = SimpleNamespace(**api)\n',
            b'                    snapshot["stages"][key].update(checkpoint=last["approved"], checkpoint_date=last["date"])\n'
            b'def augment(snapshot, project, home, api, parse_picture):\n'
            b'    h = SimpleNamespace(**api)\n'),
        (
            b'        checks.append(h.check("on-nexus-invalid", "warn", "on_nexus is not true or false, so it counts as not set"))\n'
            b'    tree, default = tree_default if tree_default is not None else default_tree(project, snapshot, h)\n'
            b'    snapshot["pictures"], snapshot["left_out"] = [], []\n',
            b'        checks.append(h.check("on-nexus-invalid", "warn", "on_nexus is not true or false, so it counts as not set"))\n'
            b'    tree, default = default_tree(project, snapshot, h)\n'
            b'    snapshot["pictures"], snapshot["left_out"] = [], []\n'),
        (
            b'    else:\n'
            b'        current = snapshot["schema"] == h.SCHEMA\n'
            b'        stage_rows = h.STAGES if current else h.LEGACY_STAGES\n'
            b'        picture_stages = h.companion("snapshot04").PICTURE_STAGES if current else PICTURE_STAGES\n'
            b'        for key, _, default_source, _, _ in stage_rows:\n'
            b'            if key not in picture_stages:\n'
            b'                continue\n',
            b'    else:\n'
            b'        for key, _, default_source, _, _ in h.STAGES:\n'
            b'            if key not in PICTURE_STAGES:\n'
            b'                continue\n'),
        (
            b'                    snapshot["pictures"].append({"part": part, "stage": key, "commit": default["commit"], "time": default["time"], "source": picture})\n'
            b'        if current:\n'
            b'            h.companion("snapshot04").pictures(snapshot, project, parts, tree, default, checks, h, home)\n'
            b'        elif snapshot["schema"] != "corthex-hub/0.2":\n'
            b'            # 0.6.0: corthex-hub/0.3 adds the sources of stages 03, 08 and 09, one picture per file (snapshot03).\n',
            b'                    snapshot["pictures"].append({"part": part, "stage": key, "commit": default["commit"], "time": default["time"], "source": picture})\n'
            b'        if snapshot["schema"] != "corthex-hub/0.2":\n'
            b'            # 0.6.0: corthex-hub/0.3 adds the sources of stages 03, 08 and 09, one picture per file (snapshot03).\n'),
    ),
    'transport.py': (
        (
            b'class Client:\n'
            b'    def __init__(self, base, env, version="0.9.0", timeout=30, publisher=None):\n'
            b'        parsed = urllib.parse.urlsplit(base)\n',
            b'class Client:\n'
            b'    def __init__(self, base, env, version="0.8.1", timeout=30, publisher=None):\n'
            b'        parsed = urllib.parse.urlsplit(base)\n'),
    ),
}

ADDED_RUNTIME = {
    'snapshot03.py': 'cd53d9f0fbe590481bc122aab97280e2f8d6fa2ecb4cec52849e9509c191e8bc',
    'snapshot04.py': '6ee25b40d25262a2f3003408e29efeb423ec1f166c1ee08c2d4425ce121ba1b7',
}

# Review fixes: reverse these exact changes before the original stage-key normalization.
REVIEW_FOLLOWUP = {
    'hub.py': (
        (
            b'    ("task", "TASK"), ("test", "TC"), ("bug", "BUG"), ("decision", "DEC"), ("scene", "SCENE"),\n'
            b')\n'
            b'KIND_NAMES = tuple(kind for kind, _ in KINDS)\n'
            b'# Each item of these kinds names at least one item of the kinds it comes from.\n'
            b'UPSTREAM = {\n'
            b'    "flow": ("requirement",),\n',
            b'    ("task", "TASK"), ("test", "TC"), ("bug", "BUG"), ("decision", "DEC"), ("scene", "SCENE"),\n'
            b')\n'
            b'KIND_NAMES = tuple(kind for kind, _ in KINDS)\n'
            b'DEFINED_IN = {kind: stage[0] for stage in STAGES for kind in stage[3]}\n'
            b'# Each item of these kinds names at least one item of the kinds it comes from.\n'
            b'UPSTREAM = {\n'
            b'    "flow": ("requirement",),\n'),
        (
            b'    if isinstance(recorded, dict) and set(recorded) - set(ALL_STAGE_KEYS):\n'
            b'        found.append(check("records-invalid", "warn", "device status file: unknown stage key",\n'
            b'                           args={"source": "device status file"}))\n'
            b'    if isinstance(recorded, dict) and (set(recorded) & set(ALL_STAGE_KEYS)) - set(stages):\n'
            b'        found.append(check("records-invalid", "warn", "device status file: stage keys from the other layout are not used",\n'
            b'                           args={"source": "device status file"}))\n'
            b'    for key, stage in stages.items():\n'
            b'        entry = stage_status(status, key)\n'
            b'        state = entry.get("state")\n',
            b'    if isinstance(recorded, dict) and set(recorded) - set(ALL_STAGE_KEYS):\n'
            b'        found.append(check("records-invalid", "warn", "device status file: unknown stage key",\n'
            b'                           args={"source": "device status file"}))\n'
            b'    for key, stage in stages.items():\n'
            b'        entry = stage_status(status, key)\n'
            b'        state = entry.get("state")\n'),
        (
            b'                found.append(entry_check)\n'
            b'    return found\n'
            b'\n'
            b'\n'
            b'MIGRATE_FIRST = "legacy stage keys are still present; use the per-project stage migration before writing new-key records"\n'
            b'MIXED_LAYOUT = "old and new stage layouts differ; finish the per-project stage migration and fetch the default branch"\n',
            b'                found.append(entry_check)\n'
            b'    return found\n'
            b'\n'
            b'\n'
            b'def stage_order(item):\n'
            b'    keys = LEGACY_STAGE_KEYS if item["stage"] in LEGACY_STAGE_KEYS else STAGE_KEYS\n'
            b'    return (keys.index(item["stage"]) if item["stage"] in keys else 99,) + id_key(item["id"])\n'
            b'\n'
            b'MIGRATE_FIRST = "legacy stage keys are still present; use the per-project stage migration before writing new-key records"\n'
            b'MIXED_LAYOUT = "old and new stage layouts differ; finish the per-project stage migration and fetch the default branch"\n'),
        (
            b'    if not wanted and environment_mode(home):\n'
            b'        own = select_projects(home, [], None)[0]\n'
            b'        wanted = [own[0]] if own[1] is not None else []\n'
            b'    failed = set()\n'
            b'    if scan and wanted:\n'
            b'        for name, project, reason in select_projects(home, wanted):\n'
            b'            if project is None:\n'
            b'                notes.append("%s: %s" % (name, reason))\n'
            b'                continue\n'
            b'            try:\n'
            b'                snapshot = make_snapshot(project, load_status(home, project.name), now, home=home)\n'
            b'                save_snapshot(home, snapshot)\n'
            b'            except ValueError as error:\n'
            b'                notes.append("%s: %s" % (name, error))\n'
            b'                failed.add(name)\n'
            b'    stored = stored_snapshots(home)\n'
            b'    snapshots = [stored[n] for n in wanted if n in stored and n not in failed]\n'
            b'    if not names:\n'
            b'        for name in sorted(n for n in stored if n not in wanted):\n'
            b'            notes.append("%s: left off the page because it is not in ~/.corthex/projects.json; its saved snapshot stays in %s" % (name, snapshot_path(home, name).parent))\n'
            b'    missing = [{"name": n, "reason": "refresh failed" if n in failed else "no snapshot"}\n'
            b'               for n in wanted if n in failed or n not in stored]\n'
            b'    path = Path(out).expanduser().resolve() if out else hub_dir(home) / "index.html"\n'
            b'    write_file(path, render_page(page_data(home, snapshots, missing, now)))\n'
            b'    return path, snapshots, notes\n',
            b'    if not wanted and environment_mode(home):\n'
            b'        own = select_projects(home, [], None)[0]\n'
            b'        wanted = [own[0]] if own[1] is not None else []\n'
            b'    if scan and wanted:\n'
            b'        for name, project, reason in select_projects(home, wanted):\n'
            b'            if project is None:\n'
            b'                notes.append("%s: %s" % (name, reason))\n'
            b'                continue\n'
            b'            snapshot = make_snapshot(project, load_status(home, project.name), now, home=home)\n'
            b'            save_snapshot(home, snapshot)\n'
            b'    stored = stored_snapshots(home)\n'
            b'    snapshots = [stored[n] for n in wanted if n in stored]\n'
            b'    if not names:\n'
            b'        for name in sorted(n for n in stored if n not in wanted):\n'
            b'            notes.append("%s: left off the page because it is not in ~/.corthex/projects.json; its saved snapshot stays in %s" % (name, snapshot_path(home, name).parent))\n'
            b'    missing = [{"name": n, "reason": "no snapshot"} for n in wanted if n not in stored]\n'
            b'    path = Path(out).expanduser().resolve() if out else hub_dir(home) / "index.html"\n'
            b'    write_file(path, render_page(page_data(home, snapshots, missing, now)))\n'
            b'    return path, snapshots, notes\n'),
        (
            b'    results = select_projects(home, args.project, args.path, repo_args(args.repo))\n'
            b'    status = 0\n'
            b'    for name, project, reason in results:\n'
            b'        if project is not None:\n'
            b'            try:\n'
            b'                snapshot = make_snapshot(project, load_status(home, project.name), home=home, schema=args.format)\n'
            b'            except ValueError as error:\n'
            b'                reason = str(error)\n'
            b'                project = None\n'
            b'        if project is None:\n'
            b'            if args.json:\n'
            b'                _local_result(args, home, name, {"failure": reason}, "failed")\n',
            b'    results = select_projects(home, args.project, args.path, repo_args(args.repo))\n'
            b'    status = 0\n'
            b'    for name, project, reason in results:\n'
            b'        if project is None:\n'
            b'            if args.json:\n'
            b'                _local_result(args, home, name, {"failure": reason}, "failed")\n'),
        (
            b'                say("%s: %s" % (name or "project", reason), sys.stderr)\n'
            b'            status = 1\n'
            b'            continue\n'
            b'        if args.json:\n'
            b'            if not args.print:\n'
            b'                save_snapshot(home, snapshot)\n',
            b'                say("%s: %s" % (name or "project", reason), sys.stderr)\n'
            b'            status = 1\n'
            b'            continue\n'
            b'        snapshot = make_snapshot(project, load_status(home, project.name), home=home, schema=args.format)\n'
            b'        if args.json:\n'
            b'            if not args.print:\n'
            b'                save_snapshot(home, snapshot)\n'),
    ),
    'commands.py': (
        (
            b'        return path.is_file() and not self.h.secret_path(path, self.root)\n'
            b'\n'
            b'\n'
            b'def route_stage(stage, command, checkout, home, h):\n'
            b'    """Use the snapshot\'s layout when a checkout is known; otherwise keep the explicit key."""\n'
            b'    if checkout is None:\n'
            b'        return stage\n'
            b'    tree, _ = h.companion("snapshot02").default_tree(checkout, {"repos": {}}, h)\n'
            b'    layout = h.snapshot_layout(checkout, h.load_status(home, checkout.name), tree)\n'
            b'    if layout is h.CURRENT_LAYOUT:\n'
            b'        return h.canonical_stage(stage)\n'
            b'    if layout is h.LEGACY_LAYOUT and stage in h.STAGE_KEYS:\n',
            b'        return path.is_file() and not self.h.secret_path(path, self.root)\n'
            b'\n'
            b'\n'
            b'def route_stage(stage, command, checkout, h):\n'
            b'    """Use the source layout, not a guessed approval scope, when a checkout is known."""\n'
            b'    if checkout is None:\n'
            b'        return stage\n'
            b'    layout = h.source_layout(checkout)\n'
            b'    if layout is h.CURRENT_LAYOUT:\n'
            b'        return h.canonical_stage(stage)\n'
            b'    if layout is h.LEGACY_LAYOUT and stage in h.STAGE_KEYS:\n'),
        (
            b'        if command == "propose" and args.source_file and checkout is None:\n'
            b'            raise CommandLine("--source-file needs the project\'s checkout on this device, to check the file\'s path: " + reason)\n'
            b'        args = argparse.Namespace(**vars(args))\n'
            b'        args.stage = route_stage(args.stage, command, checkout, home, h)\n'
            b'    request = write_request(args, names[0], home, env, h, place.url, checkout) if command in WRITES else None\n'
            b'    asks_checkpoint = request is not None and request[2].get("asks") == "checkpoint"\n'
            b'    reaches = not (command == "outbox" and not args.send)\n',
            b'        if command == "propose" and args.source_file and checkout is None:\n'
            b'            raise CommandLine("--source-file needs the project\'s checkout on this device, to check the file\'s path: " + reason)\n'
            b'        args = argparse.Namespace(**vars(args))\n'
            b'        args.stage = route_stage(args.stage, command, checkout, h)\n'
            b'    request = write_request(args, names[0], home, env, h, place.url, checkout) if command in WRITES else None\n'
            b'    asks_checkpoint = request is not None and request[2].get("asks") == "checkpoint"\n'
            b'    reaches = not (command == "outbox" and not args.send)\n'),
    ),
}
for _name, _pairs in REVIEW_FOLLOWUP.items():
    REVIEWED_STAGE_KEYS[_name] = _pairs + REVIEWED_STAGE_KEYS[_name]

# Final review: reverse the exact review follow-up changes first.
FINAL_REVIEW = {
    'hub.py': (
        (
            b'\n'
            b'def snapshot_layout(project, status, tree, *, fallback=LEGACY_LAYOUT):\n'
            b'    """Keep an old snapshot old, including its approval scopes and defaults.\n',
            b'\n'
            b'def snapshot_layout(project, status, tree):\n'
            b'    """Keep an old snapshot old, including its approval scopes and defaults.\n'),
        (
            b'    # Registration of a new project explicitly uses the current stage keys.\n'
            b'    # A first device write may distinguish no evidence from a known legacy layout.\n'
            b'    return next(iter(known)) if known else source_layout(project) or fallback\n'
            b'\n',
            b'    # Registration of a new project explicitly uses the current stage keys.\n'
            b'    return next(iter(known)) if known else source_layout(project) or LEGACY_LAYOUT\n'
            b'\n'),
    ),
    'commands.py': (
        (
            b'    source = entry.get("source") if isinstance(entry, dict) else next(row[2] for row in stage_rows if row[0] == stage)\n'
            b'    extensions = pictures.EXTENSIONS[stage]\n'
            b'    suffix = PurePosixPath(path).suffix.lower()\n'
            b'    if stage == "wireframe":\n'
            b'        pages = h.companion("snapshot03").PAGES\n'
            b'        if suffix in h.MARKDOWN or suffix in pages:\n'
            b'            source = entry.get("screens") if isinstance(entry, dict) else h.SCREEN_SOURCE\n'
            b'            extensions = h.MARKDOWN if suffix in h.MARKDOWN else pages\n'
            b'    if isinstance(entry, dict) and entry.get("skip") is True:\n',
            b'    source = entry.get("source") if isinstance(entry, dict) else next(row[2] for row in stage_rows if row[0] == stage)\n'
            b'    if isinstance(entry, dict) and entry.get("skip") is True:\n'),
        (
            b'        raise CommandLine("%s is not under %s\'s source in the project\'s settings, %s" % (path, stage, source))\n'
            b'    if suffix not in extensions:\n'
            b'        raise CommandLine("%s is not a file that %s\'s picture reads, which ends in %s" %\n'
            b'                          (path, stage, " or ".join(sorted(extensions))))\n'
            b'    if h.secret_path(root.joinpath(*PurePosixPath(path).parts), root):\n'
            b'        raise CommandLine("%s has a name that looks like a secret\'s, so the picture never reads it and the hub does not send it" % path)\n'
            b'    original = h.original_of(PurePosixPath(path), Beside(root, base, extensions, h))\n'
            b'    if original is not None:\n',
            b'        raise CommandLine("%s is not under %s\'s source in the project\'s settings, %s" % (path, stage, source))\n'
            b'    if PurePosixPath(path).suffix.lower() not in pictures.EXTENSIONS[stage]:\n'
            b'        raise CommandLine("%s is not a file that %s\'s picture reads, which ends in %s" %\n'
            b'                          (path, stage, " or ".join(sorted(pictures.EXTENSIONS[stage]))))\n'
            b'    if h.secret_path(root.joinpath(*PurePosixPath(path).parts), root):\n'
            b'        raise CommandLine("%s has a name that looks like a secret\'s, so the picture never reads it and the hub does not send it" % path)\n'
            b'    original = h.original_of(PurePosixPath(path), Beside(root, base, pictures.EXTENSIONS[stage], h))\n'
            b'    if original is not None:\n'),
    ),
    'records.py': (
        (
            b'        raise ValueError("--part must name a part declared in the project settings")\n'
            b'    # Without --repository the device status remains available until the\n'
            b"    # checkout has repository records; use the snapshot's layout for it.\n"
            b'    folder = project.root / ".corthex" / "stages"\n',
            b'        raise ValueError("--part must name a part declared in the project settings")\n'
            b'    # Without --repository the original device status remains available until\n'
            b'    # the checkout actually has repository records. Do not infer from Git.\n'
            b'    folder = project.root / ".corthex" / "stages"\n'),
        (
            b'            raise ValueError("part records need --repository for their first write")\n'
            b'        # A device-only write must not implicitly migrate a legacy snapshot.\n'
            b'        tree, _ = h.companion("snapshot02").default_tree(project, {"repos": {}}, h)\n'
            b'        if h.snapshot_layout(project, h.load_status(home, project.name), tree, fallback=None) is h.LEGACY_LAYOUT:\n'
            b'            raise ValueError(h.MIGRATE_FIRST)\n'
            b'        return None\n',
            b'            raise ValueError("part records need --repository for their first write")\n'
            b'        return None\n'),
    ),
}
for _name, _pairs in FINAL_REVIEW.items():
    REVIEWED_STAGE_KEYS[_name] = _pairs + REVIEWED_STAGE_KEYS[_name]
