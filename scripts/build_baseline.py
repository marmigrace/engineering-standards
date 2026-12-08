"""Generate the control tables in docs/baseline/index.md from docs/baseline/controls.toml.

    python3 scripts/build_baseline.py          # rewrite the generated part of the page
    python3 scripts/build_baseline.py --check  # fail if the page is out of date or the data is invalid

Only the text between the BEGIN and END markers in the page is generated; the
prose around it is edited by hand. Needs Python 3.11+ (tomllib) and nothing else.
"""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs/baseline/controls.toml"
PAGE = ROOT / "docs/baseline/index.md"
BEGIN = "<!-- BEGIN GENERATED: edit docs/baseline/controls.toml, then run python3 scripts/build_baseline.py -->"
END = "<!-- END GENERATED -->"
ID = re.compile(r"^BL-\d{2}$")
METHODS = ("Auto", "Review", "Setting")
METHOD = re.compile(r"\b(Auto|Review|Setting)\b")
STATUSES = ("Draft", "Released")


def slug(text):
    """Heading anchor as MkDocs and GitHub both build it for these headings."""
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def methods(check):
    found = set(METHOD.findall(check))
    return [m for m in METHODS if m in found]


def validate(data):
    errors = []
    if not re.fullmatch(r"\d{4}\.\d{2}", str(data.get("version", ""))):
        errors.append("version must look like YYYY.MM")
    if data.get("status") not in STATUSES:
        errors.append(f"status must be one of {', '.join(STATUSES)}")
    tiers = [t.get("id") for t in data.get("tier", [])]
    if not tiers or len(set(tiers)) != len(tiers):
        errors.append("tiers must be listed once each")
    previous = ""
    for control in data.get("control", []):
        cid = control.get("id", "?")
        for field in ("id", "tier", "title", "requirement", "check"):
            if not str(control.get(field, "")).strip():
                errors.append(f"{cid}: missing {field}")
        if not ID.match(cid):
            errors.append(f"{cid}: id must look like BL-NN")
        elif cid <= previous:
            errors.append(f"{cid}: ids must be unique and in ascending order")
        else:
            previous = cid
        if control.get("tier") not in tiers:
            errors.append(f"{cid}: unknown tier {control.get('tier')!r}")
        if not methods(control.get("check", "")):
            errors.append(f"{cid}: check must name Auto, Review or Setting")
    return errors


def render(data):
    controls = data["control"]
    lines = [
        BEGIN,
        "",
        "| Version | Status | Controls | Machine-readable |",
        "| --- | --- | --- | --- |",
        f"| {data['version']} | {data['status']} | {len(controls)} | [controls.toml](controls.toml) |",
        "",
        "## At a glance",
        "",
        "| Tier | Applies to | Controls | Auto | Review | Setting |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for tier in data["tier"]:
        members = [c for c in controls if c["tier"] == tier["id"]]
        counts = [sum(m in methods(c["check"]) for c in members) for m in METHODS]
        heading = f"{tier['name']}: {tier['applies'].lower()}"
        lines.append(
            f"| [{tier['name']}](#{slug(heading)}) | {tier['applies']} | {len(members)} | "
            + " | ".join(str(n) for n in counts) + " |"
        )
    lines += ["", "A control can be checked more than one way, so the method columns can add up to more than the total."]
    for tier in data["tier"]:
        members = [c for c in controls if c["tier"] == tier["id"]]
        lines += ["", f"## {tier['name']}: {tier['applies'].lower()}", "", "| ID | Control | Check |", "| --- | --- | --- |"]
        for c in members:
            anchor = slug(f"{c['id']}: {c['title']}")
            lines.append(f"| [{c['id']}](#{anchor}) | {c['title']} | {', '.join(methods(c['check']))} |")
        for c in members:
            lines += [
                "",
                f"### {c['id']}: {c['title']}",
                "",
                c["requirement"].rstrip(".") + ".",
                "",
                f"**Check:** {c['check']} · **Tier:** {tier['name']}",
            ]
    lines += ["", END]
    return "\n".join(lines)


def build(page_text, data):
    start, end = page_text.find(BEGIN), page_text.find(END)
    if start < 0 or end < start:
        raise ValueError(f"{PAGE.relative_to(ROOT)} needs the BEGIN and END GENERATED markers")
    return page_text[:start] + render(data) + page_text[end + len(END):]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    check_only = "--check" in argv
    data = tomllib.loads(DATA.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"{DATA.relative_to(ROOT)}: {error}")
        return 1
    current = PAGE.read_text(encoding="utf-8")
    expected = build(current, data)
    if check_only:
        if current != expected:
            print(f"{PAGE.relative_to(ROOT)} is out of date; run python3 scripts/build_baseline.py")
            return 1
        print(f"Baseline page matches controls.toml ({len(data['control'])} controls, version {data['version']})")
        return 0
    if current != expected:
        PAGE.write_text(expected, encoding="utf-8")
        print(f"Updated {PAGE.relative_to(ROOT)}")
    else:
        print(f"{PAGE.relative_to(ROOT)} already up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
