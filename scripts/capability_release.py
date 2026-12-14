"""Verify one explicitly selected capability payload using only local Git objects."""
import argparse
import json
import re
import subprocess
from pathlib import Path

from external_skills import OID, ROOT, git, read_blob, read_json, sha

LOCK = "capabilities/azure-skills.lock.json"
FILES = (LOCK, "scripts/external_skills.py")
CONTRACTS = ["external-skills-lock/1", "external-skill-inspection/1", "external-skill-pilot-review/1"]


def catalogue():
    return read_json(ROOT / "capabilities/releases.json")


def payload(source, revision, path, expected):
    entry = git(source, "ls-tree", revision, "--", path).decode().strip()
    match = re.fullmatch(r"100644 blob ([0-9a-f]{40})\t" + re.escape(path), entry)
    if not match:
        raise ValueError(f"{path}: expected regular blob, actual {entry or 'missing'}")
    data = read_blob(source, match[1])
    actual = sha(data)
    if actual != expected:
        raise ValueError(f"{path}: expected {expected}, actual {actual}")
    return data


def verify(source, version, manifest=None):
    report = dict(schema="capability-verification/1", release=version, source_head=None,
                  revision=None, result="BLOCKED", ready=False)
    try:
        if manifest is None:
            manifest = catalogue()
        if (manifest["schema"] != "capability-releases/1" or manifest["contracts"] != CONTRACTS
                or manifest["source"] != "https://github.com/marmigrace/engineering-standards"):
            raise ValueError("Unsupported manifest, repository or contract")
        report.update(source=manifest["source"], contracts=CONTRACTS)
        if version not in manifest["releases"]:
            report["source_head"] = git(source, "rev-parse", "--verify", "HEAD").decode().strip()
            raise ValueError(f"Unknown release {version}. Choose from {list(manifest['releases'])}")
        row = manifest["releases"][version]
        revision = row["revision"]
        report["revision"] = revision
        if not OID.fullmatch(revision) or set(row["files"]) != set(FILES):
            raise ValueError("Expected a full revision and exactly the lock and tool paths")
        report["source_head"] = git(source, "rev-parse", "--verify", "HEAD").decode().strip()
        if git(source, "cat-file", "-t", revision).strip() != b"commit":
            raise ValueError(f"Expected commit {revision}, actual object is not a commit")
        files = {p: payload(source, revision, p, row["files"][p]) for p in FILES}
        lock = json.loads(files[LOCK])
        pilots = sorted(k for k, v in lock["skills"].items() if v["policy"] == "pilot-docs-only")
        if lock["schema"] != CONTRACTS[0] or pilots != row["pilots"]:
            raise ValueError("Incompatible lock or pilot policy")
        report.update(result="PASS", files=row["files"], pilots=pilots,
                      subject=dict(name="azure-skills", revision=revision, digest=sha(files[LOCK])))
    except subprocess.SubprocessError:
        report["reason"] = (f"Expected revision {report['revision']}, actual HEAD {report['source_head']}. "
                            "Check the local repository and availability of pinned objects.")
    except (KeyError, TypeError, ValueError, OSError) as error:
        report["reason"] = f"Cannot verify release: {error}"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--release", required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inventory", nargs=4, metavar=("PATH", "TARGET", "CLIENT", "ENVIRONMENT"),
                      help="emit a dated core inventory for this release and environment")
    mode.add_argument("--evidence", type=Path, help="also require core workspace evidence")
    args = parser.parse_args()
    report = verify(args.source, args.release)
    if args.inventory and report["result"] == "PASS":
        from datetime import date
        from workspace_doctor import collect
        path, target, client, environment = args.inventory
        if not all(field.strip() for field in args.inventory):
            report.update(result="BLOCKED", reason="Incomplete inventory scope")
            print(json.dumps(report, indent=2))
            return 1
        inventory = collect(Path(path))
        inventory.update(source_head=report["source_head"], release=args.release)
        inventory.update(subject=report["subject"], date=date.today().isoformat(),
                         target=target, client=client, environment=environment)
        print(json.dumps(inventory, indent=2))
        return 0 if inventory["inventory_ready"] else 1
    if args.evidence and report["result"] == "PASS":
        from readiness_evidence import assess
        report["core"] = assess(args.evidence, report["subject"], args.release)
        report["ready"] = report["core"]["ready"]
        if not report["ready"]:
            report["result"] = "BLOCKED"
    print(json.dumps(report, indent=2))
    return 0 if report["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
