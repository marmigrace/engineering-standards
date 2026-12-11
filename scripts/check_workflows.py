"""Check GitHub Actions workflows against the automated rules of the workflow standard.

The standard: https://github.com/marmigrace/engineering-standards/blob/main/docs/delivery/github-actions.md

Dependency-free (Python 3.9+). It reads workflow files line by line, so it
expects ordinary block-style YAML as GitHub's own examples use. Run it from
anywhere inside a repository:

    python3 scripts/check_workflows.py [PATH ...]

With no PATH it checks .github/workflows/*.yml and *.yaml, and any
templates/*workflow*.yml, under the repository root. Given paths may be files
or directories.

An exception is a comment in the workflow file itself, with a reason:

    # workflow-check: allow GA-06 the release job pushes a tag with this token

It covers that rule for the whole file. An exception without a reason is an error.
The rules that need judgement (permissions per job, caching, runner choice and
so on) are Review items in the standard and are not checked here. Pinning,
the top-level token and risky triggers are baseline controls BL-07 to BL-09,
which scripts/check_baseline.py checks.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

STANDARD_URL = "https://github.com/marmigrace/engineering-standards/blob/main/docs/delivery/github-actions.md"
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FILE_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.yml$")
KEY = re.compile(r"""^(\s*)(?:-\s+)?(['"]?)([A-Za-z_][\w.-]*)\2\s*:(?:\s+(.*))?$""")
ALLOW = re.compile(r"#\s*workflow-check:\s*allow\s+(GA-\d{2})\b[\s:-]*(.*)$")
# Values a person outside the repository can set: titles, bodies, branch names,
# commit messages and the like. Inside run: they become shell code (template injection).
UNTRUSTED = re.compile(
    r"\$\{\{[^}]*\b(github\.head_ref"
    r"|github\.event\.(?!repository\.|inputs\.)[\w.\[\]*'\"-]*\b(title|body|message|name|email|ref|label|description|default_branch|page_name)\b)"
)
RULES = {
    "GA-01": "workflow file name is lower kebab-case with the .yml extension",
    "GA-02": "workflow has a top-level name equal to its file name without .yml",
    "GA-03": "job ids are lower kebab-case",
    "GA-04": "every job that runs steps sets timeout-minutes",
    "GA-05": "workflow sets top-level concurrency",
    "GA-06": "actions/checkout sets persist-credentials: false",
    "GA-07": "reusable workflow calls pass named secrets, not secrets: inherit",
    "GA-08": "run: scripts take untrusted event values through env:, not ${{ }}",
    "GA-09": "multi-line run: steps have a name",
}


def indent(line):
    return len(line) - len(line.lstrip(" "))


def content(line):
    """True for lines that carry YAML structure (not blank, not a comment)."""
    stripped = line.strip()
    return bool(stripped) and not stripped.startswith("#")


def strip_comment(value):
    return re.split(r"\s+#", value, maxsplit=1)[0].strip() if value else ""


def blocks(lines, start, end, level):
    """Yield (line index, key, value) for keys at exactly `level` indent in lines[start:end]."""
    for i in range(start, end):
        if not content(lines[i]) or indent(lines[i]) != level:
            continue
        match = KEY.match(lines[i])
        if match and not lines[i].lstrip().startswith("-"):
            yield i, match.group(3), strip_comment(match.group(4))


def block_end(lines, start, level, sequence=False):
    """Index of the first content line after `start` with indent <= level.

    With sequence=True, list items at the same indent as the key still belong to
    it (YAML allows `steps:` followed by `- ` at the same indent).
    """
    for i in range(start + 1, len(lines)):
        if not content(lines[i]) or indent(lines[i]) > level:
            continue
        if sequence and indent(lines[i]) == level and lines[i].lstrip().startswith("- "):
            continue
        return i
    return len(lines)


def child_level(lines, start, end):
    for i in range(start + 1, end):
        if content(lines[i]):
            return indent(lines[i])
    return None


def steps_of(lines, start, end):
    """Yield (first line index, end index, item indent) for each list item in lines[start:end]."""
    items = [i for i in range(start, end) if content(lines[i]) and lines[i].lstrip().startswith("- ")]
    if not items:
        return
    level = indent(lines[items[0]])
    items = [i for i in items if indent(lines[i]) == level]
    for n, first in enumerate(items):
        last = items[n + 1] if n + 1 < len(items) else end
        yield first, last, level


def step_keys(lines, first, last, level):
    """Keys of one step: the key on the '- ' line and keys at the item's content indent."""
    keys = {}
    head = KEY.match(lines[first])
    key_level = level + 2
    if head:
        keys[head.group(3)] = (first, strip_comment(head.group(4)))
    for i in range(first + 1, last):
        if content(lines[i]) and indent(lines[i]) == key_level:
            match = KEY.match(lines[i])
            if match:
                keys[match.group(3)] = (i, strip_comment(match.group(4)))
    return keys, key_level


def check_step(name, lines, first, last, level, job):
    keys, key_level = step_keys(lines, first, last, level)
    uses = keys.get("uses", (None, ""))[1]
    if re.match(r"^['\"]?actions/checkout@", uses):
        with_line = keys.get("with", (None, None))[0]
        persisted = True
        if with_line is not None:
            end = block_end(lines, with_line, key_level)
            for i in range(with_line + 1, end):
                if re.match(r"^\s*persist-credentials:\s*['\"]?false['\"]?\s*(#.*)?$", lines[i]):
                    persisted = False
        if persisted:
            yield "GA-06", f"{name}:{first + 1}", f"job {job}: actions/checkout keeps the token on disk; set persist-credentials: false"
    if "run" in keys:
        run_line, value = keys["run"]
        multi = value.startswith(("|", ">"))
        end = block_end(lines, run_line, key_level) if multi else run_line + 1
        end = min(end, last)
        script = [lines[run_line]] + lines[run_line + 1:end]
        for offset, text in enumerate(script):
            if UNTRUSTED.search(text):
                yield "GA-08", f"{name}:{run_line + 1 + offset}", (
                    f"job {job}: untrusted {UNTRUSTED.search(text).group(1)} in run:; "
                    "pass it through env: and quote the variable"
                )
        if multi and "name" not in keys:
            yield "GA-09", f"{name}:{first + 1}", f"job {job}: multi-line run: step has no name"


def check_file(path, display, is_workflow_dir):
    lines = path.read_text(encoding="utf-8").splitlines()
    allowed, bad_allows = {}, []
    for number, line in enumerate(lines, 1):
        match = ALLOW.search(line)
        if match:
            if match.group(2).strip():
                allowed[match.group(1)] = match.group(2).strip()
            else:
                bad_allows.append((match.group(1), number))
    found = []
    for rule, number in bad_allows:
        found.append((rule, f"{display}:{number}", "exception has no reason"))

    if is_workflow_dir and not FILE_NAME.match(path.name):
        found.append(("GA-01", display, f"rename to lower kebab-case .yml, e.g. {kebab_name(path.name)}"))

    top = {key: (i, value) for i, key, value in blocks(lines, 0, len(lines), 0)}
    stem = re.sub(r"\.ya?ml$", "", path.name)
    if "name" not in top:
        found.append(("GA-02", display, f"no top-level name:; use name: {kebab_name(path.name)[:-4]}"))
    elif is_workflow_dir and top["name"][1].strip("'\"") != stem:
        found.append(("GA-02", f"{display}:{top['name'][0] + 1}", f"name: {top['name'][1]} should be {stem}"))
    reusable_only = False
    if "on" in top:
        on_line, value = top["on"]
        if value:
            triggers = set(re.findall(r"[a-z_]+", value))
        else:
            level = child_level(lines, on_line, block_end(lines, on_line, 0))
            triggers = {k for _, k, _ in blocks(lines, on_line + 1, block_end(lines, on_line, 0), level)} if level else set()
        reusable_only = triggers == {"workflow_call"}
    if "concurrency" not in top and not reusable_only:
        found.append(("GA-05", display, "no top-level concurrency:; cancel superseded runs or queue them"))

    if "jobs" in top:
        jobs_line = top["jobs"][0]
        jobs_end = block_end(lines, jobs_line, 0)
        job_level = child_level(lines, jobs_line, jobs_end)
        job_ids = list(blocks(lines, jobs_line + 1, jobs_end, job_level)) if job_level else []
        for n, (line_index, job, _) in enumerate(job_ids):
            end = job_ids[n + 1][0] if n + 1 < len(job_ids) else jobs_end
            if not KEBAB.match(job):
                found.append(("GA-03", f"{display}:{line_index + 1}", f"job id {job} is not lower kebab-case"))
            level = child_level(lines, line_index, end)
            keys = {k: (i, v) for i, k, v in blocks(lines, line_index + 1, end, level)} if level else {}
            if "uses" in keys:
                secrets = keys.get("secrets", (None, ""))[1]
                if secrets.strip("'\"") == "inherit":
                    found.append(("GA-07", f"{display}:{keys['secrets'][0] + 1}", f"job {job}: secrets: inherit"))
                continue
            if "timeout-minutes" not in keys:
                found.append(("GA-04", f"{display}:{line_index + 1}", f"job {job} has no timeout-minutes (the default is 360)"))
            if "steps" in keys:
                steps_line = keys["steps"][0]
                steps_end = block_end(lines, steps_line, level, sequence=True)
                for first, last, item_level in steps_of(lines, steps_line + 1, steps_end):
                    found.extend(check_step(display, lines, first, last, item_level, job))

    return [f for f in found if f[0] not in allowed]


def kebab_name(name):
    stem = re.sub(r"\.ya?ml$", "", name)
    stem = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", stem)
    stem = re.sub(r"[^A-Za-z0-9]+", "-", stem).strip("-").lower()
    return f"{stem}.yml"


def repository_root(start):
    result = subprocess.run(["git", "-C", str(start), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return Path(result.stdout.strip()) if result.returncode == 0 else Path(start).resolve()


def default_files(root):
    files = []
    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        files += sorted(p for p in workflows.iterdir() if p.suffix in (".yml", ".yaml") and p.is_file())
    templates = root / "templates"
    if templates.is_dir():
        files += sorted(templates.glob("*workflow*.yml"))
    return files


def findings(paths=None, root=None):
    root = Path(root) if root else repository_root(Path.cwd())
    files = []
    for given in paths or []:
        given = Path(given)
        files += default_files(given) if given.is_dir() else [given]
    if not paths:
        files = default_files(root)
    results = []
    for path in files:
        path = path.resolve()
        try:
            display = path.relative_to(root.resolve()).as_posix()
        except ValueError:
            display = path.as_posix()
        results += check_file(path, display, path.parent.name == "workflows")
    return results, len(files)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="*", help="workflow files or repository directories")
    args = parser.parse_args(argv)
    results, count = findings(args.paths)
    for rule, where, message in results:
        print(f"{rule} {where}: {message}")
    if results:
        print(f"\n{len(results)} workflow finding(s) in {count} file(s). Rules: {STANDARD_URL}")
        return 1
    print(f"Workflow conventions: {count} file(s) checked, no findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
