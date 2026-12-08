# Issue and pull request templates

These optional starters are inspired by [github-issue-templates](https://github.com/stevemao/github-issue-templates). They help contributors provide useful context without requiring every project to use the same process.

## Templates

- [Bug report](templates/ISSUE_TEMPLATE/bug-report.yml): the behavior, reproduction steps, and relevant environment.
- [Feature request](templates/ISSUE_TEMPLATE/feature-request.yml): the problem, desired outcome, and alternatives.
- [Pull request](templates/PULL_REQUEST_TEMPLATE.md): a concise change summary, validation, and review context.

## Use in another repository

Copy the issue forms you want into `.github/ISSUE_TEMPLATE/` and the pull request template into `.github/PULL_REQUEST_TEMPLATE.md` on that repository's default branch. GitHub does not automatically load templates from this standards repository just because a project links to it. Adapt the prompts to the project, remove irrelevant fields, and check the new-issue chooser and pull request form after adding them.

Keep required fields to the minimum needed to act. Ask for logs or screenshots only when useful, and remind contributors to remove secrets and personal information. Do not direct people to disclose security vulnerabilities in public issues; establish a private reporting channel and document it in the project's `SECURITY.md` before asking for sensitive reports.

See GitHub's documentation for [issue templates and forms](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates) and [pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository).
