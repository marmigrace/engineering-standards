# Standards as code

Use automated checks for rules that can be checked reliably, and human review for context, trade-offs and approval. A passing check is evidence of only what it actually checks.

This starter includes a dependency-free local Markdown link check:

```sh
python3 scripts/check_local_links.py
python3 -m unittest discover -s tests
```

The checker verifies inline Markdown links and images with local file targets in tracked and untracked, non-ignored Markdown files. It skips code blocks and inline code, external websites, reference-style links and heading fragments. It needs Python 3 and Git. The tests exercise the checker with temporary files.

For each rule with an automated control, link the requirement to the check and its tests, and say what the check does not cover. Test validators with both valid and invalid examples; a command that exits successfully without detecting a known bad input is not evidence that the rule is enforced. Keep each rule authoritative in one place and link to it rather than maintaining competing copies.

The included `.github/workflows/standards.yml` runs these checks on pushes and pull requests when GitHub Actions is enabled. Projects can adapt it and, if useful, add a local pre-commit hook. Add formatters, secret scanners, contract validators or IaC checks only for rules and tools the project actually uses. Document prerequisites, ownership, failure behaviour and exceptions; use required CI checks where appropriate rather than relying on a bypassable local hook alone.
