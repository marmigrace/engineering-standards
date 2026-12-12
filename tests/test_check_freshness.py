import datetime
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_freshness", ROOT / "scripts" / "check_freshness.py")
fresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fresh)

GOOD = """[[source]]
id = "a-source"
page = "docs/sources.toml"
url = "https://example.org/"
claim = "Something checkable."
last_verified = 2026-12-01
review_due = 2027-03-01
"""


def run(text, *args):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "sources.toml"
        path.write_text(text)
        out = io.StringIO()
        with redirect_stdout(out):
            code = fresh.main(["--file", str(path), *args])
    return code, out.getvalue()


class FreshnessTests(unittest.TestCase):
    def test_repository_register_is_valid(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(fresh.main([]), 0, out.getvalue())

    def test_good_entry_passes(self):
        self.assertEqual(run(GOOD, "--today", "2026-12-12")[0], 0)

    def test_due_entry_is_reported_but_does_not_fail(self):
        code, out = run(GOOD, "--today", "2027-04-01")
        self.assertEqual(code, 0)
        self.assertIn("DUE      a-source", out)

    def test_due_entry_fails_in_strict_mode(self):
        self.assertEqual(run(GOOD, "--today", "2027-04-01", "--strict")[0], 1)

    def test_malformed_entries_fail(self):
        cases = {
            "missing claim": (GOOD.replace('claim = "Something checkable."\n', ""), "missing claim"),
            "unknown page": (GOOD.replace("docs/sources.toml", "docs/nope.md"), "does not exist"),
            "http url": (GOOD.replace("https://", "http://"), "must be https"),
            "review before verify": (GOOD.replace("2027-03-01", "2026-11-01"), "after last_verified"),
            "review too far": (GOOD.replace("2027-03-01", "2028-03-01"), "within a year"),
            "quoted date": (GOOD.replace("2026-12-01", '"2026-12-01"'), "must be dates"),
            "future verify": (GOOD, "in the future"),
            "bad id": (GOOD.replace('"a-source"', '"A Source"'), "lowercase"),
        }
        for name, (text, message) in cases.items():
            with self.subTest(name):
                args = ["--today", "2026-11-01"] if name == "future verify" else ["--today", "2026-12-12"]
                code, out = run(text, *args)
                self.assertEqual(code, 1, out)
                self.assertIn(message, out)


if __name__ == "__main__":
    unittest.main()
