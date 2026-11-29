"""Exercise the actual replay CLI with synthetic observations, without host actions."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/replay-routes.py"


def route(row_id, action, **conditions):
    return {"id": row_id, "when": conditions, "next": action}


def run_replay(before, after, **observations):
    payload = {
        "before": before,
        "after": after,
        "cases": [
            {"id": case_id, "observation": observation}
            for case_id, observation in observations.items()
        ],
    }
    response = subprocess.run(
        [sys.executable, str(SCRIPT)], input=json.dumps(payload),
        capture_output=True, text=True, check=True,
    )
    return {case["id"]: case for case in json.loads(response.stdout)}


class ReplayTests(unittest.TestCase):
    def test_review_edit_changes_only_new_creation(self):
        unchanged = [
            route("reconcile", "reconcile", prior="uncertain"),
            route("present", "update_if_authorized", lookup="present", prior="clear"),
            route("timeout", "draft_without_submitting", lookup="unknown", prior="clear"),
        ]
        before = unchanged + [
            route("absent", "create_if_authorized", lookup="absent", prior="clear"),
        ]
        after = unchanged + [
            route("review", "request_review", lookup="absent", prior="clear", review="pending"),
        ]
        results = run_replay(
            before, after,
            absent={"lookup": "absent", "prior": "clear", "review": "pending"},
            present={"lookup": "present", "prior": "clear"},
            timeout={"lookup": "unknown", "prior": "clear"},
            interrupted={"lookup": "absent", "prior": "uncertain"},
        )
        self.assertEqual(
            [case for case, result in results.items() if result["changed"]], ["absent"],
        )
        self.assertEqual(results["absent"]["after"]["rows"], ["review"])
        self.assertEqual(results["absent"]["after"]["actions"], ["request_review"])
        self.assertEqual(results["timeout"]["after"]["actions"], ["draft_without_submitting"])
        self.assertEqual(results["interrupted"]["after"]["actions"], ["reconcile"])

    def test_unhandled_observation_and_conflict_have_no_default(self):
        create = route("create", "create", lookup="absent")
        wait = route("wait", "wait", lookup="absent", review="pending")
        results = run_replay(
            [create], [create, wait], missing={"review": "pending"},
            overlap={"lookup": "absent", "review": "pending"},
        )
        self.assertEqual(results["missing"]["after"]["status"], "undefined")
        self.assertEqual(results["missing"]["after"]["actions"], [])
        self.assertEqual(results["overlap"]["after"]["status"], "conflict")
        self.assertEqual(results["overlap"]["after"]["rows"], ["create", "wait"])


if __name__ == "__main__":
    unittest.main()
