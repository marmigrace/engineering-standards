# Recipes

Short, tested routes through the standard for jobs that come up again and again. Each recipe links to the page that owns the detail rather than repeating it. Every command runs offline, with no cloud deployment and no paid service.

## Set up or update a repository

1. Clone this repository beside the one you are setting up.
2. See what would change. This is a dry run and writes nothing:

    ```bash
    python3 ../engineering-standards/scripts/bootstrap.py . --diff
    ```

3. On a clean branch, apply it, then review the diff and fill in the project facts in `AGENTS.md`:

    ```bash
    python3 ../engineering-standards/scripts/bootstrap.py . --apply
    ```

4. Run the [repository doctor](repository-doctor.md) for what the templates can't fix, such as Review and Setting items.

Bootstrap reads the [template manifest](https://github.com/marmigrace/engineering-standards/blob/main/templates/manifest.toml), which records the template version and the baseline release it matches. It creates missing files and leaves alone any file that already exists and differs: that file is the repository's own work, and `--diff` shows the gap. It writes `.github/standard-lock.toml` with a digest of each file it wrote, so a later run can update an untouched copy when the template changes and keep an edited one. A second run with the same templates changes nothing. Apply needs a clean Git working tree, so `git restore . && git clean -fd` rolls it back. Optional files, such as `.github/CODEOWNERS`, are added only with `--with <path>`.

## Upgrade to a new baseline release

1. Read the [release notes](../baseline/releases.md) for what became stricter.
2. Move the baseline Action pin to the release's commit, in a pull request ([verify the pinned release](baseline-action.md#verify-the-pinned-release)).
3. Run bootstrap again from a clone at that release: untouched template files update, and edited files are listed as kept.
4. Run the doctor and `python3 scripts/check.py`. To roll back, revert the pull request.

## Evaluate a skill, agent or prompt without spending money

1. Write the cases as an `eval-suite/1` file, with at least one holdout case ([evaluation contract](../ai/evaluation-contract.md)).
2. Write fake good and bad outputs, and check that the good ones pass and the bad ones fail: `python3 scripts/run_evals.py SUITE --outputs FILE`.
3. For real evidence, record outputs from fresh sessions you already pay for, freeze the suite first, and keep the receipt. Check that each claim check passes a correct refusal that quotes the bait.

## Validate infrastructure code without deploying it

Follow [Checks in CI](../cloud/terraform-terragrunt-standard.md#checks-in-ci) in the Terraform standard: `terraform fmt -check -recursive`, `terraform init -backend=false` then `terraform validate`, TFLint and the static scanners. None of these need cloud credentials. A plan against a real subscription is a separate, approved step.

## Keep outside claims fresh

Where a page states a version, a status, a licence or a price from an outside source, add an entry to [docs/sources.toml](https://github.com/marmigrace/engineering-standards/blob/main/docs/sources.toml) with the URL, the date you last checked it and a review date. `python3 scripts/check_freshness.py` checks the entries offline and lists those due for review. A due entry doesn't fail the build.
