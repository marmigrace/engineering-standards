# Git workflow, issues, and pull requests

These are recommended defaults based on established GitHub and Google engineering guidance, not claims about personal preferences. Adopt them where they fit; a project's documented constraints and agreed exceptions matter. They are practices to evaluate, not guarantees of a particular outcome.

## Issues: make work understandable

- Search for related issues before opening a new one; link relevant context instead of duplicating it.
- Use a descriptive title and explain the problem, impact, and desired outcome. For bugs, include expected and actual behaviour, a minimal reproduction, and relevant environment details when available. For proposals, describe alternatives and open questions when useful.
- Make larger work actionable by recording scope and acceptance criteria; split independent work where helpful. Every pull request into `main` closes at least one issue, so raise one through intake even for a small change; see [linked issues and bundles](linked-issues.md).
- Keep sensitive information out of public issues. Report vulnerabilities through the project's documented private channel, and remove credentials and personal information from logs and screenshots.
- Use the [starter forms](github-templates.md) as a starting point, not a substitute for context.

## Branches and commits: keep changes focused

- Start unrelated work on separate, descriptively named branches. Prefer short-lived branches where practical so changes are easier to integrate.
- Make each change cohesive and include the tests and documentation needed to understand and safely use it. Prefer small, self-contained changes that leave the project working; split large work when it can be done without creating incomplete or unsafe intermediate states.
- Write descriptive commit messages. Avoid rewriting shared history or force-pushing over other people's work without coordination and approval.
- Never commit secrets; if one is exposed, revoke or rotate it promptly. See [Git tools and practices](git-tools.md) for optional safeguards.

## Pull requests: make review and validation easy

- Open a pull request with a clear title, the problem and change, and a closing keyword (`Closes #12`) for each issue it completes; one pull request may close several related issues. Use a draft for early feedback.
- Describe how the change was validated, including any checks not run and why. Include screenshots for relevant UI changes and call out risks, migrations, rollout or rollback considerations when applicable.
- Request review from someone with relevant context when available. Reviewers should focus on correctness, security, maintainability, and meaningful risks; be respectful, explain the reason for feedback, and distinguish required changes from suggestions.
- Prefer an improvement that meets the project's requirements over delaying it for optional polish. Reply to feedback with the outcome and relevant change; explain disagreements or risks when needed.
- Address review feedback and resolve conversations once they are actually addressed. Before merging, check that applicable reviews and required checks are satisfied, and investigate failures rather than bypassing them. Delete the merged working branch when it is no longer needed.
- For solo projects without another available reviewer, use a deliberate self-review and automated checks rather than creating a review requirement that blocks all work. Document any emergency bypass and follow up on missed checks.

## Repository guardrails

Where supported by the repository's plan and permissions, consider protecting the default branch with pull requests, appropriate required checks, and review requirements when reviewers are available. Choose checks that reliably run for the changes they protect; a skipped or missing check is not evidence that a test passed. Review bypass permissions and document an emergency path. Branch protection and review settings must fit the project and should not be assumed to be configured just because this guide exists.

## Sources and further reading

- GitHub: [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [pull request reviews](https://docs.github.com/en/pull-requests/reference/pull-request-reviews), and [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- GitHub: [creating an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue) and [issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).
- Google Engineering Practices: [small changes](https://github.com/google/eng-practices/blob/master/review/developer/small-cls.md) and [writing review comments](https://github.com/google/eng-practices/blob/master/review/reviewer/comments.md).
