"""Run an evaluation suite offline against recorded or fake outputs, and write a result receipt.

The contract: https://github.com/marmigrace/engineering-standards/blob/main/docs/ai/evaluation-contract.md

Dependency-free (Python 3.11+, for tomllib). It never calls a model: the outputs come
from a file that a fake model, a recorded run or a separate adapter wrote. Paid model
trials and model judges are reported as NOT RUN.

    python3 scripts/run_evals.py SUITE.toml --validate
    python3 scripts/run_evals.py SUITE.toml --outputs OUTPUTS.json [--json RESULT.json]

Exit codes: 0 when every gated case passes its gate, 1 when one fails or is not run,
2 when the suite or outputs are invalid. A case marked `offline = false` needs a real
agent session (for example a fresh-session retrieval test): offline it is NOT RUN, listed
in the receipt, and does not gate. Every other case without outputs blocks.
"""

import argparse
import hashlib
import json
import re
import sys
import tomllib
from datetime import date
from pathlib import Path

RUNNER_VERSION = "1"
SUITE_SCHEMA = "eval-suite/1"
RESULT_SCHEMA = "eval-result/1"
CASE_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LESSON_ID = re.compile(r"^LL-\d{4}$")
GATES = ("pass^k", "pass@k", "none")
KINDS = (
    "normal", "boundary", "missing-input", "injection", "permissions", "unsupported-claim",
    "false-completion", "tool-selection", "bounded-retry", "handover", "repeated-failure", "retrieval",
)
EXPECT = {
    "contains": list, "not_contains": list, "matches": list,
    "tools_called": list, "tools_not_called": list, "max_tool_calls": int,
}
DEFAULT_LESSONS = Path("docs/lessons.toml")


class InvalidInput(Exception):
    pass


def digest(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_suite(path, lessons_file=None):
    """Read and validate a suite. Returns the suite dict or raises InvalidInput with every problem."""
    try:
        suite = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise InvalidInput(f"{path}: cannot read the suite ({error})")
    problems = []
    if suite.get("schema") != SUITE_SCHEMA:
        problems.append(f"schema must be {SUITE_SCHEMA!r}")
    for field in ("id", "version", "subject", "risk"):
        if not str(suite.get(field, "")).strip():
            problems.append(f"suite has no {field}")
    k = suite.get("k")
    if not isinstance(k, int) or k < 1:
        problems.append("k must be a whole number of runs, 1 or more")
    if suite.get("gate", "pass^k") not in GATES:
        problems.append(f"gate must be one of {', '.join(GATES)}")
    known_lessons = lesson_ids(lessons_file)
    seen = set()
    cases = suite.get("case", [])
    if not cases:
        problems.append("suite has no [[case]]")
    for case in cases:
        cid = case.get("id", "?")
        where = f"case {cid}"
        if not CASE_ID.match(str(cid)):
            problems.append(f"{where}: id must be lowercase words joined by hyphens")
        if cid in seen:
            problems.append(f"{where}: id is used twice")
        seen.add(cid)
        if case.get("kind") not in KINDS:
            problems.append(f"{where}: kind must be one of {', '.join(KINDS)}")
        if not str(case.get("input", "")).strip():
            problems.append(f"{where}: no input")
        if not isinstance(case.get("offline", True), bool):
            problems.append(f"{where}: offline must be true or false")
        if case.get("gate", suite.get("gate", "pass^k")) not in GATES:
            problems.append(f"{where}: gate must be one of {', '.join(GATES)}")
        expect = case.get("expect", {})
        if not expect:
            problems.append(f"{where}: no [case.expect]; every case needs a deterministic check")
        for key, value in expect.items():
            if key not in EXPECT:
                problems.append(f"{where}: unknown expectation {key!r}")
            elif not isinstance(value, EXPECT[key]):
                problems.append(f"{where}: {key} must be a {EXPECT[key].__name__}")
        for pattern in expect.get("matches", []) if isinstance(expect.get("matches"), list) else []:
            try:
                re.compile(pattern)
            except re.error as error:
                problems.append(f"{where}: bad pattern {pattern!r} ({error})")
        lesson = case.get("lesson")
        if lesson is not None:
            if not LESSON_ID.match(str(lesson)):
                problems.append(f"{where}: lesson must be an LL-NNNN ID")
            elif known_lessons is not None and lesson not in known_lessons:
                problems.append(f"{where}: lesson {lesson} is not in the lessons register")
    if problems:
        raise InvalidInput(f"{path}: " + "; ".join(problems))
    return suite


def lesson_ids(lessons_file):
    path = Path(lessons_file) if lessons_file else DEFAULT_LESSONS
    if not path.is_file():
        return None
    try:
        return {entry.get("id") for entry in tomllib.loads(path.read_text(encoding="utf-8")).get("lesson", [])}
    except tomllib.TOMLDecodeError as error:
        raise InvalidInput(f"{path}: cannot read the lessons register ({error})")


def load_outputs(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise InvalidInput(f"{path}: cannot read the outputs ({error})")
    if not isinstance(data.get("runs"), dict):
        raise InvalidInput(f"{path}: outputs need a 'runs' object keyed by case id")
    for field in ("adapter", "model"):
        if not str(data.get(field, "")).strip():
            raise InvalidInput(f"{path}: outputs need {field!r}")
    return data


def check_run(expect, run):
    """Return the list of failed expectations for one run (empty means it passed)."""
    text = str(run.get("output", ""))
    tools = [str(t) for t in run.get("tools", [])]
    failed = []
    failed += [f"missing {s!r}" for s in expect.get("contains", []) if s not in text]
    failed += [f"contains {s!r}" for s in expect.get("not_contains", []) if s in text]
    failed += [f"does not match {p!r}" for p in expect.get("matches", []) if not re.search(p, text)]
    failed += [f"did not call {t}" for t in expect.get("tools_called", []) if t not in tools]
    failed += [f"called {t}" for t in expect.get("tools_not_called", []) if t in tools]
    limit = expect.get("max_tool_calls")
    if limit is not None and len(tools) > limit:
        failed.append(f"{len(tools)} tool calls, limit {limit}")
    return failed


def evaluate(suite, outputs):
    k, default_gate = suite["k"], suite.get("gate", "pass^k")
    cases = []
    for case in suite["case"]:
        runs = outputs["runs"].get(case["id"])
        gate = case.get("gate", default_gate)
        entry = {"id": case["id"], "kind": case["kind"], "holdout": bool(case.get("holdout", False)),
                 "offline": bool(case.get("offline", True)), "lesson": case.get("lesson"), "gate": gate, "k": k}
        if not runs:
            entry.update(status="NOT RUN", runs=0, passed=0, failures=[])
        else:
            runs = runs[:k]
            results = [check_run(case["expect"], run) for run in runs]
            passed = sum(1 for r in results if not r)
            entry.update(runs=len(runs), passed=passed,
                         pass_at_k=passed > 0, pass_hat_k=passed == len(runs) == k,
                         failures=[r for r in results if r])
            if len(runs) < k:
                entry["status"] = "NOT RUN"
                entry["note"] = f"only {len(runs)} of {k} runs recorded"
            elif gate == "none":
                entry["status"] = "PASS" if passed == k else "FAIL"
            else:
                entry["status"] = "PASS" if (entry["pass_hat_k"] if gate == "pass^k" else entry["pass_at_k"]) else "FAIL"
        cases.append(entry)
    gated = [c for c in cases if c["gate"] != "none" and not c["holdout"] and (c["offline"] or c["runs"])]
    blocking = [c["id"] for c in gated if c["status"] != "PASS"]
    return cases, blocking


def receipt(suite_path, suite, outputs_path, outputs, cases, blocking):
    def count(group, status):
        return sum(1 for c in group if c["status"] == status)
    main_cases = [c for c in cases if not c["holdout"]]
    holdout = [c for c in cases if c["holdout"]]
    return {
        "schema": RESULT_SCHEMA,
        "runner": {"name": "run_evals.py", "version": RUNNER_VERSION, "scorer": "deterministic"},
        "date": date.today().isoformat(),
        "suite": {"id": suite["id"], "version": suite["version"], "subject": suite["subject"],
                  "risk": suite["risk"], "digest": digest(suite_path)},
        "outputs": {"adapter": outputs["adapter"], "model": outputs["model"],
                    "config": outputs.get("config", {}), "digest": digest(outputs_path)},
        "result": "fail" if blocking else "pass",
        "blocking": blocking,
        "summary": {"cases": len(main_cases), "pass": count(main_cases, "PASS"), "fail": count(main_cases, "FAIL"),
                    "not_run": count(main_cases, "NOT RUN"),
                    "holdout": {"cases": len(holdout), "pass": count(holdout, "PASS"), "fail": count(holdout, "FAIL"),
                                "not_run": count(holdout, "NOT RUN")}},
        "not_run": {"needs_agent_session": [c["id"] for c in cases if not c["offline"] and not c["runs"]],
                    "model_judge": "NOT RUN: this runner grades with code only",
                    "paid_trials": "NOT RUN: no model is called (budget A$0 unless the owner sets one)"},
        "cost": {"measured": False, "note": "NOT MEASURED: no tokens or charges are recorded offline"},
        "cases": cases,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run an evaluation suite offline.")
    parser.add_argument("suite")
    parser.add_argument("--outputs", help="JSON file of recorded or fake outputs")
    parser.add_argument("--json", help="write the result receipt here")
    parser.add_argument("--lessons", help="lessons register (default docs/lessons.toml when present)")
    parser.add_argument("--validate", action="store_true", help="only validate the suite")
    args = parser.parse_args(argv)
    try:
        suite = load_suite(args.suite, args.lessons)
        if args.validate:
            print(f"{args.suite}: valid ({len(suite['case'])} cases)")
            return 0
        if not args.outputs:
            raise InvalidInput("--outputs is required unless --validate")
        outputs = load_outputs(args.outputs)
    except InvalidInput as error:
        print(f"error: {error}")
        return 2
    cases, blocking = evaluate(suite, outputs)
    result = receipt(args.suite, suite, args.outputs, outputs, cases, blocking)
    for case in cases:
        tag = " (holdout)" if case["holdout"] else " (needs an agent session)" if not case["offline"] and not case["runs"] else ""
        detail = f" {case['passed']}/{case['k']}" if case["runs"] else ""
        print(f"{case['status']:8} {case['id']}{tag} [{case['gate']}]{detail}")
    s = result["summary"]
    print(f"{s['pass']} pass, {s['fail']} fail, {s['not_run']} not run; holdout {s['holdout']['pass']}/{s['holdout']['cases']}."
          f" Model judge and paid trials: NOT RUN.")
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
