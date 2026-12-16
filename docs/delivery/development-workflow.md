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

## Plan first and run work in parallel

For anything larger than a small fix, plan before editing. Plan mode (`Shift+Tab` or `/plan`) lets Claude research and propose before it changes files; it mainly blocks file edits, and shell commands run during planning can still change files. There are two exceptions. Where `/plan` opens a sidebar, you stay in your current permission mode and Claude can edit while it plans. In an interactive terminal session with bypass permissions available, do not rely on plan mode to block edits or commands ([permission modes](https://code.claude.com/docs/en/permission-modes)). When the request is unclear, ask Claude to interview you and write the spec to a file, then start a fresh session to build from it, so the build begins with clean context and a written definition of done ([best practices](https://code.claude.com/docs/en/best-practices)).

For separate pieces of work running at once, give each its own checkout: one git worktree per issue (`claude -w <name>`). A worktree is a fresh checkout, so gitignored files and installed dependencies are not there. The owner still merges each pull request.

## Engineering discipline

Apply the four rules in the shared AGENTS.md to each change and to delegated work. They are ordinary engineering practices, not a new optional skill or a replacement for existing controls. Keep the task small enough to verify, not so small that the required solution or safeguards are incomplete.

Before implementation, record material assumptions, the intended outcome and applicable acceptance checks. Reuse existing interfaces, patterns and tools where they fit. During implementation, keep the diff tied to the issue and report unrelated defects through intake. Reproduce a bug where practical and check the relevant normal, failure and boundary cases. For documentation or architecture work, use source, consistency, traceability and actual rendered-output checks as applicable instead of inventing code tests.

Before marking a draft pull request ready, record:

- The decision and material assumptions, or that none needed resolution.
- Why the approach is proportionate and what existing capability it reuses.
- How the changed paths satisfy the issue's acceptance criteria, with unrelated findings kept separate.
- Actual checks, outcomes and tested revision, with blocked or unrun required checks called out.

The independent reviewer examines the exact change and evidence against all four rules. Return confirmed defects for correction in the existing pull request; never weaken a test or a control for a simpler implementation. A check mark or a self-report is not proof of behaviour.

### Share and verify the instructions

The canonical versioned block is in the public standard's AGENTS.md. The template contains an audited copy of that block. Preserve local project rules, do-not-touch lists and any stricter instructions when adopting it. Use the existing bootstrap manifest and reviewed release or exact source revision; do not overwrite a project's customised AGENTS.md. When adopting a new revision, compare the diff and update only the reviewed block and the relevant client entry point. Existing consumer pins remain valid until an owner approves their update.

Claude Code can import the local AGENTS.md from CLAUDE.md; Gemini CLI can import it from GEMINI.md. Copilot uses its supported project instruction files and Codex uses AGENTS.md. Check the actual harness, not the model name. The common block also belongs in the scope passed to specialist agents. Test actual loading in a fresh authorised session, including nested and user-level instructions where relevant. Claude's context view, Gemini CLI's memory view and VS Code's agent customization diagnostics are useful for this. A successful file audit is not proof that any client loaded or obeyed the rules.

From a reviewed local standards checkout, run:

```sh
python3 scripts/check_delivery_discipline.py --repo /path/to/consumer
```

The offline audit compares the marked block and verifies the expected local instruction entry points. It does not modify the target, validate all client configuration, detect every conflicting instruction or measure model behaviour. It is separate from the released baseline controls. Missing or changed files fail the audit. Where a client has an alternative approved discovery mechanism, record that separately; do not claim the file audit passed. For the standards repository and its template, the unit suite runs the audit. Use actual client discovery and task evaluations before claiming adoption.

Compare the same synthetic tasks before and after adopting the rules: an ambiguous request, a small bug with unrelated defects nearby, a tempting unnecessary abstraction, a failed regression and a delegated task with conflicting write boundaries. Record actual target, model, revision, changed paths, acceptance checks and limitations using the existing [evaluation contract](../ai/evaluation-contract.md). Keep semantic judgements in the review, not a line-count threshold or a keyword-only test.

The four practices were informed by [the Karpathy-inspired coding guidelines at a reviewed upstream revision](https://github.com/multica-ai/andrej-karpathy-skills/tree/2c606141936f1eeef17fa3043a72095b4765b9c2). The upstream README and skill metadata declare MIT, but the inspected tree contains no standalone licence file. This standard uses independently written rules, not an imported package or copied instruction text. Do not install the upstream plugin as part of this standard.

Client guidance: [Claude Code instructions](https://code.claude.com/docs/en/memory), [Gemini CLI context](https://geminicli.com/docs/cli/gemini-md/), [VS Code custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions) and [Codex project instructions](https://developers.openai.com/codex/guides/agents-md). Recheck the supported client and version when adopting.

## Repository guardrails

Where supported by the repository's plan and permissions, consider protecting the default branch with pull requests, appropriate required checks, and review requirements when reviewers are available. Choose checks that reliably run for the changes they protect; a skipped or missing check is not evidence that a test passed. Review bypass permissions and document an emergency path. Branch protection and review settings must fit the project and should not be assumed to be configured just because this guide exists.

## Sources and further reading

- GitHub: [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow), [pull request reviews](https://docs.github.com/en/pull-requests/reference/pull-request-reviews), and [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- GitHub: [creating an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue) and [issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).
- Google Engineering Practices: [small changes](https://github.com/google/eng-practices/blob/master/review/developer/small-cls.md) and [writing review comments](https://github.com/google/eng-practices/blob/master/review/reviewer/comments.md).
