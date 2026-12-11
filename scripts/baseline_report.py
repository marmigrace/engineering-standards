"""Report a repository's baseline results for CI: annotations, a job summary and step outputs.

This is the entry point of the Standards baseline GitHub Action (action.yml at
the repository root), and it runs the same way locally:

    python3 scripts/baseline_report.py --path ../other-repo --tiers core,code

It runs the automated checks in check_baseline.py, then lists the Review and
Setting controls of the selected tiers as a checklist for a person. The Core
tier is always included because it applies to every repository.

In GitHub Actions it also writes:
- error annotations on the files and lines of each finding;
- a Markdown job summary to $GITHUB_STEP_SUMMARY;
- step outputs to $GITHUB_OUTPUT: result (pass or fail), findings (a count),
  exceptions (comma-separated IDs) and tiers (the tiers checked).

Exit codes: 0 when there are no findings (or --no-fail), 1 when there are
findings, 2 when the input is invalid. Needs Python 3.11+ (tomllib) and Git.
"""

import argparse
import os
import posixpath
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_baseline  # noqa: E402

DEFAULT_CONTROLS = HERE.parent / "docs/baseline/controls.toml"
DOCS_URL = "https://github.com/marmigrace/engineering-standards/blob/main/"
RELATIVE_LINK = re.compile(r"\]\((?!https?://|#)([^)\s]+)\)")
ALWAYS = "core"


class InputError(Exception):
    pass


def load_controls(path):
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    controls = [c for c in data.get("control", []) if c.get("status") != "retired"]
    return data, data.get("tier", []), controls


def select_tiers(requested, tiers):
    known = [t["id"] for t in tiers]
    names = {t["name"].lower(): t["id"] for t in tiers}
    words = [w.strip().lower() for w in requested.replace(" ", ",").split(",") if w.strip()]
    if "all" in words:
        return known
    chosen = {ALWAYS}
    for word in words:
        tier = word if word in known else names.get(word)
        if not tier:
            raise InputError(f"unknown tier {word!r}; choose from {', '.join(known)} or all")
        chosen.add(tier)
    return [t for t in known if t in chosen]


def annotation(rule, where, message):
    """A GitHub workflow command that marks the finding on its file and line."""
    path, _, line = where.partition(":")
    props = f"file={escape(path, True)},title={rule}"
    if line.isdigit():
        props += f",line={line}"
    level = "warning" if rule in check_baseline.REPORT_ONLY else "error"
    return f"::{level} {props}::{escape(f'{rule} {message}', False)}"


def escape(text, is_property):
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    if is_property:
        text = text.replace(":", "%3A").replace(",", "%2C")
    return text


def cell(text):
    """Table-safe text whose relative links (written from docs/baseline/) still work in a job summary."""
    text = RELATIVE_LINK.sub(lambda m: f"]({DOCS_URL}{posixpath.normpath('docs/baseline/' + m.group(1))})", str(text))
    return text.replace("|", "\\|").replace("\n", " ")


def summary(repo_name, data, tiers, controls, chosen, results, exceptions):
    by_id = {c["id"]: c for c in controls}
    tier_names = {t["id"]: t["name"] for t in tiers}
    blocking = [r for r in results if r[0] not in check_baseline.REPORT_ONLY]
    status = ("passed" if not results else f"found {len(blocking)} issue(s)" if blocking
              else f"passed, with {len(results)} report-only finding(s)")
    lines = [
        f"## Standards baseline {data.get('version', '')}: {status}",
        "",
        f"Repository: `{repo_name}` · Tiers: {', '.join(tier_names[t] for t in chosen)}",
        "",
    ]
    if results:
        lines += ["| Control | Where | Finding |", "| --- | --- | --- |"]
        for rule, where, message in results:
            title = by_id.get(rule, {}).get("title", "Exceptions file")
            note = " (report only)" if rule in check_baseline.REPORT_ONLY else ""
            lines.append(f"| {rule} {cell(title)}{note} | `{cell(where)}` | {cell(message)} |")
        lines.append("")
    else:
        lines += ["All automated checks passed.", ""]
    if exceptions:
        lines += [f"Documented exceptions: {', '.join(sorted(exceptions))}", ""]
    manual = [c for c in controls if c["tier"] in chosen and "Auto" not in c["check"] and c["id"] not in exceptions]
    if manual:
        lines += ["<details><summary>Review and Setting controls for a person to confirm "
                  f"({len(manual)})</summary>", ""]
        for c in manual:
            lines.append(f"- [ ] **{c['id']} {cell(c['title'])}** ({cell(c['check'])}): {cell(c['requirement'])}")
        lines += ["", "</details>", ""]
    lines.append(f"Standard: {check_baseline.BASELINE_URL}")
    return "\n".join(lines) + "\n"


def write_outputs(path, values):
    with open(path, "a", encoding="utf-8") as handle:
        for key, value in values.items():
            handle.write(f"{key}={value}\n")


def run(args, env):
    data, tiers, controls = load_controls(args.controls)
    chosen = select_tiers(args.tiers, tiers)
    start = Path(args.path)
    if not start.is_dir():
        raise InputError(f"path {args.path!r} is not a directory")
    if check_baseline.git(start, "rev-parse", "--show-toplevel").returncode != 0:
        raise InputError(f"{args.path!r} is not inside a Git repository; run actions/checkout first")
    root = check_baseline.repository_root(start)
    tier_of = {c["id"]: c["tier"] for c in controls}
    results, exceptions = check_baseline.findings(root, args.exceptions)
    results = [r for r in results if tier_of.get(r[0], ALWAYS) in chosen]

    in_actions = env.get("GITHUB_ACTIONS") == "true"
    for rule, where, message in results:
        print(annotation(rule, where, message) if in_actions else f"{rule} {where}: {message}")
    repo_name = env.get("GITHUB_REPOSITORY") or root.name
    if env.get("GITHUB_STEP_SUMMARY"):
        with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(summary(repo_name, data, tiers, controls, chosen, results, exceptions))
    blocking = [r for r in results if r[0] not in check_baseline.REPORT_ONLY]
    if env.get("GITHUB_OUTPUT"):
        write_outputs(env["GITHUB_OUTPUT"], {
            "result": "fail" if blocking else "pass",
            "findings": len(blocking),
            "exceptions": ",".join(sorted(exceptions)),
            "tiers": ",".join(chosen),
        })
    print(f"{len(results)} baseline finding(s) in tiers {', '.join(chosen)}" if results
          else f"Automated baseline checks passed for tiers {', '.join(chosen)}")
    return 1 if blocking and args.fail else 0


def main(argv=None, env=None):
    parser = argparse.ArgumentParser(description="Report baseline results for CI.")
    parser.add_argument("--path", default=".", help="directory inside the repository to check")
    parser.add_argument("--tiers", default=ALWAYS, help="comma-separated tier ids or names, or all")
    parser.add_argument("--exceptions", default=check_baseline.EXCEPTIONS_FILE,
                        help="exceptions file, relative to the repository root")
    parser.add_argument("--controls", default=str(DEFAULT_CONTROLS), help="baseline data file")
    parser.add_argument("--no-fail", dest="fail", action="store_false", help="exit 0 even with findings")
    args = parser.parse_args(argv)
    try:
        return run(args, os.environ if env is None else env)
    except InputError as error:
        print(f"::error title=Standards baseline::{escape(str(error), False)}"
              if (os.environ if env is None else env).get("GITHUB_ACTIONS") == "true" else f"error: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
