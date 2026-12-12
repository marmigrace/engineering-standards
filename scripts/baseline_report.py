"""Report a repository's baseline results for CI: annotations, a job summary and step outputs.

This is the entry point of the Standards baseline GitHub Action (action.yml at
the repository root), and it runs the same way locally:

    python3 scripts/baseline_report.py --path ../other-repo --tiers core,code

It runs the automated checks in check_baseline.py, then lists every Review and
Setting control of the selected tiers as a checklist for a person, including the
Review and Setting parts of mixed controls whose Auto part passed. An automated
pass is never reported as full conformance. The Core tier is always included
because it applies to every repository.

In GitHub Actions it also writes:
- error annotations on the files and lines of each finding;
- a Markdown job summary to $GITHUB_STEP_SUMMARY;
- step outputs to $GITHUB_OUTPUT: result (pass or fail), findings (a count),
  exceptions (comma-separated IDs) and tiers (the tiers checked).

With --json FILE it also writes a machine-readable report (schema
baseline-report/1): one entry per control of the selected tiers with its
methods and a result per method (PASS, FAIL, BLOCKED, NOT RUN, N/A or APPROVED
EXCEPTION), the exception records, and the standard it ran from (repository, ref
and baseline version) so a reader can check the pinned release.
See docs/delivery/baseline-action.md.

A check that cannot read its input is BLOCKED: its Auto controls (found through
docs/baseline/traceability.toml) are BLOCKED, never PASS, and the run fails.
An unknown tier or a path that is not a Git repository is BLOCKED as a whole:
with --json the report says so, and the exit code is 2.

Exit codes: 0 when there are no findings (or --no-fail), 1 when there are
findings, 2 when the input is invalid. Needs Python 3.11+ (tomllib) and Git.
"""

import argparse
import datetime
import json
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
TRACEABILITY = HERE.parent / "docs/baseline/traceability.toml"
PUBLIC_REPOSITORY = "marmigrace/engineering-standards"
DOCS_URL = "https://github.com/marmigrace/engineering-standards/blob/main/"
RELATIVE_LINK = re.compile(r"\]\((?!https?://|#)([^)\s]+)\)")
ALWAYS = "core"
METHODS = ("Auto", "Review", "Setting")
JSON_SCHEMA = "baseline-report/1"


class InputError(Exception):
    pass


def load_controls(path):
    try:
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise InputError(f"cannot read the baseline controls {path}: {error}") from error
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


def checker_of():
    """{BL-NN: checker function name} from the traceability register, or {} without one."""
    try:
        data = tomllib.loads(TRACEABILITY.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    return {e["id"]: e.get("checker", "") for e in data.get("trace", [])}


def standard_source(env):
    """Where this report's rules came from: repository, ref and how the ref was found."""
    ref = env.get("ACTION_REF", "").strip()
    how = "action ref" if ref else ""
    if not ref:
        head = check_baseline.git(HERE.parent, "rev-parse", "HEAD")
        ref = head.stdout.strip() if head.returncode == 0 else ""
        how = "git checkout" if ref else "unknown"
    return {"repository": env.get("ACTION_REPOSITORY", "").strip() or PUBLIC_REPOSITORY,
            "ref": ref or None, "ref_source": how}


def annotation(rule, where, message):
    """A GitHub workflow command that marks the finding on its file and line."""
    if rule == check_baseline.BLOCKED:
        return f"::error title={rule} {escape(where, True)}::{escape(f'{rule} {message}', False)}"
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


def methods(control):
    """The methods named in a control's check text, in a fixed order."""
    return [m for m in METHODS if m in control["check"]]


def manual_controls(controls, chosen, exceptions):
    """Controls in the chosen tiers with a Review or Setting part that a person must confirm."""
    return [c for c in controls if c["tier"] in chosen and c["id"] not in exceptions
            and {"Review", "Setting"} & set(methods(c))]


def summary(repo_name, data, tiers, controls, chosen, results, exceptions):
    by_id = {c["id"]: c for c in controls}
    tier_names = {t["id"]: t["name"] for t in tiers}
    blocking = [r for r in results if r[0] not in check_baseline.REPORT_ONLY]
    manual = manual_controls(controls, chosen, exceptions)
    blocked = [r for r in results if r[0] == check_baseline.BLOCKED]
    status = ("automated checks passed" if not results
              else f"{len(blocked)} check(s) BLOCKED and {len(blocking) - len(blocked)} issue(s)" if blocked
              else f"found {len(blocking)} issue(s)" if blocking
              else f"automated checks passed, with {len(results)} report-only finding(s)")
    if not blocking and manual:
        status += f"; {len(manual)} Review or Setting item(s) need a person"
    lines = [
        f"## Standards baseline {data.get('version', '')}: {status}",
        "",
        f"Repository: `{repo_name}` · Tiers: {', '.join(tier_names[t] for t in chosen)}",
        "",
    ]
    if results:
        lines += ["| Control | Where | Finding |", "| --- | --- | --- |"]
        for rule, where, message in results:
            title = by_id.get(rule, {}).get("title", "Check could not run" if rule == check_baseline.BLOCKED
                                            else "Exceptions file")
            note = " (report only)" if rule in check_baseline.REPORT_ONLY else ""
            lines.append(f"| {rule} {cell(title)}{note} | `{cell(where)}` | {cell(message)} |")
        lines.append("")
    else:
        lines += ["All automated checks passed.", ""]
    if exceptions:
        lines += [f"Documented exceptions: {', '.join(sorted(exceptions))}", ""]
    if manual:
        lines += ["<details><summary>Review and Setting controls for a person to confirm "
                  f"({len(manual)})</summary>", ""]
        for c in manual:
            mixed = " Its automated part is checked above." if "Auto" in methods(c) else ""
            lines.append(f"- [ ] **{c['id']} {cell(c['title'])}** ({cell(c['check'])}): "
                         f"{cell(c['requirement'])}{mixed}")
        lines += ["", "</details>", ""]
    lines.append(f"Standard: {check_baseline.BASELINE_URL}")
    return "\n".join(lines) + "\n"


def json_report(repo_name, data, controls, chosen, results, exceptions, source=None):
    """A machine-readable report: one entry per control of the chosen tiers, a result per method."""
    found = {}
    for rule, where, message in results:
        found.setdefault(rule, []).append({"where": where, "message": message})
    blocked_checks = {where for rule, where, _ in results if rule == check_baseline.BLOCKED}
    checkers = checker_of() if blocked_checks else {}
    entries = []
    for c in controls:
        if c["tier"] not in chosen:
            continue
        excused = c["id"] in exceptions
        result = {}
        for method in methods(c):
            if excused:
                result[method] = "APPROVED EXCEPTION"
            elif method == "Auto" and (checkers.get(c["id"], "") in blocked_checks
                                       or (blocked_checks and c["id"] not in checkers)):
                result[method] = "BLOCKED"
            elif method == "Auto":
                result[method] = "FAIL" if c["id"] in found else "PASS"
            else:
                result[method] = "NOT RUN"
        entries.append({"id": c["id"], "title": c["title"], "tier": c["tier"], "methods": methods(c),
                        "result": result or {"Auto": "N/A"},
                        "report_only": c["id"] in check_baseline.REPORT_ONLY,
                        "findings": found.get(c["id"], [])})
    blocking = [r for r in results if r[0] not in check_baseline.REPORT_ONLY]
    not_run = sum(1 for e in entries for v in e["result"].values() if v == "NOT RUN")
    return {
        "schema": JSON_SCHEMA,
        "baseline": {"version": data.get("version", ""), "status": data.get("status", "")},
        "standard": source or standard_source({}),
        "repository": repo_name,
        "date": datetime.date.today().isoformat(),
        "tiers": chosen,
        "automated_result": "blocked" if blocked_checks else "fail" if blocking else "pass",
        "blocked": [{"check": w, "message": m} for r, w, m in results if r == check_baseline.BLOCKED],
        "conformance": ("not known: a check could not run" if blocked_checks else "not met" if blocking else
                        f"automated checks only; {not_run} Review or Setting part(s) not run" if not_run
                        else "automated checks only"),
        "controls": entries,
        "exceptions": [exceptions[k] for k in sorted(exceptions)],
        "exception_findings": [{"rule": r, "where": w, "message": m} for r, w, m in results
                               if r in ("BL-00", check_baseline.LEGACY_EXCEPTION)],
    }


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
    if args.json:
        report = json_report(repo_name, data, controls, chosen, results, exceptions, standard_source(env))
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    blocking = [r for r in results if r[0] not in check_baseline.REPORT_ONLY]
    blocked = any(r[0] == check_baseline.BLOCKED for r in results)
    if env.get("GITHUB_OUTPUT"):
        write_outputs(env["GITHUB_OUTPUT"], {
            "result": "blocked" if blocked else "fail" if blocking else "pass",
            "findings": len(blocking),
            "exceptions": ",".join(sorted(exceptions)),
            "tiers": ",".join(chosen),
        })
    manual = manual_controls(controls, chosen, exceptions)
    print(f"{len(results)} baseline finding(s) in tiers {', '.join(chosen)}" if results
          else f"Automated baseline checks passed for tiers {', '.join(chosen)}")
    if manual:
        print(f"{len(manual)} Review or Setting item(s) still need a person; see the job summary")
    return 1 if blocking and args.fail else 0


def main(argv=None, env=None):
    parser = argparse.ArgumentParser(description="Report baseline results for CI.")
    parser.add_argument("--path", default=".", help="directory inside the repository to check")
    parser.add_argument("--tiers", default=ALWAYS, help="comma-separated tier ids or names, or all")
    parser.add_argument("--exceptions", default=check_baseline.EXCEPTIONS_FILE,
                        help="exceptions file, relative to the repository root")
    parser.add_argument("--controls", default=str(DEFAULT_CONTROLS), help="baseline data file")
    parser.add_argument("--json", default="", help="also write a machine-readable report to this file")
    parser.add_argument("--no-fail", dest="fail", action="store_false", help="exit 0 even with findings")
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    try:
        return run(args, env)
    except InputError as error:
        print(f"::error title=Standards baseline::BLOCKED {escape(str(error), False)}"
              if env.get("GITHUB_ACTIONS") == "true" else f"BLOCKED: {error}")
        if args.json:
            Path(args.json).write_text(json.dumps(blocked_report(str(error), args, env), indent=2) + "\n",
                                       encoding="utf-8")
        if env.get("GITHUB_OUTPUT"):
            write_outputs(env["GITHUB_OUTPUT"], {"result": "blocked", "findings": 0, "exceptions": "", "tiers": ""})
        return 2


def blocked_report(reason, args, env):
    """The JSON report when the run could not start: nothing was checked, so nothing passed."""
    return {
        "schema": JSON_SCHEMA,
        "baseline": {"version": "", "status": ""},
        "standard": standard_source(env),
        "repository": env.get("GITHUB_REPOSITORY") or Path(args.path).name,
        "date": datetime.date.today().isoformat(),
        "tiers": [],
        "automated_result": "blocked",
        "blocked": [{"check": "input", "message": reason}],
        "conformance": "not known: the check could not run",
        "controls": [],
        "exceptions": [],
        "exception_findings": [],
    }


if __name__ == "__main__":
    raise SystemExit(main())
