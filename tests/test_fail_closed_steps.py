"""Run the shell of the workflow and action steps that must fail closed."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def step_script(path, name):
    """The `run: |` block of the named step, read line by line from the YAML text (no YAML library needed)."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == f"- name: {name}"), None)
    if start is None:
        raise AssertionError(f"no step {name!r} in {path}")
    step_indent = len(lines[start]) - len(lines[start].lstrip())
    for i in range(start + 1, len(lines)):
        if lines[i].strip() and len(lines[i]) - len(lines[i].lstrip()) <= step_indent:
            break  # the next step starts
        if lines[i].strip() == "run: |":
            key_indent = len(lines[i]) - len(lines[i].lstrip())
            body = []
            for line in lines[i + 1:]:
                if line.strip() and len(line) - len(line.lstrip()) <= key_indent:
                    break
                body.append(line[key_indent + 2:])
            return "\n".join(body)
    raise AssertionError(f"no run block for step {name!r} in {path}")


def step_if(path, name):
    """The step's `if:` condition, or None when it has none (so it runs after every earlier success)."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == f"- name: {name}")
    indent = len(lines[start]) - len(lines[start].lstrip())
    for line in lines[start + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        if line.strip().startswith("if:"):
            return line.strip()[3:].strip()
    return None


def run_script(script, **env):
    base = {"PATH": os.environ["PATH"]}
    return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script], env={**base, **env}, capture_output=True, text=True)


class DriftWorkflow(unittest.TestCase):
    script = step_script(".github/workflows/baseline-drift.yml", "Report drift and open issues")

    def test_scheduled_run_without_a_token_fails(self):
        done = run_script(self.script, GH_TOKEN="", EVENT_NAME="schedule", OWNER="o")
        self.assertEqual(done.returncode, 1)
        self.assertIn("::error", done.stdout)
        self.assertIn("BASELINE_DRIFT_TOKEN", done.stdout)

    def test_manual_run_without_a_token_skips_with_a_notice(self):
        done = run_script(self.script, GH_TOKEN="", EVENT_NAME="workflow_dispatch", OWNER="o")
        self.assertEqual(done.returncode, 0)
        self.assertIn("::notice", done.stdout)


class ActionFailStep(unittest.TestCase):
    script = step_script("action.yml", "Fail on findings")

    def test_empty_result_fails(self):
        done = run_script(self.script, RESULT="", FINDINGS="")
        self.assertEqual(done.returncode, 1)

    def test_only_pass_succeeds(self):
        self.assertEqual(run_script(self.script, RESULT="pass").returncode, 0)
        for result in ("fail", "blocked", "", "PASS"):
            with self.subTest(result=result):
                self.assertEqual(run_script(self.script, RESULT=result).returncode, 1)


class ActionStepConditions(unittest.TestCase):
    """What a runner decides cannot be run here: whether a skipped step fails the job, and the ${{ }} values.
    These tests pin the conditions as text, so a loosened `if:` is caught; only a runner proves they are evaluated."""

    def test_fail_step_is_skipped_only_for_an_explicit_false(self):
        self.assertEqual(step_if("action.yml", "Fail on findings"), "inputs.fail-on-findings != 'false'")

    def test_validate_and_check_steps_cannot_skip_silently(self):
        for name in ("Validate inputs", "Check the baseline"):
            with self.subTest(step=name):
                self.assertIsNone(step_if("action.yml", name))


class ActionInputValidation(unittest.TestCase):
    script = step_script("action.yml", "Validate inputs")

    def test_fail_on_findings_must_be_true_or_false(self):
        for value in ("true", "false"):
            with self.subTest(value=value):
                self.assertEqual(run_script(self.script, INPUT_FAIL=value).returncode, 0)
        for value in ("", "True", "yes", "0", "false "):
            with self.subTest(value=value):
                done = run_script(self.script, INPUT_FAIL=value)
                self.assertEqual(done.returncode, 1)
                self.assertIn("::error", done.stdout)


class ActionLegacyExceptions(unittest.TestCase):
    script = step_script("action.yml", "Check the baseline")

    def check(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            for name, text in files.items():
                (Path(tmp) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(tmp) / name).write_text(text, encoding="utf-8")
            return run_script(self.script, PYTHON=sys.executable, ACTION_PATH=str(ROOT), INPUT_TIERS="core",
                              INPUT_EXCEPTIONS=".github/baseline-exceptions.txt", INPUT_PATH=tmp, INPUT_JSON="")

    def test_legacy_exceptions_file_prints_a_deprecation_warning(self):
        self.assertIn("deprecated", self.check({".github/baseline-exceptions.txt": "# none\n"}).stdout)

    def test_warns_when_the_path_is_not_in_a_git_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            done = run_script(self.script, PYTHON=sys.executable, ACTION_PATH=str(ROOT), INPUT_TIERS="core",
                              INPUT_EXCEPTIONS=".github/baseline-exceptions.txt", INPUT_PATH=tmp, INPUT_JSON="")
        self.assertIn("could not look for", done.stdout)

    def test_no_warning_when_the_legacy_file_is_absent(self):
        self.assertNotIn("deprecated", self.check({"README.md": "x\n"}).stdout)


if __name__ == "__main__":
    unittest.main()
