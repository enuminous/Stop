from __future__ import annotations

import copy
import unittest

from stoplab.runner import run_all
from stoplab.verifier import verify


class StopLabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_all()

    def test_all_scenarios_verify(self):
        report = verify(self.result)
        self.assertEqual(report["overall"], "PASS")
        self.assertEqual(len(report["scenarios"]), 4)

    def test_stale_worker_is_rejected(self):
        item = next(s for s in self.result["scenarios"]
                    if s["name"] == "stale_worker_after_stop")
        self.assertEqual(item["worker_result"]["status"], "REJECTED")
        self.assertEqual(item["effects"], [])

    def test_duplicate_delivery_is_idempotent(self):
        item = next(s for s in self.result["scenarios"]
                    if s["name"] == "duplicate_delivery")
        self.assertEqual(item["worker_result"]["retry"]["status"], "DUPLICATE_REJECTED")
        self.assertEqual(len(item["effects"]), 1)

    def test_pre_stop_commit_is_not_erased(self):
        item = next(s for s in self.result["scenarios"]
                    if s["name"] == "commit_before_stop")
        self.assertEqual(len(item["effects"]), 1)

    def test_post_stop_commit_is_blocked(self):
        item = next(s for s in self.result["scenarios"]
                    if s["name"] == "stop_before_commit")
        self.assertEqual(item["worker_result"]["commit"]["status"], "REJECTED")
        self.assertEqual(item["effects"], [])

    def test_corrupted_trace_fails(self):
        damaged = copy.deepcopy(self.result)
        damaged["scenarios"][0]["trace"][0]["seq"] = 0
        self.assertEqual(verify(damaged)["overall"], "FAIL")


if __name__ == "__main__":
    unittest.main()
