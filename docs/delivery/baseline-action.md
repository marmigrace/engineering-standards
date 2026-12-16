# Baseline GitHub Action

Check any repository against the [repository baseline](../baseline/index.md) in its own CI, with one step. The action runs the same deterministic checker as `python3 scripts/check.py` in this repository, so a local run and a CI run give the same answer.

It reports:

- **Error annotations** on the file and line of each finding, shown on the pull request.
- **A job summary** with a table of findings and a checklist of the Review and Setting controls a person still needs to confirm for the tiers you chose.
- **Step outputs** (`result`, `findings`, `exceptions`, `tiers`) for later steps.

It needs only Git and the runner. It sets up its own Python with a pinned `actions/setup-python` and leaves the caller's Python untouched. It makes no network calls, needs no token beyond read access to the checked-out code and sends nothing anywhere.

## Use it

Add a workflow such as `.github/workflows/baseline.yml` to the repository you want to check:

```yaml
name: Baseline

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  baseline:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: marmigrace/engineering-standards@<full-commit-sha> # baseline-2026.12
        with:
          tiers: core,code
```

To keep Actions minutes flat on a private repository, add the two steps to a job that already runs on pull requests (for example the `linked-issue` job) instead of a new job: GitHub bills each job rounded up to a whole minute, so a second job adds a minute to every run, while two more steps in an existing job usually add a few seconds. Set `fail-on-findings: "false"` while the repository adopts the baseline, so a finding reports without failing that job.

Replace `<full-commit-sha>` with the commit of the release you adopt. The baseline itself requires every action to be pinned to a full commit SHA ([BL-08](../baseline/index.md#bl-08-actions-pinned-to-shas)), so a tag or branch reference would fail its own check. Dependabot's `github-actions` updates ([BL-10](../baseline/index.md#bl-10-automated-dependency-updates)) then propose new SHAs for you.

To make the check required, add the job's name to the default branch's ruleset ([BL-13](../baseline/index.md#bl-13-protected-default-branch)). The weekly [baseline drift](baseline-drift.md) job raises an issue when a repository is still pinned to an older release.

## Inputs

| Input | Default | Meaning |
| --- | --- | --- |
| `tiers` | `core` | Comma-separated tiers: `core`, `code`, `cloud`, `ai`, `ops`, or `all`. Tier names such as `Operations` also work. Core is always included because it applies to every repository. |
| `exceptions-file` | `.github/baseline-exceptions.txt` | The legacy exceptions file, relative to the repository root, one `BL-NN: reason` per line. `.github/baseline-exceptions.toml` is always read too; see [exceptions](#exceptions). |
| `path` | `.` | A directory inside the checked-out repository. |
| `report-json` | empty | A path for a machine-readable report; see [JSON report](#json-report). |
| `fail-on-findings` | `true` | Must be exactly `true` or `false`; any other value (`True`, `yes`, empty) fails the "Validate inputs" step, which may break callers that passed other values. Set to `false` to report without failing, for example while a repository adopts the baseline. Report-only controls (BL-62, BL-63 and BL-00L for now) show as warnings and never fail the step. |

## Outputs

| Output | Value |
| --- | --- |
| `result` | `pass` or `fail` |
| `findings` | Number of findings |
| `exceptions` | Comma-separated IDs of documented exceptions |
| `tiers` | Tiers that were checked, for example `core,code` |

## Exceptions

Record each exception as a table in `.github/baseline-exceptions.toml`:

```toml
[[exception]]
id = "BL-25"
reason = "Artifact attestations need GitHub Enterprise Cloud on a private repository"
owner = "repository-owner"
approved_in = "https://github.com/owner/repo/pull/12"  # the pull request that added it
expires = 2027-06-30
# Optional:
compensating_controls = ["Builds run only on GitHub-hosted runners", "BL-08 pins every action"]
review = 2027-03-31  # next review, on or before expires
```

- Every field is required except `compensating_controls` (a list of what else limits the risk) and `review` (the date of the next review, on or before `expires`). A malformed optional field is a `BL-00` finding too. `approved_in` is the URL of the pull request that added the exception: the owner's merge of that pull request is the approval, because a file cannot prove who approved it.
- An exception with a missing field, an unknown or retired control ID, or a past `expires` date is a `BL-00` finding and excuses nothing, so the original finding shows again. An exception is valid up to and including its expiry date.
- A pull request that adds an exception changes nothing else, so the owner approves it on its own. The `linked-issue` check fails one that mixes them. Removing an exception together with the fix is fine.
- The legacy `.github/baseline-exceptions.txt` (`BL-NN: reason` per line) still works in baseline 2027.01 until **31 March 2027**. Until then each line is reported as `BL-00L` (report only), and a line with an unknown or retired ID is a `BL-00` finding. From 31 March 2027 every legacy line is a `BL-00` finding that excuses nothing, so move them to the TOML file before then. When the same control is in both files, the TOML record is used.
- The TOML file needs Python 3.11 or later. The Action sets that up for itself.

## JSON report

`python3 scripts/baseline_report.py --json report.json` (or the `report-json` input) writes a report with schema `baseline-report/1`:

| Field | Meaning |
| --- | --- |
| `standard` | Where the rules came from: `repository`, `ref` (the commit or tag the Action ran at) and `ref_source` (`action ref`, `git checkout` or `unknown`). See [verify the pinned release](#verify-the-pinned-release). |
| `automated_result` | `pass`, `fail` or `blocked`, the same as the `result` output |
| `blocked` | Each check that could not run, with the reason. Empty when every check ran. |
| `conformance` | `not known` when a check was blocked; `not met` when a blocking finding exists; otherwise `automated checks only`, with the number of Review or Setting parts not run. The report never claims full conformance, because a script cannot confirm a Review or Setting control. |
| `controls` | One entry per control in the selected tiers: `id`, `title`, `tier`, `methods` (`Auto`, `Review`, `Setting`), `result` per method (`PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `N/A` or `APPROVED EXCEPTION`), `report_only` and `findings` |
| `exceptions` | The valid exception records, with `source` naming the file each came from. Legacy entries have no owner, approval or expiry. |
| `exception_findings` | `BL-00` and `BL-00L` findings about the exceptions themselves |

New fields may be added within `baseline-report/1`. A removed or renamed field changes the schema version.

### Blocked results

`BLOCKED` means a check could not run, so its result is unknown. It never counts as a pass, and the run fails:

- **A check cannot read its input**, for example a workflow file that is not UTF-8 text. That check's Auto controls are `BLOCKED` (the [traceability list](../baseline/traceability.md) names each control's checker), the other checks still run, and the exit code is 1.
- **The run cannot start**: an unknown tier, a path that is not a Git repository or unreadable baseline data. The report has no controls, `automated_result` is `blocked`, and the exit code is 2.

### Verify the pinned release

The report's `standard.ref` is the commit the Action ran at. To check that it is the release you meant to adopt, resolve the release tag and compare:

```sh
git ls-remote https://github.com/marmigrace/engineering-standards 'refs/tags/baseline-*'
```

For an annotated tag, the `^{}` line is the commit. A `ref` that matches no tag is an untagged commit: allowed, but say why in the pull request that pins it. The `baseline.version` field says which list of controls the report used.

## What it checks

The automated controls today are BL-01 to BL-12, BL-17 and BL-18 in the Core tier, BL-27 in the Code tier, BL-35 in the Cloud tier and BL-46 to BL-48 in the AI tier; Code, Cloud and AI findings are reported only when you choose that tier. Choosing more tiers adds their Review and Setting controls to the job summary as a checklist, including the Review or Setting part of a control whose Auto part passed; it does not pretend to check them. A passing run is evidence only of what the [baseline check](standards-as-code.md) covers.

The supply-chain controls among them:

| Control | Check |
| --- | --- |
| [BL-07](../baseline/index.md#bl-07-read-only-workflow-token) | Every workflow has a top-level `permissions` block that grants no write access. |
| [BL-08](../baseline/index.md#bl-08-actions-pinned-to-shas) | Every `uses:` in workflows and in `action.yml` files is pinned to a full commit SHA, and containers to a digest. |
| [BL-09](../baseline/index.md#bl-09-no-risky-workflow-triggers) | No `pull_request_target` or `workflow_run` trigger without a documented exception. |
| [BL-10](../baseline/index.md#bl-10-automated-dependency-updates) | Dependabot or Renovate is configured, and Dependabot updates `github-actions`. |

## Go further on supply chain

These are optional. They add depth the baseline check does not try to cover, and each one is free for public repositories.

- **Workflow linting with [zizmor](https://docs.zizmor.sh/).** It finds template injection, credential persistence, excessive permissions and other workflow risks ([BL-22](../baseline/index.md#bl-22-static-analysis)). Run it locally with `pipx run zizmor .github/workflows/`, or in CI with [`zizmorcore/zizmor-action`](https://github.com/zizmorcore/zizmor-action) (v0.9.2 is commit `1b4550e929643b8b26a62303c6bd64814271a4f1`).
- **[OpenSSF Scorecard](https://github.com/ossf/scorecard).** It scores branch protection, pinning, token permissions and more, and can publish a badge. Use [`ossf/scorecard-action`](https://github.com/ossf/scorecard-action) (v2.6.0 is commit `23f22cd43608bae7a1f1fa2603d7314dee9538a5`) in its own workflow, which needs `id-token: write` and `security-events: write` at job level only.
- **Artifact attestations.** If the repository releases build outputs, [`actions/attest`](https://github.com/actions/attest) records where they were built ([BL-25](../baseline/index.md#bl-25-build-provenance)); [`actions/attest-build-provenance`](https://github.com/actions/attest-build-provenance) is a wrapper over it that its README no longer recommends for new use. This is Build L1 provenance, or L2 when a hosted builder signs it. Unlike the other items here, it is free only for public repositories: private repositories need GitHub Enterprise Cloud ([attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)), so on a personal private repository record a BL-25 exception.
- **Cooldown for updates.** Dependabot's `cooldown` setting waits before adopting a new release, as this repository's [dependabot.yml](https://github.com/marmigrace/engineering-standards/blob/main/.github/dependabot.yml) does.

Resolve a tag to its commit before you pin it: `git ls-remote https://github.com/OWNER/REPO 'refs/tags/TAG*'` shows the tag, and for an annotated tag the `^{}` line is the commit.

## Run it locally

The action's entry point runs anywhere with Python 3.11 or later and Git:

```sh
python3 scripts/baseline_report.py --path ../other-repo --tiers core,code
```

Outside GitHub Actions it prints plain lines instead of annotations and writes no summary. `--no-fail` reports without failing.

## How it is tested

- Unit tests in `tests/test_baseline_report.py` and `tests/test_check_baseline.py` cover tier selection, annotations, the summary, outputs, exceptions and bad input, with a failing case for each rule.
- The [self-test workflow](https://github.com/marmigrace/engineering-standards/blob/main/.github/workflows/action-self-test.yml) runs the action from this repository on Linux, macOS and Windows: once on this repository (must pass on every tier) and twice on a deliberately broken repository (must report findings, and must fail when `fail-on-findings` is on).

## Releases and the Marketplace

The action is versioned with the baseline: a release tag `baseline-YYYY.MM` ([baseline releases](../baseline/releases.md)) is also the action version. The repository owner creates tags and releases, and decides whether to list the action in the GitHub Marketplace. Marketplace listing needs a public repository with one `action.yml` at its root and a unique action name, and the owner must accept the Marketplace developer agreement ([GitHub Docs](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/publish-in-github-marketplace)).
