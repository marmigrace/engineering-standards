# Issue and pull request templates

These optional starters are inspired by [github-issue-templates](https://github.com/stevemao/github-issue-templates). They help contributors provide useful context without requiring every project to use the same process. See the [development workflow](development-workflow.md) for recommended issue and review practices.

## Templates

- [Bug report](https://github.com/marmigrace/engineering-standards/blob/main/.github/ISSUE_TEMPLATE/bug-report.yml): the behaviour, reproduction steps, and relevant environment.
- [Feature request](https://github.com/marmigrace/engineering-standards/blob/main/.github/ISSUE_TEMPLATE/feature-request.yml): the problem, desired outcome, and alternatives.
- [Pull request](https://github.com/marmigrace/engineering-standards/blob/main/.github/PULL_REQUEST_TEMPLATE.md): a change summary, the issues it closes with a line on why they share one pull request, local validation, a short checklist (local checks, docs, Actions minutes, SHA-pinned actions, no secrets or employer names) and review notes.

## Use in another repository

Repositories created from this template already contain these files in the locations GitHub uses. For an existing repository, copy the issue forms you want into `.github/ISSUE_TEMPLATE/` and the pull request template into `.github/PULL_REQUEST_TEMPLATE.md` on its default branch. A link to this repository alone does not install them. Adapt the prompts to the project, remove irrelevant fields, and check the new-issue chooser and pull request form after adding them.

Alternatively, GitHub supports [default community health files](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file) in a **public** repository named `.github` owned by the account. Those defaults can apply to repositories without their own corresponding files. A repository's own valid issue templates or issue template configuration replace the default issue-template set rather than merging with it. This standards repository is not that defaults repository.

Keep required fields to the minimum needed to act. Ask for logs or screenshots only when useful, and remind contributors to remove secrets and personal information. Do not direct people to disclose security vulnerabilities in public issues; establish a private reporting channel and document it in the project's `SECURITY.md` before asking for sensitive reports.

See GitHub's documentation for [issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms) and [pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository).
