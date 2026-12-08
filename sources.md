# Source collection

This is an index of useful material reviewed while building these guides, not an assertion that all of it applies across every project. Private sources require permission. Project-specific decisions, thresholds, scripts and organisation-specific content remain in their source repositories unless deliberately adapted.

| Source | Useful material | How it is used here |
| --- | --- | --- |
| [AI workspace](https://github.com/marmigrace/aac-ai-workspace/tree/dev) (private) | Standards, Claude and Copilot instructions, reusable skills, evaluation fixtures, drawing, file naming and architecture guidance | Portable principles in the AI, architecture, drawing, naming and writing guides; consult the source for its own rules and implementation. |
| [Logikos Nexus](https://github.com/marmigrace/logikos) | AI-native design, deterministic assurance, human accountability and versioned evidence | Design principles, clearly distinguished from implemented capabilities. |
| [awesome-git-addons](https://github.com/stevemao/awesome-git-addons) | Git extensions | Optional [Git tools](git-tools.md), selected for practical use. |
| [github-issue-templates](https://github.com/stevemao/github-issue-templates) | Issue and pull request template examples | Adaptable [templates](github-templates.md). |
| [Anthropic skills](https://github.com/anthropics/skills) | Claude skills and packaging examples | Reference for tool-specific skill design; evaluate before use. |
| [OWASP LLM Top 10](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications) | AI application security risks | Security guidance, including prompt injection and least privilege. |
| [Microsoft Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming) | Azure resource naming and tagging guidance | Adaptable Azure practices, not a confirmed organisation-specific convention. |
| [Architecture decision records](https://github.com/architecture-decision-record/architecture-decision-record) and [Microsoft engineering playbook](https://github.com/microsoft/code-with-engineering-playbook) | Decisions, review and delivery practices | A lightweight decision template and guidance. |
| [Zalando API guidelines](https://github.com/zalando/restful-api-guidelines) and [Azure Verified Modules](https://github.com/Azure/Azure-Verified-Modules) | API-first design and infrastructure module standards | Optional [API and infrastructure guidance](api-and-infrastructure.md), not wholesale adoption. |
| [Azure Quickstart Templates](https://github.com/Azure/azure-quickstart-templates) | Community-contributed ARM and Bicep examples | Starting points to review and adapt, not a production security baseline. |
| [Azure Policy](https://github.com/Azure/azure-policy) | Built-in policy definitions and samples | Reference for scoped, tested governance controls and exceptions. |
| [GitHub Policy as Code](https://github.com/advanced-security/policy-as-code) | Policy checks over GitHub security findings | Optional security guidance; requires appropriate features and permissions. |
| [AutoRest](https://github.com/Azure/autorest) | OpenAPI client generation | Deprecated; see its replacement guidance before selecting tooling or planning migration. |
| [FinOps Foundation](https://www.finops.org/framework/) and the private AI workspace's [cost standard](https://github.com/marmigrace/aac-ai-workspace/blob/dev/standards/cost-and-value-standard.md) | Cost, allocation and value practices | Adapted [FinOps guidance](finops.md); workspace-specific thresholds are not universal. |
| [FINOS architecture as code](https://github.com/finos/architecture-as-code) and [The Open Group TOGAF](https://www.opengroup.org/togaf) | Machine-readable architecture and an enterprise architecture framework | [Architecture guidance](architecture-as-code.md); tools and formal framework adoption remain project choices. |

For source-specific references, see the linked guides. Recheck external facts and product capabilities when making a decision; links and platform behaviour can change.

## Expert panel sources

Sources for the [expert panel](expert-panel.md) and [repository baseline](repo-baseline.md), checked on 2026-12-08. "Fetched" means the page itself was read; "Search" means the fact was confirmed from search results because this environment could not reach the site, so recheck before relying on detail.

| Source | Used for | Checked by |
| --- | --- | --- |
| [OpenSSF Scorecard checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md) | Risk levels for branch protection, token permissions, pinning, dependency updates, security policy | Fetched |
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices), [permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks) | Short `CLAUDE.md`, one check command, deny rules and `Stop` hooks for hard rules | Fetched |
| [Anthropic: develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | Success criteria and evaluations before prompt changes | Fetched (HTTP 200) |
| [Microsoft Learn: Azure Login with OpenID Connect](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) | OIDC from GitHub Actions to Azure | Fetched via Microsoft Learn search |
| [gitleaks-action](https://github.com/gitleaks/gitleaks-action) v3.0.0 README and [zizmor-action](https://github.com/zizmorcore/zizmor-action) v0.9.2 `action.yml` | Licence requirement for personal accounts; `advanced-security` input | Cloned and read |
| Action commit SHAs in the kit | `actions/checkout` v7.0.1, `zizmor-action` v0.9.2, `gitleaks-action` v3.0.0 | `git ls-remote` against release tags |
| [OWASP Top 10:2025](https://owasp.org/Top10/2025/) and [ASVS 5.0](https://owasp.org/www-project-application-security-verification-standard/) | Web application risks; verification levels (ASVS 5.0 released May 2025) | Search |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) and [Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) | LLM and agent threats (agentic list released December 2025) | Search |
| [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) and [SP 800-218A](https://csrc.nist.gov/pubs/sp/800/218/a/final) | Secure development practices; generative AI profile. SSDF 1.1 is final; a 1.2 draft was published December 2025 | Search |
| [SLSA](https://slsa.dev/) | Build provenance levels (1.1 approved April 2025; site lists 1.2 as current) | Search |
| [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/about-push-protection) and [Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Secret Protection availability; workflow hardening | Search |
| [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework), [Azure Well-Architected](https://learn.microsoft.com/en-us/azure/well-architected/), [AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html), [Azure budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) | AI risk, cloud design pillars, cost alerts | Well-known references; not re-fetched |
| [Google SRE book](https://sre.google/sre-book/service-level-objectives/), [DORA metrics](https://dora.dev/guides/dora-metrics/), [OpenTelemetry](https://opentelemetry.io/docs/), [Twelve-Factor App](https://12factor.net/config), [Dev Containers](https://containers.dev/), [EditorConfig](https://editorconfig.org/), [pre-commit](https://pre-commit.com/), [OpenSSF Concise Guide](https://best.openssf.org/Concise-Guide-for-Developing-More-Secure-Software), [Microsoft engineering fundamentals](https://microsoft.github.io/code-with-engineering-playbook/engineering-fundamentals-checklist/) | Reliability, delivery metrics, telemetry, configuration and developer-environment practices | Well-known references; not re-fetched |
