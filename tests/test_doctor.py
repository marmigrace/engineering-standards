import datetime
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import doctor  # noqa: E402
from test_check_baseline import GOOD, PR  # noqa: E402

OLD = "1" * 40
NEW = "2" * 40


def workflow(ref):
    return ("name: ci\non: push\npermissions:\n  contents: read\nconcurrency:\n  group: ci\njobs:\n  check:\n"
            "    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n"
            f"      - uses: marmigrace/engineering-standards@{ref} # baseline\n")


def snapshot(root):
    """Every file's path and content hash, to prove the doctor wrote nothing."""
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


class DoctorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "repo"

    def tearDown(self):
        self.directory.cleanup()

    def repo(self, files, base=True):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        for name, text in ({**GOOD, **files} if base else files).items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return self.root

    def run_doctor(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = doctor.main([str(self.root), "--release-ref", NEW, *args])
        return code, out.getvalue()

    def items(self, area):
        found, _ = doctor.diagnose(self.root, ROOT, doctor.baseline_report.DEFAULT_CONTROLS, "core", NEW)
        return [e for e in found if e["area"] == area]

    def test_bare_repository_fails_on_check_command_and_warns_on_pin(self):
        self.repo({"README.md": "# x\n"}, base=False)
        code, out = self.run_doctor()
        self.assertEqual(code, 1)
        self.assertIn("FAIL      check command [BL-04]", out)
        self.assertIn("WARN      baseline pin: no workflow runs the baseline Action", out)

    def test_current_pin_passes(self):
        self.repo({".github/workflows/ci.yml": workflow(NEW)})
        self.assertEqual([e["status"] for e in self.items("baseline pin")], ["PASS"])

    def test_stale_pin_warns_with_the_latest_release(self):
        self.repo({".github/workflows/ci.yml": workflow(OLD)})
        [entry] = self.items("baseline pin")
        self.assertEqual(entry["status"], "WARN")
        self.assertIn(NEW[:12], entry["message"])

    def test_branch_pin_fails(self):
        self.repo({".github/workflows/ci.yml": workflow("main")})
        [entry] = self.items("baseline pin")
        self.assertEqual((entry["status"], entry["control"]), ("FAIL", "BL-08"))

    def test_two_different_pins_fail(self):
        self.repo({".github/workflows/ci.yml": workflow(NEW), ".github/workflows/other.yml": workflow(OLD)})
        self.assertIn("FAIL", [e["status"] for e in self.items("baseline pin")])

    def test_latest_release_unknown_is_not_run(self):
        self.repo({".github/workflows/ci.yml": workflow(OLD)})
        empty = Path(self.directory.name) / "standards"
        subprocess.run(["git", "init", "-q", str(empty)], check=True)
        [entry] = doctor.check_pin(self.root, empty)
        self.assertEqual(entry["status"], "NOT RUN")
        self.assertIn("no baseline-* tags", entry["message"])

    def test_invalid_lock_file_fails(self):
        self.repo({"skills-lock.json": "{not json"})
        code, out = self.run_doctor()
        self.assertEqual(code, 1)
        self.assertIn("FAIL      configuration: skills-lock.json does not parse", out)

    def test_invalid_settings_file_fails(self):
        self.repo({".claude/settings.json": '{"enabledPlugins": }'})
        self.assertIn("FAIL", [e["status"] for e in self.items("configuration")])

    def test_manifest_without_lock_or_toolchain_warns(self):
        self.repo({"package.json": '{"name": "x", "scripts": {"check": "node t.js"}}'})
        self.assertEqual([e["status"] for e in self.items("locks")], ["WARN"])
        self.assertEqual([e["control"] for e in self.items("toolchain")], ["BL-28"])

    def test_lock_and_toolchain_pin_pass(self):
        self.repo({"pyproject.toml": '[project]\nname = "x"\n', "uv.lock": "version = 1\n", ".python-version": "3.12\n"})
        self.assertEqual(self.items("locks"), [])
        self.assertEqual([e["status"] for e in self.items("toolchain")], ["PASS"])

    def test_baseline_finding_fails_with_its_control(self):
        self.repo({}).joinpath("SECURITY.md").unlink()
        entries = self.items("baseline")
        self.assertTrue(any(e["status"] == "FAIL" and e["control"] == "BL-02" for e in entries))

    def test_exception_expiring_soon_warns(self):
        soon = (datetime.date.today() + datetime.timedelta(days=10)).isoformat()
        self.repo({".github/baseline-exceptions.toml":
                   f'[[exception]]\nid = "BL-11"\nreason = "generated"\nowner = "o"\napproved_in = "{PR}"\n'
                   f"expires = {soon}\n"})
        [entry] = self.items("exceptions")
        self.assertEqual((entry["status"], entry["control"]), ("WARN", "BL-11"))

    def test_manual_items_and_settings_are_reported_not_run(self):
        self.repo({})
        found, _ = doctor.diagnose(self.root, ROOT, doctor.baseline_report.DEFAULT_CONTROLS, "core", NEW)
        statuses = {e["area"]: e["status"] for e in found}
        self.assertEqual((statuses["evidence"], statuses["settings"], statuses["dependencies"]),
                         ("NOT RUN", "NOT RUN", "NOT RUN"))

    def test_doctor_changes_nothing(self):
        self.repo({".github/workflows/ci.yml": workflow(OLD), "skills-lock.json": "{not json",
                   "package.json": "{}"})
        before = snapshot(self.root)
        self.run_doctor("--tiers", "all")
        self.assertEqual(snapshot(self.root), before)

    def test_json_report(self):
        self.repo({".github/workflows/ci.yml": workflow(NEW)})
        report = Path(self.directory.name) / "doctor.json"
        code, _ = self.run_doctor("--json", str(report))
        data = json.loads(report.read_text())
        self.assertEqual(data["schema"], "doctor-report/1")
        self.assertEqual(data["result"], "fail" if code else "pass")
        self.assertEqual(sum(data["counts"].values()), len(data["items"]))

    def test_not_a_repository_is_invalid_input(self):
        self.root.mkdir(parents=True)
        code, out = self.run_doctor()
        self.assertEqual(code, 2)
        self.assertIn("not inside a Git repository", out)

    def test_the_standard_itself_is_recognised(self):
        [entry] = doctor.check_pin(ROOT, ROOT)
        self.assertEqual(entry["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
