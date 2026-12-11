import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_workflows.py"
spec = importlib.util.spec_from_file_location("check_workflows", SCRIPT)
workflows = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflows)

ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 40
GOOD = f"""name: ci

on:
  pull_request:

permissions:
  contents: read

concurrency:
  group: ${{{{ github.workflow }}}}-${{{{ github.ref }}}}
  cancel-in-progress: true

jobs:
  check:
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@{SHA} # v7
        with:
          persist-credentials: false
      - name: Run checks
        env:
          TITLE: ${{{{ github.event.pull_request.title }}}}
        run: |
          echo "$TITLE"
          python3 scripts/check.py
  call:
    uses: ./.github/workflows/reusable.yml
    secrets:
      token: ${{{{ secrets.TOKEN }}}}
"""


class WorkflowTests(unittest.TestCase):
    def rules(self, text, name="ci.yml"):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / ".github" / "workflows"
            folder.mkdir(parents=True)
            path = folder / name
            path.write_text(text, encoding="utf-8")
            return sorted({rule for rule, _, _ in workflows.check_file(path, name, True)})

    def test_good_workflow_passes(self):
        self.assertEqual(self.rules(GOOD), [])

    def test_file_name(self):
        self.assertEqual(self.rules(GOOD, "Build_Test.yaml"), ["GA-01", "GA-02"])
        self.assertEqual(self.rules(GOOD, "build.yml"), ["GA-02"])
        self.assertEqual(workflows.kebab_name("Build_Test.yaml"), "build-test.yml")
        self.assertEqual(workflows.kebab_name("checkPR.yml"), "check-pr.yml")

    def test_missing_name_and_concurrency(self):
        text = GOOD.replace("name: ci\n", "").replace("concurrency:\n  group: ${{ github.workflow }}-${{ github.ref }}\n  cancel-in-progress: true\n", "")
        self.assertEqual(self.rules(text), ["GA-02", "GA-05"])

    def test_reusable_only_workflow_needs_no_concurrency(self):
        text = GOOD.replace("on:\n  pull_request:\n", "on:\n  workflow_call:\n")
        text = text.replace("concurrency:\n  group: ${{ github.workflow }}-${{ github.ref }}\n  cancel-in-progress: true\n", "")
        self.assertEqual(self.rules(text), [])

    def test_job_id_and_timeout(self):
        text = GOOD.replace("  check:\n", "  Check_All:\n").replace("    timeout-minutes: 10\n", "")
        self.assertEqual(self.rules(text), ["GA-03", "GA-04"])

    def test_checkout_credentials(self):
        self.assertEqual(self.rules(GOOD.replace("          persist-credentials: false\n", "          fetch-depth: 0\n")), ["GA-06"])
        self.assertEqual(self.rules(GOOD.replace("        with:\n          persist-credentials: false\n", "")), ["GA-06"])

    def test_indentless_steps(self):
        text = GOOD.replace("      - uses:", "    - uses:").replace("        with:\n          persist", "      with:\n        persist")
        text = text.replace("      - name: Run checks\n        env:\n          TITLE", "    - name: Run checks\n      env:\n        TITLE")
        text = text.replace('        run: |\n          echo "$TITLE"\n          python3', '      run: |\n        echo "$TITLE"\n        python3')
        self.assertEqual(self.rules(text), [])
        self.assertEqual(self.rules(text.replace("        persist-credentials: false\n", "        fetch-depth: 0\n")), ["GA-06"])

    def test_secrets_inherit(self):
        text = GOOD.replace("    secrets:\n      token: ${{ secrets.TOKEN }}\n", "    secrets: inherit\n")
        self.assertEqual(self.rules(text), ["GA-07"])

    def test_template_injection(self):
        text = GOOD.replace('echo "$TITLE"', 'echo "${{ github.event.pull_request.title }}"')
        self.assertEqual(self.rules(text), ["GA-08"])
        text = GOOD.replace('echo "$TITLE"', "git checkout ${{ github.head_ref }}")
        self.assertEqual(self.rules(text), ["GA-08"])
        safe = GOOD.replace('echo "$TITLE"', 'echo "${{ github.sha }} ${{ github.event.pull_request.number }}"')
        self.assertEqual(self.rules(safe), [])

    def test_unnamed_multiline_run(self):
        self.assertEqual(self.rules(GOOD.replace("      - name: Run checks\n        env:", "      - env:")), ["GA-09"])
        single = GOOD.replace("      - name: Run checks\n", "      - run: python3 --version\n      - name: Run checks\n")
        self.assertEqual(self.rules(single), [])

    def test_exception_needs_reason(self):
        bad = GOOD.replace("          persist-credentials: false\n", "          fetch-depth: 0\n")
        self.assertEqual(self.rules(bad + "# workflow-check: allow GA-06 the release job pushes a tag\n"), [])
        self.assertEqual(self.rules(bad + "# workflow-check: allow GA-06\n"), ["GA-06"])

    def test_this_repository_and_template_pass(self):
        results, count = workflows.findings(root=ROOT)
        self.assertEqual(results, [])
        self.assertGreaterEqual(count, 6)


if __name__ == "__main__":
    unittest.main()
