# Standards as code

Use automated checks for rules that can be checked reliably, and human review for context, trade-offs and approval. A passing check is evidence of only what it actually checks.

Run every check with one command:

```sh
python3 scripts/check.py
```

It runs dependency-free checks: the local Markdown link check (`scripts/check_local_links.py`), the [repository baseline](../baseline/index.md) check (`scripts/check_baseline.py`), the [workflow conventions](github-actions.md) check (`scripts/check_workflows.py`) and the unit tests. In this repository it also runs `scripts/build_baseline.py --check`, which validates [controls.toml](../baseline/controls.toml) and fails if the baseline page was not regenerated after a change. The baseline check covers only the items marked **Auto** in the baseline. Its secret scan looks for credential file names and a few high-confidence token formats; it is not a replacement for a full scanner such as gitleaks. Record a justified exception in `.github/baseline-exceptions.toml` with its reason, owner, approving pull request and expiry date ([exceptions](baseline-action.md#exceptions)); an incomplete, unknown or expired exception fails the check and excuses nothing. Add an exception in its own pull request, never in the pull request it excuses, so a person approves it separately; the `linked-issue` check enforces this. Removing an exception together with the fix is fine.

The link checker verifies inline Markdown links and images with local file targets in tracked and untracked, non-ignored Markdown files. It also checks links to the repository's own files on GitHub (`blob` or `tree` URLs on the default branch, as the docs site uses for `scripts/` and `templates/`), reading the repository name from the `origin` remote. It skips code blocks and inline code, other websites, reference-style links and heading fragments. It needs Python 3.11 or later and Git. The tests exercise the checker with temporary files.

For each rule with an automated control, link the requirement to the check and its tests, and say what the check does not cover. Test validators with both valid and invalid examples; a command that exits successfully without detecting a known bad input is not evidence that the rule is enforced. Keep each rule authoritative in one place and link to it rather than maintaining competing copies.

The docs workflow (`.github/workflows/docs.yml`) builds the site with `mkdocs build --strict` on every pull request, which fails on broken links, missing anchors and pages left out of the navigation, and publishes it to GitHub Pages from the default branch.

The included `.github/workflows/standards.yml` runs `scripts/check.py` on pushes and pull requests when GitHub Actions is enabled. Projects can adapt it and, if useful, add a local pre-commit hook. Other repositories can run the baseline check without copying the script by using the [baseline GitHub Action](baseline-action.md). Add formatters, secret scanners, contract validators or IaC checks only for rules and tools the project actually uses. Document prerequisites, ownership, failure behaviour and exceptions; use required CI checks where appropriate rather than relying on a bypassable local hook alone.
