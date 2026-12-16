import io
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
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


class FakeGitHub:
    """Stands in for baseline_drift.GitHub: no network."""

    def __init__(self, issues=None, fail_post=None):
        self.issues, self.fail_post, self.paths, self.posted = issues or [], fail_post, [], []

    def pages(self, path):
        self.paths.append(path)
        return iter(self.issues)

    def request(self, method, path, payload=None, allow_404=False):
        if self.fail_post:
            raise urllib.error.HTTPError(path, self.fail_post, "gone", {}, None)
        self.posted.append(path)
        return {"html_url": "https://github.com/o/r/issues/9"}


TITLE = "Update the engineering-standards pin to baseline-2027.03"


class OpenIssue(unittest.TestCase):
    def test_closed_issue_with_same_title_is_not_raised_again(self):
        gh = FakeGitHub([{"title": TITLE, "html_url": "https://github.com/o/r/issues/3", "state": "closed"}])
        url, status = drift.open_issue(gh, "o/r", TITLE, "body")
        self.assertEqual((url, status), ("https://github.com/o/r/issues/3", "closed"))
        self.assertEqual(gh.posted, [])
        self.assertIn("state=all", gh.paths[0])

    def test_open_issue_is_reported_and_pull_requests_are_ignored(self):
        gh = FakeGitHub([{"title": TITLE, "html_url": "u1", "state": "open", "pull_request": {}}, {"title": TITLE, "html_url": "u2", "state": "open"}])
        self.assertEqual(drift.open_issue(gh, "o/r", TITLE, "body"), ("u2", "open"))

    def test_new_issue_is_created_when_none_exists(self):
        gh = FakeGitHub([])
        self.assertEqual(drift.open_issue(gh, "o/r", TITLE, "body"), ("https://github.com/o/r/issues/9", "created"))


class Collect(unittest.TestCase):
    def repo(self, name, private):
        return {"full_name": name, "private": private, "default_branch": "main"}

    def collect(self, gh, repos, **kwargs):
        errors = io.StringIO()
        drift.workflow_files = lambda gh_, name, branch: {"w.yml": f"uses: marmigrace/engineering-standards@{OLD}"}
        with redirect_stderr(errors):
            return drift.collect(gh, repos, "marmigrace/engineering-standards", "baseline-2027.03", NEW, True), errors.getvalue()

    def setUp(self):
        self.original = drift.workflow_files

    def tearDown(self):
        drift.workflow_files = self.original

    def test_issues_disabled_is_skipped_with_a_warning_and_the_run_continues(self):
        for code in (404, 410):
            with self.subTest(code=code):
                repos = [self.repo("o/off", False), self.repo("o/next", False)]
                report, warnings = self.collect(FakeGitHub(fail_post=code), repos)
                self.assertEqual([r.name for r in report], ["o/off", "o/next"])
                self.assertTrue(all(r.state.startswith("skipped") for r in report))
                self.assertIn("warning", warnings)
                self.assertFalse(drift.has_errors(report))

    def test_other_api_errors_are_recorded_and_fail_the_run_at_the_end(self):
        report, _ = self.collect(FakeGitHub(fail_post=500), [self.repo("o/a", False), self.repo("o/b", False)])
        self.assertEqual(len(report), 2)
        self.assertTrue(drift.has_errors(report))

    def test_network_error_on_one_repository_is_recorded_as_an_error(self):
        def unreachable(gh, name, branch):
            raise urllib.error.URLError("reset")

        drift.workflow_files = unreachable
        with redirect_stderr(io.StringIO()):
            report = drift.collect(FakeGitHub(), [self.repo("o/a", False)], "marmigrace/engineering-standards", "r", NEW, False)
        self.assertTrue(drift.has_errors(report))


class PrivateRepositoriesStayOutOfLogs(unittest.TestCase):
    def test_report_names_public_repositories_and_counts_private_ones(self):
        report = [
            drift.Row("pub/open-source", False, "drift: 1 pin(s)", "opened https://github.com/pub/open-source/issues/1"),
            drift.Row("pub/current", False, "current", ""),
            drift.Row("me/secret-project", True, "drift: 2 pin(s)", "opened https://github.com/me/secret-project/issues/7"),
            drift.Row("me/internal-guide", True, "current", ""),
            drift.Row("me/other-private", True, "not adopted", ""),
        ]
        text = drift.render_report("baseline-2027.03", NEW, report)
        self.assertIn("pub/open-source", text)
        self.assertIn("https://github.com/pub/open-source/issues/1", text)
        for private in ("secret-project", "internal-guide", "other-private", "issues/7"):
            self.assertNotIn(private, text)
        self.assertIn("Private repositories (3;", text)
        self.assertIn("1 drifting", text)

    def test_warnings_do_not_name_private_repositories(self):
        errors = io.StringIO()
        with redirect_stderr(errors):
            drift.warn(drift.Row("me/secret-project", True, "", ""), "issues are unavailable")
            drift.warn(drift.Row("pub/open", False, "", ""), "issues are unavailable")
        self.assertNotIn("secret-project", errors.getvalue())
        self.assertIn("pub/open", errors.getvalue())


class MainFailsClosed(unittest.TestCase):
    """The weekly job must not report success when it checked nothing."""

    def run_main(self, repos, tags=None, argv=()):
        tags = [{"name": "baseline-2027.03", "commit": {"sha": NEW}}] if tags is None else tags

        class Gh:
            token = "t"

            def pages(self, path):
                return iter(tags)

            def get(self, path, allow_404=False):
                raise urllib.error.HTTPError(path, 500, "boom", {}, None)

        originals = (drift.GitHub, drift.list_repositories, drift.collect)
        drift.GitHub = lambda token: Gh()
        drift.list_repositories = repos if callable(repos) else (lambda gh, owner: repos)
        drift.collect = lambda gh, repos_, *a: [drift.Row(r["full_name"], False, "current", "") for r in repos_ if r["full_name"] != "o/standard"]
        out, err = io.StringIO(), io.StringIO()
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = drift.main(["--owner", "o", "--standard", "o/standard", "--summary", "", *argv])
        finally:
            drift.GitHub, drift.list_repositories, drift.collect = originals
        return code, out.getvalue(), err.getvalue()

    def test_zero_repositories_checked_fails(self):
        code, out, err = self.run_main([])
        self.assertEqual(code, 2)
        self.assertIn("0 repositories checked", out + err)

    def test_no_release_tag_fails_because_nothing_was_compared(self):
        code, out, err = self.run_main([{"full_name": "o/a"}], tags=[{"name": "v1", "commit": {"sha": OLD}}])
        self.assertEqual(code, 2)
        self.assertIn("error", err)

    def test_release_tag_that_does_not_exist_fails(self):
        code, _, err = self.run_main([{"full_name": "o/a"}], argv=["--release", "baseline-1999.01"])
        self.assertEqual(code, 2)
        self.assertIn("baseline-1999.01 not found", err)

    def test_prints_how_many_repositories_were_checked(self):
        code, out, _ = self.run_main([{"full_name": "o/a"}, {"full_name": "o/b"}, {"full_name": "o/standard"}])
        self.assertEqual(code, 0)
        self.assertIn("2 repositories checked", out)

    def test_network_error_fails_with_exit_2_not_a_traceback(self):
        def unreachable(gh, owner):
            raise urllib.error.URLError("network down")

        code, _, err = self.run_main(unreachable)
        self.assertEqual(code, 2)
        self.assertIn("error", err)


if __name__ == "__main__":
    unittest.main()
