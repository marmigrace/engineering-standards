# Standards as code

Use automated checks for rules that can be checked reliably, and human review for context, trade-offs and approval. A passing check is evidence of only what it actually checks.

Run every check with one command:

```sh
python3 scripts/check.py
```

It runs three dependency-free checks: the local Markdown link check (`scripts/check_local_links.py`), the [repository baseline](repo-baseline.md) check (`scripts/check_baseline.py`) and the unit tests. The baseline check covers only the items marked **Auto** in the baseline. Its secret scan looks for credential file names and a few high-confidence token formats; it is not a replacement for a full scanner such as gitleaks. Record a justified exception in `.github/baseline-exceptions.txt` as `BL-NN: reason`; an exception without a reason fails the check.

The link checker verifies inline Markdown links and images with local file targets in tracked and untracked, non-ignored Markdown files. It skips code blocks and inline code, external websites, reference-style links and heading fragments. It needs Python 3 and Git. The tests exercise the checker with temporary files.

For each rule with an automated control, link the requirement to the check and its tests, and say what the check does not cover. Test validators with both valid and invalid examples; a command that exits successfully without detecting a known bad input is not evidence that the rule is enforced. Keep each rule authoritative in one place and link to it rather than maintaining competing copies.

The included `.github/workflows/standards.yml` runs `scripts/check.py` on pushes and pull requests when GitHub Actions is enabled. Projects can adapt it and, if useful, add a local pre-commit hook. Add formatters, secret scanners, contract validators or IaC checks only for rules and tools the project actually uses. Document prerequisites, ownership, failure behaviour and exceptions; use required CI checks where appropriate rather than relying on a bypassable local hook alone.
