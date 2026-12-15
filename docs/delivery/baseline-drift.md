# Baseline drift

A repository that adopts the standard pins the [baseline GitHub Action](baseline-action.md) and the [linked-issue action](linked-issues.md) to a full commit SHA. When a new baseline is released, every pin to an older commit is **drift**: the repository is still checked against the old controls. A weekly job finds it and raises an issue, so the update goes through the repository's normal intake and pull request flow.

## How it works

1. The repository owner releases a version by tagging `baseline-YYYY.MM` ([baseline releases](../baseline/releases.md)).
2. Every Monday at 21:00 UTC, the [Baseline drift workflow](https://github.com/marmigrace/engineering-standards/blob/main/.github/workflows/baseline-drift.yml) in this repository runs [`scripts/baseline_drift.py`](https://github.com/marmigrace/engineering-standards/blob/main/scripts/baseline_drift.py). It reads the owner's non-archived, non-fork repositories, finds each `uses: marmigrace/engineering-standards...@<sha>` in their workflow files and compares it with the newest release tag.
3. For each repository with an older pin it opens one issue, **Update the engineering-standards pin to baseline-YYYY.MM**, unless an issue with that title already exists, open or closed. A closed issue counts, so a won't-fix is not raised again every week; the next release has a new title and gets a new issue. The issue has Goal, Done when, Touches and Not in scope, lists each stale pin and ends with the intake marker, so it can be worked like any other ready issue.
4. Someone, or an agent with the `work-an-issue` skill, repins, fixes or excepts the new findings and opens a pull request that closes the issue. A person merges.

The job writes a table of public repositories (current, drifting or not adopted) to its job summary. Private repositories appear only as counts, never by name or issue link, because the logs and summaries of a public repository are readable by anyone. A repository whose issues are disabled (HTTP 404 or 410) is skipped with a warning; any other API error on one repository is recorded in its row and fails the run at the end, after the other repositories have been checked. Until the first release tag exists, or when no repository is checked, the run fails: nothing was compared, so it must not look like a pass. A scheduled run also fails when `BASELINE_DRIFT_TOKEN` is not set; only a manual run skips with a notice.

## Why an issue, not a pull request

- An issue costs no Actions minutes in the target repository; a pull request would start that repository's checks on every drift run.
- The job needs only Issues: write, not Contents: write, so a leaked token cannot change code.
- The update often needs a decision (fix a new finding, or record an exception), which belongs with a person or the agent working the issue.

## Cost

- The workflow runs in this public repository, so GitHub does not bill its minutes. One run a week reads a few files per repository and takes about a minute.
- Target repositories pay nothing for the drift run itself. The pull request that later fixes the drift runs their normal pull request checks once.

## Set it up

A scheduled run fails and a manual run skips until the owner adds a secret, because the default `GITHUB_TOKEN` cannot read other repositories.

1. Create a [fine-grained personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) for the owner, limited to the repositories to watch, with **Metadata: read**, **Contents: read** and **Issues: write**, and an expiry date.
2. Add it as the secret `BASELINE_DRIFT_TOKEN` of the `drift` environment of this repository (an environment secret, not a repository secret).
3. Run the workflow once by hand (**Actions → baseline-drift → Run workflow**) and read its summary.

The token can read every private repository it is limited to, and it sits in the secrets of a public repository, so treat it as a high-value credential:

- Give it the shortest expiry you can renew reliably. A fine-grained token lasts at most one year, and an organisation can set a shorter limit. Renew it before it expires; an expired token fails the run, which GitHub emails about.
- Limit it to the repositories to watch and to the three permissions above.
- Store it as a secret of a `drift` [environment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) limited to the `main` branch, so a workflow on another branch cannot read it. The job already declares `environment: drift`.
- The `drift` environment requires the owner's approval before each run, so a scheduled run waits for a click. GitHub cancels a run left waiting for 30 days, and a run that checked nothing and was cancelled does not fail. This is a known limit; the owner decides whether to keep the required reviewer.
- Keep **Require approval for all outside collaborators** on for workflow runs in the repository's Actions settings.

## Scheduled runs stop after 60 days of inactivity

GitHub disables scheduled workflows in a public repository when it has had no repository activity for 60 days. For a repository maintained by one person, a quiet two months silently stops drift detection. To turn it back on, open **Actions**, choose **baseline-drift** and select **Enable workflow**; see [Disabling and enabling a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows). Do not add commits only to keep it alive.

## Run it locally

```sh
python3 scripts/baseline_drift.py --owner marmigrace                     # report only
python3 scripts/baseline_drift.py --owner marmigrace --release <sha>     # compare with a commit before the first tag
python3 scripts/baseline_drift.py --owner marmigrace --repo OWNER/NAME   # one repository
```

It exits 1 when pins drift and `--open-issues` was not given, so it can also gate a local script. It exits 2 when nothing could be compared: no release tag, zero repositories checked, or an API or network error.
