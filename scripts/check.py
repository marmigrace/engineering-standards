"""Run every local check for this repository with one command.

    python3 scripts/check.py

CI runs the same command. Projects add their own build, lint and test
commands to CHECKS; keep each one deterministic and runnable offline where
practical.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

CHECKS = [
    ("Local Markdown links", [PY, "scripts/check_local_links.py"]),
    ("Repository baseline", [PY, "scripts/check_baseline.py"]),
    ("Diagrams", [PY, "scripts/check_diagrams.py"]),
    ("Workflow conventions", [PY, "scripts/check_workflows.py"]),
    ("Lessons register", [PY, "scripts/check_lessons.py"]),
]
# This repository only: the kit in templates/repo does not copy these scripts or the files they read.
if (ROOT / "scripts/build_baseline.py").is_file():
    CHECKS.append(("Brand contrast", [PY, "scripts/check_brand_contrast.py"]))
    CHECKS.append(("Baseline page up to date", [PY, "scripts/build_baseline.py", "--check"]))
    CHECKS.append(("Baseline traceability", [PY, "scripts/check_traceability.py"]))
    CHECKS.append(("Template manifest", [PY, "scripts/bootstrap.py", "--check-manifest"]))
    CHECKS.append(("Source freshness", [PY, "scripts/check_freshness.py"]))
# unittest exits with an error when it finds no tests, so only run it when there are some.
if any((ROOT / "tests").glob("test_*.py")):
    CHECKS.append(("Unit tests", [PY, "-m", "unittest", "discover", "-s", "tests"]))


def main():
    failed = []
    for name, command in CHECKS:
        print(f"== {name}: {' '.join(command[1:] if command[0] == PY else command)}", flush=True)
        if subprocess.run(command, cwd=ROOT).returncode != 0:
            failed.append(name)
    print()
    if failed:
        print(f"FAILED: {', '.join(failed)}")
        return 1
    print(f"All {len(CHECKS)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
