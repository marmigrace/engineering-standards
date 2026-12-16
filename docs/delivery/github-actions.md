# GitHub Actions workflows

How to name, structure, secure and run GitHub Actions workflows. The rules marked **Auto** are checked by `python3 scripts/check_workflows.py`, which `python3 scripts/check.py` runs. Pinning, the read-only default token and risky triggers are baseline controls [BL-07 to BL-09](../baseline/index.md#core-every-repository), which the baseline check already covers. Every rule below cites its source in [Sources](#sources).

**Status:** Active, December 2026. The owner decided the open choices on 11 December 2026; see [Decisions](#decisions). The Auto rules are baseline control [BL-62](../baseline/index.md#bl-62-workflow-conventions) from release 2027.01, reported but not failing until the owner makes them blocking.

## Rules at a glance

| ID | Rule | Check |
| --- | --- | --- |
| GA-01 | Workflow files are lower kebab-case `.yml`, named for what they do | Auto |
| GA-02 | Every workflow has a top-level `name:` equal to its file name without `.yml` | Auto |
| GA-03 | Job ids are lower kebab-case and stable | Auto |
| GA-04 | Every job that runs steps sets `timeout-minutes` | Auto |
| GA-05 | Every workflow sets top-level `concurrency` | Auto (reusable-only workflows exempt) |
| GA-06 | `actions/checkout` sets `persist-credentials: false` | Auto |
| GA-07 | Reusable workflow calls pass named secrets, never `secrets: inherit` | Auto |
| GA-08 | `run:` scripts never expand untrusted event values with `${{ }}` | Auto |
| GA-09 | Multi-line `run:` steps have a `name:` | Auto |
| GA-10 | Write permissions are granted per job, with a comment saying why | Review |
| GA-11 | Pull requests trigger only `pull_request`; `push` only on `main` and tags | Review |
| GA-12 | Path filters never skip a workflow whose job is a required check | Review |
| GA-13 | Cloud access uses OIDC, not stored keys; deployments use environments | Review |
| GA-14 | Repeated steps become a composite action; repeated jobs a reusable workflow | Review |
| GA-15 | One version of each action across a repository, updated by Dependabot | Review |
| GA-16 | Hosted jobs use `ubuntu-24.04`; self-hosted runners only in private repositories, behind the fork guard | Review |
| GA-17 | Caches are keyed on lock files and never written by untrusted triggers | Review |
| GA-18 | Workflow files are linted with actionlint and zizmor | Review (see [baseline action](baseline-action.md)) |

An exception goes in the workflow file itself, next to the line it covers, with a reason: `# workflow-check: allow GA-06 the release job pushes a tag with this token`. The checker reports an exception that has no reason.

## Naming

GitHub constrains the syntax: a job id "must start with a letter or `_` and contain only alphanumeric characters, `-`, or `_`" ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_id)). Within that, this standard picks one style so names are predictable across repositories.

| Thing | Convention | Example | Why |
| --- | --- | --- | --- |
| Workflow file (GA-01) | Lower kebab-case, `.yml`, named for the purpose, not the trigger | `ci.yml`, `release.yml`, `linked-issue.yml`, `deploy-staging.yml` | Matches the repository's other file names and GitHub's starter workflows; one extension avoids two spellings. |
| Workflow `name:` (GA-02) | The file name without `.yml` | `linked-issue`, `docs`, `release` | One name per workflow: the Actions tab, badges and the file all match, so a workflow is found by either. |
| `run-name:` | Optional; set it for manual or scheduled runs so the list is readable | `Deploy ${{ inputs.environment }}` | Without it the run is named after the commit or pull request title ([`run-name`](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#run-name)). |
| Job id (GA-03) | Lower kebab-case verb or noun, stable over time | `build`, `test`, `linked-issue`, `deploy` | A required status check is matched by the job's name; renaming a required job breaks the ruleset until it is updated. |
| Job `name:` | Leave it out unless a matrix needs it; then keep the id in it | `test (${{ matrix.os }})` | Fewer names to keep in step with rulesets. |
| Step `name:` (GA-09) | Sentence case, starting with a verb; required on multi-line `run:` steps | `Run all local checks` | Logs read as a list of actions ([Nimble style guide](https://nimblehq.co/compass/development/code-conventions/github-actions/)). A single `uses:` step may rely on the action's own name. |
| Composite action folder | `actions/<kebab-name>/action.yml` | `actions/linked-issue/action.yml` | One folder per action, as this repository already does. |
| Reusable workflow | `.github/workflows/<kebab-name>.yml` with only `on: workflow_call` | `python-checks.yml` | GitHub only loads reusable workflows from `.github/workflows` ([reusing workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations)). |
| Inputs, outputs, environment variables | Inputs and outputs kebab-case; environment variables `UPPER_SNAKE` | `fail-on-findings`, `INPUT_PATH` | Matches GitHub's own actions and shell conventions. |
| Concurrency group | `${{ github.workflow }}-${{ github.event.pull_request.number \|\| github.ref }}` | | One running instance per pull request or branch. |

### Renaming a workflow or job

A required status check is matched by the check name GitHub shows, which comes from the job (its `name:`, or its id when it has none), not from the workflow name. So:

1. **Renaming a file or workflow `name:`** changes no check name. It is safe; update badges and links in the same pull request.
2. **Renaming a job id or job `name:`** changes the check name. Before merging, list the repository's required checks (**Settings → Rules → Rulesets**, or `gh api repos/OWNER/REPO/rulesets/ID`). If the old name is required, add the new name to the ruleset first, merge, then remove the old one. Otherwise the pull request waits for a check that never runs.
3. Prefer never renaming a required job: keep its id stable and change only what the job does.

## Structure and cost

- **Timeouts on every job (GA-04).** The default `timeout-minutes` is 360 ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idtimeout-minutes)), so a hung job on a private repository can burn six hours of minutes. Set roughly three times the normal run time.
- **Concurrency on every workflow (GA-05).** Without it, superseded runs keep going and waste minutes; zizmor's [`concurrency-limits`](https://docs.zizmor.sh/audits/#concurrency-limits) audit flags the same gap. Use `cancel-in-progress: true` for pull request checks and `false` for deployments and anything that writes, so a half-finished deploy is never cancelled.
- **Fewer, merged jobs on private repositories.** GitHub rounds each job up to the next whole minute ([runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing)), so three 10-second jobs bill three minutes and one job with three steps bills one. Public repositories on standard runners are free ([Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).
- **Triggers (GA-11).** Pull request checks use `pull_request`; `push` runs only on `main` or tags. Running both on a branch with an open pull request doubles the runs. Scheduled workflows need an owner and a reason in a comment, and Frozen or Archived repositories run none ([repository lifecycle](repository-lifecycle.md)).
- **Path filters with care (GA-12).** `paths` and `paths-ignore` save minutes, but if a filter skips a workflow, "checks associated with that workflow will remain in a 'Pending' state" and a pull request that requires them cannot merge ([skipping workflow runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs)). For a required check, keep the workflow running and skip steps inside the job instead.
- **Caching (GA-17).** Use the setup actions' built-in cache (`cache: pip`, `cache: npm`) keyed on lock files. Caches unused for 7 days are evicted and the default limit is 10 GB per repository ([dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching#usage-limits-and-eviction-policy)). Only trusted triggers may write the default branch's cache; GitHub now gives low-trust triggers read-only access, and a workflow must not opt back in to writing.

## Security

- **Least privilege (BL-07, GA-10).** Set `permissions: contents: read` at the top and grant writes per job with a comment. "If you specify the access for any of these permissions, all of those that are not specified are set to `none`" ([`GITHUB_TOKEN` permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions)). OpenSSF Scorecard rates Token-Permissions **High** risk ([Scorecard checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md#token-permissions)).
- **Pin actions to full commit SHAs (BL-08)** with the version in a comment, as GitHub recommends ([secure use](https://docs.github.com/en/actions/reference/security/secure-use#using-third-party-actions)). Tags can be moved: in March 2025 the `tj-actions/changed-files` tags were repointed to code that printed secrets to logs ([CISA alert](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction)). GitHub's new [workflow dependency lockfile](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) (`.github/workflows/actions.lock`, made by `gh actions-lock`) also pins transitive dependencies; see [Decisions](#decisions).
- **No dangerous triggers (BL-09).** `pull_request_target` and `workflow_run` with untrusted code "can be exploited to take over a repository" ([secure use](https://docs.github.com/en/actions/reference/security/secure-use#mitigating-the-risks-of-untrusted-code-checkout); [GitHub Security Lab, pwn requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/)). Scorecard rates Dangerous-Workflow **Critical**.
- **No template injection (GA-08).** Titles, bodies, branch names and commit messages are attacker-controlled. Pass them through `env:` and quote the variable, "the preferred approach" in GitHub's guidance ([secure use](https://docs.github.com/en/actions/reference/security/secure-use#good-practices-for-mitigating-script-injection-attacks); [Security Lab, untrusted input](https://securitylab.github.com/resources/github-actions-untrusted-input/)).
- **No stored token on disk (GA-06).** `actions/checkout` keeps a credential on disk by default; before v6.0.0 it sat in `.git/config` ([zizmor `artipacked`](https://docs.zizmor.sh/audits/#artipacked)). Set `persist-credentials: false` and give a job that pushes its own scoped token.
- **Named secrets only (GA-07).** `secrets: inherit` hands every secret to the called workflow; zizmor says it "should almost never be used" ([`secrets-inherit`](https://docs.zizmor.sh/audits/#secrets-inherit)).
- **OIDC and environments (GA-13).** Cloud logins use OpenID Connect, which issues "a short-lived access token that is only valid for a single job" instead of stored keys ([OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)). Deploy jobs use a GitHub environment so secrets and approvals are scoped to it ([GitHub Well-Architected: securing Actions](https://learn.github.com/well-architected/application-security/recommendations/actions-security/)).
- **Protect the workflow folder.** Workflow changes go through the same pull request and ruleset as code; GitHub suggests `CODEOWNERS` on `.github/workflows` where a second reviewer exists ([secure use](https://docs.github.com/en/actions/reference/security/secure-use#using-codeowners-to-monitor-changes)).
- **Lint (GA-18).** [actionlint](https://github.com/rhysd/actionlint) catches syntax and expression errors; [zizmor](https://docs.zizmor.sh/audits/) catches the security patterns above and more. Both run locally and need no service.

## Reuse and versioning

- **Composite action for steps, reusable workflow for jobs (GA-14).** A composite action bundles steps that run inside the caller's job (setup, a check). A reusable workflow (`on: workflow_call`) is a whole job or pipeline with its own runner and permissions. Reusable workflows nest up to ten levels, a caller may use at most 50 of them, and "`GITHUB_TOKEN` permissions can only be the same or more restrictive in nested workflows" ([reusing workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations)). Keep shared ones in this repository so one change reaches every consumer through Dependabot or the drift job.
- **Callers pin shared actions by SHA too.** A lockfile does not cover reusable workflow calls (`jobs.<id>.uses`), so pin those by SHA ([lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)).
- **Publishing an action.** Follow GitHub's [action versioning](https://github.com/actions/toolkit/blob/main/docs/action-versioning.md): a release per version and a moving major tag. This repository's baseline action is released as `baseline-YYYY.MM` ([releases](releases-and-changelogs.md)).
- **One version per action (GA-15).** Dependabot's `github-actions` ecosystem (BL-10) updates SHA pins and their comments. A 7-day `cooldown` lets the community find a bad release first ([zizmor `dependabot-cooldown`](https://docs.zizmor.sh/audits/#dependabot-cooldown)). Note Dependabot raises alerts only for semantic-version references, not SHA pins ([secure use](https://docs.github.com/en/actions/reference/security/secure-use#being-aware-of-security-vulnerabilities-in-actions-you-use)), so update pins regularly.

## Runners

- **`ubuntu-24.04`, not `ubuntu-latest` (GA-16).** `ubuntu-latest` moves to new Ubuntu releases; today it is Ubuntu 26.04, and `ubuntu-24.04` and `ubuntu-24.04-arm` remain available ([runner images](https://github.com/actions/runner-images#available-images)). Every hosted Linux job uses `ubuntu-24.04`; moving to a newer version is one planned pull request per repository after the tools are tested.
- **Self-hosted runners only in private repositories.** GitHub says self-hosted runners "should almost never be used for public repositories", because anyone can open a pull request that runs on them, and that they "can be persistently compromised by untrusted code" ([secure use: self-hosted runners](https://docs.github.com/en/actions/reference/security/secure-use#hardening-for-self-hosted-runners)).
- **Prefer ephemeral runners.** Just-in-time runners "perform at most one job before being automatically removed" (same source); [Actions Runner Controller](https://github.com/actions/actions-runner-controller) scales ephemeral runners on Kubernetes. A persistent runner needs, at least: one repository per runner, no secrets or keys on the host, workspace cleanup between jobs, regular runner updates and logs kept off the host ([self-hosted runner checklist](https://github.com/dduzgun-security/github-self-hosted-runners)).
- **Route to a self-hosted runner through a variable with a fallback, behind a fork guard**, so a repository runs on GitHub-hosted runners until the variable is set, and a pull request from a fork or from Dependabot never reaches the self-hosted runner:

```yaml
runs-on: ${{ (github.event_name != 'pull_request' || github.event.pull_request.head.repo.full_name == github.repository) && github.actor != 'dependabot[bot]' && vars.RUNS_ON && fromJSON(vars.RUNS_ON) || 'ubuntu-24.04' }}
```

- **Runtime monitoring** such as [StepSecurity Harden-Runner](https://github.com/step-security/harden-runner) audits network egress; its community tier is free only for public repositories on GitHub-hosted runners.

## Scorecard workflow

`.github/workflows/scorecard.yml` runs [OpenSSF Scorecard](https://github.com/ossf/scorecard-action) weekly, on every push to `main` and on demand. It grants `contents: read`, `security-events: write` and `id-token: write` to the one job that needs them; the workflow itself has no token access. The `id-token` permission lets the action publish results to the Scorecard API with OIDC, so no secret is needed on a public repository. It uploads the SARIF results to code scanning and keeps a copy as a workflow artifact for 5 days. The action is pinned by SHA like every other action here, so its `action.yaml` is fixed, but that file runs the Docker image `ghcr.io/ossf/scorecard-action:v2.6.0` by a mutable tag. The SHA pin does not cover the image's contents; this is an accepted risk.

To use it on another public repository, copy the file and update the pinned SHAs with Dependabot. The Scorecard score is a prompt for review, not a pass mark.

## Starting a workflow

Copy [`templates/workflow-template.yml`](https://github.com/marmigrace/engineering-standards/blob/main/templates/workflow-template.yml) and set `name:` to the new file name. It meets every Auto rule and the baseline; `python3 scripts/check_workflows.py` checks it.

## Decisions

Decided by the owner on 11 December 2026.

| # | Decision | Options | Decided |
| --- | --- | --- | --- |
| 1 | Workflow file naming | Kebab-case by purpose (`release.yml`), or Nimble's `verb_environment.yml` | Kebab-case by purpose. |
| 2 | Workflow `name:` style | Sentence case (`Linked issue`), or kebab-case matching the file (`check-pr`) | Kebab-case matching the file (GA-02). |
| 3 | Lockfile or SHA pins | Keep SHA pins (BL-08), or adopt `gh actions-lock` | Keep SHA pins; pilot the lockfile in this repository in early 2027. |
| 4 | Default hosted label | `ubuntu-latest`, or a version such as `ubuntu-24.04` | `ubuntu-24.04` (GA-16). |
| 5 | Promote GA-01 to GA-09 into the baseline | A new baseline release with these as controls, or keep them in this guide | Baseline control BL-62 in release 2027.01, report-only first. |
| 6 | Self-hosted runners | Persistent with a fork guard, ephemeral per job, or as they are | Persistent with the fork guard above; the host VM is rebuilt monthly. |

## Audit, December 2026

A read-only audit of 83 workflow files across 23 repositories on 11 December 2026 found:

| Finding | Workflows | Rule |
| --- | --- | --- |
| `actions/checkout` without `persist-credentials: false` | 29 | GA-06 |
| No top-level `concurrency` | 24 | GA-05 |
| Jobs with no `timeout-minutes` (24 jobs) | 20 | GA-04 |
| Tag-pinned actions (`@v4`, `@v5`) | 1 | BL-08 |
| Scheduled triggers | 3 | GA-11 |
| `pull_request_target`, `workflow_run`, `secrets: inherit` or template injection | 0 | BL-09, GA-07, GA-08 |
| Same action pinned to two or more versions across repositories | 8 actions (`actions/checkout` at 4) | GA-15 |
| Workflow `name:` not equal to the file name | 70 (most used sentence case) | GA-02 |
| Unnamed steps | 192 of 387 steps | GA-09 |

All file names were already kebab-case `.yml`. Findings for this repository were fixed in the same change; the rest are tracked per repository.

## Sources

Read on 11 December 2026. GitHub Docs pages were read from the [github/docs](https://github.com/github/docs) source at commit `e101f4f`.

| Source | Used for |
| --- | --- |
| [GitHub Docs: secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) | Least privilege, SHA pinning, script injection, dangerous triggers, CODEOWNERS, self-hosted runner hardening, JIT runners |
| [GitHub Docs: workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) | Job id syntax, `run-name`, `permissions`, `timeout-minutes` default of 360 |
| [GitHub Docs: reusing workflow configurations](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations) | Reusable workflow limits and permission inheritance |
| [GitHub Docs: dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) | Cache scope, untrusted-trigger restriction, 7-day eviction, 10 GB limit |
| [GitHub Docs: skipping workflow runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs) | Path-filtered required checks stay Pending |
| [GitHub Docs: workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) and [gh-actions-lock](https://github.com/github/gh-actions-lock) | Lockfile format, transitive pinning, reusable workflows not covered |
| [GitHub Docs: OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) | Short-lived cloud credentials |
| [GitHub Docs: Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) and [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing) | Public repositories free; per-job rounding to whole minutes |
| [GitHub Well-Architected: securing GitHub Actions](https://learn.github.com/well-architected/application-security/recommendations/actions-security/) | OIDC, rulesets, least privilege, pinning, environments, trusted runners |
| [GitHub Security Lab: preventing pwn requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/) and [untrusted input](https://securitylab.github.com/resources/github-actions-untrusted-input/) | `pull_request_target` risk; injection through event values |
| [OpenSSF Scorecard checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md) | Risk ratings: Dangerous-Workflow Critical, Token-Permissions High, Pinned-Dependencies Medium |
| [zizmor audits](https://docs.zizmor.sh/audits/) | `artipacked`, `concurrency-limits`, `secrets-inherit`, `dependabot-cooldown`, `cache-poisoning`, `template-injection` |
| [actionlint](https://github.com/rhysd/actionlint) | Workflow syntax and expression linting |
| [CISA: tj-actions/changed-files compromise](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction) | Real-world case for SHA pinning |
| [actions/toolkit: action versioning](https://github.com/actions/toolkit/blob/main/docs/action-versioning.md) | Release and major-tag practice for published actions |
| [actions/runner-images](https://github.com/actions/runner-images) | Current runner labels; `ubuntu-latest` is Ubuntu 26.04 |
| [Actions Runner Controller](https://github.com/actions/actions-runner-controller), [self-hosted runner checklist](https://github.com/dduzgun-security/github-self-hosted-runners) and [StepSecurity Harden-Runner](https://github.com/step-security/harden-runner) | Ephemeral runners, host hardening, runtime monitoring and its free tier |
| [Nimble Compass: GitHub Actions conventions](https://nimblehq.co/compass/development/code-conventions/github-actions/) and [github/awesome-copilot: Actions CI/CD instructions](https://github.com/github/awesome-copilot/blob/main/instructions/github-actions-ci-cd-best-practices.instructions.md) | Published naming and style conventions compared for GA-01, GA-02 and GA-09 |
