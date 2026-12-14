"""Offline release tests also work in shallow CI checkouts."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import capability_release as release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.manifest = release.catalogue()
        for path in release.FILES:
            dest = self.repo / path
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes((ROOT / path).read_bytes())
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "fixture")
        self.head = self.git("rev-parse", "HEAD")
        self.row = self.manifest["releases"]["2026.12.1"]
        self.row["revision"] = self.head
        # The fixture is local. Later unrelated edits to HEAD need not match a historical digest.
        self.row["files"] = {p: release.sha((self.repo / p).read_bytes()) for p in release.FILES}
        skills = json.loads((self.repo / release.LOCK).read_bytes())["skills"]
        self.row["pilots"] = sorted(k for k, v in skills.items() if v["policy"] == "pilot-docs-only")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def test_select_and_recover(self):
        for version, count in [("2026.12", 2), ("2026.12.1", 5)]:
            self.assertEqual(len(release.catalogue()["releases"][version]["pilots"]), count)
        (self.repo / release.LOCK).write_text("dirty")
        for version, expected in (("2026.12.1", "PASS"), ("2026.12", "BLOCKED"),
                                  ("latest", "BLOCKED"), ("2026.12.1", "PASS")):
            result = release.verify(self.repo, version, self.manifest)
            self.assertEqual(result["result"], expected, result)
            self.assertEqual(result["source_head"], self.head)
            self.assertEqual(result["release"], version)
            self.assertFalse(result["ready"])
        self.assertEqual((self.repo / release.LOCK).read_text(), "dirty")

    def test_wrong_digest_and_metadata(self):
        for path in release.FILES:
            with self.subTest(path=path):
                manifest = copy.deepcopy(self.manifest)
                manifest["releases"]["2026.12.1"]["files"][path] = "sha256:" + "0" * 64
                result = release.verify(self.repo, "2026.12.1", manifest)
                self.assertEqual(result["result"], "BLOCKED")
                self.assertIn("actual", result["reason"])
                self.assertIn(path, result["reason"])
        for key, value in [("files", {"../tool": "bad"}), ("revision", "HEAD"), ("pilots", [])]:
            manifest = copy.deepcopy(self.manifest)
            manifest["releases"]["2026.12.1"][key] = value
            self.assertEqual(release.verify(self.repo, "2026.12.1", manifest)["result"], "BLOCKED")

    def test_cli_missing_source(self):
        run = subprocess.run([sys.executable, str(ROOT / "scripts/capability_release.py"),
                              "--release", "2026.12", "--source", str(self.repo / "missing")],
                             capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(json.loads(run.stdout)["result"], "BLOCKED")
