# Expert panel: what practitioners set up

This guide answers "what would an experienced engineer in each role set up in every repository?" We cannot interview people, so each role's answer is drawn from the public standards and guidance that practitioners in that role actually cite. Every row names its source; [sources.md](../sources.md#expert-panel-sources) records how each was checked. Treat these as informed defaults, not proof that a project is secure or compliant.

The enforceable result is the [repository baseline](index.md). This page explains why each baseline item exists. When the same roles review work rather than set it up, they follow the [review personas](personas.md).

## Forward-deployed engineer

Works inside a customer's environment, ships fast and hands over something the customer can run.

| They set up | Why | Source |
| --- | --- | --- |
| A one-command check (`python3 scripts/check.py` or the stack's equivalent) and a README "run it" section that works on a clean machine | Customers and successors must reproduce your result without you | [Microsoft engineering fundamentals checklist](https://microsoft.github.io/code-with-engineering-playbook/engineering-fundamentals-checklist/) |
| Configuration in environment variables, never in code; a committed `.env.example` with no values | The same build moves between your sandbox and the customer's environment | [The Twelve-Factor App: config](https://12factor.net/config) |
| A dev container or documented toolchain versions | Removes "works on my laptop" when you are not there | [Development Containers specification](https://containers.dev/) |
| Decision records, a runbook and a handover checklist | The customer owns the system after you leave | [Forward-deployed engineering toolkit](../delivery/forward-deployed-engineering.md), [ADR template](https://github.com/marmigrace/engineering-standards/blob/main/templates/architecture-decision-record.md) |

## AI engineer

Builds model-driven features and uses coding agents.

| They set up | Why | Source |
| --- | --- | --- |
| Success criteria and an evaluation set **before** changing a prompt, model or tool | Without a test, "it looks better" is not evidence | [Anthropic: define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) |
| A short `AGENTS.md`/`CLAUDE.md` holding only what the agent cannot read from the code, plus the command that checks its work | Every line costs attention on every task; a check lets the agent verify itself | [Claude Code best practices](https://code.claude.com/docs/en/best-practices) |
| Hard rules as deny rules and hooks, not instructions (for example, deny reading `.env`) | Instructions are followed "nearly every time"; deny rules and hooks are applied every time | [Claude Code permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks) |
| Threat review against prompt injection, excessive agency, sensitive data disclosure and unbounded consumption | These are the top-ranked LLM and agent risks | [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/), [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) |
| Pinned model IDs, versioned prompts and recorded evaluation results | Results must be reproducible and comparable | [NIST SP 800-218A (SSDF profile for generative AI)](https://csrc.nist.gov/pubs/sp/800/218/a/final), [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) |

## Cloud engineer

Owns infrastructure, identity and cost (Azure first for these projects).

| They set up | Why | Source |
| --- | --- | --- |
| Infrastructure as code with pinned provider versions and a committed lock file; plan reviewed before apply | Repeatable, reviewable changes | [Terraform and Terragrunt on Azure](../cloud/terraform-azure.md), [Azure Verified Modules](https://github.com/Azure/Azure-Verified-Modules) |
| OpenID Connect (workload identity federation) from GitHub Actions to Azure; no long-lived cloud secrets in GitHub | Nothing to leak or rotate | [Microsoft Learn: Azure Login with OpenID Connect](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) |
| A budget with alerts on every subscription or resource group before the first deployment | Spend is noticed in days, not at invoice time | [Azure Cost Management budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets), [FinOps and value](../cloud/finops.md) |
| Design reviewed against the five pillars: reliability, security, cost, operations, performance | A shared checklist for trade-offs | [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/), [AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) |
| Naming and tagging conventions, enforced by policy where available | Ownership and cost allocation | [Azure naming and tagging](../cloud/azure-naming-and-tagging.md) |

## Security engineer

Owns the software supply chain and secure development lifecycle.

| They set up | Why | Source |
| --- | --- | --- |
| `SECURITY.md`, least-privilege workflow tokens, actions pinned to full commit SHAs, no unsafe `pull_request_target` | These are scored as high or critical risk by OpenSSF Scorecard | [OpenSSF Scorecard checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md), [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) |
| A dependency update tool (Dependabot or Renovate) and known-vulnerability alerts | Scorecard "Dependency-Update-Tool" and "Vulnerabilities" | [OpenSSF Scorecard checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md) |
| Secret scanning before code leaves the machine and in CI | Push protection on private personal repositories needs paid GitHub Secret Protection, so a local scanner such as gitleaks fills the gap | [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/about-push-protection), [gitleaks](https://github.com/gitleaks/gitleaks) |
| Static analysis of workflows and code (zizmor for Actions; a language linter or SAST for code) | Catches injection and privilege mistakes in CI definitions and code | [zizmor](https://github.com/zizmorcore/zizmor), [OpenSSF Concise Guide](https://best.openssf.org/Concise-Guide-for-Developing-More-Secure-Software) |
| Application requirements mapped to a recognised level; provenance for released artefacts | Gives "secure" a testable meaning | [OWASP ASVS 5.0](https://owasp.org/www-project-application-security-verification-standard/), [OWASP Top 10:2025](https://owasp.org/Top10/2025/), [SLSA](https://slsa.dev/), [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) |

## Platform and developer-experience engineer

Makes the right thing the easy thing.

| They set up | Why | Source |
| --- | --- | --- |
| One entry point that runs every local check, used unchanged by CI | Local and CI results agree | [Standards as code](../delivery/standards-as-code.md) |
| `.editorconfig`, a formatter and linter for the stack, and an optional pre-commit hook | Removes style debate from review | [EditorConfig](https://editorconfig.org/), [pre-commit](https://pre-commit.com/) |
| Issue and pull request templates, `CODEOWNERS` and branch rules proposed in docs | Predictable review and ownership | [Issue and pull request templates](../delivery/github-templates.md), [GitHub CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) |
| Delivery measured with DORA's five metrics: change lead time, deployment frequency, failed deployment recovery time, change fail rate and deployment rework rate | Improvement needs a baseline | [DORA metrics](https://dora.dev/guides/dora-metrics/) |

## Site reliability engineer

Keeps running services healthy.

| They set up | Why | Source |
| --- | --- | --- |
| Service level objectives and an error budget for anything users depend on | Decides when to slow down and fix reliability | [Google SRE book: SLOs](https://sre.google/sre-book/service-level-objectives/) |
| Structured logs, metrics and traces through a vendor-neutral standard | Diagnose without redeploying | [OpenTelemetry](https://opentelemetry.io/docs/) |
| A runbook per alert and a blameless post-incident review template | Faster recovery and learning | [Google SRE book: postmortem culture](https://sre.google/sre-book/postmortem-culture/) |
| Rollback tested before release | Recovery time depends on it | [Deploy checklist practices](../delivery/development-workflow.md#pull-requests-make-review-and-validation-easy) |

## Where the roles agree

All six roles converge on the same core, which is why it is the [Core tier](index.md#core-every-repository) of the baseline: a working one-command check, no secrets in the repository, pinned and least-privilege automation, automated dependency updates, a private vulnerability route, and written decisions. The panel's review of this repository is in [the expert review](../reviews/2026-12-expert-review.md).
