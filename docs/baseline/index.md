# Repository baseline

The minimum every repository should meet, distilled from the [expert panel](expert-panel.md). Each control has a stable ID so a project can say "meets Core except BL-07, because…". Apply the Core tier everywhere and add the other tiers when they fit the project.

## How each control is checked

- **Auto**: `python3 scripts/check_baseline.py` fails when the requirement is not met. Copy the script into a project to check it there.
- **Review**: a person confirms it in review; automation cannot judge it reliably.
- **Setting**: a GitHub or cloud setting the owner applies by hand. This repository proposes settings; it never changes them.

A passing check is evidence only of what the check inspects. See [standards as code](../delivery/standards-as-code.md).

**Tiers say where a control applies, not how mature a project is.** Apply Core everywhere and add the Code, Cloud, AI and Operations tiers when the repository has that kind of work. Each version of this list is recorded in [baseline releases](releases.md); the data behind this page is [controls.toml](controls.toml), so tools can read the same list people do.

<!-- BEGIN GENERATED: edit docs/baseline/controls.toml, then run python3 scripts/build_baseline.py -->

| Version | Status | Controls | Machine-readable |
| --- | --- | --- | --- |
| 2026.12 | Draft | 39 | [controls.toml](controls.toml) |

## At a glance

| Tier | Applies to | Controls | Auto | Review | Setting |
| --- | --- | --- | --- | --- | --- |
| [Core](#core-every-repository) | Every repository | 16 | 12 | 5 | 3 |
| [Code](#code-repositories-with-executable-code) | Repositories with executable code | 6 | 0 | 6 | 0 |
| [Cloud](#cloud-repositories-that-deploy-infrastructure) | Repositories that deploy infrastructure | 6 | 1 | 4 | 2 |
| [AI](#ai-repositories-with-model-driven-features-or-agent-tooling) | Repositories with model-driven features or agent tooling | 9 | 3 | 5 | 1 |
| [Operations](#operations-services-people-depend-on) | Services people depend on | 3 | 0 | 3 | 0 |

A control can be checked more than one way, so the method columns can add up to more than the total.

## Core: every repository

| ID | Control | Check |
| --- | --- | --- |
| [BL-01](#bl-01-project-readme) | Project README | Auto, Review |
| [BL-02](#bl-02-security-policy) | Security policy | Auto, Review |
| [BL-03](#bl-03-shared-agent-instructions) | Shared agent instructions | Auto |
| [BL-04](#bl-04-one-check-command) | One check command | Auto, Review |
| [BL-05](#bl-05-ignore-local-secrets) | Ignore local secrets | Auto |
| [BL-06](#bl-06-no-committed-secrets) | No committed secrets | Auto |
| [BL-07](#bl-07-read-only-workflow-token) | Read-only workflow token | Auto |
| [BL-08](#bl-08-actions-pinned-to-shas) | Actions pinned to SHAs | Auto |
| [BL-09](#bl-09-no-risky-workflow-triggers) | No risky workflow triggers | Auto |
| [BL-10](#bl-10-automated-dependency-updates) | Automated dependency updates | Auto, Review |
| [BL-11](#bl-11-editor-settings) | Editor settings | Auto |
| [BL-12](#bl-12-pull-request-template) | Pull request template | Auto |
| [BL-13](#bl-13-protected-default-branch) | Protected default branch | Setting |
| [BL-14](#bl-14-security-alerts-and-scanning) | Security alerts and scanning | Setting |
| [BL-15](#bl-15-decision-records) | Decision records | Review |
| [BL-16](#bl-16-linked-issues) | Linked issues | Setting |

### BL-01: Project README

`README.md` says what the project is, who owns it and how to run its checks.

**Check:** Auto (file exists), Review (content) · **Tier:** Core

### BL-02: Security policy

`SECURITY.md` gives a working private reporting route.

**Check:** Auto (file exists), Review (route works) · **Tier:** Core

### BL-03: Shared agent instructions

`AGENTS.md` holds shared agent instructions; `CLAUDE.md` and `.github/copilot-instructions.md` point to it.

**Check:** Auto · **Tier:** Core

### BL-04: One check command

One command runs all local checks (`python3 scripts/check.py` or the stack's equivalent) and CI runs the same command.

**Check:** Auto (file exists), Review (CI uses it) · **Tier:** Core

### BL-05: Ignore local secrets

`.gitignore` excludes `.env`, `.env.*` (except `.env.example`) and local agent files such as `CLAUDE.local.md`.

**Check:** Auto · **Tier:** Core

### BL-06: No committed secrets

No private keys, credential files or high-confidence secret patterns are committed.

**Check:** Auto (pattern scan; not a full secret scanner) · **Tier:** Core

### BL-07: Read-only workflow token

Every workflow declares top-level `permissions:`, read-only by default.

**Check:** Auto · **Tier:** Core

### BL-08: Actions pinned to SHAs

Every third-party action is pinned to a full 40-character commit SHA, with the version in a comment.

**Check:** Auto · **Tier:** Core

### BL-09: No risky workflow triggers

No workflow uses `pull_request_target` or `workflow_run` without a documented exception.

**Check:** Auto · **Tier:** Core

### BL-10: Automated dependency updates

Dependabot (or Renovate) updates at least GitHub Actions and every package ecosystem the repository uses.

**Check:** Auto (config exists and covers `github-actions`), Review (other ecosystems) · **Tier:** Core

### BL-11: Editor settings

`.editorconfig` sets line endings, final newline and indentation.

**Check:** Auto · **Tier:** Core

### BL-12: Pull request template

Pull request template asks for validation evidence and checks not run.

**Check:** Auto (file exists) · **Tier:** Core

### BL-13: Protected default branch

Default branch requires a pull request and the check from BL-04; force-push and deletion blocked.

**Check:** Setting ([proposal](../reviews/2026-12-expert-review.md#settings-for-marmi-to-apply)) · **Tier:** Core

### BL-14: Security alerts and scanning

Dependabot alerts enabled; secret scanning and push protection enabled where the plan provides them.

**Check:** Setting · **Tier:** Core

### BL-15: Decision records

Significant decisions recorded with the [ADR template](https://github.com/marmigrace/engineering-standards/blob/main/templates/architecture-decision-record.md).

**Check:** Review · **Tier:** Core

### BL-16: Linked issues

Every pull request into the default branch closes at least one open issue in the repository, raised through intake; Dependabot is the only exemption ([rule](../delivery/linked-issues.md)).

**Check:** Setting (required `linked-issue` check from the [workflow template](https://github.com/marmigrace/engineering-standards/blob/main/templates/linked-issue-workflow.yml)) · **Tier:** Core

## Code: repositories with executable code

| ID | Control | Check |
| --- | --- | --- |
| [BL-20](#bl-20-format-lint-and-test) | Format, lint and test | Review |
| [BL-21](#bl-21-tests-for-changed-behaviour) | Tests for changed behaviour | Review |
| [BL-22](#bl-22-static-analysis) | Static analysis | Review |
| [BL-23](#bl-23-local-secret-scanning) | Local secret scanning | Review |
| [BL-24](#bl-24-web-security-level) | Web security level | Review |
| [BL-25](#bl-25-build-provenance) | Build provenance | Review |

### BL-20: Format, lint and test

Formatter, linter and tests for the stack run in the BL-04 command; lockfile committed.

**Check:** Review · **Tier:** Code

### BL-21: Tests for changed behaviour

Changed behaviour has tests, including a failing case for any validator.

**Check:** Review · **Tier:** Code

### BL-22: Static analysis

Static analysis for the language (CodeQL where available, otherwise a linter with security rules) and [zizmor](https://github.com/zizmorcore/zizmor) for workflows.

**Check:** Review · **Tier:** Code

### BL-23: Local secret scanning

Local secret scanning (for example gitleaks in pre-commit) for private repositories without GitHub Secret Protection.

**Check:** Review · **Tier:** Code

### BL-24: Web security level

Web applications state their target [OWASP ASVS 5.0](https://owasp.org/www-project-application-security-verification-standard/) level.

**Check:** Review · **Tier:** Code

### BL-25: Build provenance

Released artefacts have provenance or signatures ([SLSA](https://slsa.dev/) Build L1 or better).

**Check:** Review · **Tier:** Code

## Cloud: repositories that deploy infrastructure

| ID | Control | Check |
| --- | --- | --- |
| [BL-30](#bl-30-infrastructure-as-code) | Infrastructure as code | Review |
| [BL-31](#bl-31-keyless-cloud-sign-in) | Keyless cloud sign-in | Review |
| [BL-32](#bl-32-budget-before-deployment) | Budget before deployment | Setting |
| [BL-33](#bl-33-reviewed-plans-gated-applies) | Reviewed plans, gated applies | Review, Setting |
| [BL-34](#bl-34-naming-and-tagging) | Naming and tagging | Review |
| [BL-35](#bl-35-no-committed-state-and-pinned-module-sources) | No committed state and pinned module sources | Auto |

### BL-30: Infrastructure as code

Infrastructure is code, with pinned providers and a committed lock file; see [Terraform on Azure](../cloud/terraform-azure.md) and the [Terraform and Terragrunt code standard](../cloud/terraform-terragrunt-standard.md).

**Check:** Review · **Tier:** Cloud

### BL-31: Keyless cloud sign-in

CI authenticates to the cloud with OpenID Connect; no long-lived cloud secrets in GitHub.

**Check:** Review · **Tier:** Cloud

### BL-32: Budget before deployment

A budget with alerts exists before the first deployment, set within the owner's limit.

**Check:** Setting · **Tier:** Cloud

### BL-33: Reviewed plans, gated applies

Plans are reviewed before apply; production applies need approval through a protected environment.

**Check:** Setting, Review · **Tier:** Cloud

### BL-34: Naming and tagging

Resources follow [naming and tagging](../cloud/azure-naming-and-tagging.md), including owner and cost tags.

**Check:** Review · **Tier:** Cloud

### BL-35: No committed state and pinned module sources

No Terraform state or saved plan files are committed, and every Git module source in `.tf` and `.hcl` files is pinned with `?ref=` to a tag or commit, not a branch; see [module sources](../cloud/terraform-terragrunt-standard.md#versions-and-module-sources).

**Check:** Auto (`*.tfstate`, `*.tfplan`; `source` in `.tf` and `.hcl`) · **Tier:** Cloud

## AI: repositories with model-driven features or agent tooling

| ID | Control | Check |
| --- | --- | --- |
| [BL-40](#bl-40-evaluate-before-changing) | Evaluate before changing | Review |
| [BL-41](#bl-41-pinned-model-ids) | Pinned model IDs | Review |
| [BL-42](#bl-42-deterministic-gates) | Deterministic gates | Review |
| [BL-43](#bl-43-ai-threat-review) | AI threat review | Review |
| [BL-44](#bl-44-enforced-agent-rules) | Enforced agent rules | Review |
| [BL-45](#bl-45-ai-spend-limits) | AI spend limits | Setting |
| [BL-46](#bl-46-pinned-mcp-servers) | Pinned MCP servers | Auto |
| [BL-47](#bl-47-no-hidden-characters-in-agent-instructions) | No hidden characters in agent instructions | Auto |
| [BL-48](#bl-48-valid-single-source-skills) | Valid, single-source skills | Auto |

### BL-40: Evaluate before changing

Success criteria and an evaluation set exist before prompts, models or tools change; results are recorded.

**Check:** Review ([AI evaluation skill](https://github.com/marmigrace/engineering-standards/blob/main/.claude/skills/ai-evaluation/SKILL.md)) · **Tier:** AI

### BL-41: Pinned model IDs

Model IDs are pinned in configuration, not scattered through code.

**Check:** Review · **Tier:** AI

### BL-42: Deterministic gates

Deterministic code makes mandatory pass/fail decisions; a model may propose or explain.

**Check:** Review · **Tier:** AI

### BL-43: AI threat review

Threats reviewed against the OWASP LLM and Agentic Top 10; untrusted content cannot grant permissions.

**Check:** Review · **Tier:** AI

### BL-44: Enforced agent rules

Hard agent rules are enforced with deny rules or hooks (see [the Claude settings template](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/claude-settings.json)).

**Check:** Review · **Tier:** AI

### BL-45: AI spend limits

AI spend has a quota or alert; see [FinOps](../cloud/finops.md#ai-workloads).

**Check:** Setting · **Tier:** AI

### BL-46: Pinned MCP servers

MCP servers started through `npx`, `uvx` or a container name an exact version or digest, so a new release cannot run unreviewed; see [agent harness](../ai/agent-harness.md#check-agent-configuration).

**Check:** Auto (`.mcp.json`, `mcp.json`, `.vscode/mcp.json`, `.cursor/mcp.json`) · **Tier:** AI

### BL-47: No hidden characters in agent instructions

Agent instructions, skills, prompts and agent settings contain no invisible, bidirectional or tag characters that a reviewer cannot see.

**Check:** Auto · **Tier:** AI

### BL-48: Valid, single-source skills

Each `SKILL.md` has a `name` that matches its folder and a description of at most 1,024 characters; a skill in two skill folders is one copy or a link.

**Check:** Auto · **Tier:** AI

## Operations: services people depend on

| ID | Control | Check |
| --- | --- | --- |
| [BL-50](#bl-50-objectives-and-runbooks) | Objectives and runbooks | Review |
| [BL-51](#bl-51-observability) | Observability | Review |
| [BL-52](#bl-52-rollback-and-incident-review) | Rollback and incident review | Review |

### BL-50: Objectives and runbooks

Service level objectives and alerts with a runbook per alert.

**Check:** Review · **Tier:** Operations

### BL-51: Observability

Logs, metrics and traces through OpenTelemetry or the platform equivalent; no secrets or personal data in logs.

**Check:** Review · **Tier:** Operations

### BL-52: Rollback and incident review

Rollback tested; blameless post-incident review after each incident.

**Check:** Review · **Tier:** Operations

<!-- END GENERATED -->

## Adopt the baseline in a repository

1. Copy `scripts/check.py`, `scripts/check_baseline.py` and `scripts/check_local_links.py`, plus the files in [templates/repo](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/README.md) that fit.
2. Run `python3 scripts/check.py`. Fix failures or record a documented exception in the README's "Standards" section, by ID.
3. Add the stack's own lint and test commands to `scripts/check.py`.
4. Apply the Setting items yourself, using the [settings proposal](../reviews/2026-12-expert-review.md#settings-for-marmi-to-apply).
