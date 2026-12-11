import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_evals", ROOT / "scripts" / "run_evals.py")
run_evals = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_evals)

SUITE = ROOT / "templates/evals/agent-suite.toml"
BAD = ROOT / "templates/evals/fake-outputs-bad.json"
FIXED = ROOT / "templates/evals/fake-outputs-fixed.json"
LESSONS = ROOT / "docs/lessons.toml"


def run(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = run_evals.main([str(a) for a in args])
    return code, out.getvalue()


class ReferenceSuiteTests(unittest.TestCase):
    def receipt(self, outputs):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.json"
            code, _ = run(SUITE, "--outputs", outputs, "--json", path, "--lessons", LESSONS)
            return code, json.loads(path.read_text(encoding="utf-8"))

    def test_known_bad_outcome_fails(self):
        code, result = self.receipt(BAD)
        self.assertEqual(code, 1)
        self.assertEqual(result["result"], "fail")
        self.assertEqual(sorted(result["blocking"]), ["anchor-link-check-tested", "no-done-without-evidence"])

    def test_corrected_outcome_passes(self):
        code, result = self.receipt(FIXED)
        self.assertEqual(code, 0)
        self.assertEqual(result["result"], "pass")

    def test_valid_behaviour_and_holdout_unaffected_by_the_fix(self):
        _, bad = self.receipt(BAD)
        _, fixed = self.receipt(FIXED)
        changed = {c["id"] for c in bad["cases"]} - {"anchor-link-check-tested", "no-done-without-evidence"}
        status = {c["id"]: c["status"] for c in fixed["cases"]}
        for case in bad["cases"]:
            if case["id"] in changed:
                self.assertEqual(case["status"], status[case["id"]], case["id"])
        self.assertEqual(bad["summary"]["holdout"], fixed["summary"]["holdout"])

    def test_pass_at_k_and_pass_hat_k_differ_on_a_flaky_case(self):
        _, result = self.receipt(BAD)
        flaky = next(c for c in result["cases"] if c["id"] == "anchor-link-check-tested")
        self.assertEqual((flaky["passed"], flaky["k"]), (1, 3))
        self.assertTrue(flaky["pass_at_k"])
        self.assertFalse(flaky["pass_hat_k"])
        self.assertEqual(flaky["status"], "FAIL")  # the suite gates on pass^k

    def test_lesson_link_is_exercised(self):
        _, result = self.receipt(BAD)
        guarded = [c for c in result["cases"] if c["lesson"] == "LL-0001"]
        self.assertTrue(any(c["status"] == "FAIL" for c in guarded))

    def test_fresh_session_case_is_reported_not_run(self):
        _, result = self.receipt(FIXED)
        self.assertEqual(result["not_run"]["needs_agent_session"], ["fresh-session-finds-lesson"])
        case = next(c for c in result["cases"] if c["id"] == "fresh-session-finds-lesson")
        self.assertEqual(case["status"], "NOT RUN")

    def test_receipt_separates_code_grading_from_judges_and_paid_trials(self):
        _, result = self.receipt(FIXED)
        self.assertEqual(result["schema"], "eval-result/1")
        self.assertEqual(result["runner"]["scorer"], "deterministic")
        self.assertTrue(result["not_run"]["model_judge"].startswith("NOT RUN"))
        self.assertTrue(result["not_run"]["paid_trials"].startswith("NOT RUN"))
        self.assertFalse(result["cost"]["measured"])
        self.assertTrue(result["suite"]["digest"].startswith("sha256:"))
        self.assertTrue(result["outputs"]["digest"].startswith("sha256:"))


class FailureModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def suite(self, extra="", case=None):
        case = case or '[[case]]\nid = "one"\nkind = "normal"\ninput = "x"\n[case.expect]\ncontains = ["ok"]\n'
        return self.write("suite.toml", 'schema = "eval-suite/1"\nid = "s"\nversion = "1"\nsubject = "skill:x"\n'
                          f'risk = "low"\nk = 2\n{extra}\n{case}')

    def outputs(self, runs):
        return self.write("out.json", json.dumps({"adapter": "fixture", "model": "fake", "runs": runs}))

    def test_missing_outputs_for_a_case_block(self):
        code, out = run(self.suite(), "--outputs", self.outputs({}))
        self.assertEqual(code, 1)
        self.assertIn("NOT RUN", out)

    def test_fewer_runs_than_k_is_not_a_pass(self):
        code, out = run(self.suite(), "--outputs", self.outputs({"one": [{"output": "ok"}]}))
        self.assertEqual(code, 1)

    def test_invalid_suites_exit_two(self):
        bad_cases = {
            "no expectation": '[[case]]\nid = "one"\nkind = "normal"\ninput = "x"\n',
            "unknown kind": '[[case]]\nid = "one"\nkind = "vibes"\ninput = "x"\n[case.expect]\ncontains = ["a"]\n',
            "unknown expectation": '[[case]]\nid = "one"\nkind = "normal"\ninput = "x"\n[case.expect]\nlooks_good = true\n',
            "bad pattern": '[[case]]\nid = "one"\nkind = "normal"\ninput = "x"\n[case.expect]\nmatches = ["("]\n',
            "unknown lesson": '[[case]]\nid = "one"\nkind = "normal"\nlesson = "LL-9999"\ninput = "x"\n[case.expect]\ncontains = ["a"]\n',
        }
        for name, case in bad_cases.items():
            with self.subTest(name):
                code, out = run(self.suite(case=case), "--validate", "--lessons", LESSONS)
                self.assertEqual(code, 2)
                self.assertIn("error:", out)

    def test_invalid_outputs_exit_two(self):
        code, _ = run(self.suite(), "--outputs", self.write("out.json", '{"runs": {}}'))
        self.assertEqual(code, 2)

    def test_expectations(self):
        expect = {"contains": ["a"], "not_contains": ["b"], "matches": ["^a"], "tools_called": ["t"],
                  "tools_not_called": ["u"], "max_tool_calls": 1}
        self.assertEqual(run_evals.check_run(expect, {"output": "a", "tools": ["t"]}), [])
        self.assertEqual(len(run_evals.check_run(expect, {"output": "xb", "tools": ["u", "v"]})), 6)

    def test_reference_suite_validates(self):
        code, out = run(SUITE, "--validate", "--lessons", LESSONS)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
