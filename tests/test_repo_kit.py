"""The kit in templates/repo passes its own check command when copied as its README says."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "templates/repo"
README = """# Demo

**Status:** Active. A scratch repository.

## Getting started

Run the check.

## Contributing

Raise an issue first.

## Licence

All rights reserved.
"""


class RepoKitTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        shutil.copytree(KIT, self.repo, dirs_exist_ok=True)
        (self.repo / ".claude").mkdir()
        (self.repo / "claude-settings.json").rename(self.repo / ".claude/settings.json")
        (self.repo / "scripts").mkdir()
        listed = re.findall(r"`(scripts/\w+\.py)`", (KIT / "README.md").read_text(encoding="utf-8"))
        for name in (*listed, "SECURITY.md", ".gitignore", ".github/PULL_REQUEST_TEMPLATE.md"):
            shutil.copy(ROOT / name, self.repo / name)
        (self.repo / "README.md").write_text(README, encoding="utf-8")
        self.git("init", "-q")

    def git(self, *arguments):
        subprocess.run(["git", *arguments], cwd=self.repo, check=True)

    def check(self):
        self.git("add", "-A", "-f")
        return subprocess.run(
            [sys.executable, "scripts/check.py"], cwd=self.repo, capture_output=True, text=True
        )

    def test_a_fresh_copy_passes(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_deliberate_mistakes_are_caught(self):
        (self.repo / ".env.prod").write_text("A=1\n", encoding="utf-8")
        (self.repo / ".github/workflows/bad.yml").write_text(
            "name: bad\non: push\npermissions: write-all\njobs:\n  a:\n    runs-on: ubuntu-latest\n"
            "    steps:\n      - uses: actions/checkout@v4\n",
            encoding="utf-8",
        )
        result = self.check()
        self.assertEqual(result.returncode, 1)
        for rule in ("BL-06", "BL-07", "BL-08"):
            self.assertIn(rule, result.stdout)


if __name__ == "__main__":
    unittest.main()
