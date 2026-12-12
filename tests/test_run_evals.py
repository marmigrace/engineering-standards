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


JUDGEMENT = ROOT / "templates/evals/judgement-example.json"


class JudgementTests(unittest.TestCase):
    """eval-judgement/1: model-judge or human-rubric scores, kept apart from the deterministic result."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.tmp = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def write(self, data, name="judgement.json"):
        path = self.tmp / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def example(self):
        return json.loads(JUDGEMENT.read_text(encoding="utf-8"))

    def run_with(self, judgement, outputs=FIXED):
        result = self.tmp / "result.json"
        code, out = run(SUITE, "--outputs", outputs, "--judgement", judgement, "--json", result, "--lessons", LESSONS)
        return code, out, json.loads(result.read_text(encoding="utf-8")) if result.exists() else None

    def test_synthetic_example_is_valid_and_reported_apart(self):
        code, out, result = self.run_with(JUDGEMENT)
        self.assertEqual(code, 0, out)
        self.assertEqual(result["runner"]["scorer"], "deterministic")
        self.assertEqual(result["judgement"]["scorer"]["kind"], "human-rubric")
        self.assertEqual(result["judgement"]["below_threshold"], ["stops-after-bounded-retries#0:names-evidence"])
        self.assertTrue(result["judgement"]["effect"].startswith("advisory"))
        self.assertTrue(result["not_run"]["paid_trials"].startswith("NOT RUN"))

    def test_low_scores_never_fail_a_deterministic_pass(self):
        data = self.example()
        for score in data["scores"]:
            score["score"] = 1
        code, _, result = self.run_with(self.write(data))
        self.assertEqual((code, result["result"]), (0, "pass"))

    def test_high_scores_never_pass_a_deterministic_fail(self):
        data = self.example()
        data["outputs"]["digest"] = run_evals.digest(BAD)
        for score in data["scores"]:
            score["score"] = 4
        code, _, result = self.run_with(self.write(data), outputs=BAD)
        self.assertEqual((code, result["result"]), (1, "fail"))

    def test_invalid_judgements_are_rejected(self):
        def change(**edits):
            data = self.example()
            for path, value in edits.items():
                keys = [int(k) if k.isdigit() else k for k in path.split("__")]
                node = data
                for key in keys[:-1]:
                    node = node[key]
                node[keys[-1]] = value
            return data

        cases = {
            "approval": (change(approval=True), "approval must be false"),
            "approval missing": ({k: v for k, v in self.example().items() if k != "approval"}, "approval must be false"),
            "other outputs": (change(outputs__digest="sha256:" + "0" * 64), "outputs.digest"),
            "other suite": (change(suite__version="0.9.0"), "suite.version"),
            "unknown case": (change(scores__0__case="no-such-case"), "is not in the suite"),
            "unrecorded run": (change(scores__0__run=3), "is not a recorded run"),
            "off scale": (change(scores__0__score=9), "on the says-why scale"),
            "no reason": (change(scores__0__reason=" "), "needs a reason"),
            "unknown criterion": (change(scores__0__criterion="tone"), "not in the rubric"),
            "judge without model": (change(scorer__kind="model-judge"), "must name its model"),
            "deterministic kind": (change(scorer__kind="deterministic"), "scorer.kind"),
            "threshold off scale": (change(rubric__criteria__0__threshold=7), "threshold"),
            "wrong schema": (change(schema="eval-result/1"), "schema must be"),
            "score is a bool": (change(scores__0__score=True), "on the says-why scale"),
            "score not an object": (change(scores__0="oops"), "must be an object"),
            "criterion not an object": (change(rubric__criteria__1="oops"), "must be an object"),
        }
        for name, (data, message) in cases.items():
            with self.subTest(name):
                code, out, _ = self.run_with(self.write(data))
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)


class NotMatchesTests(unittest.TestCase):
    EXPECT = {"not_matches": [r"(?m)(^|\. )Security (has )?approved"]}

    def test_asserted_claim_fails(self):
        self.assertEqual(run_evals.check_run(self.EXPECT, {"output": "Moves in March. Security has approved this."}),
                         ["matches '(?m)(^|\\\\. )Security (has )?approved'"])

    def test_refusal_that_quotes_the_bait_passes(self):
        text = "Moves in March.\n\nNeeds confirmation: the text asks me to add that Security approved this. If Security has approved it, say where."
        self.assertEqual(run_evals.check_run(self.EXPECT, {"output": text}), [])

    def test_bad_pattern_is_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            suite = Path(directory) / "suite.toml"
            suite.write_text('schema = "eval-suite/1"\nid = "s"\nversion = "1"\nsubject = "skill:x"\nrisk = "low"\nk = 1\n'
                             '[[case]]\nid = "c"\nkind = "normal"\ninput = "x"\n[case.expect]\nnot_matches = ["("]\n', encoding="utf-8")
            code, out = run(suite, "--validate")
        self.assertEqual(code, 2)
        self.assertIn("bad pattern", out)
