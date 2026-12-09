import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_local_links import missing_links, self_url_pattern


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

    def test_links_in_nested_list_items_are_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "README.md"
            source.write_text(
                "- item\n    - nested [bad](missing1.md)\n\n    continued [bad](missing2.md)\n"
                "\nParagraph\n\n    [code](missing3.md)\n",
                encoding="utf-8",
            )
            self.assertEqual(list(missing_links(source)), [(2, "missing1.md"), (4, "missing2.md")])

    def test_outer_link_of_an_image_link_is_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "img.png").write_text("", encoding="utf-8")
            source = root / "README.md"
            source.write_text("[![alt](img.png)](missing.md)\n[![alt](img.png)](img.png)\n", encoding="utf-8")
            self.assertEqual(list(missing_links(source)), [(1, "missing.md")])

    def test_own_github_urls_are_checked_against_the_working_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            (root / "scripts" / "check.py").write_text("", encoding="utf-8")
            base = "https://github.com/owner/repo"
            source = root / "README.md"
            source.write_text(
                f"[Good]({base}/blob/main/scripts/check.py#L1)\n[Dir]({base}/tree/main/scripts)\n"
                f"[Missing]({base}/blob/main/scripts/gone.py)\n[Other](https://github.com/owner/other/blob/main/x.md)\n",
                encoding="utf-8",
            )
            pattern = self_url_pattern("git@github.com:owner/repo.git")
            self.assertEqual(list(missing_links(source, root, pattern)), [(3, f"{base}/blob/main/scripts/gone.py")])
            self.assertEqual(list(missing_links(source)), [])

    def test_self_url_pattern_ignores_non_github_remotes(self):
        self.assertIsNone(self_url_pattern("https://example.com/owner/repo.git"))
        self.assertIsNotNone(self_url_pattern("https://github.com/owner/repo\n"))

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
