# Baseline drift

A repository that adopts the standard pins the [baseline GitHub Action](baseline-action.md) and the [linked-issue action](linked-issues.md) to a full commit SHA. When a new baseline is released, every pin to an older commit is **drift**: the repository is still checked against the old controls. A weekly job finds it and raises an issue, so the update goes through the repository's normal intake and pull request flow.

## How it works

1. The repository owner releases a version by tagging `baseline-YYYY.MM` ([baseline releases](../baseline/releases.md)).
2. Every Monday at 21:00 UTC, the [Baseline drift workflow](https://github.com/marmigrace/engineering-standards/blob/main/.github/workflows/baseline-drift.yml) in this repository runs [`scripts/baseline_drift.py`](https://github.com/marmigrace/engineering-standards/blob/main/scripts/baseline_drift.py). It reads the owner's non-archived, non-fork repositories, finds each `uses: marmigrace/engineering-standards...@<sha>` in their workflow files and compares it with the newest release tag.
3. For each repository with an older pin it opens one issue, **Update the engineering-standards pin to baseline-YYYY.MM**, unless an open issue with that title already exists. The issue has Goal, Done when, Touches and Not in scope, lists each stale pin and ends with the intake marker, so it can be worked like any other ready issue.
4. Someone, or an agent with the `work-an-issue` skill, repins, fixes or excepts the new findings and opens a pull request that closes the issue. A person merges.

The job writes a table of every repository (current, drifting or not adopted) to its job summary. Until the first release tag exists it reports that there is nothing to compare with and stops.

## Why an issue, not a pull request

- An issue costs no Actions minutes in the target repository; a pull request would start that repository's checks on every drift run.
- The job needs only Issues: write, not Contents: write, so a leaked token cannot change code.
- The update often needs a decision (fix a new finding, or record an exception), which belongs with a person or the agent working the issue.

## Cost

- The workflow runs in this public repository, so GitHub does not bill its minutes. One run a week reads a few files per repository and takes about a minute.
- Target repositories pay nothing for the drift run itself. The pull request that later fixes the drift runs their normal pull request checks once.

## Set it up

The job skips until the owner adds a secret, because the default `GITHUB_TOKEN` cannot read other repositories.

1. Create a [fine-grained personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) for the owner, limited to the repositories to watch, with **Metadata: read**, **Contents: read** and **Issues: write**, and an expiry date.
2. Add it to this repository as the Actions secret `BASELINE_DRIFT_TOKEN`.
3. Run the workflow once by hand (**Actions → Baseline drift → Run workflow**) and read its summary.

Renew the token before it expires; an expired token fails the run, which GitHub emails about.

## Run it locally

```sh
python3 scripts/baseline_drift.py --owner marmigrace                     # report only
python3 scripts/baseline_drift.py --owner marmigrace --release <sha>     # compare with a commit before the first tag
python3 scripts/baseline_drift.py --owner marmigrace --repo OWNER/NAME   # one repository
```

It exits 1 when pins drift and `--open-issues` was not given, so it can also gate a local script.
