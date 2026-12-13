"""Inventory a development workspace without installing or executing discovered tools."""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

PROFILES = {
    "core": ("git", "gh", "make"),
    "application": ("node", "npm", "uv"),
    "ai": (),
    "azure": ("az", "terraform"),
    "assurance": (),
    "documentation": (),
}
HACKATHON = ("application", "ai", "assurance", "documentation")
MANUAL = {
    "core": ("repository-authentication", "approved-installation", "rebuild-recovery"),
    "application": ("runtime-and-lockfile-smoke", "app-and-mock-demo"),
    "ai": ("assistant-discovery", "model-permissions", "mcp-approval-and-smoke"),
    "azure": ("sandbox-scope-and-authentication",),
    "assurance": ("project-tests-and-security",),
    "documentation": ("document-and-diagram-render",),
}


def selected_profiles(profiles):
    selected = {"core"}
    for profile in profiles:
        selected.update(HACKATHON if profile == "hackathon" else (profile,))
    return [profile for profile in PROFILES if profile in selected]


def item(name, status, required, message, *, manual=False):
    return {"id": name, "status": status, "required": required,
            "manual": manual, "message": message}


def collect(root, profiles=(), require_codespaces=False, min_free_gib=1):
    """Presence is evidence of presence only, never of functional readiness."""
    profiles = selected_profiles(profiles)
    checks = []
    available = root.is_dir()
    checks.append(item("workspace-directory", "PASS" if available else "FAIL", True,
                       "Directory exists" if available else "Workspace directory missing"))
    if available:
        try:
            free = shutil.disk_usage(root).free // (1024 ** 3)
            checks.append(item("free-storage", "PASS" if free >= min_free_gib else "FAIL", True,
                               f"{free} GiB free; requested minimum {min_free_gib} GiB"))
        except OSError:
            checks.append(item("free-storage", "BLOCKED", True, "Cannot measure free storage"))
    else:
        checks.append(item("free-storage", "BLOCKED", True, "Workspace directory missing"))
    checks.append(item("python-runtime", "PASS" if sys.version_info >= (3, 11) else "FAIL", True,
                       f"Checker runtime: Python {sys.version_info.major}.{sys.version_info.minor}"))
    signal = os.environ.get("CODESPACES", "").lower() == "true"
    checks.append(item("codespaces-signal", "PASS" if signal else ("FAIL" if require_codespaces else "NOT APPLICABLE"),
                       require_codespaces, "Environment marker only; does not prove identity or policy"))
    configs = ([root / ".devcontainer.json", root / ".devcontainer/devcontainer.json"]
               + list((root / ".devcontainer").glob("*/devcontainer.json")))
    count = sum(path.is_file() for path in configs)
    config_status = "PASS" if count else ("FAIL" if require_codespaces else "NOT APPLICABLE")
    checks.append(item("devcontainer-presence", config_status, require_codespaces,
                       f"{count} configuration file(s); selection, syntax and rebuild not checked"))
    for profile in profiles:
        for tool in PROFILES[profile]:
            present = shutil.which(tool) is not None
            checks.append(item(f"tool-{tool}", "PASS" if present else "FAIL", True,
                               "Found on PATH; version and trust not checked" if present else "Not found on PATH"))
        for gate in MANUAL[profile]:
            checks.append(item(gate, "NOT RUN", True, "Requires separate target-environment evidence", manual=True))
    if require_codespaces:
        checks.append(item("private-port-and-enterprise-policy", "NOT RUN", True,
                           "Verify effective access, policy and private port forwarding in the target", manual=True))
    for profile in PROFILES:
        if profile not in profiles:
            checks.append(item(f"profile-{profile}", "NOT APPLICABLE", False, "Profile not selected"))
    inventory_ready = all(c["status"] == "PASS" for c in checks if c["required"] and not c["manual"])
    return {"schema": "workspace-doctor/1", "profiles": profiles, "checks": checks,
            "inventory_ready": inventory_ready,
            "ready": all(c["status"] == "PASS" for c in checks if c["required"])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--profile", action="append", choices=[*PROFILES, "hackathon"], default=[])
    parser.add_argument("--require-codespaces", action="store_true")
    parser.add_argument("--min-free-gib", type=int, default=1)
    parser.add_argument("--json", action="store_true", help="print machine-readable report to stdout")
    parser.add_argument("--inventory-only", action="store_true", help="exit based on inventory, not readiness")
    args = parser.parse_args(argv)
    if args.min_free_gib < 0:
        parser.error("--min-free-gib must be non-negative")
    report = collect(args.path, args.profile, args.require_codespaces, args.min_free_gib)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for check in report["checks"]:
            print(f"{check['status']:14} {check['id']}: {check['message']}")
        print(f"Inventory ready: {report['inventory_ready']}; environment ready: {report['ready']}")
    return 0 if report["inventory_ready" if args.inventory_only else "ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
