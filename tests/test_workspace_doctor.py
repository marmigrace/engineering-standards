import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("workspace_doctor", ROOT / "scripts/workspace_doctor.py")
doctor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doctor)


class WorkspaceDoctorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        for target, value in (("shutil.which", "/bin/example"),
                              ("shutil.disk_usage", type("Usage", (), {"free": 4 * 1024 ** 3})())):
            module, attr = target.split(".")
            mock = patch.object(getattr(doctor, module), attr, return_value=value)
            mock.start()
            self.addCleanup(mock.stop)
        environment = patch.dict(doctor.os.environ, {"CODESPACES": "true"}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def by_id(self, report):
        return {row["id"]: row["status"] for row in report["checks"]}

    def test_presence_does_not_certify_environment(self):
        report = doctor.collect(self.root)
        self.assertTrue(report["inventory_ready"])
        self.assertFalse(report["ready"])
        self.assertEqual(self.by_id(report)["repository-authentication"], "NOT RUN")

    def test_missing_tool_fails_inventory(self):
        doctor.shutil.which.return_value = None
        report = doctor.collect(self.root)
        self.assertFalse(report["inventory_ready"])
        self.assertEqual(self.by_id(report)["tool-git"], "FAIL")

    def test_unreadable_storage_is_blocked(self):
        doctor.shutil.disk_usage.side_effect = OSError()
        self.assertEqual(self.by_id(doctor.collect(self.root))["free-storage"], "BLOCKED")

    def test_low_storage_fails(self):
        self.assertEqual(self.by_id(doctor.collect(self.root, min_free_gib=5))["free-storage"], "FAIL")

    def test_codespaces_requires_configuration_and_marker(self):
        self.assertFalse(doctor.collect(self.root, require_codespaces=True)["inventory_ready"])
        (self.root / ".devcontainer.json").write_text("{}")
        report = doctor.collect(self.root, require_codespaces=True)
        self.assertTrue(report["inventory_ready"])
        self.assertEqual(self.by_id(report)["private-port-and-enterprise-policy"], "NOT RUN")
        with patch.dict(doctor.os.environ, {}, clear=True):
            self.assertFalse(doctor.collect(self.root, require_codespaces=True)["inventory_ready"])

    def test_hackathon_profile_does_not_require_azure(self):
        report = doctor.collect(self.root, ["hackathon", "ai"])
        self.assertEqual(report["profiles"], ["core", "application", "ai", "assurance", "documentation"])
        self.assertEqual(self.by_id(report)["profile-azure"], "NOT APPLICABLE")
        self.assertEqual(self.by_id(report)["model-permissions"], "NOT RUN")

    def test_json_and_exit_codes(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(doctor.main([str(self.root), "--json", "--inventory-only"]), 0)
        self.assertFalse(json.loads(output.getvalue())["ready"])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(doctor.main([str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
