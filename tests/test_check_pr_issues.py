import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_pr_issues
from check_pr_issues import evaluate, find_links

REPO = "marmigrace/example"
ISSUES = {
    1: {"state": "open"},
    2: {"state": "open"},
    3: {"state": "closed"},
    4: {"state": "open", "pull_request": {}},
}


def lookup(number):
    return ISSUES.get(number)


class FindLinksTests(unittest.TestCase):
    def test_keyword_forms(self):
        body = (
            "Closes #1\nfixes: #2\nResolved #3\n"
            f"Fix {REPO}#4\nclose https://github.com/{REPO}/issues/5\n"
        )
        self.assertEqual(find_links(body, REPO), [(REPO, n) for n in (1, 2, 3, 4, 5)])

    def test_bare_references_and_repeats_do_not_count_twice(self):
        self.assertEqual(find_links("See #9. Closes #1, #2. Closes #1", REPO), [(REPO, 1)])

    def test_comments_and_code_are_ignored(self):
        body = "<!-- Closes #1 -->\n`Closes #2`\n```\nCloses #3\n```\n"
        self.assertEqual(find_links(body, REPO), [])

    def test_words_that_only_contain_a_keyword(self):
        self.assertEqual(find_links("prefixes #1 and enclose #2", REPO), [])


class EvaluateTests(unittest.TestCase):
    def test_no_link_fails(self):
        passed, messages = evaluate("Tidy the README.", "someone", REPO, lookup)
        self.assertFalse(passed)
        self.assertIn("No linked issue", messages[0])

    def test_empty_body_fails(self):
        self.assertFalse(evaluate(None, "someone", REPO, lookup)[0])

    def test_one_open_issue_passes(self):
        self.assertEqual(evaluate("Closes #1", "someone", REPO, lookup), (True, ["Linked open issue: #1"]))

    def test_several_open_issues_pass(self):
        passed, messages = evaluate("Closes #1\nFixes #2", "someone", REPO, lookup)
        self.assertTrue(passed)
        self.assertEqual(messages, ["Linked open issues: #1, #2"])

    def test_closed_issue_fails(self):
        passed, messages = evaluate("Closes #1\nCloses #3", "someone", REPO, lookup)
        self.assertFalse(passed)
        self.assertEqual(messages, ["#3 is closed; link an open issue"])

    def test_nonexistent_issue_fails(self):
        passed, messages = evaluate("Resolves #99", "someone", REPO, lookup)
        self.assertFalse(passed)
        self.assertEqual(messages, [f"#99 does not exist in {REPO}"])

    def test_pull_request_number_fails(self):
        passed, messages = evaluate("Closes #4", "someone", REPO, lookup)
        self.assertFalse(passed)
        self.assertIn("is a pull request", messages[0])

    def test_issue_in_another_repository_fails(self):
        passed, messages = evaluate("Closes other/repo#1", "someone", REPO, lookup)
        self.assertFalse(passed)
        self.assertIn("another repository", messages[0])

    def test_same_repository_named_in_full_passes(self):
        self.assertTrue(evaluate(f"Closes {REPO.upper()}#1", "someone", REPO, lookup)[0])

    def test_allowed_bot_passes_without_link(self):
        passed, messages = evaluate("Bump a dependency", "dependabot[bot]", REPO, lookup)
        self.assertTrue(passed)
        self.assertIn("exemption list", messages[0])

    def test_extra_allowed_author(self):
        self.assertTrue(evaluate("", "release-bot", REPO, lookup, ["release-bot"])[0])

    def test_unlisted_bot_still_needs_a_link(self):
        self.assertFalse(evaluate("", "someone-else[bot]", REPO, lookup)[0])


class ExceptionsRuleTests(unittest.TestCase):
    EXC = check_pr_issues.EXCEPTIONS_FILE

    def test_adding_exception_with_other_changes_fails(self):
        files = [{"filename": self.EXC, "additions": 1}, {"filename": "src/app.py", "additions": 5}]
        self.assertFalse(check_pr_issues.exceptions_rule(files)[0])

    def test_exception_alone_passes(self):
        self.assertTrue(check_pr_issues.exceptions_rule([{"filename": self.EXC, "additions": 1}])[0])

    def test_removing_exception_with_fix_passes(self):
        files = [{"filename": self.EXC, "additions": 0, "deletions": 1}, {"filename": "src/app.py", "additions": 5}]
        self.assertTrue(check_pr_issues.exceptions_rule(files)[0])

    def test_adding_toml_exception_with_other_changes_fails(self):
        files = [{"filename": ".github/baseline-exceptions.toml", "additions": 6},
                 {"filename": "src/app.py", "additions": 3}]
        passed, messages = check_pr_issues.exceptions_rule(files)
        self.assertFalse(passed)
        self.assertIn("baseline-exceptions.toml", messages[0])

    def test_no_exception_change_passes(self):
        self.assertTrue(check_pr_issues.exceptions_rule([{"filename": "README.md", "additions": 2}])[0])

    def test_main_fails_when_pr_adds_exception_and_code(self):
        event = {"pull_request": {"number": 7, "body": "Closes #1", "user": {"login": "someone"}},
                 "repository": {"full_name": REPO}}
        files = [{"filename": self.EXC, "additions": 1}, {"filename": "a.py", "additions": 1}]

        def fake(path, auth):
            return files if "/files" in path else ISSUES.get(int(path.rsplit("/", 1)[1]))

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "event.json"
            path.write_text(json.dumps(event), encoding="utf-8")
            with mock.patch.object(check_pr_issues, "token", return_value=None), mock.patch.object(
                check_pr_issues, "api_get", side_effect=fake
            ), mock.patch.dict("os.environ", {"GITHUB_REPOSITORY": ""}), mock.patch("builtins.print"):
                self.assertEqual(check_pr_issues.main(["--event", str(path)]), 1)


class MainTests(unittest.TestCase):
    def run_event(self, body, author="someone", extra=()):
        event = {"pull_request": {"body": body, "user": {"login": author}}, "repository": {"full_name": REPO}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "event.json"
            path.write_text(json.dumps(event), encoding="utf-8")
            with mock.patch.object(check_pr_issues, "token", return_value=None), mock.patch.object(
                check_pr_issues, "api_get", side_effect=lambda p, a: ISSUES.get(int(p.rsplit("/", 1)[1]))
            ), mock.patch.dict("os.environ", {"GITHUB_REPOSITORY": ""}), mock.patch("builtins.print"):
                return check_pr_issues.main(["--event", str(path), *extra])

    def test_event_exit_codes(self):
        self.assertEqual(self.run_event("Closes #1"), 0)
        self.assertEqual(self.run_event("No link"), 1)
        self.assertEqual(self.run_event("", "release-bot", ["--allow-author", "a, release-bot"]), 0)


if __name__ == "__main__":
    unittest.main()
