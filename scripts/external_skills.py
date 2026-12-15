"""Inspect pinned external skills locally. Never run their instructions or tools."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
OID = re.compile(r"[0-9a-f]{40}")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TARGETS = {"github-copilot": ".github/skills", "claude-code": ".claude/skills",
           "codex": ".agents/skills", "gemini-cli": ".gemini/skills"}
DISCOVERY = {".agents", ".github", ".claude", ".gemini", ".codex", ".copilot", ".cursor"}
POLICIES = {"pilot-docs-only", "review-only", "restricted"}
MAX_FILE = 2_000_000
MAX_PACKAGE = 10_000_000


def sha(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def blob_oid(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def read_json(path):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("Duplicate JSON key")
            obj[key] = value
        return obj
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("Expected JSON object")
    return data


def relative(value):
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("Invalid relative path")
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or str(path) != value or any(
            p in {".", ".."} or p.casefold() == ".git" or ":" in p or
            any(ord(c) < 32 for c in p) for p in path.parts):
        raise ValueError("Unsafe relative path")
    return value


def load_lock(path):
    lock = read_json(path)
    if (lock.get("schema") != "external-skills-lock/1" or
            not re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", lock["source"]) or
            lock["licence"]["spdx"] != "MIT"):
        raise ValueError("Unsupported lock or licence")
    for oid in (lock["commit"], lock["tree"], lock["licence"]["blob"], lock["manifest"]["blob"]):
        if not OID.fullmatch(oid):
            raise ValueError("Require full immutable Git object IDs")
    relative(lock["licence"]["path"])
    relative(lock["manifest"]["path"])
    seen = set()
    if not isinstance(lock["skills"], dict) or not lock["skills"]:
        raise ValueError("No skills selected")
    for name, row in lock["skills"].items():
        if (not NAME.fullmatch(name) or relative(row["path"]).split("/")[-1] != name or
                row["path"] in seen or not OID.fullmatch(row["tree"]) or
                not OID.fullmatch(row["skill_blob"]) or row["policy"] not in POLICIES or
                type(row["files"]) is not int or not 0 < row["files"] <= 2000):
            raise ValueError("Invalid or duplicate skill pin")
        seen.add(row["path"])
    if not isinstance(lock["profiles"], dict) or not lock["profiles"]:
        raise ValueError("No profiles selected")
    for profile, names in lock["profiles"].items():
        if (not NAME.fullmatch(profile) or not isinstance(names, list) or not names or
                len(set(names)) != len(names) or not set(names) <= lock["skills"].keys()):
            raise ValueError("Invalid profile selection")
    return lock


def git(source, *args):
    # Do not inherit a caller's repository redirection or allow lazy fetch/replacements.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0",
               GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", "-c", "protocol.allow=never", "-C", str(source), *args],
                          env=env, capture_output=True, check=True, timeout=20).stdout


def read_blob(source, oid):
    if not OID.fullmatch(oid):
        raise ValueError("Invalid blob ID")
    size = int(git(source, "cat-file", "-s", oid))
    if size > MAX_FILE:
        raise ValueError("File exceeds review limit")
    data = git(source, "cat-file", "blob", oid)
    if len(data) != size or blob_oid(data) != oid:
        raise ValueError("Blob integrity mismatch")
    return data


def inspect(source, lock, names):
    commit = lock["commit"]
    if git(source, "rev-parse", "--verify", commit + "^{commit}").decode().strip() != commit:
        raise ValueError("Commit unavailable")
    if git(source, "rev-parse", commit + "^{tree}").decode().strip() != lock["tree"]:
        raise ValueError("Source tree mismatch")
    for entry in (lock["licence"], lock["manifest"]):
        if git(source, "rev-parse", commit + ":" + entry["path"]).decode().strip() != entry["blob"]:
            raise ValueError("Licence or manifest pin mismatch")
    licence = read_blob(source, lock["licence"]["blob"])
    manifest_data = read_blob(source, lock["manifest"]["blob"])
    packages = {}
    for name in names:
        row = lock["skills"][name]
        plugin = row.get("plugin")
        plugin_version = row.get("plugin_version")
        if plugin is not None or plugin_version is not None:
            if not isinstance(plugin, str) or not isinstance(plugin_version, str):
                raise ValueError("Incomplete plugin pin")
            parts = PurePosixPath(row["path"]).parts
            try:
                skills_index = parts.index("skills")
            except ValueError as error:
                raise ValueError("Plugin skill path has no skills directory") from error
            if skills_index < 1 or skills_index != len(parts) - 2 or parts[skills_index - 1] != plugin:
                raise ValueError("Plugin skill path does not match its plugin pin")
            plugin_root = "/".join(parts[:skills_index])
            plugin_manifest_path = f"{plugin_root}/.claude-plugin/plugin.json"
            plugin_blob = git(source, "rev-parse", f"{commit}:{plugin_manifest_path}").decode().strip()
            try:
                plugin_manifest = json.loads(read_blob(source, plugin_blob))
                marketplace = json.loads(manifest_data)
            except (ValueError, UnicodeDecodeError) as error:
                raise ValueError("Invalid plugin or marketplace manifest") from error
            if not isinstance(plugin_manifest, dict) or not isinstance(marketplace, dict):
                raise ValueError("Invalid plugin or marketplace manifest")
            if plugin_manifest.get("name") != plugin or plugin_manifest.get("version") != plugin_version:
                raise ValueError("Plugin pin mismatch")
            listed_plugins = marketplace.get("plugins") if isinstance(marketplace, dict) else None
            if listed_plugins is not None:
                if not isinstance(listed_plugins, list):
                    raise ValueError("Invalid marketplace plugin list")
                entries = [entry for entry in listed_plugins
                           if isinstance(entry, dict) and entry.get("name") == plugin]
                if len(entries) != 1:
                    raise ValueError("Marketplace plugin pin mismatch")
                source_path = entries[0].get("source")
                if isinstance(source_path, str) and source_path.removeprefix("./").rstrip("/") != plugin_root:
                    raise ValueError("Marketplace plugin source mismatch")
        if git(source, "rev-parse", commit + ":" + row["path"]).decode().strip() != row["tree"]:
            raise ValueError(f"Skill tree mismatch: {name}")
        entries = git(source, "ls-tree", "-r", "-z", row["tree"]).split(b"\0")
        files, metadata, folded, prefixes, total = {}, {}, set(), {}, 0
        for record in filter(None, entries):
            info, raw = record.split(b"\t", 1)
            mode, kind, oid = info.decode().split()
            path = relative(raw.decode("utf-8"))
            if (kind != "blob" or mode not in {"100644", "100755"} or
                    path.casefold() in folded or path.split("/")[0].casefold() == "license"):
                raise ValueError("Unsafe file type, name or collision")
            folded.add(path.casefold())
            parts = PurePosixPath(path).parts
            for end in range(1, len(parts) + 1):
                prefix = "/".join(parts[:end])
                if prefixes.setdefault(prefix.casefold(), prefix) != prefix:
                    raise ValueError("Case-colliding package paths")
            data = read_blob(source, oid)
            total += len(data)
            if total > MAX_PACKAGE:
                raise ValueError("Package exceeds review limit")
            files[path] = data
            metadata[path] = {"mode": mode, "blob": oid, "sha256": sha(data)}
        if len(files) != row["files"] or metadata.get("SKILL.md", {}).get("blob") != row["skill_blob"]:
            raise ValueError("Package inventory mismatch")
        digest = sha(json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode())
        packages[name] = (files, {"tree": row["tree"], "package_sha256": digest, "files": metadata,
                                  "policy": row["policy"], "plugin": row.get("plugin"),
                                  "plugin_version": row.get("plugin_version")})
    return licence, packages


def marketplace_name(source, lock):
    data = json.loads(read_blob(source, lock["manifest"]["blob"]))
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(name, str) or not name:
        raise ValueError("Marketplace manifest has no name")
    return name


def enabled_plugins(workspace):
    enabled = set()
    for relative_path in (".claude/settings.json", ".claude/settings.local.json"):
        path = Path(workspace) / relative_path
        if not path.is_file():
            continue
        try:
            settings = read_json(path)
        except (OSError, ValueError) as error:
            raise ValueError(f"Invalid Claude settings: {relative_path}") from error
        plugins = settings.get("enabledPlugins", {})
        if not isinstance(plugins, dict):
            raise ValueError(f"Invalid enabledPlugins object: {relative_path}")
        enabled.update(name for name, value in plugins.items() if value)
    return enabled


def skill_routes(name, workspace):
    routes = []
    for folder in sorted(set(TARGETS.values())):
        path = Path(workspace) / folder / name
        if path.exists() or path.is_symlink():
            routes.append((folder, path))
    return routes


def check_routes(name, workspace, plugin=None, active_plugins=None):
    routes = skill_routes(name, workspace)
    if len(routes) > 1:
        raise ValueError(f"second loading route for {name}")
    if plugin and plugin in (active_plugins if active_plugins is not None else enabled_plugins(workspace)) and routes:
        raise ValueError(f"second loading route for {name}: {plugin} is enabled")
    return routes


def check_source_packages(source, lock, packages):
    plugin_roots = {}
    for name, row in lock["skills"].items():
        if row.get("plugin") is None:
            continue
        parts = PurePosixPath(row["path"]).parts
        skills_index = parts.index("skills")
        plugin_root = "/".join(parts[:skills_index])
        plugin_roots.setdefault(plugin_root, set()).add(name)

    for name, (expected, metadata) in packages.items():
        directory = Path(source) / lock["skills"][name]["path"]
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"Missing or unsafe skill package: {name}")
        actual = {}
        for path in directory.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"Symlink in skill package: {name}")
            if not path.is_file() and not path.is_dir():
                raise ValueError(f"Unsafe skill package entry: {name}")
            if path.is_file():
                relative_path = relative(path.relative_to(directory).as_posix())
                mode = "100755" if path.stat().st_mode & 0o111 else "100644"
                if mode != metadata["files"].get(relative_path, {}).get("mode"):
                    raise ValueError(f"Skill package mode mismatch: {name}")
                actual[relative_path] = path.read_bytes()
        if actual != expected:
            raise ValueError(f"Working skill package differs from lock: {name}")

    for plugin_root, expected in plugin_roots.items():
        skills_root = Path(source) / plugin_root / "skills"
        if skills_root.is_symlink() or not skills_root.is_dir():
            raise ValueError(f"Missing or unsafe plugin skills directory: {plugin_root}")
        actual = set()
        for path in skills_root.iterdir():
            if path.is_symlink():
                raise ValueError(f"Symlink in plugin skills directory: {plugin_root}")
            if path.is_dir() and (path / "SKILL.md").is_file():
                actual.add(path.name)
        if actual != expected:
            raise ValueError(f"Plugin skill inventory mismatch: {plugin_root}")


def check(lock, source, workspace=None):
    git(source, "merge-base", "--is-ancestor", lock["commit"], "HEAD")
    names = list(lock["skills"])
    licence, packages = inspect(source, lock, names)
    check_source_packages(source, lock, packages)
    if workspace is not None:
        workspace = clean_path(workspace)
        active = enabled_plugins(workspace)
        market = marketplace_name(source, lock)
        for name in names:
            plugin = lock["skills"][name].get("plugin")
            plugin_id = f"{plugin}@{market}" if plugin else None
            check_routes(name, workspace, plugin_id, active)
    return {"schema": "external-skill-lock-check/1", "status": "PASS", "commit": lock["commit"],
            "skills": names, "workspace": str(workspace) if workspace is not None else None,
            "integrity": "PASS", "evaluation": "NOT RUN"}


def clean_path(path):
    path = Path(os.path.abspath(path))
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symbolic-link destinations are not allowed")
    return path


def write_new(directory, files):
    directory.mkdir(parents=False, exist_ok=False)
    # No overwrite or executable modes. Leave partial output visible on an I/O failure.
    for name, data in files.items():
        path = directory / relative(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(data)
        path.chmod(0o600)


def pilot_files(name, package, licence):
    files, meta = package
    if meta["policy"] != "pilot-docs-only":
        raise ValueError("This skill is review-only or restricted")
    for path, data in files.items():
        if (meta["files"][path]["mode"] != "100644" or Path(path).suffix.lower() not in {".md", ".txt"} or
                any(p.startswith(".") for p in PurePosixPath(path).parts)):
            raise ValueError("Pilot accepts documentation only")
        if re.search(r"[\u200b-\u200f\u2028-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]", data.decode("utf-8")):
            raise ValueError("Hidden control characters in pilot content")
    text = files["SKILL.md"].decode("utf-8")
    parts = text.split("\n---\n", 1)
    if not text.startswith("---\n") or len(parts) != 2 or not re.search(r"(?m)^name: " + re.escape(name) + r"$", parts[0]):
        raise ValueError("Invalid skill identity")
    if any(key not in {"name", "description", "license", "metadata", "compatibility"}
           for key in re.findall(r"(?m)^([\w-]+):", parts[0])):
        raise ValueError("Unreviewed skill front matter capability")
    return {**files, "LICENSE": licence}


def approve(lock, name, package, licence, target, workspace, approval):
    expected = {"schema": "external-skill-pilot-review/1", "decision": "approved-offline-pilot",
                "source": lock["source"], "commit": lock["commit"], "skill": name,
                "package_sha256": package[1]["package_sha256"], "licence_sha256": sha(licence),
                "target": target, "workspace": str(workspace), "offline_only": True}
    if approval.get("offline_only") is not True or any(approval.get(k) != v for k, v in expected.items()) or not all(
            isinstance(approval.get(k), str) and approval[k].strip()
            for k in ("reviewed_by", "approval_ref", "sandbox_ref")):
        raise ValueError("Missing or mismatched owner pilot review")


def install(lock, name, package, licence, target, workspace, approval):
    workspace = clean_path(workspace)
    if not workspace.is_dir():
        raise ValueError("Workspace must already exist")
    files = pilot_files(name, package, licence)
    approve(lock, name, package, licence, target, workspace, approval)
    for folder in set(TARGETS.values()):
        existing = clean_path(workspace / folder / name)
        if existing.exists():
            raise ValueError("Existing skill copy: review drift before any change")
    dest = clean_path(workspace / TARGETS[target] / name)
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_new(dest, files)
    return dest


def verify(name, package, licence, target, workspace, plugin=None):
    workspace = clean_path(workspace)
    expected = pilot_files(name, package, licence)
    directory = clean_path(workspace / TARGETS[target] / name)
    if not directory.is_dir():
        raise ValueError("Pilot skill is not installed")
    actual = {}
    for path in directory.rglob("*"):
        if path.is_symlink() or (not path.is_file() and not path.is_dir()):
            raise ValueError("Unsafe installed entry")
        if path.is_file():
            if path.stat().st_size > MAX_FILE or path.stat().st_mode & 0o111:
                raise ValueError("Unsafe installed file")
            actual[path.relative_to(directory).as_posix()] = path.read_bytes()
    if actual != expected:
        raise ValueError("Installed package differs from reviewed source")
    check_routes(name, workspace, plugin)
    return directory


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("catalogue", "check", "inspect", "stage", "install", "verify"))
    parser.add_argument("--lock", type=Path, default=ROOT / "capabilities/azure-skills.lock.json")
    parser.add_argument("--source", type=Path)
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--profile")
    select.add_argument("--skill")
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--target", choices=TARGETS)
    parser.add_argument("--plugin")
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        lock = load_lock(args.lock)
        if args.action == "catalogue":
            print(json.dumps({"schema": lock["schema"], "skills": lock["skills"], "profiles": lock["profiles"],
                              "status": "CANDIDATE", "evaluation": "NOT RUN"}, indent=2))
            return 0
        if args.action == "check":
            if args.source is None:
                raise ValueError("Specify a local source")
            print(json.dumps(check(lock, args.source, args.workspace), indent=2))
            return 0
        if args.source is None or not (args.profile or args.skill):
            raise ValueError("Specify a local source and a profile or skill")
        names = [args.skill] if args.skill else lock["profiles"][args.profile]
        licence, packages = inspect(args.source, lock, names)
        receipt = {"schema": "external-skill-inspection/1", "source": lock["source"], "commit": lock["commit"],
                   "licence_sha256": sha(licence), "skills": {k: v[1] for k, v in packages.items()},
                   "integrity": "PASS", "evaluation": "NOT RUN", "authorised_for_execution": False}
        if args.action == "stage":
            if not args.destination:
                raise ValueError("A new review destination is required")
            dest = clean_path(args.destination)
            if any(p.casefold() in DISCOVERY for p in dest.parts):
                raise ValueError("Stage outside agent discovery directories")
            files = {f"{name}/{path}": data for name, (content, _) in packages.items() for path, data in content.items()}
            files["LICENSE"] = licence
            files["inspection.json"] = json.dumps(receipt, indent=2).encode() + b"\n"
            write_new(dest, files)
            receipt["staged"] = str(dest)
        elif args.action in {"install", "verify"}:
            if not args.skill or not args.workspace or not args.target:
                raise ValueError("Select exactly one skill, target and workspace")
            if args.action == "install":
                if not args.apply or not args.approval:
                    raise ValueError("Explicit --apply and owner review are required")
                dest = install(lock, args.skill, packages[args.skill], licence, args.target,
                               args.workspace, read_json(args.approval))
            else:
                dest = verify(args.skill, packages[args.skill], licence, args.target, args.workspace, args.plugin)
            receipt["workspace_copy"] = str(dest)
        print(json.dumps(receipt, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        print(json.dumps({"status": "BLOCKED", "message": "Invalid, unavailable, unsafe or unapproved dependency inputs",
                          "evaluation": "NOT RUN", "authorised_for_execution": False}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
