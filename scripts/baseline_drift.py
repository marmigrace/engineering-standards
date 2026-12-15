"""Find repositories that pin this standard to an old commit, and raise an issue in each.

A repository adopts the standard by pinning its actions to a full commit SHA,
for example in .github/workflows/*.yml:

    uses: marmigrace/engineering-standards@<sha> # baseline-2026.12

When a new baseline is released (a `baseline-YYYY.MM` tag), every pin that is
not the release commit is drift. This script lists the owner's repositories,
reads their workflow files through the GitHub REST API and reports each pin
that differs from the latest release. With --open-issues it opens one issue per
drifting repository, or leaves the existing one alone, so the repository's
normal intake and pull request flow does the update.

    python3 scripts/baseline_drift.py --owner marmigrace
    python3 scripts/baseline_drift.py --owner marmigrace --open-issues

It uses only the standard library and makes no changes other than issues. The
token comes from GH_TOKEN or GITHUB_TOKEN, or `gh auth token`. Reading private
repositories and opening issues in them needs a fine-grained token with
Metadata: read, Contents: read and Issues: write on those repositories.

Private repositories are never named in the output or the job summary, because
the logs of a public repository are world-readable: they appear only as counts.
A repository whose issues are disabled (HTTP 404 or 410) is skipped with a
warning. An issue, open or closed, with the same title counts as already raised.

Exit codes: 0 when nothing drifts or issues were raised, 1 when pins drift and
--open-issues was not given, 2 when nothing could be compared: bad input, an API
or network error, no release tag or zero repositories checked.
"""

import argparse
import base64
import collections
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
STANDARD = "marmigrace/engineering-standards"
TAG_PREFIX = "baseline-"
ISSUE_TITLE = "Update the engineering-standards pin to {release}"
MARKER = "<!-- raised-by: intake -->"
DRIFT_MARKER = "<!-- baseline-drift -->"


def pin_pattern(standard):
    """Match `uses: OWNER/REPO[/path]@<40-hex>` for the standard's repository."""
    return re.compile(
        rf"uses:\s*['\"]?{re.escape(standard)}(?P<path>/[^@\s'\"]*)?@(?P<sha>[0-9a-fA-F]{{40}})\b",
        re.IGNORECASE,
    )


def find_pins(text, standard=STANDARD):
    """Return (line number, action path, sha) for every pin of the standard in a workflow file."""
    pattern = pin_pattern(standard)
    pins = []
    for number, line in enumerate(text.splitlines(), start=1):
        for match in pattern.finditer(line):
            pins.append((number, (match.group("path") or "/").lstrip("/") or ".", match.group("sha").lower()))
    return pins


def latest_release(tags):
    """Pick the newest `baseline-YYYY.MM[.N]` tag from the REST tags list. Returns (name, sha) or None."""

    def key(name):
        parts = name[len(TAG_PREFIX):].split(".")
        return [int(p) if p.isdigit() else -1 for p in parts]

    releases = [t for t in tags if t["name"].startswith(TAG_PREFIX) and re.fullmatch(r"\d{4}\.\d{2}(\.\d+)?", t["name"][len(TAG_PREFIX):])]
    if not releases:
        return None
    newest = max(releases, key=lambda t: key(t["name"]))
    return newest["name"], newest["commit"]["sha"].lower()


def stale_pins(files, release_sha, standard=STANDARD):
    """files maps path -> text. Returns [(path, line, action, sha)] for pins that are not the release commit."""
    stale = []
    for path in sorted(files):
        for line, action, sha in find_pins(files[path], standard):
            if sha != release_sha:
                stale.append((path, line, action, sha))
    return stale


def issue_body(repo, release, release_sha, stale, standard=STANDARD):
    rows = "\n".join(f"| `{path}` | {line} | `{action}` | `{sha[:12]}` |" for path, line, action, sha in stale)
    return f"""**Goal**
Pin this repository to the current release of the engineering standard, {release}, so its baseline and linked-issue checks use the current controls.

**Done when**
- [ ] Every `{standard}` pin in `.github/workflows/` uses `{release_sha}` with the comment `# {release}`.
- [ ] The baseline step's findings for the new release are fixed, or listed in `.github/baseline-exceptions.txt` with a reason.
- [ ] The repository's check command passes.

**Depends on:** none

**Touches:** `.github/workflows/`, `.github/baseline-exceptions.txt` if needed

**Decisions needed:** none

**Not in scope**
- Changing tiers, rulesets or settings
- Other changes the new release suggests beyond its automated findings

**Found pins**

| File | Line | Action | Pinned commit |
| --- | --- | --- | --- |
{rows}

**Sources**
- [Baseline releases](https://marmigrace.github.io/engineering-standards/baseline/releases/)
- [Baseline drift](https://marmigrace.github.io/engineering-standards/delivery/baseline-drift/)

Raised by the weekly baseline drift job in `{standard}`. It opens at most one issue per repository and release.
{DRIFT_MARKER}
{MARKER}"""


class GitHub:
    def __init__(self, token):
        self.token = token

    def get(self, path, allow_404=False):
        return self.request("GET", path, allow_404=allow_404)

    def request(self, method, path, payload=None, allow_404=False):
        url = path if path.startswith("http") else API + path
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("User-Agent", "engineering-standards-baseline-drift")
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read() or b"null")
        except urllib.error.HTTPError as err:
            if allow_404 and err.code == 404:
                return None
            raise

    def pages(self, path):
        page = 1
        while True:
            sep = "&" if "?" in path else "?"
            items = self.get(f"{path}{sep}per_page=100&page={page}") or []
            yield from items
            if len(items) < 100:
                return
            page += 1


def token_from_environment():
    for name in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(name):
            return os.environ[name]
    try:
        out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=False)
        return out.stdout.strip() or None
    except OSError:
        return None


def list_repositories(gh, owner):
    """Every non-archived, non-fork repository of the owner that the token can see."""
    me = gh.get("/user", allow_404=True) if gh.token else None
    path = "/user/repos?affiliation=owner" if me and me.get("login", "").lower() == owner.lower() else f"/users/{owner}/repos?type=owner"
    return [r for r in gh.pages(path) if not r.get("archived") and not r.get("fork") and r["owner"]["login"].lower() == owner.lower()]


def workflow_files(gh, full_name, branch):
    listing = gh.get(f"/repos/{full_name}/contents/.github/workflows?ref={urllib.parse.quote(branch)}", allow_404=True) or []
    files = {}
    for item in listing:
        if item.get("type") == "file" and item["name"].endswith((".yml", ".yaml")):
            blob = gh.get(item["url"])
            files[item["path"]] = base64.b64decode(blob.get("content", "")).decode("utf-8", "replace")
    return files


def open_issue(gh, full_name, title, body):
    """Open the drift issue unless one with the same title exists, open or closed.

    Returns (url, status) where status is "created", "open" or "closed". A closed
    issue still counts, so a won't-fix is not raised again every week.
    """
    for issue in gh.pages(f"/repos/{full_name}/issues?state=all"):
        if "pull_request" not in issue and issue["title"] == title:
            return issue["html_url"], "closed" if issue.get("state") == "closed" else "open"
    created = gh.request("POST", f"/repos/{full_name}/issues", {"title": title, "body": body})
    return created["html_url"], "created"


Row = collections.namedtuple("Row", "name private state issue")
ISSUES_UNAVAILABLE = (404, 410)


def label(row):
    return "a private repository" if row.private else row.name


def warn(row, message):
    print(f"warning: {label(row)}: {message}", file=sys.stderr)


def has_errors(report):
    return any(row.state.startswith("error") for row in report)


def collect(gh, repos, standard, release, release_sha, open_issues):
    """Check each repository; one repository's failure is recorded and does not stop the others."""
    report = []
    for repo in repos:
        if repo["full_name"].lower() == standard.lower():
            continue
        row = Row(repo["full_name"], repo.get("private", True), "", "")
        try:
            files = workflow_files(gh, repo["full_name"], repo["default_branch"])
            pins = [p for text in files.values() for p in find_pins(text, standard)]
            stale = stale_pins(files, release_sha, standard)
            if not pins:
                report.append(row._replace(state="not adopted"))
            elif not stale:
                report.append(row._replace(state="current"))
            elif open_issues:
                title = ISSUE_TITLE.format(release=release)
                url, status = open_issue(gh, repo["full_name"], title, issue_body(repo["full_name"], release, release_sha, stale, standard))
                note = {"created": "opened ", "open": "already open ", "closed": "already raised and closed "}[status]
                report.append(row._replace(state=f"drift: {len(stale)} pin(s)", issue=note + url))
            else:
                report.append(row._replace(state=f"drift: {len(stale)} pin(s)"))
        except urllib.error.HTTPError as err:
            if err.code in ISSUES_UNAVAILABLE and open_issues:
                warn(row, f"issues unavailable (HTTP {err.code}); skipped")
                report.append(row._replace(state="skipped: issues unavailable"))
            else:
                warn(row, f"GitHub API error {err.code}")
                report.append(row._replace(state=f"error: HTTP {err.code}"))
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            warn(row, f"cannot reach GitHub: {err.__class__.__name__}")
            report.append(row._replace(state="error: unreachable"))
    return report


def render_report(release, release_sha, report):
    """Markdown report. Public repositories by name; private ones only as counts."""
    public = [row for row in report if not row.private]
    private = [row for row in report if row.private]
    lines = [f"## Baseline drift against {release} (`{release_sha[:12]}`)", "", "| Repository | State | Issue |", "| --- | --- | --- |"]
    lines += [f"| {row.name} | {row.state} | {row.issue} |" for row in public]
    if private:
        counts = collections.Counter("drifting" if row.state.startswith("drift") else row.state.split(":")[0] for row in private)
        parts = [f"{counts[key]} {key}" for key in ("current", "drifting", "not adopted", "skipped", "error") if counts[key]]
        lines += ["", f"Private repositories ({len(private)}; names and issue links are not shown in public logs): " + ", ".join(parts) + "."]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--owner", required=True, help="user or organisation whose repositories to check")
    parser.add_argument("--standard", default=STANDARD, help="the standard's repository, OWNER/NAME")
    parser.add_argument("--release", help="tag, or a full commit SHA, to compare with; default: the newest baseline-YYYY.MM tag")
    parser.add_argument("--repo", action="append", default=[], help="check only this repository, OWNER/NAME; repeatable")
    parser.add_argument("--open-issues", action="store_true", help="open one issue per drifting repository")
    parser.add_argument("--summary", default=os.environ.get("GITHUB_STEP_SUMMARY"), help="append a Markdown report here")
    args = parser.parse_args(argv)

    gh = GitHub(token_from_environment())
    try:
        tags = list(gh.pages(f"/repos/{args.standard}/tags"))
        if args.release and re.fullmatch(r"[0-9a-fA-F]{40}", args.release):
            release, release_sha = f"commit {args.release[:12]}", args.release.lower()
        elif args.release:
            match = [t for t in tags if t["name"] == args.release]
            if not match:
                print(f"error: tag {args.release} not found in {args.standard}", file=sys.stderr)
                return 2
            release, release_sha = args.release, match[0]["commit"]["sha"].lower()
        else:
            found = latest_release(tags)
            if not found:
                print(f"error: no {TAG_PREFIX}YYYY.MM release tag in {args.standard}; nothing was compared, so this is a failure, not a pass", file=sys.stderr)
                return 2
            release, release_sha = found

        repos = [gh.get(f"/repos/{name}") for name in args.repo] if args.repo else list_repositories(gh, args.owner)
        report = collect(gh, repos, args.standard, release, release_sha, args.open_issues)
    except urllib.error.HTTPError as err:
        print(f"error: GitHub API {err.code}", file=sys.stderr)
        return 2
    except (urllib.error.URLError, TimeoutError, OSError) as err:
        print(f"error: cannot reach GitHub: {err.__class__.__name__}", file=sys.stderr)
        return 2

    text = render_report(release, release_sha, report)
    print(text)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(text + "\n")
    drifting = [r for r in report if r.state.startswith("drift")]
    print(f"{len(report)} repositories checked")
    if not report:
        print("error: 0 repositories checked; the token may lack access, so this is a failure, not a pass", file=sys.stderr)
        return 2
    if has_errors(report):
        return 2
    return 1 if drifting and not args.open_issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
