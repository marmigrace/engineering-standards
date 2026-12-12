# Baseline releases

Each version of the [repository baseline](index.md) has a dated version number, so a project can say which list it meets: "meets baseline 2026.12 Core and Code". The machine-readable list for every version is [controls.toml](controls.toml) at that version's tag.

## How versions work

- **Version numbers are `YYYY.MM`**, the month the version was released. A second release in the same month adds a suffix such as `2026.12.1`.
- **Control IDs are permanent.** A control keeps its ID when its wording is clarified. A removed control is marked retired and its ID is never reused, so an exception such as `BL-07: reason` cannot silently change meaning.
- **A change that makes a control stricter, adds a control or retires one is a new version.** Wording fixes that do not change what a project must do can go in without one.
- **Draft** means the version is still open for change on the default branch. **Released** means it is frozen at a Git tag named `baseline-YYYY.MM`.

## Release a version

1. In [controls.toml](controls.toml), set `version` and change `status` to `"Released"`.
2. Run `python3 scripts/build_baseline.py`, then `python3 scripts/check.py`.
3. Add the version to the list below with its changes, and merge through a pull request.
4. The repository owner tags the merge commit `baseline-YYYY.MM` and creates a GitHub release from the tag.
5. The weekly [baseline drift](../delivery/baseline-drift.md) job then opens an issue in each repository still pinned to an older commit.

## Versions

### Unreleased

Nothing yet.

### 2027.01 (released December 2026)

Released on 12 December 2026 under the number it was planned with, so that the pages and dates that already name 2027.01 stay correct (issue [#68](https://github.com/marmigrace/engineering-standards/issues/68)). The exception changes make the baseline stricter, so they needed the new version.

- **Exceptions have an owner, an approval and an expiry.** They are recorded in `.github/baseline-exceptions.toml` with `id`, `reason`, `owner`, `approved_in` (the pull request that added it) and `expires`. A missing field, an unknown or retired control ID, or a past expiry is a `BL-00` finding that excuses nothing. Records may also give `compensating_controls` and a `review` date. Legacy `BL-NN: reason` lines still work and are reported as `BL-00L` (report only) until **31 March 2027**; from that date each legacy line is a `BL-00` finding that excuses nothing. See [exceptions](../delivery/baseline-action.md#exceptions).
- **Traceability and blocked results.** Each Auto control links to its checker, a failing and a passing test and the checker's limits in the [traceability list](traceability.md), which `check.py` keeps in step with the code. A check that cannot read its input, an unknown tier or a path that is not a repository is `BLOCKED`: never a pass, and the run fails. The JSON report records the standard's repository and ref so a reader can [verify the pinned release](../delivery/baseline-action.md#verify-the-pinned-release).
- **Mixed controls are reported in full.** The job summary lists the Review and Setting part of every control whose Auto part passed (BL-01 to BL-04, BL-10, BL-18, BL-19, BL-27, BL-59 and BL-60), and the heading says how many items still need a person. An automated pass is no longer worded as if the repository conforms.
- **JSON report.** `baseline_report.py --json` and the Action's `report-json` input write a `baseline-report/1` report with a result per control and method. The Action's outputs are unchanged.
- BL-63 (AI tier, report only) checks `docs/lessons.toml`, where a repository has one, with the [lessons register](../ai/learning-from-mistakes.md) check. It reports findings without failing the baseline check until the owner makes it blocking.
- BL-04 now accepts the stack's own entry point named `check` (a Makefile or justfile target, a Taskfile task or a `package.json` script) as well as `scripts/check.py`. This accepts more repositories than before, so it needs no new version.

### 2026.12 (released 10 December 2026)

The first versioned baseline: 58 controls in five tiers (Core 23, Code 11, Cloud 8, AI 13, Operations 3). It is distilled from the [expert panel](expert-panel.md) and checked against this repository in the [December 2026 expert review](../reviews/2026-12-expert-review.md).

- BL-01 to BL-12 are checked automatically by `scripts/check_baseline.py`, locally and through the [baseline GitHub Action](../delivery/baseline-action.md). BL-08 also covers actions called from `action.yml` files.
- BL-46 to BL-48 add automated AI-tier checks for agent configuration: pinned MCP servers, no hidden characters in agent instructions, and valid, single-source skills. See [agent harness](../ai/agent-harness.md).
- BL-35 adds an automated Cloud-tier check: no committed Terraform state or plan files, and Git module sources pinned with `?ref=`. See the [Terraform and Terragrunt code standard](../cloud/terraform-terragrunt-standard.md).
- BL-17 to BL-19, BL-26 to BL-29, BL-36, BL-37, BL-49 and BL-53 to BL-58 come from the December 2026 gap research: sensitive data, threat modelling, Azure workload security, containers, repository lifecycle, runtimes, releases, recovery, RAG, AI gateways, production agents, licensing and AI disclosure, and interface contracts. BL-17 (captures, dumps and build output), BL-18 (image alt text) and BL-27 (container base images and non-root user) are checked automatically. The Core and AI tiers had no free IDs left in their ranges, so later controls take the next free number (BL-53 onwards) whatever their tier; the page still groups them by tier.
- BL-59 and BL-60 add the [README standard](../documentation/readme-standard.md) and the [repository structure](../delivery/repository-structure.md) by repository type. BL-19 gains an Auto part (a `**Status:**` line near the top of the README), BL-59 checks the README's title, getting-started, contributing and licence sections and its contents, and BL-60 checks that no document is kept in two formats. BL-15 now names `docs/adr/` as the home for decision records, and BL-03 reports an `AGENTS.md` over 150 lines. The structure guide adds conformance levels 0 to 3 mapped to lifecycle states and a setup, check and test contract.
- Each control now has a short title and its own anchor (for example [BL-08](index.md#bl-08-actions-pinned-to-shas)), and the list is kept as data in `controls.toml`.

The version scheme and the stable, never-reused IDs follow the approach of the [OpenSSF Open Source Project Security Baseline](https://baseline.openssf.org/), which publishes dated versions of its controls.
