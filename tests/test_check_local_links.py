import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_local_links import missing_links


class LocalLinkTests(unittest.TestCase):
    def test_existing_encoded_target_and_missing_image(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a file.md").write_text("", encoding="utf-8")
            source = root / "README.md"
            source.write_text(
                "[Good](a%20file.md#section)\n![Missing](missing.png)\n",
                encoding="utf-8",
            )
            self.assertEqual(list(missing_links(source)), [(2, "missing.png")])

    def test_external_anchors_and_code_are_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "README.md"
            source.write_text(
                "[External](https://example.com/a)\n[Section](#heading)\n"
                "`[Inline](missing.md)`\n```md\n[Code](missing.md)\n```\n"
                "    [Indented](missing.md)\n",
                encoding="utf-8",
            )
            self.assertEqual(list(missing_links(source)), [])

    def test_command_reports_missing_links_in_untracked_markdown(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "README.md").write_text("[Missing](missing.md)\n", encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "scripts" / "check_local_links.py"
            command = [sys.executable, str(script)]
            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("README.md:1: missing missing.md", result.stdout)
            (root / "missing.md").write_text("", encoding="utf-8")
            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
