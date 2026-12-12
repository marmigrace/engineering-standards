"""Check the source freshness register and list the claims that are due for review.

    python3 scripts/check_freshness.py [--file docs/sources.toml] [--today YYYY-MM-DD] [--strict]

Each entry in docs/sources.toml records a page's claim about an outside source, where it came
from, when a person last verified it and when it is due again. The check is offline: it never
fetches a URL. It fails on a malformed entry (missing field, unknown page, non-https URL,
review date not after the verified date or more than a year after it). An entry past its review
date is reported as DUE and, unless --strict, does not fail: a calendar date should not break
an unrelated pull request.
"""

import argparse
import datetime
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "docs/sources.toml"
ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FIELDS = ("id", "page", "url", "claim", "last_verified", "review_due")


def check(entries, root, today):
    problems, due, seen = [], [], set()
    for n, entry in enumerate(entries):
        where = f"source {entry.get('id', n)}"
        missing = [f for f in FIELDS if f not in entry or entry[f] in ("", None)]
        if missing:
            problems.append(f"{where}: missing {', '.join(missing)}")
            continue
        if not ID.match(str(entry["id"])) or entry["id"] in seen:
            problems.append(f"{where}: id must be unique lowercase words joined by hyphens")
        seen.add(entry["id"])
        if not (root / entry["page"]).is_file():
            problems.append(f"{where}: page {entry['page']} does not exist")
        if not str(entry["url"]).startswith("https://"):
            problems.append(f"{where}: url must be https")
        verified, review = entry["last_verified"], entry["review_due"]
        if not (isinstance(verified, datetime.date) and isinstance(review, datetime.date)):
            problems.append(f"{where}: last_verified and review_due must be dates (YYYY-MM-DD, no quotes)")
            continue
        if verified > today:
            problems.append(f"{where}: last_verified {verified} is in the future")
        if not verified < review <= verified + datetime.timedelta(days=366):
            problems.append(f"{where}: review_due must be after last_verified and within a year of it")
        if review < today:
            due.append(entry)
    return problems, due


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=Path, default=DEFAULT)
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    parser.add_argument("--strict", action="store_true", help="fail when an entry is due for review")
    args = parser.parse_args(argv)
    if not args.file.is_file():
        print(f"No source register at {args.file}; nothing to check")
        return 0
    try:
        entries = tomllib.loads(args.file.read_text(encoding="utf-8")).get("source", [])
    except tomllib.TOMLDecodeError as error:
        print(f"{args.file}: {error}")
        return 1
    problems, due = check(entries, ROOT, args.today)
    for line in problems:
        print(line)
    for entry in due:
        print(f"DUE      {entry['id']}: review was due {entry['review_due']} ({entry['page']})")
    print(f"{len(entries)} source(s): {len(problems)} problem(s), {len(due)} due for review")
    return 1 if problems or (args.strict and due) else 0


if __name__ == "__main__":
    sys.exit(main())
