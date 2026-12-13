"""Exact brief trace and version changes relative to the reviewed 0.9.0 runtime."""

REVIEWED_BRIEF_IDS = {
    "hub.py": tuple((new.encode("utf-8"), old.encode("utf-8")) for new, old in (
        (
            "\n"
            "VERSION = \"0.10.0\"\n"
            "SCHEMA = \"corthex-hub/0.4\"\n",
            "\n"
            "VERSION = \"0.9.0\"\n"
            "SCHEMA = \"corthex-hub/0.4\"\n",
        ),
        (
            "STAGES = (\n"
            "    (\"brief\", \"Product brief\", \"docs/brief/brief.md\", (\"goal\", \"metric\"), True),\n"
            "    (\"domain\", \"Domain discovery\", \"docs/domain/\", (\"context\", \"term\"), True),\n",
            "STAGES = (\n"
            "    (\"brief\", \"Product brief\", \"docs/brief/brief.md\", (), True),\n"
            "    (\"domain\", \"Domain discovery\", \"docs/domain/\", (\"context\", \"term\"), True),\n",
        ),
        (
            "\n"
            "# ID kinds and their default prefixes, in the documented settings order.\n"
            "KINDS = (\n",
            "\n"
            "# ID kinds and their default prefixes, in the order of the stage contract.\n"
            "KINDS = (\n",
        ),
        (
            "    (\"task\", \"TASK\"), (\"test\", \"TC\"), (\"bug\", \"BUG\"), (\"decision\", \"DEC\"), (\"scene\", \"SCENE\"),\n"
            "    (\"goal\", \"GOAL\"), (\"metric\", \"METRIC\"),\n"
            ")\n"
            "BRIEF_KINDS = {\"goal\", \"metric\"}\n"
            "KIND_NAMES = tuple(kind for kind, _ in KINDS)\n",
            "    (\"task\", \"TASK\"), (\"test\", \"TC\"), (\"bug\", \"BUG\"), (\"decision\", \"DEC\"), (\"scene\", \"SCENE\"),\n"
            ")\n"
            "KIND_NAMES = tuple(kind for kind, _ in KINDS)\n",
        ),
        (
            "UPSTREAM = {\n"
            "    \"metric\": (\"goal\",),\n"
            "    \"flow\": (\"requirement\",),\n",
            "UPSTREAM = {\n"
            "    \"flow\": (\"requirement\",),\n",
        ),
        (
            "COPY_TIMES = {\"exported_at\", \"refreshed_at\", \"copied_at\", \"synced_at\", \"refreshed\", \"exported\"}\n"
            "ID_HEADERS = {\"id\", \"key\", \"아이디\", \"키\"}\n"
            "\n",
            "COPY_TIMES = {\"exported_at\", \"refreshed_at\", \"copied_at\", \"synced_at\", \"refreshed\", \"exported\"}\n"
            "ID_HEADERS = {\"id\", \"key\", \"아이디\", \"번호\", \"키\"}\n"
            "\n",
        ),
        (
            "\n"
            "    def __init__(self, ids, include_policy=True, include_brief=False):\n"
            "        ids = ids if isinstance(ids, dict) else {}\n",
            "\n"
            "    def __init__(self, ids, include_policy=True):\n"
            "        ids = ids if isinstance(ids, dict) else {}\n",
        ),
        (
            "                continue\n"
            "            if kind in BRIEF_KINDS and not include_brief:\n"
            "                continue\n"
            "            prefixes, digits = id_format(ids.get(kind), default)\n",
            "                continue\n"
            "            prefixes, digits = id_format(ids.get(kind), default)\n",
        ),
        (
            "                if prefix in self.kind_of:\n"
            "                    # A new default must not take a prefix from an existing custom kind.\n"
            "                    if kind in BRIEF_KINDS and kind not in ids:\n"
            "                        continue\n"
            "                    self.clashes.append((prefix, self.kind_of[prefix], kind))\n",
            "                if prefix in self.kind_of:\n"
            "                    self.clashes.append((prefix, self.kind_of[prefix], kind))\n",
        ),
        (
            "    \"\"\"The index of a table's ID column, from its header, or None.\"\"\"\n"
            "    header = header or ()\n"
            "    for index, name in enumerate(header):\n"
            "        if name in ID_HEADERS:\n"
            "            return index\n"
            "    return next((index for index, name in enumerate(header) if name == \"번호\" or name.endswith(\" id\")), None)\n"
            "\n",
            "    \"\"\"The index of a table's ID column, from its header, or None.\"\"\"\n"
            "    for index, name in enumerate(header or ()):\n"
            "        if name in ID_HEADERS or name.endswith(\" id\"):\n"
            "            return index\n"
            "    return None\n"
            "\n",
        ),
        (
            "    subject = None\n"
            "    declared = scan.ids.whole(meta.get(\"id\", \"\"))\n"
            "    if declared and (declared[1] not in BRIEF_KINDS or declared[1] in src.kinds):\n"
            "        subject = declared[:2]\n"
            "    else:\n",
            "    subject = None\n"
            "    if scan.ids.whole(meta.get(\"id\", \"\")):\n"
            "        subject = scan.ids.whole(meta[\"id\"])[:2]\n"
            "    else:\n",
        ),
        (
            "        if match and (match.end() == len(src.stem) or src.stem[match.end()] in \" _-.\"):\n"
            "            kind = scan.ids.kind_of[match.group(1)]\n"
            "            if kind not in BRIEF_KINDS or kind in src.kinds:\n"
            "                subject = match.group(0), kind\n"
            "    if subject:\n",
            "        if match and (match.end() == len(src.stem) or src.stem[match.end()] in \" _-.\"):\n"
            "            subject = match.group(0), scan.ids.kind_of[match.group(1)]\n"
            "    if subject:\n",
        ),
        (
            "\n"
            "def read_stages(project, scan, problems, policy, brief_ids=None):\n"
            "    stages = {}\n",
            "\n"
            "def read_stages(project, scan, problems, policy):\n"
            "    stages = {}\n",
        ),
        (
            "    settings = settings if isinstance(settings, dict) else {}\n"
            "    standard_ids = scan.ids\n"
            "    for (key, name, default, kinds, readable), source_field in layout.sources():\n"
            "        if brief_ids is not None:\n"
            "            if key == \"brief\":\n"
            "                scan.ids = brief_ids\n"
            "            else:\n"
            "                # Brief is scanned first. Its definitions opt later stages into the new IDs.\n"
            "                if not any(brief_ids.kind(ident) in BRIEF_KINDS for ident in scan.defs):\n"
            "                    scan.ids = standard_ids\n"
            "                brief_ids = None\n"
            "        given = settings.get(key) if isinstance(settings.get(key), dict) else None\n",
            "    settings = settings if isinstance(settings, dict) else {}\n"
            "    for (key, name, default, kinds, readable), source_field in layout.sources():\n"
            "        given = settings.get(key) if isinstance(settings.get(key), dict) else None\n",
        ),
        (
            "            found.append(check(\"screen-not-in-sitemap\", \"warn\", \"%s has a screen definition but is not in the sitemap\" % ident, [ident], scan.layout.screen_docs, {\"id\": ident}))\n"
            "        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items or kind == \"metric\"]\n"
            "        related = scan.links.get(ident, ()) if kind == \"metric\" else near.get(ident, ())\n"
            "        linked = {scan.ids.kind(other) for other in related if not (other in items and is_inactive(items[other]))}\n"
            "        if wanted and not linked.intersection(UPSTREAM[kind]):\n",
            "            found.append(check(\"screen-not-in-sitemap\", \"warn\", \"%s has a screen definition but is not in the sitemap\" % ident, [ident], scan.layout.screen_docs, {\"id\": ident}))\n"
            "        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items]\n"
            "        linked = {scan.ids.kind(other) for other in near.get(ident, ()) if not (other in items and is_inactive(items[other]))}\n"
            "        if wanted and not linked.intersection(UPSTREAM[kind]):\n",
        ),
        (
            "    policy = policy_source(project, layout)\n"
            "    include_policy = policy is not None or (isinstance(configured, dict) and \"policy\" in configured)\n"
            "    brief_configured = not layout.legacy and isinstance(configured, dict) and bool(BRIEF_KINDS & configured.keys())\n"
            "    ids = IdFormat(configured, include_policy=include_policy, include_brief=brief_configured)\n"
            "    brief_ids = (IdFormat(configured, include_policy=include_policy, include_brief=True)\n"
            "                 if not layout.legacy and not brief_configured else None)\n"
            "    scan = Scan(ids, layout)\n",
            "    policy = policy_source(project, layout)\n"
            "    ids = IdFormat(configured, include_policy=policy is not None or\n"
            "                   (isinstance(configured, dict) and \"policy\" in configured))\n"
            "    scan = Scan(ids, layout)\n",
        ),
        (
            "        problems.append(check(\"cycle-invalid\", \"warn\", \"Invalid cycle; treating the project as a project cycle\"))\n"
            "    stages = read_stages(project, scan, problems, policy, brief_ids)\n"
            "    items = build_items(scan)\n",
            "        problems.append(check(\"cycle-invalid\", \"warn\", \"Invalid cycle; treating the project as a project cycle\"))\n"
            "    stages = read_stages(project, scan, problems, policy)\n"
            "    items = build_items(scan)\n",
        ),
        (
            "            stages[\"wireframe\"][\"items\"] = sum(1 for item in items.values() if item[\"stage\"] == \"wireframe\")\n"
            "    checks = problems + item_checks(scan, items, stages) + apply_status(stages, status, scan.ids)\n"
            "    checks.sort(key=lambda c: (LEVELS.index(c[\"level\"]), layout.keys.index(c[\"stage\"]) if c.get(\"stage\") in layout.keys else 99))\n",
            "            stages[\"wireframe\"][\"items\"] = sum(1 for item in items.values() if item[\"stage\"] == \"wireframe\")\n"
            "    checks = problems + item_checks(scan, items, stages) + apply_status(stages, status, ids)\n"
            "    checks.sort(key=lambda c: (LEVELS.index(c[\"level\"]), layout.keys.index(c[\"stage\"]) if c.get(\"stage\") in layout.keys else 99))\n",
        ),
        (
            "        },\n"
            "        \"ids\": dict(sorted(scan.ids.kind_of.items())),\n"
            "        \"repos\": repos,\n",
            "        },\n"
            "        \"ids\": dict(sorted(ids.kind_of.items())),\n"
            "        \"repos\": repos,\n",
        ),
    )),
    "snapshot02.py": tuple((new.encode("utf-8"), old.encode("utf-8")) for new, old in (
        (
            "    # Use the same policy activation as the item scan.\n"
            "    snapshot_kinds = set(snapshot[\"ids\"].values())\n"
            "    h.picture_ids = h.IdFormat(project.settings.get(\"ids\"), include_policy=\"policy\" in snapshot_kinds,\n"
            "                               include_brief=bool({\"goal\", \"metric\"} & snapshot_kinds))\n"
            "    checks = []\n",
            "    # Use the same policy activation as the item scan.\n"
            "    h.picture_ids = h.IdFormat(project.settings.get(\"ids\"), include_policy=\"policy\" in snapshot[\"ids\"].values())\n"
            "    checks = []\n",
        ),
    )),
    "transport.py": tuple((new.encode("utf-8"), old.encode("utf-8")) for new, old in (
        (
            "class Client:\n"
            "    def __init__(self, base, env, version=\"0.10.0\", timeout=30, publisher=None):\n"
            "        parsed = urllib.parse.urlsplit(base)\n",
            "class Client:\n"
            "    def __init__(self, base, env, version=\"0.9.0\", timeout=30, publisher=None):\n"
            "        parsed = urllib.parse.urlsplit(base)\n",
        ),
    )),
}
