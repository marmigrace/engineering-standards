"""Inspect a repository against the standard, read only, and say what to fix next.

    python3 scripts/doctor.py [PATH] [--tiers core,code] [--json FILE] [--release-ref REF]

The doctor never writes to the repository it inspects. It reuses the existing
checkers rather than adding a policy of its own: check_baseline.py for the
automated baseline controls and exceptions, check_workflows.py for the workflow
rules, and baseline_report.py for the Review and Setting items a person must
confirm. On top of those it looks at what makes a repository easy to keep
current: the baseline Action pin, the check command, lock and configuration
files, and toolchain pins.

Every item has a status:

- PASS: checked, and fine.
- FAIL: checked, and needs fixing. The doctor exits 1 when any item fails.
- WARN: checked, and worth a look, but the standard does not require it.
- NOT RUN: not checked, with the reason (for example, settings need the GitHub API).

With --json FILE it also writes the items as schema doctor-report/1. It runs
offline; it needs Python 3.11+ and Git. See docs/delivery/repository-doctor.md.
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import baseline_report  # noqa: E402
import check_baseline  # noqa: E402
import check_workflows  # noqa: E402

SCHEMA = "doctor-report/1"
PUBLIC_REPO = "marmigrace/engineering-standards"
ACTION_PIN = re.compile(r"uses:\s*['\"]?marmigrace/engineering-standards@([^\s'\"#]+)")
SHA = re.compile(r"^[0-9a-f]{40}$")
EXPIRY_WARNING_DAYS = 30
# Manifests and the lock files that pin them. A manifest with none of its locks is a WARN:
# BL-20 asks for a committed lockfile, but it is a Review control for code repositories only.
LOCKS = {
    "package.json": ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock"),
    "pyproject.toml": ("uv.lock", "poetry.lock", "pdm.lock", "requirements.txt"),
    "Cargo.toml": ("Cargo.lock",),
    "go.mod": ("go.sum",),
    "Gemfile": ("Gemfile.lock",),
}
TOOLCHAIN_PINS = (".python-version", ".nvmrc", ".node-version", ".tool-versions", "mise.toml", ".mise.toml",
                  "rust-toolchain.toml", "rust-toolchain", ".terraform-version", "global.json")
PARSED = {".json": json.loads, ".toml": tomllib.loads}
CONFIG_FILES = ("skills-lock.json", ".claude/settings.json", ".mcp.json", ".claude-plugin/marketplace.json",
                ".github/baseline-exceptions.toml", "docs/lessons.toml", "inherits.toml", "package.json",
                "pyproject.toml", "Cargo.toml")


def item(area, status, message, control=None, fix=None):
    return {"area": area, "status": status, "message": message, "control": control, "fix": fix}


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)


def latest_release(standards):
    """(tag, commit) of the newest baseline-YYYY.MM tag in a clone of the standard, or (None, why)."""
    tags = git(standards, "tag", "-l", "baseline-*", "--sort=-version:refname")
    names = [t for t in tags.stdout.split() if t]
    if tags.returncode != 0 or not names:
        return None, f"no baseline-* tags in {standards}; fetch tags or pass --release-ref"
    commit = git(standards, "rev-list", "-n", "1", names[0]).stdout.strip()
    return (names[0], commit) if commit else (None, f"cannot resolve {names[0]}")


def tag_for(standards, sha):
    found = git(standards, "tag", "--points-at", sha, "-l", "baseline-*").stdout.split()
    return found[0] if found else None


def check_pin(root, standards, release_ref=None):
    """The baseline Action pin: present, a full SHA, and the latest release."""
    pins = []
    for path in sorted((root / ".github/workflows").glob("*.y*ml")):
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            match = ACTION_PIN.search(check_baseline.strip_comment(line))
            if match:
                pins.append((f"{path.relative_to(root).as_posix()}:{number}", match.group(1)))
    if not pins:
        if (root / "action.yml").is_file() and (root / "docs/baseline/controls.toml").is_file():
            return [item("baseline pin", "PASS", "this repository is the standard; it tests the Action from its own tree")]
        return [item("baseline pin", "WARN", "no workflow runs the baseline Action, so CI does not report drift", None,
                     f"add a step `uses: {PUBLIC_REPO}@<release commit>`; see docs/delivery/baseline-action.md")]
    if release_ref:
        latest = (release_ref if not SHA.match(release_ref) else tag_for(standards, release_ref) or "given",
                  release_ref)
    else:
        latest = latest_release(standards)
    items = []
    for where, ref in pins:
        if not SHA.match(ref):
            items.append(item("baseline pin", "FAIL", f"{where} pins {ref!r}, not a full commit SHA", "BL-08",
                              "pin the release tag's 40-character commit, with the tag in a comment"))
        elif latest[0] is None:
            items.append(item("baseline pin", "NOT RUN", f"{where} pins {ref[:12]}; cannot tell if it is current: {latest[1]}"))
        elif ref == latest[1]:
            items.append(item("baseline pin", "PASS", f"{where} pins the latest release {latest[0]} ({ref[:12]})"))
        else:
            name = tag_for(standards, ref)
            items.append(item("baseline pin", "WARN",
                              f"{where} pins {name or 'an untagged commit'} ({ref[:12]}); the latest release is "
                              f"{latest[0]} ({latest[1][:12]})", None,
                              "repin in its own pull request after reading the release notes"))
    if len({ref for _, ref in pins}) > 1:
        items.append(item("baseline pin", "FAIL", "workflows pin the baseline Action at different commits", None,
                          "use one pin everywhere"))
    return items


def check_command(root):
    if check_baseline.has_check_command(root):
        return [item("check command", "PASS", "one check command found (scripts/check.py or a `check` target)", "BL-04")]
    return [item("check command", "FAIL", "no single check command", "BL-04",
                 "add scripts/check.py or a `check` target that runs every local check")]


def check_baseline_results(root, controls_file, tiers):
    data, all_tiers, controls = baseline_report.load_controls(controls_file)
    chosen = baseline_report.select_tiers(tiers, all_tiers)
    tier_of = {c["id"]: c["tier"] for c in controls}
    results, exceptions = check_baseline.findings(root)
    results = [r for r in results if tier_of.get(r[0], "core") in chosen]
    items = []
    for rule, where, message in results:
        status = "WARN" if rule in check_baseline.REPORT_ONLY else "FAIL"
        items.append(item("baseline", status, f"{where}: {message}", rule))
    if not results:
        items.append(item("baseline", "PASS", f"automated checks pass for tiers {', '.join(chosen)} "
                                              f"(baseline {data.get('version', '?')})"))
    soon = datetime.date.today() + datetime.timedelta(days=EXPIRY_WARNING_DAYS)
    for control, record in sorted(exceptions.items()):
        expires = check_baseline.as_date(record.get("expires")) if isinstance(record, dict) else None
        if expires and expires <= soon:
            items.append(item("exceptions", "WARN", f"exception for {control} expires on {expires}", control,
                              "renew it in a pull request with a new approval, or fix the gap"))
    manual = baseline_report.manual_controls(controls, chosen, exceptions)
    if manual:
        items.append(item("evidence", "NOT RUN",
                          f"{len(manual)} Review or Setting item(s) need a person: "
                          + ", ".join(c["id"] for c in manual)))
    return items, chosen


def check_workflow_rules(root):
    results, count = check_workflows.findings(root=root)
    if not count:
        return [item("workflows", "WARN", "no workflow files; CI does not run the check command", "BL-04")]
    if not results:
        return [item("workflows", "PASS", f"{count} workflow file(s) follow GA-01 to GA-09")]
    return [item("workflows", "WARN", f"{where}: {rule} {message}", "BL-62") for rule, where, message
            in ((r[0], r[1], r[2]) for r in results)]


def check_files(root):
    items = []
    for name in CONFIG_FILES:
        path = root / name
        if not path.is_file():
            continue
        try:
            PARSED[path.suffix](path.read_text(encoding="utf-8"))
        except (ValueError, tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
            items.append(item("configuration", "FAIL", f"{name} does not parse: {error.__class__.__name__}: {error}",
                              None, "fix the syntax; tools that read it fail or ignore it silently"))
    if not items:
        items.append(item("configuration", "PASS", "lock and configuration files that exist all parse"))
    for manifest, locks in LOCKS.items():
        if (root / manifest).is_file() and not any((root / lock).is_file() for lock in locks):
            items.append(item("locks", "WARN", f"{manifest} has no lock file ({', '.join(locks)})", "BL-20",
                              "commit the lock file your package manager writes"))
    pins = [name for name in TOOLCHAIN_PINS if (root / name).is_file()]
    manifests = [m for m in LOCKS if (root / m).is_file()]
    if manifests and not pins:
        items.append(item("toolchain", "WARN", f"{', '.join(manifests)} but no toolchain version file "
                                               f"({', '.join(TOOLCHAIN_PINS[:4])}, ...)", "BL-28",
                          "pin the runtime version so local and CI runs match"))
    elif pins:
        items.append(item("toolchain", "PASS", f"toolchain pinned in {', '.join(pins)}"))
    return items


NOT_RUN = (
    item("settings", "NOT RUN", "rulesets, required checks, secret scanning and Dependabot need the GitHub API; "
                                "the doctor stays offline"),
    item("dependencies", "NOT RUN", "known-vulnerability lookups need the network; use Dependabot or OSV in CI"),
)


def diagnose(root, standards, controls_file, tiers="core", release_ref=None):
    """Every doctor item for ROOT, in a fixed order, and the tiers checked."""
    items = check_command(root) + check_pin(root, standards, release_ref)
    baseline_items, chosen = check_baseline_results(root, controls_file, tiers)
    items += baseline_items + check_workflow_rules(root) + check_files(root) + list(NOT_RUN)
    return items, chosen


def main(argv=None):
    parser = argparse.ArgumentParser(description="Inspect a repository against the standard, read only.")
    parser.add_argument("path", nargs="?", default=".", help="any directory inside the repository")
    parser.add_argument("--tiers", default="core", help="comma-separated tier ids or names, or all")
    parser.add_argument("--json", default="", help="also write the report (doctor-report/1) to this file")
    parser.add_argument("--standards", default=str(HERE.parent), help="clone of the standard, for release tags")
    parser.add_argument("--release-ref", default=None, help="treat this commit or tag as the latest release")
    args = parser.parse_args(argv)
    start = Path(args.path)
    if not start.is_dir() or git(start, "rev-parse", "--show-toplevel").returncode != 0:
        print(f"error: {args.path!r} is not inside a Git repository")
        return 2
    root = check_baseline.repository_root(start)
    try:
        items, chosen = diagnose(root, Path(args.standards), baseline_report.DEFAULT_CONTROLS, args.tiers,
                                 args.release_ref)
    except baseline_report.InputError as error:
        print(f"error: {error}")
        return 2
    for entry in items:
        control = f" [{entry['control']}]" if entry["control"] else ""
        fix = f"\n          fix: {entry['fix']}" if entry["fix"] and entry["status"] in ("FAIL", "WARN") else ""
        print(f"{entry['status']:8}  {entry['area']}{control}: {entry['message']}{fix}")
    counts = {s: sum(1 for e in items if e["status"] == s) for s in ("PASS", "FAIL", "WARN", "NOT RUN")}
    print(f"\n{root.name}: {counts['FAIL']} fail, {counts['WARN']} warn, {counts['PASS']} pass, "
          f"{counts['NOT RUN']} not run (tiers {', '.join(chosen)}). The doctor changed nothing.")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "schema": SCHEMA, "repository": root.name, "date": datetime.date.today().isoformat(),
            "tiers": chosen, "result": "fail" if counts["FAIL"] else "pass", "counts": counts, "items": items,
        }, indent=2) + "\n", encoding="utf-8")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
