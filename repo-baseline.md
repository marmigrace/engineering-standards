# Repository baseline

The minimum every repository should meet, distilled from the [expert panel](expert-panel.md). Each requirement has an ID so a project can say "meets Core except BL-07, because…". Apply the Core tier everywhere and add the other tiers when they fit the project.

**How it is checked**

- **Auto**: `python3 scripts/check_baseline.py` fails when the requirement is not met. Copy the script into a project to check it there.
- **Review**: a person confirms it in review; automation cannot judge it reliably.
- **Setting**: a GitHub or cloud setting the owner applies by hand. This repository proposes settings; it never changes them.

A passing check is evidence only of what the check inspects. See [standards as code](standards-as-code.md).

## Core: every repository

| ID | Requirement | Check |
| --- | --- | --- |
| BL-01 | `README.md` says what the project is, who owns it and how to run its checks | Auto (file exists), Review (content) |
| BL-02 | `SECURITY.md` gives a working private reporting route | Auto (file exists), Review (route works) |
| BL-03 | `AGENTS.md` holds shared agent instructions; `CLAUDE.md` and `.github/copilot-instructions.md` point to it | Auto |
| BL-04 | One command runs all local checks (`python3 scripts/check.py` or the stack's equivalent) and CI runs the same command | Auto (file exists), Review (CI uses it) |
| BL-05 | `.gitignore` excludes `.env`, `.env.*` (except `.env.example`) and local agent files such as `CLAUDE.local.md` | Auto |
| BL-06 | No private keys, credential files or high-confidence secret patterns are committed | Auto (pattern scan; not a full secret scanner) |
| BL-07 | Every workflow declares top-level `permissions:`, read-only by default | Auto |
| BL-08 | Every third-party action is pinned to a full 40-character commit SHA, with the version in a comment | Auto |
| BL-09 | No workflow uses `pull_request_target` or `workflow_run` without a documented exception | Auto |
| BL-10 | Dependabot (or Renovate) updates at least GitHub Actions and every package ecosystem the repository uses | Auto (config exists and covers `github-actions`), Review (other ecosystems) |
| BL-11 | `.editorconfig` sets line endings, final newline and indentation | Auto |
| BL-12 | Pull request template asks for validation evidence and checks not run | Auto (file exists) |
| BL-13 | Default branch requires a pull request and the check from BL-04; force-push and deletion blocked | Setting ([proposal](reviews/2026-12-expert-review.md#settings-for-marmi-to-apply)) |
| BL-14 | Dependabot alerts enabled; secret scanning and push protection enabled where the plan provides them | Setting |
| BL-15 | Significant decisions recorded with the [ADR template](templates/architecture-decision-record.md) | Review |

## Code tier: repositories with executable code

| ID | Requirement | Check |
| --- | --- | --- |
| BL-20 | Formatter, linter and tests for the stack run in the BL-04 command; lockfile committed | Review |
| BL-21 | Changed behaviour has tests, including a failing case for any validator | Review |
| BL-22 | Static analysis for the language (CodeQL where available, otherwise a linter with security rules) and [zizmor](https://github.com/zizmorcore/zizmor) for workflows | Review |
| BL-23 | Local secret scanning (for example gitleaks in pre-commit) for private repositories without GitHub Secret Protection | Review |
| BL-24 | Web applications state their target [OWASP ASVS 5.0](https://owasp.org/www-project-application-security-verification-standard/) level | Review |
| BL-25 | Released artefacts have provenance or signatures ([SLSA](https://slsa.dev/) Build L1 or better) | Review |

## Cloud tier: repositories that deploy infrastructure

| ID | Requirement | Check |
| --- | --- | --- |
| BL-30 | Infrastructure is code, with pinned providers and a committed lock file; see [Terraform on Azure](terraform-azure.md) | Review |
| BL-31 | CI authenticates to the cloud with OpenID Connect; no long-lived cloud secrets in GitHub | Review |
| BL-32 | A budget with alerts exists before the first deployment, set within the owner's limit | Setting |
| BL-33 | Plans are reviewed before apply; production applies need approval through a protected environment | Setting, Review |
| BL-34 | Resources follow [naming and tagging](azure-naming-and-tagging.md), including owner and cost tags | Review |

## AI tier: repositories with model-driven features or agent tooling

| ID | Requirement | Check |
| --- | --- | --- |
| BL-40 | Success criteria and an evaluation set exist before prompts, models or tools change; results are recorded | Review ([AI evaluation skill](.claude/skills/ai-evaluation/SKILL.md)) |
| BL-41 | Model IDs are pinned in configuration, not scattered through code | Review |
| BL-42 | Deterministic code makes mandatory pass/fail decisions; a model may propose or explain | Review |
| BL-43 | Threats reviewed against the OWASP LLM and Agentic Top 10; untrusted content cannot grant permissions | Review |
| BL-44 | Hard agent rules are enforced with deny rules or hooks (see [the Claude settings template](templates/repo/claude-settings.json)) | Review |
| BL-45 | AI spend has a quota or alert; see [FinOps](finops.md#ai-workloads) | Setting |

## Operations tier: services people depend on

| ID | Requirement | Check |
| --- | --- | --- |
| BL-50 | Service level objectives and alerts with a runbook per alert | Review |
| BL-51 | Logs, metrics and traces through OpenTelemetry or the platform equivalent; no secrets or personal data in logs | Review |
| BL-52 | Rollback tested; blameless post-incident review after each incident | Review |

## Adopt the baseline in a repository

1. Copy `scripts/check.py`, `scripts/check_baseline.py` and `scripts/check_local_links.py`, plus the files in [templates/repo](templates/repo/README.md) that fit.
2. Run `python3 scripts/check.py`. Fix failures or record a documented exception in the README's "Standards" section, by ID.
3. Add the stack's own lint and test commands to `scripts/check.py`.
4. Apply the Setting items yourself, using the [settings proposal](reviews/2026-12-expert-review.md#settings-for-marmi-to-apply).
