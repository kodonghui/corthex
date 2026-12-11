"""Compare a source-derived screen inventory with the actual evidence. Read-only."""
import argparse
import json
import sys
from pathlib import Path

LEGACY_STAGES = ("01-domain", "02-prd", "03-user-flow", "04-functional-spec",
          "05-erd", "06-api", "07-sitemap", "08-screen-states")
STAGES = ("brief", "domain", "requirements", "user-flow", "service-flow", "wireframe", "functional-spec", "erd", "api", "integration")
DEVELOPMENT_STAGES = ("mockup", "wbs")
LEGACY_DEVELOPMENT_STAGES = ("09-mockup", "10-wbs")
KINDS = ("term", "field", "action", "transition", "response", "state", "route")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def keyed(rows, label):
    if not isinstance(rows, list):
        raise ValueError("%s rows must be a list" % label)
    result = {}
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not nonempty(row.get("key")):
            raise ValueError("%s row %d needs a nonempty key" % (label, number))
        if row["key"] in result:
            raise ValueError("duplicate row key at %s row %d" % (label, number))
        result[row["key"]] = row
    return result


def compare(expected, observed, development=False):
    if not isinstance(expected, dict) or not isinstance(observed, dict):
        raise ValueError("both inventories must be JSON objects")
    sources = expected.get("sources")
    actual_sources = observed.get("sources")
    if not isinstance(sources, dict) or not isinstance(actual_sources, dict):
        raise ValueError("both inventories need a sources object")
    # Keep both old screen receipts and the old PRD receipt in an old-key
    # inventory. They are not equivalent to the new merged/split approvals.
    old = set(LEGACY_STAGES + LEGACY_DEVELOPMENT_STAGES)
    new = set(STAGES + DEVELOPMENT_STAGES)
    keys = set(sources) | set(actual_sources)
    if keys & old and keys & new:
        raise ValueError("mixed stage layouts in inventories; reconcile the original receipts first")
    required = ((LEGACY_STAGES + (LEGACY_DEVELOPMENT_STAGES if development else ())) if keys & old
                else (STAGES + (DEVELOPMENT_STAGES if development else ())))
    issues = []
    for stage in required:
        record = sources.get(stage)
        if not isinstance(record, dict):
            issues.append("missing input: " + stage)
            continue
        status = record.get("status")
        if status == "read":
            if not all(nonempty(record.get(name)) for name in ("where", "revision", "checkpoint")):
                issues.append("input needs location, revision and checkpoint: " + stage)
        elif status in ("skipped", "inapplicable"):
            if not nonempty(record.get("reason")):
                issues.append("input needs skip reason: " + stage)
        else:
            issues.append("input not established: " + stage)
        if actual_sources.get(stage) != record:
            issues.append("input evidence differs or is stale: " + stage)
    wanted = keyed(expected.get("rows"), "expected")
    got = keyed(observed.get("rows"), "observed")
    if not wanted:
        issues.append("no expected screen items")
    counts = {kind: [0, 0] for kind in KINDS}
    for number, (key, row) in enumerate(wanted.items(), 1):
        kind = row.get("kind")
        applicable = row.get("applicable", True)
        if kind not in KINDS or not isinstance(applicable, bool):
            raise ValueError("expected row %d has invalid kind or applicability" % number)
        if not nonempty(row.get("source")) or not nonempty(row.get("expected")):
            raise ValueError("expected row %d needs a source and expectation" % number)
        if applicable:
            counts[kind][1] += 1
        actual = got.get(key)
        if actual is None:
            issues.append("missing coverage: %r" % key)
            continue
        has_evidence = nonempty(actual.get("evidence"))
        if not has_evidence:
            issues.append("no evidence: %r" % key)
        if actual.get("result") == ("not applicable" if applicable else "pass"):
            issues.append("applicability differs: %r" % key)
        elif actual.get("result") != ("pass" if applicable else "not applicable"):
            issues.append("not passed: %r" % key)
        elif applicable and has_evidence:
            counts[kind][0] += 1
    for key in sorted(got.keys() - wanted.keys()):
        issues.append("unexpected coverage: %r" % key)
    if wanted and not any(total for _, total in counts.values()):
        issues.append("no applicable screen items")
    return counts, issues


def read(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true", help="also require mockup and WBS inputs")
    parser.add_argument("expected", help="source inventory and expected rows JSON")
    parser.add_argument("observed", help="actual source revisions and observed rows JSON")
    opts = parser.parse_args(argv)
    try:
        counts, issues = compare(read(opts.expected), read(opts.observed), opts.development)
    except (OSError, UnicodeError, RecursionError, TypeError) as error:
        print("Could not check inventories: %s" % type(error).__name__, file=sys.stderr)
        return 2
    except ValueError as error:
        # Structural errors above give row positions, not user-supplied values.
        print("Invalid inventories: %s" % error, file=sys.stderr)
        return 2
    for kind, (passed, total) in counts.items():
        print("%s: %d/%d applicable rows passed" % (kind, passed, total))
    print("Row totals are not distinct screen-type or API-operation counts; count those from the source inventory.")
    for issue in issues:
        print(issue)
    print("Incomplete" if issues else "Declared inventory covered; semantic review still required")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
