"""The persona file's machine-readable block matches its prose sections."""

import re
import tomllib
import unittest
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / "docs" / "baseline" / "personas.md"


def load():
    text = PAGE.read_text(encoding="utf-8")
    match = re.search(r"```toml\n(.*?)\n```", text, re.S)
    if not match:
        raise AssertionError("personas.md has no ```toml block")
    return text, tomllib.loads(match.group(1))


class PersonaFileTests(unittest.TestCase):
    def test_ids_are_unique(self):
        _, data = load()
        ids = [p["id"] for p in data["persona"]]
        self.assertEqual(len(ids), len(set(ids)), ids)

    def test_every_persona_is_described(self):
        text, data = load()
        prose = text.split("```toml")[0]
        for persona in data["persona"]:
            pid = persona["id"]
            if persona["set"] == "core":
                self.assertIn(f"### {persona['name']} (`{pid}`)", prose)
            else:
                self.assertIn(f"| `{pid}` |", prose, pid)

    def test_fields(self):
        _, data = load()
        for persona in data["persona"]:
            self.assertEqual(set(persona), {"id", "name", "set", "external_sources"}, persona)
            self.assertIn(persona["set"], {"core", "domain"})

    def test_brief_template_exists(self):
        brief = PAGE.parents[2] / "templates" / "review-panel-brief.md"
        self.assertTrue(brief.is_file())


if __name__ == "__main__":
    unittest.main()
