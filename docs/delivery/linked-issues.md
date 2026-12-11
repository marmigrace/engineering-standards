# Linked issues and pull request bundles

Every change on `main` traces to an issue. The rule is per pull request, not per commit.

## The rule

- **Every pull request into `main` closes at least one open issue in its own repository.** Write one closing keyword per issue in the pull request body: `Closes #12`, `Fixes #12` or `Resolves #12`. GitHub links only the reference right after a keyword, so `Closes #12, #13` closes #12 alone; write `Closes #12` and `Closes #13`.
- **One pull request may close several related issues.** That is the preferred shape; see [bundles](#bundles-fewer-smaller-pull-requests).
- **Commits need no issue reference.** Commit messages follow the [naming and versioning](naming-and-versioning.md) guide.
- **Dependabot is the only exemption.** Its pull requests pass without a link. A repository that needs another exemption adds the login to its workflow's `allow-authors` input and says why in a comment next to it.
- **No bypass.** Administrators do not bypass the check; if it is wrong, fix the pull request body or the check.

A linked issue fails the check when it does not exist, is closed, is a pull request, or is in another repository. To reference work elsewhere, link it in prose without a closing keyword and open a local issue for this repository's part.

## Raising issues: through intake

Every new issue goes through an **intake** step, whoever raises it, so the pull request that closes it has something firm to close. Where the repository or your assistant has an `intake` skill, use it; otherwise follow the same steps by hand.

1. Question the request until it has one outcome, a scope and a **Done when** someone can test.
2. Search the open issues for the same outcome. If one covers it, use that issue and raise nothing.
3. Keep it to one issue of size `size:s` or `size:m`. Narrow a bigger ask to the part wanted first; never split one request into several issues.
4. Draft the issue with Goal, Done when, Depends on, **Touches** (the files or resources it changes), Decisions needed and Not in scope. Show the draft and raise it only after the requester says yes.
5. Compare **Touches** with the open issues. If another open issue touches the same files or resource, give both the same `bundle:<name>` label (see below) and say so in the draft.
6. End the body with the marker `<!-- raised-by: intake -->` on its own line.

## Bundles: fewer, smaller pull requests

Plan work so that one pull request closes a group of related issues, a **bundle**, instead of one pull request per issue.

- Issues join a bundle when their **Touches** lines share a resource or files, or one cannot be verified without the other. Intake proposes the label when it raises the issue; a planner can add it later.
- A bundle stays small enough for one reviewer to read in one sitting. Split it when the diff stops being reviewable, not when the issue count grows.
- Label the issues `bundle:<name>`, for example `bundle:key-vault-kit`, so the board shows which issues will merge together. Create the label when the bundle is planned and delete it once the pull request merges.
- The pull request template asks why the issues share one pull request. One sentence is enough: the shared resource, files or verification.

## How it is enforced

The deterministic checker [`scripts/check_pr_issues.py`](https://github.com/marmigrace/engineering-standards/blob/main/scripts/check_pr_issues.py) reads the pull request body, ignoring HTML comments and code, finds the closing references and asks the GitHub REST API about each linked issue: one request per issue. It uses no AI and no dependencies beyond Python's standard library.

The same check enforces one more rule: a pull request that **adds** to `.github/baseline-exceptions.toml` (or the legacy `.github/baseline-exceptions.txt`) changes no other file. An exception is then raised in its own small pull request that the owner approves on its own, and an agent cannot excuse the change it is making. Removing an exception together with the fix is allowed. This costs one extra API request per run.

Run it locally against any pull request (a private repository needs `GH_TOKEN`, `GITHUB_TOKEN` or a signed-in `gh`):

```sh
python3 scripts/check_pr_issues.py --repo OWNER/NAME --pr 12
```

In CI, the composite action [`actions/linked-issue`](https://github.com/marmigrace/engineering-standards/blob/main/actions/linked-issue/action.yml) runs the same script on the `pull_request` event. Copy [`templates/linked-issue-workflow.yml`](https://github.com/marmigrace/engineering-standards/blob/main/templates/linked-issue-workflow.yml) to `.github/workflows/linked-issue.yml` and pin the action to a full commit SHA. The workflow:

- runs only for pull requests into `main`, on `opened`, `edited`, `reopened` and `synchronize`, so editing the body re-runs it and each new commit gets a fresh result;
- needs no checkout, no setup step and only `issues: read` and `pull-requests: read`;
- cancels a superseded run for the same pull request;
- finishes in a few seconds. GitHub bills each job rounded up to a whole minute, so a private repository pays **one minute per run**; public repositories pay nothing.

Then make the job a **required status check** named `linked-issue` in the ruleset that protects `main`, alongside "Require a pull request before merging" and no bypass list. Add the required check only after the workflow is on `main`, or open pull requests wait for a check that never reports.

## Sources

- GitHub: [linking a pull request to an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) (closing keywords and their forms).
- GitHub: [available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) (required status checks, bypass).
- GitHub: [billing for GitHub Actions](https://docs.github.com/en/billing/managing-billing-for-your-products/managing-billing-for-github-actions/about-billing-for-github-actions) (per-job rounding to the minute).
