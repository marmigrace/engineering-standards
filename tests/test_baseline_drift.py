import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import baseline_drift as drift  # noqa: E402

OLD = "1a8bb72fd944ff45763857e50187edddaf9350dc"
NEW = "1cd03701568359c94469fabb2981456093c41048"
WORKFLOW = f"""jobs:
  checks:
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: marmigrace/engineering-standards@{OLD} # baseline-2026.12
      - uses: marmigrace/engineering-standards/actions/linked-issue@{NEW}
      - uses: marmigrace/engineering-standards@main
"""


class FindPins(unittest.TestCase):
    def test_finds_root_and_subpath_pins_with_lines(self):
        self.assertEqual(
            drift.find_pins(WORKFLOW),
            [(5, ".", OLD), (6, "actions/linked-issue", NEW)],
        )

    def test_ignores_other_repositories_and_branch_refs(self):
        self.assertEqual(drift.find_pins("- uses: someone/engineering-standards-fork@" + OLD + "\n- uses: marmigrace/engineering-standards@main"), [])

    def test_quoted_uses_and_upper_case_sha(self):
        self.assertEqual(drift.find_pins(f"uses: 'marmigrace/engineering-standards@{OLD.upper()}'"), [(1, ".", OLD)])


class LatestRelease(unittest.TestCase):
    def tag(self, name, sha):
        return {"name": name, "commit": {"sha": sha}}

    def test_picks_newest_dated_release_and_ignores_other_tags(self):
        tags = [self.tag("v9.9.9", "a" * 40), self.tag("baseline-2026.12", OLD), self.tag("baseline-2027.03", NEW), self.tag("baseline-2027.01", "b" * 40)]
        self.assertEqual(drift.latest_release(tags), ("baseline-2027.03", NEW))

    def test_same_month_suffix_is_newer(self):
        tags = [self.tag("baseline-2026.12", OLD), self.tag("baseline-2026.12.1", NEW)]
        self.assertEqual(drift.latest_release(tags), ("baseline-2026.12.1", NEW))

    def test_none_without_release_tags(self):
        self.assertIsNone(drift.latest_release([self.tag("baseline-draft", OLD)]))


class StalePins(unittest.TestCase):
    def test_only_pins_other_than_the_release_are_stale(self):
        stale = drift.stale_pins({".github/workflows/ci.yml": WORKFLOW}, NEW)
        self.assertEqual(stale, [(".github/workflows/ci.yml", 5, ".", OLD)])

    def test_current_repository_has_no_stale_pins(self):
        self.assertEqual(drift.stale_pins({"a.yml": f"uses: marmigrace/engineering-standards@{NEW}"}, NEW), [])


class IssueBody(unittest.TestCase):
    def test_body_is_an_intake_issue_listing_each_pin(self):
        body = drift.issue_body("owner/repo", "baseline-2027.03", NEW, [(".github/workflows/ci.yml", 5, ".", OLD)])
        for part in ("**Goal**", "**Done when**", "**Touches:**", "**Not in scope**", NEW, OLD[:12], drift.DRIFT_MARKER):
            self.assertIn(part, body)
        self.assertTrue(body.endswith(drift.MARKER))


if __name__ == "__main__":
    unittest.main()
