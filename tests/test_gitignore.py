import subprocess
import tempfile
import unittest
from pathlib import Path


class GitignoreTests(unittest.TestCase):
    def test_infrastructure_outputs_are_ignored_but_lockfile_is_not(self):
        source = Path(__file__).resolve().parents[1] / ".gitignore"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / ".gitignore").write_text(source.read_text(), encoding="utf-8")
            for path in (".terraform/provider", ".terragrunt-cache/module",
                         "terraform.tfstate", "terraform.tfstate.backup", "change.tfplan"):
                result = subprocess.run(["git", "check-ignore", "-q", path], cwd=root)
                self.assertEqual(result.returncode, 0, path)
            result = subprocess.run(["git", "check-ignore", "-q", ".terraform.lock.hcl"], cwd=root)
            self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
