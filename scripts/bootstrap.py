"""Propose, then apply, the standard's template files in a repository, without overwriting anyone's work.

    python3 scripts/bootstrap.py TARGET                 # dry run: say what would change, write nothing
    python3 scripts/bootstrap.py TARGET --diff          # dry run, with a diff for each file kept or updated
    python3 scripts/bootstrap.py TARGET --apply         # write the changes and the lock file
    python3 scripts/bootstrap.py TARGET --with .github/CODEOWNERS   # include an optional file
    python3 scripts/bootstrap.py --check-manifest       # validate templates/manifest.toml (check.py runs this)

The files come from templates/manifest.toml (template-manifest/1). For each one the target gets a status:

- create:  the target has no such file. Apply writes it.
- current: the target already matches the template. Nothing to do.
- update:  bootstrap wrote this file earlier, nobody has edited it since, and the template has
           changed. Apply replaces it. The lock file proves the "nobody has edited it" part.
- keep:    the file exists and differs from the template, and it isn't an untouched earlier copy.
           It is the repository's own work, so bootstrap never overwrites it. --diff shows the gap.

Apply writes only the manifest's targets and `.github/standard-lock.toml`, which records the
template version and the digest of each file as written. It needs a Git repository with a clean
working tree, so `git restore . && git clean -fd` (or dropping the branch) rolls everything back.
It never touches settings, secrets, branches or anything outside the target directory, and a
second run with the same templates changes nothing. Offline, standard library only (Python 3.11+).
"""

import argparse
import difflib
import hashlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "templates/manifest.toml"
LOCK = ".github/standard-lock.toml"
SCHEMA = "template-manifest/1"
REPORT = "bootstrap-report/1"


class Refused(Exception):
    pass


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def safe_target(target):
    """A relative path inside the repository, never into .git or upwards."""
    path = PurePosixPath(target)
    return bool(target) and bool(path.parts) and path.parts != (".",) and not path.is_absolute() \
        and ".." not in path.parts and path.parts[0].lower() != ".git" and "\\" not in target


def blocked(target_dir, target):
    """Why writing TARGET would leave the plain folders of TARGET_DIR, or None. Every part of the
    path is checked with lstat: a symlink anywhere, or a parent that is a file, blocks the write."""
    path = target_dir
    parts = PurePosixPath(target).parts
    for index, part in enumerate(parts):
        path = path / part
        if path.is_symlink():
            return f"{path.relative_to(target_dir).as_posix()} is a symbolic link"
        if index < len(parts) - 1 and path.exists() and not path.is_dir():
            return f"{path.relative_to(target_dir).as_posix()} is a file, not a folder"
    return None


def load_manifest(path=MANIFEST, root=ROOT):
    """Read and validate the manifest. Returns it, or raises Refused listing every problem."""
    try:
        manifest = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise Refused(f"{path}: cannot read the manifest ({error})")
    problems = []
    if manifest.get("schema") != SCHEMA:
        problems.append(f"schema must be {SCHEMA!r}")
    for field in ("version", "baseline", "python"):
        if not str(manifest.get(field, "")).strip():
            problems.append(f"no {field}")
    controls = root / "docs/baseline/controls.toml"
    if controls.is_file():
        released = tomllib.loads(controls.read_text(encoding="utf-8")).get("version")
        if manifest.get("baseline") != released:
            problems.append(f"baseline is {manifest.get('baseline')!r} but docs/baseline/controls.toml is {released!r}")
    seen = set()
    files = manifest.get("file", [])
    if not files:
        problems.append("no [[file]] entries")
    for entry in files:
        source, target = entry.get("source", ""), entry.get("target", "")
        if not (root / source).is_file():
            problems.append(f"{source!r}: source file does not exist")
        if not safe_target(target) or target == LOCK:
            problems.append(f"{target!r}: target must be a relative path inside the repository, not .git or the lock")
        if target in seen:
            problems.append(f"{target!r}: listed twice")
        seen.add(target)
        if not isinstance(entry.get("optional", False), bool):
            problems.append(f"{target!r}: optional must be true or false")
    if problems:
        raise Refused(f"{path}: " + "; ".join(problems))
    return manifest


def read_lock(target_dir):
    path = target_dir / LOCK
    why = blocked(target_dir, LOCK)
    if why:
        raise Refused(f"{path}: {why}; the lock file must be a plain file in the repository")
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8")).get("files", {})
    except tomllib.TOMLDecodeError as error:
        raise Refused(f"{path}: cannot read the lock file ({error}); fix or delete it first")


def plan(target_dir, manifest, include=(), root=ROOT):
    """One item per manifest file that applies: target, status, and the bytes to write."""
    lock = read_lock(target_dir)
    items = []
    for entry in manifest["file"]:
        target = entry["target"]
        if entry.get("optional") and target not in include:
            continue
        wanted = (root / entry["source"]).read_bytes()
        path = target_dir / target
        why = blocked(target_dir, target)
        if why or (path.exists() and not path.is_file()):
            items.append({"target": target, "status": "keep", "reason": why or "not a regular file", "data": wanted})
            continue
        if not path.exists():
            status, reason = "create", "missing"
        else:
            have = path.read_bytes()
            if have == wanted:
                status, reason = "current", "matches the template"
            elif lock.get(target) == digest(have):
                status, reason = "update", "untouched since bootstrap wrote it; the template changed"
            else:
                status, reason = "keep", "the repository's own version; never overwritten"
        items.append({"target": target, "status": status, "reason": reason, "data": wanted})
    return items


def clean_git(target_dir):
    inside = subprocess.run(["git", "-C", str(target_dir), "rev-parse", "--is-inside-work-tree"],
                            capture_output=True, text=True)
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        raise Refused(f"{target_dir} is not a Git working tree; apply needs Git so the change can be rolled back")
    dirty = subprocess.run(["git", "-C", str(target_dir), "status", "--porcelain"], capture_output=True, text=True)
    if dirty.stdout.strip():
        raise Refused(f"{target_dir} has uncommitted changes; commit or stash them first so the change can be rolled back")


def apply(target_dir, manifest, items):
    lock = read_lock(target_dir)
    for item in items:  # check every path again before the first write, so nothing is half applied
        why = blocked(target_dir, item["target"]) if item["status"] in ("create", "update") else None
        if why:
            raise Refused(f"{item['target']}: {why}; nothing was written")
    for item in items:
        if item["status"] in ("create", "update"):
            path = target_dir / item["target"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(item["data"])
        if item["status"] in ("create", "update", "current"):
            lock[item["target"]] = digest(item["data"])
    text = ("# Written by engineering-standards scripts/bootstrap.py. It records each template file as written,\n"
            "# so a later run can tell an untouched copy (safe to update) from your own edits (kept).\n"
            f'template_version = "{manifest["version"]}"\nbaseline = "{manifest["baseline"]}"\n\n[files]\n'
            + "".join(f'"{target}" = "{lock[target]}"\n' for target in sorted(lock)))
    path = target_dir / LOCK
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def show_diff(target_dir, item):
    try:
        have = (target_dir / item["target"]).read_text(encoding="utf-8").splitlines(keepends=True)
        want = item["data"].decode("utf-8").splitlines(keepends=True)
    except (OSError, UnicodeDecodeError):
        return "  (binary or unreadable; no diff)\n"
    return "".join(difflib.unified_diff(have, want, f"{item['target']} (yours)", f"{item['target']} (template)"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", nargs="?", help="repository to bootstrap")
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    parser.add_argument("--diff", action="store_true", help="show a diff for files kept or updated")
    parser.add_argument("--with", dest="include", action="append", default=[], metavar="TARGET",
                        help="include an optional file, by its target path")
    parser.add_argument("--json", help="write a bootstrap-report/1 JSON report here")
    parser.add_argument("--manifest", default=str(MANIFEST), help=argparse.SUPPRESS)
    parser.add_argument("--check-manifest", action="store_true", help="only validate the manifest")
    args = parser.parse_args(argv)
    try:
        manifest = load_manifest(args.manifest)
        if args.check_manifest:
            print(f"templates/manifest.toml: valid, version {manifest['version']}, baseline {manifest['baseline']}, "
                  f"{len(manifest['file'])} files")
            return 0
        if not args.target:
            raise Refused("give a target repository, or --check-manifest")
        target_dir = Path(args.target).resolve()
        if not target_dir.is_dir():
            raise Refused(f"{target_dir} is not a directory")
        unknown = set(args.include) - {e["target"] for e in manifest["file"] if e.get("optional")}
        if unknown:
            raise Refused(f"--with names no optional file: {', '.join(sorted(unknown))}")
        items = plan(target_dir, manifest, args.include)
        if args.apply:
            clean_git(target_dir)
            apply(target_dir, manifest, items)
    except Refused as error:
        print(f"refused: {error}")
        return 2
    for item in items:
        print(f"{item['status']:8} {item['target']} ({item['reason']})")
        if args.diff and item["status"] in ("keep", "update"):
            print(show_diff(target_dir, item), end="")
    counts = {s: sum(1 for i in items if i["status"] == s) for s in ("create", "update", "current", "keep")}
    done = "applied" if args.apply else "dry run, nothing written"
    print(f"{done}: {counts['create']} create, {counts['update']} update, {counts['current']} current, "
          f"{counts['keep']} kept as yours (template {manifest['version']}, baseline {manifest['baseline']})")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "schema": REPORT, "template_version": manifest["version"], "baseline": manifest["baseline"],
            "applied": args.apply, "counts": counts,
            "files": [{k: v for k, v in i.items() if k != "data"} for i in items]}, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
