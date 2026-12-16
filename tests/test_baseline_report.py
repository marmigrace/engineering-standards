import datetime
import io
import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import baseline_report as report  # noqa: E402

TIERS = tomllib.loads((ROOT / "docs/baseline/controls.toml").read_text(encoding="utf-8"))["tier"]


def make_repo(root, files):
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


BAD = {
    "README.md": "# Bad\n",
    ".github/workflows/ci.yml": "on: push\njobs:\n  t:\n    steps:\n      - uses: actions/checkout@v4\n",
}


class TierTests(unittest.TestCase):
    def test_core_is_always_included(self):
        self.assertEqual(report.select_tiers("", TIERS), ["core"])
        self.assertEqual(report.select_tiers("ai", TIERS), ["core", "ai"])

    def test_names_ids_and_all(self):
        self.assertEqual(report.select_tiers("Operations, CLOUD", TIERS), ["core", "cloud", "ops"])
        self.assertEqual(report.select_tiers("all", TIERS), [t["id"] for t in TIERS])

    def test_unknown_tier_is_rejected(self):
        with self.assertRaises(report.InputError):
            report.select_tiers("core,mobile", TIERS)


class FormatTests(unittest.TestCase):
    def test_annotation_has_file_line_and_escapes(self):
        self.assertEqual(
            report.annotation("BL-08", ".github/workflows/ci.yml:5", "50% off\nnow"),
            "::error file=.github/workflows/ci.yml,title=BL-08,line=5::BL-08 50%25 off%0Anow",
        )
        self.assertEqual(report.annotation("BL-11", ".editorconfig", "missing"),
                         "::error file=.editorconfig,title=BL-11::BL-11 missing")

    def test_report_only_controls_are_warnings(self):
        self.assertTrue(report.annotation("BL-62", "a.yml:3", "GA-04").startswith("::warning "))
        self.assertTrue(report.annotation("BL-07", "a.yml:3", "x").startswith("::error "))

    def test_cell_makes_relative_links_absolute(self):
        self.assertEqual(
            report.cell("see [FinOps](../cloud/finops.md#ai) | [x](https://a.example/b)"),
            f"see [FinOps]({report.DOCS_URL}docs/cloud/finops.md#ai) \\| [x](https://a.example/b)",
        )


class RunTests(unittest.TestCase):
    def run_report(self, files, *args, actions=True):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            make_repo(root, files)
            summary, outputs = Path(directory) / "summary.md", Path(directory) / "outputs.txt"
            env = {"GITHUB_STEP_SUMMARY": str(summary), "GITHUB_OUTPUT": str(outputs)}
            if actions:
                env["GITHUB_ACTIONS"] = "true"
            stdout = io.StringIO()
            # Legacy exception lines stop counting on a fixed date; these tests are about today's behaviour.
            with redirect_stdout(stdout), mock.patch.object(report.check_baseline, "LEGACY_FAILS_FROM", datetime.date.max):
                code = report.main(["--path", str(root), *args], env)
            text = summary.read_text(encoding="utf-8") if summary.exists() else ""
            values = dict(line.split("=", 1) for line in outputs.read_text().splitlines()) if outputs.exists() else {}
            return code, stdout.getvalue(), text, values

    def test_findings_fail_with_annotations_summary_and_outputs(self):
        code, out, summary, values = self.run_report(BAD)
        self.assertEqual(code, 1)
        self.assertIn("::error file=.github/workflows/ci.yml,title=BL-08,line=5::", out)
        self.assertIn("| BL-08 Actions pinned to SHAs | `.github/workflows/ci.yml:5` |", summary)
        self.assertEqual(values["result"], "fail")
        self.assertGreater(int(values["findings"]), 5)
        self.assertEqual(values["tiers"], "core")

    def test_no_fail_reports_but_exits_zero(self):
        code, _, _, values = self.run_report(BAD, "--no-fail")
        self.assertEqual((code, values["result"]), (0, "fail"))

    def test_this_repository_passes_every_tier(self):
        stdout = io.StringIO()
        with tempfile.TemporaryDirectory() as directory:
            outputs = Path(directory) / "out.txt"
            with redirect_stdout(stdout):
                code = report.main(["--path", str(ROOT), "--tiers", "all"], {"GITHUB_OUTPUT": str(outputs)})
            self.assertIn("result=pass", outputs.read_text())
        self.assertEqual(code, 0)

    def test_summary_lists_manual_controls_for_selected_tiers_only(self):
        _, _, summary, _ = self.run_report(BAD, "--tiers", "ai", "--no-fail")
        self.assertIn("BL-41 Pinned model IDs", summary)
        self.assertIn("BL-13 Protected default branch", summary)
        self.assertNotIn("BL-30", summary)

    def test_exception_hides_finding_and_manual_item(self):
        files = {**BAD, ".github/baseline-exceptions.txt": "BL-08: demo\nBL-13: no branch rules on this plan\n"}
        _, out, summary, values = self.run_report(files, "--no-fail")
        self.assertNotIn("BL-08", out)
        self.assertNotIn("BL-13 Protected", summary)
        self.assertEqual(values["exceptions"], "BL-08,BL-13")

    def test_mixed_controls_keep_their_manual_part(self):
        # BL-04 is "Auto (command exists), Review (CI uses it ...)": the Review part must be listed.
        _, _, summary, _ = self.run_report(BAD, "--no-fail")
        self.assertIn("**BL-04 ", summary)
        self.assertIn("Its automated part is checked above.", summary)
        controls = tomllib.loads((ROOT / "docs/baseline/controls.toml").read_text(encoding="utf-8"))["control"]
        mixed = [c["id"] for c in controls if c["tier"] == "core" and "Auto" in c["check"]
                 and ("Review" in c["check"] or "Setting" in c["check"])]
        self.assertGreater(len(mixed), 3)
        for control in mixed:
            self.assertIn(f"**{control} ", summary)

    def test_passing_automated_checks_are_not_called_conformance(self):
        stdout = io.StringIO()
        with tempfile.TemporaryDirectory() as directory:
            summary = Path(directory) / "summary.md"
            with redirect_stdout(stdout):
                report.main(["--path", str(ROOT)], {"GITHUB_STEP_SUMMARY": str(summary)})
            heading = summary.read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("automated checks passed", heading)
        self.assertIn("need a person", heading)

    def test_json_report_gives_a_result_per_method(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "report.json"
            files = {**BAD, ".github/baseline-exceptions.txt": "BL-13: no branch rules on this plan\n"}
            self.run_report(files, "--no-fail", "--json", str(out))
            data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], "baseline-report/1")
        self.assertEqual(data["automated_result"], "fail")
        self.assertEqual(data["conformance"], "not met")
        by_id = {c["id"]: c for c in data["controls"]}
        self.assertEqual(by_id["BL-08"]["result"], {"Auto": "FAIL"})
        self.assertEqual(by_id["BL-04"]["result"]["Review"], "NOT RUN")
        self.assertEqual(set(by_id["BL-13"]["result"].values()), {"APPROVED EXCEPTION"})
        self.assertEqual(data["exceptions"][0]["owner"], None)
        self.assertEqual(data["exception_findings"][0]["rule"], "BL-00L")
        self.assertNotIn("BL-41", by_id)

    def test_local_run_prints_plain_lines(self):
        _, out, _, _ = self.run_report(BAD, "--no-fail", actions=False)
        self.assertIn("BL-08 .github/workflows/ci.yml:5: action not pinned", out)

    def test_bad_input_exits_two(self):
        code, out, _, _ = self.run_report(BAD, "--tiers", "mobile")
        self.assertEqual(code, 2)
        self.assertIn("unknown tier", out)
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()) as buffer:
            self.assertEqual(report.main(["--path", directory], {}), 2)
        self.assertIn("not inside a Git repository", buffer.getvalue())

    def test_unknown_tier_writes_a_blocked_report(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "report.json"
            code, out_text, _, values = self.run_report(BAD, "--tiers", "mobile", "--json", str(out))
            data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(code, 2)
        self.assertIn("BLOCKED", out_text)
        self.assertEqual(values["result"], "blocked")
        self.assertEqual(data["automated_result"], "blocked")
        self.assertEqual(data["controls"], [])
        self.assertIn("unknown tier", data["blocked"][0]["message"])

    def test_unreadable_controls_file_is_blocked(self):
        code, out, _, _ = self.run_report(BAD, "--controls", "/no/such/controls.toml")
        self.assertEqual(code, 2)
        self.assertIn("cannot read the baseline controls", out)

    def test_a_check_that_cannot_run_blocks_its_controls(self):
        files = {**BAD, ".github/workflows/ci.yml": "on: push\n"}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            make_repo(root, files)
            (root / ".github/workflows/ci.yml").write_bytes(b"on: push\n\xff\xfe\n")
            out = Path(directory) / "report.json"
            with redirect_stdout(io.StringIO()):
                code = report.main(["--path", str(root), "--json", str(out)], {})
            data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(code, 1)
        self.assertEqual(data["automated_result"], "blocked")
        by_id = {c["id"]: c for c in data["controls"]}
        for control in ("BL-07", "BL-08", "BL-09"):
            self.assertEqual(by_id[control]["result"]["Auto"], "BLOCKED")
        self.assertEqual(by_id["BL-01"]["result"]["Auto"], "PASS")
        self.assertIn("check_workflows", [b["check"] for b in data["blocked"]])

    def test_report_names_the_standard_it_ran_from(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "report.json"
            with tempfile.TemporaryDirectory() as repo:
                make_repo(Path(repo), BAD)
                env = {"ACTION_REF": "a" * 40, "ACTION_REPOSITORY": "example/standards"}
                with redirect_stdout(io.StringIO()):
                    report.main(["--path", repo, "--no-fail", "--json", str(out)], env)
            data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["standard"], {"repository": "example/standards", "ref": "a" * 40,
                                            "ref_source": "action ref"})
        local = report.standard_source({})
        self.assertEqual(local["repository"], report.PUBLIC_REPOSITORY)
        self.assertIn(local["ref_source"], ("git checkout", "unknown"))


class ActionMetadataTests(unittest.TestCase):
    def test_inputs_match_the_report_script(self):
        action = (ROOT / "action.yml").read_text(encoding="utf-8")
        for name in ("tiers", "exceptions-file", "path", "fail-on-findings"):
            self.assertIn(f"\n  {name}:\n", action)
        for output in ("result", "findings", "exceptions", "tiers"):
            self.assertIn(f"steps.check.outputs.{output}", action)
        self.assertIn("scripts/baseline_report.py", action)
        self.assertIn("ACTION_REF: ${{ github.action_ref }}", action)
        self.assertIn("RESULT: ${{ steps.check.outputs.result }}", action)  # the fail step needs == pass
        self.assertNotIn("${{ inputs.", action.split("- name: Check the baseline", 1)[1].split("run: |", 1)[1].split("- name: Fail", 1)[0])


if __name__ == "__main__":
    unittest.main()
