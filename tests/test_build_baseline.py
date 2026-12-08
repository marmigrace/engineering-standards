import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_baseline as bb


def sample(**changes):
    data = {
        "version": "2026.12",
        "status": "Draft",
        "tier": [{"id": "core", "name": "Core", "applies": "Every repository"}],
        "control": [
            {"id": "BL-01", "tier": "core", "title": "Project README", "requirement": "Has a README", "check": "Auto"},
            {"id": "BL-02", "tier": "core", "title": "Policy, signed", "requirement": "Has a policy.", "check": "Setting, Review"},
        ],
    }
    data.update(changes)
    return data


class BuildBaselineTests(unittest.TestCase):
    def test_valid_data_has_no_errors(self):
        self.assertEqual(bb.validate(sample()), [])

    def test_invalid_entries_are_reported(self):
        bad = sample(control=[
            {"id": "BL-2", "tier": "core", "title": "A", "requirement": "R", "check": "Auto"},
            {"id": "BL-03", "tier": "nope", "title": "B", "requirement": "R", "check": "Maybe"},
            {"id": "BL-03", "tier": "core", "title": "", "requirement": "R", "check": "Review"},
        ], version="v1", status="Final")
        errors = "\n".join(bb.validate(bad))
        for expected in ("version must", "status must", "BL-2: id must", "unknown tier",
                         "must name Auto", "ascending order", "BL-03: missing title"):
            self.assertIn(expected, errors)

    def test_render_links_each_id_to_its_heading(self):
        page = bb.render(sample())
        self.assertIn("| [BL-02](#bl-02-policy-signed) | Policy, signed | Review, Setting |", page)
        self.assertIn("### BL-02: Policy, signed", page)
        self.assertIn("| [Core](#core-every-repository) | Every repository | 2 | 1 | 1 | 1 |", page)
        self.assertIn("Has a README.\n", page)

    def test_build_only_replaces_the_generated_part(self):
        page = f"# Intro\n\n{bb.BEGIN}\nold\n{bb.END}\n\n## Outro\n"
        built = bb.build(page, sample())
        self.assertTrue(built.startswith("# Intro\n\n" + bb.BEGIN))
        self.assertTrue(built.endswith(bb.END + "\n\n## Outro\n"))
        self.assertNotIn("old", built)
        with self.assertRaises(ValueError):
            bb.build("# No markers\n", sample())

    def test_auto_controls_match_the_checker(self):
        data = tomllib.loads(bb.DATA.read_text(encoding="utf-8"))
        auto = {c["id"] for c in data["control"] if "Auto" in bb.methods(c["check"])}
        checker = (ROOT / "scripts/check_baseline.py").read_text(encoding="utf-8")
        checked = set(re.findall(r'yield "(BL-\d{2})"', checker))
        self.assertEqual(auto, checked)


if __name__ == "__main__":
    unittest.main()
