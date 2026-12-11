"""Check that a pull request links at least one open issue in its own repository.

The rule is in docs/delivery/linked-issues.md. A pull request passes when its
body has at least one closing keyword (Closes, Fixes or Resolves, in any
GitHub form) followed by an issue in the same repository, and every linked
issue exists, is open and is an issue rather than a pull request. Authors on
the exemption list (bots) pass without a link. A pull request that adds a
baseline exception must change nothing else.

Run it locally against a real pull request:

    python3 scripts/check_pr_issues.py --repo OWNER/NAME --pr 12

or in GitHub Actions, where it reads the pull_request event:

    python3 scripts/check_pr_issues.py --event "$GITHUB_EVENT_PATH"

It uses only the standard library and the GitHub REST API: one request per
linked issue, plus one for the pull request when --pr is used. The token comes
from GITHUB_TOKEN or GH_TOKEN, or `gh auth token` when neither is set. A public
repository needs no token.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

# Accounts that may open a pull request without a linked issue. Keep this short
# and explicit: Dependabot only, as decided on 9 Dec 2026. A repository adds its
# own with --allow-author and says why in its workflow.
EXEMPT_AUTHORS = frozenset({"dependabot[bot]"})

# GitHub's closing keywords. GitHub links only the reference that directly
# follows a keyword, so "Closes #1, #2" closes #1 alone: write one keyword per
# issue.
KEYWORD = r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)"
REPO = r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
LINK = re.compile(
    rf"\b{KEYWORD}\s*:?\s+"
    rf"(?:(?P<repo>{REPO})#(?P<n1>\d+)"
    rf"|#(?P<n2>\d+)"
    rf"|https://github\.com/(?P<urlrepo>{REPO})/issues/(?P<n3>\d+))\b",
    re.IGNORECASE,
)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
FENCE = re.compile(r"^(```|~~~).*?^\1", re.DOTALL | re.MULTILINE)
INLINE_CODE = re.compile(r"`[^`\n]*`")

API = "https://api.github.com"

# Exceptions to the repository baseline. A pull request that adds to one of these
# files changes nothing else, so the owner reviews the exception on its own and an
# agent cannot excuse its own change (docs/delivery/baseline-action.md).
EXCEPTIONS_FILES = (".github/baseline-exceptions.toml", ".github/baseline-exceptions.txt")
EXCEPTIONS_FILE = EXCEPTIONS_FILES[1]  # the legacy name, kept for callers


def strip_ignored(body):
    """Remove HTML comments and code, where template placeholders and examples live."""
    body = COMMENT.sub("", body or "")
    body = FENCE.sub("", body)
    return INLINE_CODE.sub("", body)


def find_links(body, repo):
    """Return the linked issues as (repo, number) pairs in first-seen order, without repeats."""
    links = []
    for match in LINK.finditer(strip_ignored(body)):
        target = match.group("repo") or match.group("urlrepo") or repo
        number = int(match.group("n1") or match.group("n2") or match.group("n3"))
        link = (target, number)
        if link not in links:
            links.append(link)
    return links


def evaluate(body, author, repo, get_issue, allow_authors=()):
    """Decide whether a pull request passes.

    get_issue(number) returns the issue as the REST API does (a dict with
    "state" and, for a pull request, "pull_request") or None when it does not
    exist. Returns (passed, messages).
    """
    exempt = EXEMPT_AUTHORS | set(allow_authors)
    if author in exempt:
        return True, [f"{author} is on the exemption list; no linked issue needed"]

    links = find_links(body, repo)
    if not links:
        return False, [
            "No linked issue. Add a line such as `Closes #12` to the pull request "
            "body, one keyword per issue (Closes, Fixes or Resolves)."
        ]

    problems, linked = [], []
    for target, number in links:
        if target.lower() != repo.lower():
            problems.append(f"{target}#{number} is in another repository; link an issue in {repo}")
            continue
        issue = get_issue(number)
        if issue is None:
            problems.append(f"#{number} does not exist in {repo}")
        elif "pull_request" in issue:
            problems.append(f"#{number} is a pull request, not an issue")
        elif issue.get("state") != "open":
            problems.append(f"#{number} is {issue.get('state')}; link an open issue")
        else:
            linked.append(f"#{number}")

    if problems:
        return False, problems
    return True, [f"Linked open issue{'s' if len(linked) > 1 else ''}: {', '.join(linked)}"]


def exceptions_rule(files):
    """Check that a pull request adding baseline exceptions changes nothing else.

    files is the REST list of changed files (dicts with "filename" and
    "additions"). Removing an exception alongside the fix is allowed.
    Returns (passed, messages).
    """
    names = [item.get("filename") for item in files]
    added = [item.get("filename") for item in files
             if item.get("filename") in EXCEPTIONS_FILES and item.get("additions", 0) > 0]
    if added and len(names) > 1:
        return False, [
            f"This pull request adds to {added[0]} and changes other files. "
            "Raise the exception in its own pull request so the owner approves it separately."
        ]
    return True, []


def token():
    found = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if found:
        return found
    try:
        result = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() or None


def api_get(path, auth):
    """GET a REST path; return the JSON, or None on 404 (missing, or hidden from this token)."""
    request = urllib.request.Request(f"{API}{path}")
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    request.add_header("User-Agent", "check-pr-issues")
    if auth:
        request.add_header("Authorization", f"Bearer {auth}")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return None
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--event", help="path to a pull_request event JSON (GITHUB_EVENT_PATH)")
    source.add_argument("--pr", type=int, help="pull request number to fetch (needs --repo)")
    parser.add_argument("--repo", help="OWNER/NAME; defaults to GITHUB_REPOSITORY")
    parser.add_argument(
        "--allow-author",
        action="append",
        default=[],
        help="extra login that may skip the check; repeat or separate with commas",
    )
    args = parser.parse_args(argv)

    repo = args.repo or os.environ.get("GITHUB_REPOSITORY")
    auth = token()
    if args.event:
        with open(args.event, encoding="utf-8") as handle:
            event = json.load(handle)
        pr = event.get("pull_request")
        if not pr:
            print("Not a pull_request event; nothing to check.")
            return 0
        repo = repo or event["repository"]["full_name"]
    else:
        if not repo:
            parser.error("--pr needs --repo OWNER/NAME")
        pr = api_get(f"/repos/{repo}/pulls/{args.pr}", auth)
        if pr is None:
            print(f"Pull request {repo}#{args.pr} not found")
            return 2

    allow = [login.strip() for item in args.allow_author for login in item.split(",") if login.strip()]
    passed, messages = evaluate(
        pr.get("body"),
        pr["user"]["login"],
        repo,
        lambda number: api_get(f"/repos/{repo}/issues/{number}", auth),
        allow,
    )
    number = pr.get("number")
    if number:
        files = []
        for page in range(1, 31):
            batch = api_get(f"/repos/{repo}/pulls/{number}/files?per_page=100&page={page}", auth) or []
            files.extend(batch)
            if len(batch) < 100:
                break
        rule_passed, rule_messages = exceptions_rule(files)
        passed = passed and rule_passed
        messages = messages + rule_messages
    in_actions = os.environ.get("GITHUB_ACTIONS") == "true"
    for message in messages:
        if not passed and in_actions:
            print(f"::error title=Linked issue::{message}")
        else:
            print(message)
    print("PASS" if passed else "FAIL: see docs/delivery/linked-issues.md")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
