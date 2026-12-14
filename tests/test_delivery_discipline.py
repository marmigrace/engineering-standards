"""Exercise the instruction audit with both conforming and broken fixtures."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("discipline", ROOT / "scripts/check_delivery_discipline.py")
discipline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(discipline)


class DisciplineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.expected = ["four approved rules"]
        self.agents = f"# Project rules\n{discipline.START}\nfour approved rules\n{discipline.END}\n"
        self.put("AGENTS.md", self.agents)
        self.put("CLAUDE.md", "@AGENTS.md\n")
        self.put("GEMINI.md", "@./AGENTS.md\n")
        self.put(".github/copilot-instructions.md", "Read and follow `AGENTS.md`.\n")

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def problems(self):
        return discipline.check(self.root, self.expected)

    def test_valid_files_and_local_additions(self):
        self.put("AGENTS.md", self.agents + "\nKeep our stricter local security rule.\n")
        self.assertEqual(self.problems(), [])

    def test_missing_changed_duplicate_and_reversed_block(self):
        for text in ("# Missing\n", self.agents.replace("four approved rules", "changed"),
                     self.agents * 2, f"{discipline.END}\nrules\n{discipline.START}\n"):
            with self.subTest(text=text):
                self.put("AGENTS.md", text)
                self.assertTrue(self.problems())

    def test_missing_or_unloaded_entry_points(self):
        for file in ("CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"):
            with self.subTest(file=file):
                original = (self.root / file).read_text()
                self.put(file, "# Instructions\n")
                self.assertTrue(any(file in problem for problem in self.problems()))
                self.put(file, original)

    def test_fenced_example_does_not_count(self):
        self.put("GEMINI.md", "```text\n@./AGENTS.md\n```\n")
        self.assertTrue(any("GEMINI.md" in problem for problem in self.problems()))

    def test_fenced_or_commented_block_does_not_count(self):
        for text in ("````markdown\n" + self.agents + "```\n````\n",
                     "<!--\n" + self.agents + "-->\n"):
            with self.subTest(text=text):
                self.put("AGENTS.md", text)
                self.assertTrue(self.problems())

    def test_commented_import_does_not_count(self):
        self.put("CLAUDE.md", "<!--\n@AGENTS.md\n-->\n")
        self.assertTrue(any("CLAUDE.md" in problem for problem in self.problems()))

    def test_missing_file_and_symlink_are_not_passes(self):
        (self.root / "CLAUDE.md").unlink()
        self.assertTrue(self.problems())
        (self.root / "CLAUDE.md").symlink_to(self.root / "AGENTS.md")
        self.assertTrue(any("symbolic link" in problem for problem in self.problems()))

    def test_repository_and_template_agree(self):
        self.assertEqual(discipline.main([]), 0)


if __name__ == "__main__":
    unittest.main()
