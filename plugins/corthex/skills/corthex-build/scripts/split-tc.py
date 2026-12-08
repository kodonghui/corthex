#!/usr/bin/env python3
"""Print a round-robin assignment of independent QA cases to reserved devices."""

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED = ("id", "case", "steps", "expected")
OPTIONAL = ("setup", "role", "from")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def split_cases(rows, devices):
    if not devices or any(
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]*", device)
        for device in devices
    ):
        raise ValueError("give distinct reserved device IDs")
    # Simulator UUIDs are case-insensitive identifiers of the same device.
    identities = [
        device.lower() if re.fullmatch(
            r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", device
        ) else device
        for device in devices
    ]
    if len(identities) != len(set(identities)):
        raise ValueError("give distinct reserved device IDs")
    if not isinstance(rows, list) or not rows:
        raise ValueError("give a nonempty JSON array of TC rows")
    assignments = [{"device": device, "cases": []} for device in devices]
    seen = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or any(
            key not in row or not isinstance(row[key], str) or not row[key].strip()
            for key in REQUIRED
        ):
            raise ValueError("each row needs nonempty id, case, steps and expected text")
        # Projects may choose their own trace prefixes and digit counts.
        if not re.fullmatch(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]{1,6}", row["id"]) or row["id"] in seen:
            raise ValueError("TC IDs must be valid and unique within this environment")
        seen.add(row["id"])
        if any(key in row and not isinstance(row[key], str) for key in OPTIONAL):
            raise ValueError("optional setup, role and from fields must be text")
        # The tester gets the approved case, not prior results or known-bug answers.
        picked = {key: row[key] for key in REQUIRED + OPTIONAL if key in row}
        assignments[index % len(devices)]["cases"].append(picked)
    return [assignment for assignment in assignments if assignment["cases"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path, help="JSON array exported from the test plan")
    parser.add_argument("--device", action="append", required=True, help="reserved serial or UUID")
    args = parser.parse_args()
    try:
        rows = json.loads(args.cases.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        plan = split_cases(rows, args.device)
    except (OSError, UnicodeError, ValueError, RecursionError):
        # Do not repeat arbitrary input (a case, path or device ID) in an error.
        parser.exit(2, "Invalid case file or device assignment; see --help.\n")
    # ASCII JSON also works on hosts whose stdout is not configured for UTF-8.
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
