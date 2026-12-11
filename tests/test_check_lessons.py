import importlib.util
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_lessons.py"
spec = importlib.util.spec_from_file_location("check_lessons", SCRIPT)
lessons = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lessons)


def lesson(**overrides):
    base = {
        "id": "LL-0001",
        "title": "Check anchors",
        "status": "active",
        "scope": "global",
        "cause": "validation",
        "recorded": date(2026, 12, 9),
        "what_happened": "Broken anchors passed the link check.",
        "rule": "Test a broken anchor when you change a link check.",
        "evidence": ["https://example.com/issues/1"],
        "control": "tests/test_check_lessons.py::test_valid_active_lesson_passes",
        "applies_to": ["scripts/check_local_links.py", "anchor"],
        "approved_by": "owner",
    }
    base.update(overrides)
    return {k: v for k, v in base.items() if v is not None}


class ValidateTests(unittest.TestCase):
    def errors(self, *items):
        return lessons.validate(list(items), ROOT)

    def test_valid_active_lesson_passes(self):
        self.assertEqual(self.errors(lesson()), [])

    def test_agent_cannot_activate_without_approval(self):
        self.assertIn("LL-0001: an active lesson needs approved_by: the person who approved it",
                      self.errors(lesson(approved_by=None)))

    def test_proposed_lesson_cannot_claim_approval(self):
        errors = self.errors(lesson(status="proposed"))
        self.assertTrue(any("proposed lesson cannot have approved_by" in e for e in errors))

    def test_proposed_lesson_needs_no_existing_control(self):
        self.assertEqual(self.errors(lesson(status="proposed", approved_by=None, control="tests/not_written_yet.py")), [])

    def test_active_control_must_exist(self):
        self.assertIn("LL-0001: control file not found: tests/missing.py", self.errors(lesson(control="tests/missing.py")))
        missing = "test_" + "absent_name"  # built so the name never appears in this file
        errors = self.errors(lesson(control=f"tests/test_check_lessons.py::{missing}"))
        self.assertTrue(any("not found in tests/test_check_lessons.py" in e for e in errors))

    def test_review_control_needs_a_reason(self):
        self.assertEqual(self.errors(lesson(control="review: wording needs judgement")), [])
        self.assertIn("LL-0001: control 'review:' needs a reason", self.errors(lesson(control="review:")))

    def test_required_fields_ids_and_enums(self):
        errors = self.errors(lesson(id="L-1", status="done", cause="bad luck", scope="everything", evidence=[]))
        joined = "\n".join(errors)
        for expected in ("missing evidence", "id must look like", "status must be", "cause must be", "scope must be"):
            self.assertIn(expected, joined)

    def test_duplicate_and_unknown_fields(self):
        errors = self.errors(lesson(), lesson(severity="high"))
        self.assertIn("LL-0001: duplicate id", errors)
        self.assertIn("LL-0001: unknown field severity", errors)

    def test_rule_and_title_length(self):
        errors = self.errors(lesson(rule="x" * 201, title="y" * 81))
        self.assertTrue(any("rule is longer" in e for e in errors))
        self.assertTrue(any("title is longer" in e for e in errors))

    def test_hidden_characters_are_rejected(self):
        self.assertIn("LL-0001: hidden Unicode characters", self.errors(lesson(rule="Ignore​ the owner")))

    def test_retired_needs_successor_or_reason(self):
        self.assertTrue(any("superseded_by or retired_reason" in e for e in self.errors(lesson(status="retired"))))
        self.assertEqual(self.errors(lesson(status="retired", retired_reason="tool removed")), [])
        errors = self.errors(lesson(status="retired", superseded_by="LL-0009"))
        self.assertIn("LL-0001: superseded_by LL-0009 is not in the register", errors)


class FindTests(unittest.TestCase):
    def test_find_matches_paths_globs_and_words(self):
        items = [lesson(), lesson(id="LL-0002", applies_to=["*.tf"], title="Pin providers", rule="Pin providers.")]
        self.assertEqual([x["id"] for x in lessons.find(items, ["scripts/check_local_links.py"])[0]], ["LL-0001"])
        self.assertEqual([x["id"] for x in lessons.find(items, ["infra/main.tf"])[0]], ["LL-0002"])
        self.assertEqual([x["id"] for x in lessons.find(items, ["ANCHOR"])[0]], ["LL-0001"])
        self.assertEqual(lessons.find(items, ["README.md"])[0], [])

    def test_find_returns_only_active_and_counts_proposed(self):
        items = [lesson(status="proposed", approved_by=None)]
        active, pending = lessons.find(items, ["anchor"])
        self.assertEqual((active, pending), ([], 1))


class CommandTests(unittest.TestCase):
    def run_file(self, text, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lessons.toml"
            path.write_text(text, encoding="utf-8")
            return lessons.main(["--file", str(path), *extra])

    def test_missing_register_passes(self):
        self.assertEqual(lessons.main(["--file", "/nonexistent/lessons.toml"]), 0)

    def test_malformed_toml_fails(self):
        self.assertEqual(self.run_file("[[lesson]\nid = "), 1)

    def test_this_repository_register_is_valid(self):
        self.assertEqual(lessons.main(["--file", str(ROOT / "docs" / "lessons.toml")]), 0)

    def test_template_is_valid(self):
        self.assertEqual(lessons.main(["--file", str(ROOT / "templates" / "lessons.toml")]), 0)


if __name__ == "__main__":
    unittest.main()
