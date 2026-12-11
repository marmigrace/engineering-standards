"""Check the lessons register and find the lessons that apply to a task.

The standard: https://github.com/marmigrace/engineering-standards/blob/main/docs/ai/learning-from-mistakes.md

Dependency-free (Python 3.11+, for tomllib). Run it from anywhere inside a
repository:

    python3 scripts/check_lessons.py                 # validate docs/lessons.toml
    python3 scripts/check_lessons.py --find PATH ...  # active lessons for these files or words

Validation fails on a malformed register, an active lesson with no recorded
approval, and an active lesson whose control does not exist. A repository
without a register passes: the register is optional until it holds a lesson.
"""

import argparse
import fnmatch
import re
import subprocess
import sys
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 and older: the baseline check reports this instead
    tomllib = None
from datetime import date
from pathlib import Path

DEFAULT = Path("docs/lessons.toml")
ID = re.compile(r"^LL-\d{4}$")
STATUSES = ("proposed", "active", "retired")
CAUSES = {
    "instructions": "missing, ambiguous or conflicting instructions",
    "knowledge": "stale or wrong knowledge",
    "context": "the right context was not retrieved or was lost between sessions",
    "judgement": "a reasoning or judgement error",
    "tool": "the wrong tool, or a defect in a tool",
    "validation": "a check was missing or did not catch the problem",
    "verification": "work was claimed done without evidence",
    "external": "an outside service or dependency failed",
}
SCOPE = re.compile(r"^(global|repo|(skill|tool|agent):[a-z0-9][a-z0-9-]*)$")
REQUIRED = ("id", "title", "status", "scope", "cause", "recorded", "what_happened", "rule", "evidence", "control", "applies_to")
OPTIONAL = ("approved_by", "recurrences", "superseded_by", "retired_reason")
# Zero-width, bidirectional and tag characters: a reviewer cannot see them, a model reads them (BL-47).
HIDDEN = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
MAX_TITLE = 80
MAX_RULE = 200


def repo_root():
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return Path(out.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return Path.cwd()


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def control_errors(control, root):
    """Return problems with a control reference: a path, optionally `path::name`, or `review: reason`."""
    if control.startswith("review:"):
        return [] if control[len("review:"):].strip() else ["control 'review:' needs a reason"]
    path, _, name = control.partition("::")
    file = root / path
    if not file.is_file():
        return [f"control file not found: {path}"]
    if name and not re.search(rf"\b{re.escape(name)}\b", file.read_text(encoding="utf-8", errors="replace")):
        return [f"control {name!r} not found in {path}"]
    return []


def validate(lessons, root):
    """Return a list of 'LL-NNNN: problem' strings for the register's lessons."""
    errors = []
    seen = set()
    ids = {lesson.get("id") for lesson in lessons}
    for index, lesson in enumerate(lessons, 1):
        lid = lesson.get("id", f"lesson {index}")
        problems = []
        for key in REQUIRED:
            if key not in lesson or lesson[key] in ("", []):
                problems.append(f"missing {key}")
        for key in lesson:
            if key not in REQUIRED and key not in OPTIONAL:
                problems.append(f"unknown field {key}")
        if not isinstance(lid, str) or not ID.match(lid):
            problems.append("id must look like LL-0001")
        elif lid in seen:
            problems.append("duplicate id")
        seen.add(lid)
        status = lesson.get("status")
        if status not in STATUSES:
            problems.append(f"status must be one of {', '.join(STATUSES)}")
        if "cause" in lesson and lesson["cause"] not in CAUSES:
            problems.append(f"cause must be one of {', '.join(CAUSES)}")
        if "scope" in lesson and not SCOPE.match(str(lesson["scope"])):
            problems.append("scope must be global, repo, or skill:/tool:/agent:<name>")
        if "recorded" in lesson and not isinstance(lesson["recorded"], date):
            problems.append("recorded must be a TOML date, such as 2026-12-11")
        if len(str(lesson.get("title", ""))) > MAX_TITLE:
            problems.append(f"title is longer than {MAX_TITLE} characters")
        if len(str(lesson.get("rule", ""))) > MAX_RULE:
            problems.append(f"rule is longer than {MAX_RULE} characters; keep the detail in what_happened")
        for key in ("evidence", "applies_to", "recurrences"):
            if key in lesson and not isinstance(lesson[key], list):
                problems.append(f"{key} must be a list")
        if any(HIDDEN.search(text) for value in lesson.values() for text in strings(value)):
            problems.append("hidden Unicode characters")
        approved = str(lesson.get("approved_by", "")).strip()
        if status == "active":
            if not approved:
                problems.append("an active lesson needs approved_by: the person who approved it")
            if isinstance(lesson.get("control"), str):
                problems.extend(control_errors(lesson["control"], root))
        if status == "proposed" and approved:
            problems.append("a proposed lesson cannot have approved_by; set status to active when a person approves it")
        if status == "retired":
            successor = lesson.get("superseded_by")
            if not successor and not lesson.get("retired_reason"):
                problems.append("a retired lesson needs superseded_by or retired_reason")
            if successor and successor not in ids:
                problems.append(f"superseded_by {successor} is not in the register")
        errors.extend(f"{lid}: {problem}" for problem in problems)
    return errors


def load(path):
    if tomllib is None:
        raise ValueError("reading the register needs Python 3.11 or later")
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    lessons = data.get("lesson", [])
    if not isinstance(lessons, list):
        raise ValueError("use [[lesson]] tables")
    return lessons


def matches(lesson, terms):
    """True when a term matches one of the lesson's applies_to patterns, or appears in its title or rule."""
    patterns = [str(p) for p in lesson.get("applies_to", [])]
    words = " ".join([str(lesson.get("title", "")), str(lesson.get("rule", ""))] + patterns).lower()
    for term in terms:
        if any(fnmatch.fnmatch(term, p) or fnmatch.fnmatch(term.lower(), p.lower()) for p in patterns):
            return True
        if term.lower() in words:
            return True
    return False


def find(lessons, terms):
    """Active lessons that apply to the terms, and how many proposed ones also match (not yet approved)."""
    active = [lesson for lesson in lessons if lesson.get("status") == "active" and matches(lesson, terms)]
    pending = sum(1 for lesson in lessons if lesson.get("status") == "proposed" and matches(lesson, terms))
    return active, pending


def summary(lessons):
    active = [lesson for lesson in lessons if lesson.get("status") == "active"]
    automated = sum(1 for lesson in active if not str(lesson.get("control", "")).startswith("review:"))
    proposed = sum(1 for lesson in lessons if lesson.get("status") == "proposed")
    recurred = sum(1 for lesson in lessons if lesson.get("recurrences"))
    return (
        f"{len(lessons)} lesson(s): {len(active)} active ({automated} with an automated control), "
        f"{proposed} proposed, {recurred} recurred"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=Path, help=f"register to check (default {DEFAULT})")
    parser.add_argument("--find", nargs="+", metavar="TERM", help="print active lessons for these paths or words")
    args = parser.parse_args(argv)
    root = repo_root()
    path = args.file or root / DEFAULT
    if not path.is_file():
        print(f"No lessons register at {path}; nothing to check")
        return 0
    try:
        lessons = load(path)
    except ValueError as error:  # tomllib.TOMLDecodeError is a ValueError
        print(f"{path}: {error}")
        return 1
    if args.find:
        active, pending = find(lessons, args.find)
        for lesson in active:
            print(f"{lesson['id']} {lesson['title']}\n  Rule: {lesson['rule']}\n  Control: {lesson['control']}")
        print(f"{len(active)} active lesson(s) apply" + (f"; {pending} proposed lesson(s) match but are not approved" if pending else ""))
        return 0
    errors = validate(lessons, root)
    for error in errors:
        print(f"{path.name}: {error}")
    print(summary(lessons))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
