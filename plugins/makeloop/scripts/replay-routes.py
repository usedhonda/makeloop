#!/usr/bin/env python3
"""Compare two draft routing tables against identical observations. No actions run."""

import json
import sys


def decide(rows, observation):
    matches = [
        row for row in rows
        if all(key in observation and observation[key] == value
               for key, value in row["when"].items())
    ]
    actions = sorted({row["next"] for row in matches})
    status = "matched" if len(actions) == 1 else "conflict" if actions else "undefined"
    return {"status": status, "rows": [row["id"] for row in matches], "actions": actions}


def validate_entries(entries, mapping_key, *, route_table=False):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected a nonempty list")
    seen = set()
    for entry in entries:
        entry_id = entry["id"]
        values = entry[mapping_key]
        if not isinstance(entry_id, str) or not entry_id.strip() or entry_id in seen:
            raise ValueError("Expected a unique nonempty ID")
        if not isinstance(values, dict) or not all(isinstance(v, str) for v in values.values()):
            raise ValueError("Expected a map of string observations")
        if route_table and (not isinstance(entry["next"], str) or not entry["next"].strip()):
            raise ValueError("Expected a next-action label")
        seen.add(entry_id)


def replay(payload):
    validate_entries(payload["before"], "when", route_table=True)
    validate_entries(payload["after"], "when", route_table=True)
    validate_entries(payload["cases"], "observation")
    results = []
    for case in payload["cases"]:
        before = decide(payload["before"], case["observation"])
        after = decide(payload["after"], case["observation"])
        results.append({
            "id": case["id"],
            "before": before,
            "after": after,
            "changed": before["actions"] != after["actions"],
        })
    return results


def main():
    try:
        result = replay(json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, AttributeError):
        print("Invalid replay input; check the route and observation format.", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
