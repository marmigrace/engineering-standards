import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_traceability as trace  # noqa: E402


class TraceabilityTests(unittest.TestCase):
    def setUp(self):
        self.controls, self.trace = trace.load()
        self.funcs = trace.functions(trace.CHECKER)
        self.checks = trace.checks_tuple(trace.CHECKER)
        self.tests = trace.tests(trace.TESTS)

    def run_problems(self, data):
        return trace.problems(self.controls, data, self.funcs, self.checks, self.tests)

    def entry(self, data, cid):
        return next(e for e in data["trace"] if e["id"] == cid)

    def test_repository_traces_every_auto_control(self):
        self.assertEqual(self.run_problems(self.trace), [])
        self.assertEqual(trace.main([]), 0)

    def test_missing_and_extra_entries(self):
        data = copy.deepcopy(self.trace)
        data["trace"] = [e for e in data["trace"] if e["id"] != "BL-05"]
        data["trace"].append({**self.entry(self.trace, "BL-11"), "id": "BL-13"})
        found = self.run_problems(data)
        self.assertIn("BL-05: Auto control with no traceability entry", found)
        self.assertIn("BL-13: has an entry but is not an Auto control", found)

    def test_checker_must_exist_and_yield_the_control(self):
        data = copy.deepcopy(self.trace)
        self.entry(data, "BL-05")["checker"] = "check_nothing"
        self.entry(data, "BL-06")["checker"] = "check_gitignore"
        found = self.run_problems(data)
        self.assertIn("BL-05: checker 'check_nothing' is not in check_baseline.CHECKS", found)
        self.assertIn("BL-06: checker check_gitignore never yields BL-06", found)

    def test_helper_calls_count(self):
        # BL-08 is yielded by unpinned_uses, which check_workflows calls.
        self.assertTrue(trace.names_control("check_workflows", "BL-08", self.funcs))

    def test_tests_must_exist_and_failing_tests_name_the_control(self):
        data = copy.deepcopy(self.trace)
        self.entry(data, "BL-05")["fails"] = ["test_check_baseline.BaselineTests.test_editorconfig"]
        self.entry(data, "BL-11")["passes"] = ["test_check_baseline.BaselineTests.test_gone"]
        self.entry(data, "BL-12")["limits"] = " "
        found = self.run_problems(data)
        self.assertIn("BL-05: fails test test_check_baseline.BaselineTests.test_editorconfig does not name BL-05", found)
        self.assertIn("BL-11: passes test test_check_baseline.BaselineTests.test_gone does not exist", found)
        self.assertIn("BL-12: no limits", found)

    def test_page_is_built_from_the_data(self):
        self.assertEqual(trace.PAGE.read_text(encoding="utf-8"), trace.render(self.controls, self.trace))


if __name__ == "__main__":
    unittest.main()
