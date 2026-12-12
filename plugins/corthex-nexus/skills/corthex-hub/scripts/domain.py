"""Read the English/Korean stage-01 table forms without executing markup."""
import re
import unicodedata

HEADERS = {
    "context": ("context", "컨텍스트"), "type": ("type", "종류"),
    "aggregates": ("aggregates", "애그리거트"),
    "given_by": ("given by", "주는 쪽"), "read_model": ("read model", "읽기 모델", "리드 모델"),
    "command": ("command", "명령", "커맨드"), "aggregate": ("aggregate", "애그리거트"),
    "events": ("events", "사건", "이벤트"), "shows": ("shows", "보여 주는 것"),
    "from": ("from", "어디서"), "to": ("to", "어디로"), "kind": ("kind", "종류"),
    "why": ("why", "까닭"), "data": ("data", "오가는 것", "데이터"),
    "pattern": ("pattern", "패턴"),
    "hotspot": ("hotspot", "핫스팟"), "state": ("state", "상태"),
    "answer": ("answer or next step", "답이나 다음 할 일"),
    "id": ("id",), "term": ("term", "용어"), "status": ("status", "상태"),
    "definition": ("definition", "정의"),
    "lane": ("lane", "흐름"),
}


def word(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", text)).casefold()


def trace_ids(text, h, kind=None):
    return [ident for ident, found, _ in h.picture_ids.find(text) if kind is None or kind == found]


def tables(lines, h):
    index = 0
    fenced = False
    while index < len(lines):
        if re.match(r"^\s*(`{3,}|~{3,})", lines[index]):
            fenced = not fenced
        if fenced or index + 1 >= len(lines) or not h.is_table(lines[index]):
            index += 1
            continue
        divider = h.cells(lines[index + 1])
        if not divider or not all(re.fullmatch(r":?-{3,}:?", x.strip()) for x in divider):
            index += 1
            continue
        header = [h.norm(h.plain(x)) for x in h.cells(lines[index])]
        columns = {key: next((i for i, name in enumerate(header) if name in aliases), None)
                   for key, aliases in HEADERS.items()}
        index += 2
        while index < len(lines) and h.is_table(lines[index]):
            values = h.cells(lines[index])
            yield index + 1, {key: values[col] if col < len(values) else "" for key, col in columns.items() if col is not None}
            index += 1


def partial(checks, h, file, line, why, part):
    row = h.check("picture-partial", "warn", file + ":" + str(line) + ": " + why, stage=getattr(h, "picture_stage", "01-domain"))
    if part:
        row["part"] = part
    checks.append(row)


class BoardWarnings:
    """Keep one incomplete board from crowding other checks out of a snapshot."""
    LIMIT = 50

    def __init__(self, checks, h, part):
        self.checks, self.h, self.part = checks, h, part
        self.counts = {}

    def add(self, rule, where, message, refs=()):
        count = self.counts.get(rule, 0) + 1
        self.counts[rule] = count
        if count <= self.LIMIT:
            row = self.h.check(rule, "warn", where + ": " + message, refs, getattr(self.h, "picture_stage", "01-domain"))
            if self.part:
                row["part"] = self.part
            self.checks.append(row)

    def finish(self, documents):
        omitted = sum(max(0, count - self.LIMIT) for count in self.counts.values())
        if omitted:
            partial(self.checks, self.h, documents[-1][0], 1,
                    "%d additional board warnings exceed the picture's per-rule check limit" % omitted, self.part)


def read_model_state(value, h):
    normalized = h.norm(value)
    if normalized in ("not needed", "필요 없음"):
        return "not_needed"
    return "open" if normalized in h.EMPTY or normalized in ("not drawn", "아직 미정") else "named"


def outcome(value, h):
    # Preserve the original event array (names, not prefixes); describe its
    # relation separately. A mixed cell must not assert either relation.
    cells = [x.strip() for x in value.split(",") if h.plain(x)]
    alternatives = [bool(re.match(r"^(?:or|또는)\s+", x, re.I)) for x in cells]
    if len(cells) < 2:
        return None
    if not any(alternatives):
        return "together"
    if not alternatives[0] and all(alternatives[1:]):
        return "one_of"
    return "mixed"


def policy_trigger(given, h):
    # Only the documented forms are event/time triggers. Keep older prose
    # without a recognizable trigger as text, never infer it from a command.
    result = {"kind": "text", "event": "", "contexts": [], "condition": "", "note": given}
    body = re.match(r"^(?:Policy|정책)\s*:\s*(.*)$", given, re.I)
    if not body:
        return result
    body = body.group(1)
    time = re.match(r"^(?:at\s+|시간\s*:\s*)(.+)$", body, re.I)
    if time:
        result.update(kind="time", note=time.group(1))
        return result
    contexts, note = [], ""
    transaction = re.search(r",\s*(one transaction|한 트랜잭션)\s*$", body, re.I)
    if transaction:
        note = transaction.group(1)
        body = body[:transaction.start()].rstrip()
    condition = re.search(r",\s*(?:if\s+|조건\s*:\s*)(.+)$", body, re.I)
    event_body = body[:condition.start()].rstrip() if condition else body.strip()
    # Also accept the earlier spelling with the note before the condition.
    preceding_note = re.search(r",\s*(one transaction|한 트랜잭션)\s*$", event_body, re.I)
    if preceding_note:
        note = ", ".join(dict.fromkeys(x for x in (preceding_note.group(1), note) if x))
        event_body = event_body[:preceding_note.start()].rstrip()
    # Only a final parenthetical in the event clause names the source
    # context. A CTX ID in a condition is not a trigger context.
    # Older forms can carry a transaction note inside that parenthetical.
    context = re.search(r"\(([^()]*)\)$", event_body)
    if context:
        contexts = trace_ids(context.group(1), h, "context")[:20]
        if contexts:
            extra = context.group(1)
            for ident in contexts:
                extra = extra.replace(ident, "")
            note = ", ".join(dict.fromkeys(x for x in (extra.strip(" ,·"), note) if x))
            event_body = event_body[:context.start()].rstrip()
            result["contexts"] = contexts
    event = re.fullmatch(r"when\s+(.+)|(.+)이면", event_body, re.I)
    if event:
        result.update(kind="event", event=h.plain(event.group(1) or event.group(2), 120),
                      contexts=contexts, condition=h.plain(condition.group(1), 300) if condition else "",
                      note=h.plain(note, 300))
    return result


def aggregate_rules(records, names, h, warnings):
    """Read both the indented list and the old inline named-aggregate form."""
    if not records:
        return []
    pattern = re.compile(r"(?:^|(?<=[.;])\s+)(" +
                         "|".join(re.escape(name) for name in sorted(names, key=len, reverse=True)) +
                         r")\s*:\s*", re.I) if names else None
    rules = []
    for raw, where, inline in records:
        text = h.plain(raw, 1000000)
        starts = list(pattern.finditer(text)) if pattern else []
        # A nested bullet belongs to one aggregate. The older inline form can
        # list several, but a colon after an abbreviation is still prose.
        starts = [match for match in starts if match.start() == 0 or
                  inline and not re.search(r"\b(?:[A-Za-z]\.){2,}$|\b(?:etc|vs|Mr|Mrs|Dr)\.$",
                                           text[max(0, match.start() - 16):match.start()], re.I)]
        if text and (not starts or text[:starts[0].start()].strip()):
            warnings.add("picture-partial", where, "aggregate rule does not start with a known aggregate name")
        for index, match in enumerate(starts):
            aggregate = next((name for name in names if word(name) == word(match.group(1))), match.group(1))
            value = text[match.end():starts[index + 1].start() if index + 1 < len(starts) else len(text)].strip()
            # Each parenthesized source at a sentence end closes one rule.
            # Older text may put the confidence label after its source.
            end = 0
            for source in re.finditer(r"\s*\(([^()]*)\)(?:\.?\s*(\[(?:sure|inferred|guess|확실|추론|추측)\]))?(?:[.;](?=\s|$)|$)", value, re.I):
                clean = value[end:source.start()].strip()
                if source.group(2):
                    clean += " " + source.group(2)
                if h.one_line(clean):
                    rules.append({"aggregate": aggregate, "text": h.one_line(clean, 300),
                                  "source": h.one_line(source.group(1), 300), "where": where})
                end = source.end()
            # Without a source, keep remaining text intact, not guessed sources.
            if h.one_line(value[end:]):
                rules.append({"aggregate": aggregate, "text": h.one_line(value[end:], 300),
                              "source": "", "where": where})
    return rules


def board_checks(picture, warnings, h):
    events = {}
    aggregates, unknown_rules = {}, {}
    for aggregate in picture["aggregates"][:500]:
        aggregates.setdefault(aggregate["context"], []).append(aggregate)
    name_patterns = {}
    for ident, items in aggregates.items():
        names = sorted({item["name"] for item in items if item["name"]}, key=lambda name: (-len(name), name))
        if names:
            # Take the longest name first, then check the suffix separately
            # so a longer name with an inflection cannot fall back to its
            # shorter aggregate prefix.
            name_patterns[ident] = re.compile(r"(?<!\w)(" + "|".join(re.escape(name) for name in names) + ")", re.I)
    unknown = r"\b(?:unknown|not (?:yet )?known|open|tbd)\b"
    unknown_ko = r"(?:미정|모름|정해지지 않|아직\s*(?:정해지지|모르|알려지지))"
    unknown_rule = re.compile(r"\brules?\b.*" + unknown + "|" + unknown + r".*\brules?\b|규칙.*" +
                              unknown_ko + "|" + unknown_ko + r".*규칙", re.I)
    name_suffix = re.compile(r"^(?:[^\w]|$|(?:s|es|(?:에서|에게|으로|부터|까지|이나|이랑|은|는|이|가|의|에|을|를|과|와|로|도|만|들|랑){1,3})(?=[^\w]|$))",
                             re.I)
    for hotspot in picture["hotspots"]:
        if h.norm(hotspot["state"]) in ("answered", "closed", "resolved", "done", "답함", "답변 완료", "닫힘", "해결", "해결됨", "완료"):
            continue
        if unknown_rule.search(hotspot["text"]):
            for ident in hotspot["contexts"]:
                if ident in name_patterns:
                    unknown_rules.setdefault(ident, set()).update(
                        word(match.group(1)) for match in name_patterns[ident].finditer(hotspot["text"])
                        if name_suffix.match(hotspot["text"][match.end():]))
    known_rules = {}
    for context in picture["contexts"]:
        if not context["removed"]:
            events.setdefault(context["id"], set()).update(
                word(event) for row in context["rows"] for event in row["events"] if event)
            known_rules.setdefault(context["id"], set()).update(word(rule["aggregate"]) for rule in context["rules"])
    all_events = set().union(*events.values())
    checked_rules = set()
    for context in picture["contexts"][:200]:
        if context["removed"]:
            continue
        ident = context["id"]
        for row in context["rows"][:200]:
            trigger = row.get("trigger", {})
            if trigger.get("kind") == "event":
                sources = trigger["contexts"] or [ident]
                if not any(word(trigger["event"]) in events.get(source, set()) for source in sources):
                    if not trigger["contexts"] and re.search(r"\([^()]*\)$", trigger["event"]):
                        # Older prose may end in a context name or a note, not
                        # a trace ID. If the entire event name does not match,
                        # preserve that ambiguous prose without inventing a link.
                        row["trigger"] = {"kind": "text", "event": "", "contexts": [],
                                          "condition": "", "note": row["given_by"]}
                    else:
                        warnings.add("board-trigger-unmatched", row["where"],
                                     "policy trigger has no matching event: " + trigger["event"], [ident] if ident else [])
        if ident in checked_rules:
            continue
        checked_rules.add(ident)
        known = known_rules.get(ident, set())
        checked_names = set()
        for aggregate in aggregates.get(ident, []):
            name = aggregate["name"]
            normalized = word(name)
            if aggregate["removed"] or normalized in known or normalized in checked_names:
                continue
            checked_names.add(normalized)
            if normalized in unknown_rules.get(ident, set()):
                continue
            warnings.add("board-rule-missing", aggregate["where"],
                         name + " has no aggregate rule or rules-unknown hotspot", [ident] if ident else [])
    # A timeline-only draft is legitimate before the command step.
    if any(context["rows"] for context in picture["contexts"]):
        unmatched = set()
        for lane in picture.get("timeline", [])[:50]:
            for place in lane["places"]:
                for event in place:
                    name = word(event)
                    if name not in all_events and name not in unmatched:
                        unmatched.add(name)
                        warnings.add("board-event-unmatched", lane["where"],
                                     "timeline event has no command row: " + event)


def parse(documents, checks, h, part):
    picture = {"format": 1, "contexts": [], "aggregates": [], "read_models": [], "dependencies": [], "hotspots": [], "glossary": []}
    warnings = BoardWarnings(checks, h, part)
    pending_rules = []
    for file, text in documents:
        text = h.STRUCK.sub(" ", text)
        lines = text.splitlines()
        rows = list(tables(lines, h))
        glossary, removed, glossary_rows = {}, set(), []
        for line, row in rows:
            ids = trace_ids(row.get("id", ""), h)
            if ids and "status" in row and h.is_removed({"status": row["status"]}):
                removed.update(ids)
            if "term" in row:
                for ident in (x for x in ids if h.picture_ids.kind(x) == "term"):
                    glossary.setdefault(word(h.plain(row["term"], 120)), []).append(ident)
                    glossary_rows.append({"id": ident, "term": h.plain(row["term"], 120),
                        "definition": h.plain(row.get("definition", ""), 300),
                        "context": h.plain(row.get("context", ""), 120), "removed": ident in removed,
                        "where": file + ":" + str(line)})
        for term in glossary_rows:
            term["removed"] = term["id"] in removed
        contexts, positions = {}, []
        current, nearest, context_level = None, None, 0
        rule_lines, in_rules, status, in_header = {}, False, None, True
        header_start = next((index for index, line in enumerate(lines[1:], 2)
                             if line.strip() in ("---", "...")), 0) if lines and lines[0].strip() == "---" else 0
        fenced = False
        for index, line in enumerate(lines, 1):
            if re.match(r"^\s*(`{3,}|~{3,})", line):
                fenced = not fenced
                in_rules = False
            if fenced:
                continue
            if in_header and index > header_start:
                found = re.match(r"^\s*(?:Status|상태)\s*:\s*(.*)", line, re.I)
                if found and status is None:
                    status = h.plain(found.group(1), 300)
                if re.match(r"^#{2,6}\s+", line):
                    in_header = False
            heading = re.match(r"^(#{1,6})\s+(.+)", line)
            if heading:
                in_rules = False
                lead = h.picture_ids.lead(h.plain(heading.group(2), 300))
                if lead and lead[1] == "context":
                    in_header = False
                    ident, _, _, name = lead
                    current = contexts.setdefault(ident, {"id": ident, "name": h.plain(name, 120), "type": "", "purpose": "",
                        "removed": ident in removed, "external": "", "rows": [], "rules": [], "where": file + ":" + str(index)})
                    nearest, context_level = current, len(heading.group(1))
                    positions.append((index, current, nearest))
                elif current and len(heading.group(1)) <= context_level:
                    current = None
                    positions.append((index, None, nearest))
            if current:
                purpose = re.match(r"^\s*(?:Purpose|목적)\s*:\s*(.*)", line, re.I)
                external = re.match(r"^\s*[-*]\s*(?:External systems|바깥 시스템|외부 시스템)\s*:\s*(.*)", line, re.I)
                if purpose:
                    current["purpose"] = h.plain(purpose.group(1), 300)
                if external:
                    current["external"] = h.plain(external.group(1), 300)
                rule = re.match(r"^\s*[-*]\s*(?:Aggregate rules|애그리거트 규칙)\s*:\s*(.*)", line, re.I)
                child = re.match(r"^(?: {2,}|\t)[-*]\s+(.+)", line)
                if rule:
                    in_rules = True
                    rule_lines.setdefault(current["id"], []).append((rule.group(1), file + ":" + str(index), True))
                elif in_rules and child:
                    rule_lines.setdefault(current["id"], []).append((child.group(1), file + ":" + str(index), False))
                elif line.strip():
                    in_rules = False
        if not contexts:
            if text.strip():
                partial(checks, h, file, 1, "document has no context heading", part)
            continue
        if status is not None:
            picture.setdefault("status", status)
        picture["glossary"].extend(glossary_rows)
        aggregate_defs = []
        model_defs = []

        def located(line):
            candidates = [(context, previous) for start, context, previous in positions if start <= line]
            return candidates[-1] if candidates else (None, None)

        def add_terms(target, value, context, where):
            # A TERM ID in parentheses belongs to the name before it, not to
            # the next comma-separated aggregate.
            for name in re.split(r"\s*,\s*|\s*<br\s*/?>\s*", value):
                clean = h.plain(name, 300)
                if not clean or h.norm(clean) in h.EMPTY or h.norm(clean) == "not drawn":
                    continue
                explicit = trace_ids(clean, h, "term")
                for ident in explicit:
                    clean = clean.replace(ident, "")
                clean = h.one_line(re.sub(r"\(\s*\)", "", clean), 120)
                target.append((clean, context, explicit[0] if explicit else None, where))

        for line, row in rows:
            where = file + ":" + str(line)
            if {"context", "type", "aggregates"} <= row.keys():
                for ident in trace_ids(row["context"], h, "context"):
                    context = contexts.get(ident)
                    if context:
                        context["type"] = h.plain(row["type"], 120)
                    add_terms(aggregate_defs, row["aggregates"], ident, where)
            if {"given_by", "read_model", "command", "aggregate", "events"} <= row.keys():
                context, previous = located(line)
                if context is None:
                    partial(checks, h, file, line, "command table is under no context heading", part)
                    context = previous
                    if context is None:
                        context = contexts.setdefault("", {"id": "", "name": "", "type": "", "purpose": "",
                            "removed": False, "external": "", "rows": [], "rules": [], "where": where})
                given = h.plain(row["given_by"], 300)
                events = [h.plain(re.sub(r"^(?:or|또는)\s+", "", x.strip(), flags=re.I), 120)
                          for x in row["events"].split(",") if x.strip()]
                parsed = {"given_by": given, "policy": bool(re.search(r"(?:\bPolicy\s*:|정책\s*:)", given, re.I)),
                    "read_model": h.plain(row["read_model"], 120), "command": h.plain(row["command"], 120),
                    "aggregate": h.plain(row["aggregate"], 120), "events": events[:20], "where": where}
                parsed["read_model_state"] = read_model_state(parsed["read_model"], h)
                relation = outcome(row["events"], h)
                if relation == "mixed":
                    warnings.add("board-events-mixed", where, "event cell mixes together and alternative events",
                                 [context["id"]] if context["id"] else [])
                elif relation:
                    parsed["outcome"] = relation
                if parsed["policy"]:
                    parsed["trigger"] = policy_trigger(given, h)
                context["rows"].append(parsed)
                add_terms(aggregate_defs, row["aggregate"], context["id"], where)
                if parsed["read_model_state"] == "named":
                    add_terms(model_defs, row["read_model"], context["id"], where)
            if {"read_model", "shows"} <= row.keys():
                name = word(h.plain(row["read_model"], 120))
                used = [c for c in contexts.values() if any(r["read_model_state"] == "named" and
                        word(r["read_model"]) == name for r in c["rows"])]
                for context in used:
                    add_terms(model_defs, row["read_model"], context["id"], where)
            if {"from", "to", "kind", "why", "data"} <= row.keys():
                kind = h.plain(row["kind"], 120).casefold()
                picture["dependencies"].append({"from": h.plain(row["from"], 120), "to": h.plain(row["to"], 120),
                    "kind": "call" if kind.startswith(("call", "바로 묻기", "호출")) else "event" if kind.startswith(("event", "사건 알림", "이벤트")) else "",
                    "why": h.plain(row["why"], 300), "data": h.plain(row["data"], 300), "where": where})
                if "pattern" in row:
                    picture["dependencies"][-1]["pattern"] = h.plain(row["pattern"], 300)
            if {"hotspot", "context", "state", "answer"} <= row.keys():
                words = h.plain(row["hotspot"], 300)
                hotspot = {"text": words, "contexts": trace_ids(row["context"], h, "context")[:20],
                    "state": h.plain(row["state"], 120), "answer": h.plain(row["answer"], 300), "where": where}
                number = re.match(r"^(\d+)\s*[.)]?\s+", words)
                if number and int(number.group(1)) > 0:
                    hotspot["number"] = int(number.group(1))
                picture["hotspots"].append(hotspot)
            if {"lane", "events"} <= row.keys():
                places = []
                for place in re.split(r"\s*→\s*", row["events"])[:200]:
                    names = re.split(r",?\s+(?:or|또는)\s+", place)
                    cleaned = [h.plain(x, 120) for x in names if h.plain(x, 120)][:10]
                    if cleaned:
                        places.append(cleaned)
                picture.setdefault("timeline", []).append({"lane": h.plain(row["lane"], 120), "places": places, "where": where})
        for ident, context in contexts.items():
            pending_rules.append((context, rule_lines.get(ident, [])))
        picture["contexts"].extend(contexts.values())
        for target, definitions in (("aggregates", aggregate_defs), ("read_models", model_defs)):
            seen = set()
            for name, context, explicit, where in definitions:
                key = context, word(name)
                if key in seen:
                    continue
                seen.add(key)
                candidates = [explicit] if explicit else glossary.get(word(name), [])
                row = {"name": name, "context": context, "removed": bool(candidates and candidates[0] in removed), "where": where}
                if candidates:
                    row["term"] = candidates[0]
                if len(candidates) != 1:
                    warning = h.check("board-term-missing", "warn", name + " has " + ("multiple" if candidates else "no") + " glossary terms", [context] if context else [], getattr(h, "picture_stage", "01-domain"), {"name": name, "context": context})
                    if part:
                        warning["part"] = part
                    checks.append(warning)
                picture[target].append(row)
    # A picture can contain several files of the same part. Resolve rule
    # labels against every known aggregate in that context, not just the
    # table in the rule's own file. Keep the original where and context copy.
    names_by_context = {}
    for aggregate in picture["aggregates"]:
        names_by_context.setdefault(aggregate["context"], set()).add(aggregate["name"])
    for context, records in pending_rules:
        context["rules"] = aggregate_rules(records, sorted(names_by_context.get(context["id"], set())), h, warnings)
    board_checks(picture, warnings, h)
    warnings.finish(documents)
    for key, limit in (("contexts", 200), ("aggregates", 500), ("read_models", 500), ("dependencies", 500), ("hotspots", 500), ("timeline", 50), ("glossary", 500)):
        if key in picture and len(picture[key]) > limit:
            picture[key] = picture[key][:limit]
            partial(checks, h, documents[-1][0], 1, key + " exceeds its picture limit", part)
    for context in picture["contexts"]:
        if len(context["rows"]) > 200:
            partial(checks, h, context["where"].rsplit(":", 1)[0], 1, "context rows exceed their picture limit", part)
        context["rows"] = context["rows"][:200]
        if len(context["rules"]) > 500:
            partial(checks, h, context["where"].rsplit(":", 1)[0], 1, "aggregate rules exceed their picture limit", part)
        context["rules"] = context["rules"][:500]
    return picture if picture["contexts"] else None
