"""Check that every automated baseline control traces to its checker and tests.

    python3 scripts/check_traceability.py [--write]

docs/baseline/traceability.toml lists, for each control whose check includes Auto,
the function in scripts/check_baseline.py that produces its result, at least one
test that expects its finding and one that expects none, and the checker's limits.
This script fails when:

- an Auto control has no entry, or an entry names a control that is not Auto;
- the checker is not in check_baseline.CHECKS, or neither it nor a function it
  calls names the control;
- a named test does not exist, or a failing test does not name the control;
- an entry has no limits;
- docs/baseline/traceability.md is not the page this file builds (--write rebuilds it).

The unit tests themselves run in check.py, so a listed test that stops passing fails there.
"""

import argparse
import ast
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROLS = ROOT / "docs/baseline/controls.toml"
TRACE = ROOT / "docs/baseline/traceability.toml"
PAGE = ROOT / "docs/baseline/traceability.md"
CHECKER = ROOT / "scripts/check_baseline.py"
TESTS = ROOT / "tests"
SOURCE_URL = "https://github.com/marmigrace/engineering-standards/blob/main/"


def auto_controls(controls):
    return {c["id"]: c for c in controls["control"] if c.get("status") != "retired" and "Auto" in c["check"]}


def functions(path):
    """{name: (source, names it calls)} for the top-level functions in PATH."""
    text = path.read_text(encoding="utf-8")
    found = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef):
            calls = {n.func.id for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            found[node.name] = (ast.get_source_segment(text, node), calls)
    return found


def checks_tuple(path):
    """The function names in check_baseline.CHECKS."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "CHECKS" for t in node.targets):
            return {e.id for e in node.value.elts}
    return set()


def tests(directory):
    """{module.Class.method: source} for every test method."""
    found = {}
    for path in sorted(directory.glob("test_*.py")):
        text = path.read_text(encoding="utf-8")
        for node in ast.parse(text).body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name.startswith("test_"):
                        found[f"{path.stem}.{node.name}.{item.name}"] = ast.get_source_segment(text, item)
    return found


def names_control(name, control, funcs, seen=None):
    """True when function NAME, or a function it calls in the same file, yields CONTROL."""
    seen = seen or set()
    if name in seen or name not in funcs:
        return False
    seen.add(name)
    source, calls = funcs[name]
    return f'"{control}"' in source or any(names_control(c, control, funcs, seen) for c in calls)


def problems(controls, trace, funcs, checks, found_tests):
    out = []
    auto = auto_controls(controls)
    entries = {}
    for entry in trace.get("trace", []):
        cid = entry.get("id", "?")
        if cid in entries:
            out.append(f"{cid}: listed twice")
        entries[cid] = entry
    for cid in sorted(set(auto) - set(entries)):
        out.append(f"{cid}: Auto control with no traceability entry")
    for cid in sorted(set(entries) - set(auto)):
        out.append(f"{cid}: has an entry but is not an Auto control")
    for cid, entry in sorted(entries.items()):
        if cid not in auto:
            continue
        checker = entry.get("checker", "")
        if checker not in checks:
            out.append(f"{cid}: checker {checker!r} is not in check_baseline.CHECKS")
        elif not names_control(checker, cid, funcs):
            out.append(f"{cid}: checker {checker} never yields {cid}")
        for kind in ("fails", "passes"):
            if not entry.get(kind):
                out.append(f"{cid}: no {kind} test")
            for test in entry.get(kind, []):
                if test not in found_tests:
                    out.append(f"{cid}: {kind} test {test} does not exist")
                elif kind == "fails" and cid not in found_tests[test]:
                    out.append(f"{cid}: fails test {test} does not name {cid}")
        if not str(entry.get("limits", "")).strip():
            out.append(f"{cid}: no limits")
    return out


def link(test):
    module, cls, method = test.split(".")
    return f"[`{cls}.{method}`]({SOURCE_URL}tests/{module}.py)"


def render(controls, trace):
    auto = auto_controls(controls)
    lines = [
        "<!-- Generated from traceability.toml by scripts/check_traceability.py --write. Do not edit. -->",
        "",
        "# Baseline traceability",
        "",
        "Each automated (Auto) control of the [baseline](index.md), the function in "
        f"[`scripts/check_baseline.py`]({SOURCE_URL}scripts/check_baseline.py) that produces its result, "
        "the tests that prove it fails and passes, and what an automated pass does not prove. "
        "`python3 scripts/check.py` fails when this list and the code drift apart.",
        "",
        "A check that cannot read its input is reported as `BLOCKED`, never as a pass, and fails the run. "
        "In the [JSON report](../delivery/baseline-action.md#json-report) every Auto control of that checker is `BLOCKED`.",
        "",
        "| Control | Checker | Fails in | Passes in | Limits |",
        "| --- | --- | --- | --- | --- |",
    ]
    for entry in sorted(trace.get("trace", []), key=lambda e: e["id"]):
        cid = entry["id"]
        title = auto.get(cid, {}).get("title", "")
        cells = [f"{cid} {title}", f"`{entry['checker']}`", "<br>".join(link(t) for t in entry["fails"]),
                 "<br>".join(link(t) for t in entry["passes"]), entry["limits"]]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(lines) + "\n"


def load():
    controls = tomllib.loads(CONTROLS.read_text(encoding="utf-8"))
    trace = tomllib.loads(TRACE.read_text(encoding="utf-8"))
    return controls, trace


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check baseline control traceability.")
    parser.add_argument("--write", action="store_true", help="rebuild docs/baseline/traceability.md")
    args = parser.parse_args(argv)
    controls, trace = load()
    found = problems(controls, trace, functions(CHECKER), checks_tuple(CHECKER), tests(TESTS))
    page = render(controls, trace)
    if args.write:
        PAGE.write_text(page, encoding="utf-8")
    elif not PAGE.is_file() or PAGE.read_text(encoding="utf-8") != page:
        found.append(f"{PAGE.relative_to(ROOT)} is out of date; run python3 scripts/check_traceability.py --write")
    for problem in found:
        print(problem)
    if found:
        print(f"{len(found)} traceability problem(s)")
        return 1
    print(f"{len(auto_controls(controls))} Auto controls trace to their checker and tests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
