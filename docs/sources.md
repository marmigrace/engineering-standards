# Source collection

This is an index of public material used to build these guides, not an assertion that all of it applies to every project. Every source here is publicly readable; the standard does not depend on any private or employer repository.

| Source | Useful material | How it is used here |
| --- | --- | --- |
| [C4 model](https://c4model.com/), [draw.io docs](https://www.drawio.com/doc/) and [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Diagram levels, editable sources and accessibility | [Diagrams and drawings](architecture/diagrams-and-drawings.md). |
| [Australian Government Style Manual](https://www.stylemanual.gov.au/), [Google developer documentation style guide](https://developers.google.com/style) and [Diátaxis](https://diataxis.fr/) | Plain-language technical writing and documentation types | [Writing and documentation](documentation/writing-and-documentation.md). |
| [FinOps Foundation](https://www.finops.org/framework/) | Cost, allocation and value practices | Adapted [FinOps guidance](cloud/finops.md). |
| [awesome-git-addons](https://github.com/stevemao/awesome-git-addons) | Git extensions | Optional [Git tools](delivery/git-tools.md), selected for practical use. |
| [github-issue-templates](https://github.com/stevemao/github-issue-templates) | Issue and pull request template examples | Adaptable [templates](delivery/github-templates.md). |
| [ECC agent harness](https://github.com/affaan-m/ECC) (MIT), [τ-bench](https://arxiv.org/abs/2406.12045) and the [Agent Skills specification](https://agentskills.io/specification) | Verification loop, pass^k reliability, MCP pinning, hidden-character and skill metadata checks | [Agent harness](ai/agent-harness.md) and BL-46 to BL-48; ideas adapted, the bundle is not installed. |
| [Anthropic skills](https://github.com/anthropics/skills) | Claude skills and packaging examples | Reference for tool-specific skill design; evaluate before use. |
| [OWASP LLM Top 10](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications) | AI application security risks | Security guidance, including prompt injection and least privilege. |
| [HashiCorp Terraform style guide](https://developer.hashicorp.com/terraform/language/style), [antonbabenko/terraform-best-practices](https://github.com/antonbabenko/terraform-best-practices), [aws-samples/aws-terraform-best-practices](https://github.com/aws-samples/aws-terraform-best-practices) (archived) and [gruntwork-io/terragrunt-infrastructure-catalog-example](https://github.com/gruntwork-io/terragrunt-infrastructure-catalog-example) | Terraform naming, layout, variables and outputs; Terragrunt catalog, units and stacks | [Terraform and Terragrunt code standard](cloud/terraform-terragrunt-standard.md) and BL-35; where they disagree, the page says which it follows. Read 2026-12-09. |
| [Microsoft Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming) | Azure resource naming and tagging guidance | Adaptable Azure practices, not a confirmed organisation-specific convention. |
| [Architecture decision records](https://github.com/architecture-decision-record/architecture-decision-record) and [Microsoft engineering playbook](https://github.com/microsoft/code-with-engineering-playbook) | Decisions, review and delivery practices | A lightweight decision template and guidance. |
| [Zalando API guidelines](https://github.com/zalando/restful-api-guidelines) and [Azure Verified Modules](https://github.com/Azure/Azure-Verified-Modules) | API-first design and infrastructure module standards | Optional [API and infrastructure guidance](architecture/api-and-infrastructure.md), not wholesale adoption. |
| [Azure Quickstart Templates](https://github.com/Azure/azure-quickstart-templates) | Community-contributed ARM and Bicep examples | Starting points to review and adapt, not a production security baseline. |
| [Azure Policy](https://github.com/Azure/azure-policy) | Built-in policy definitions and samples | Reference for scoped, tested governance controls and exceptions. |
| [GitHub Policy as Code](https://github.com/advanced-security/policy-as-code) | Policy checks over GitHub security findings | Optional security guidance; requires appropriate features and permissions. |
| [AutoRest](https://github.com/Azure/autorest) | OpenAPI client generation | Deprecated; see its replacement guidance before selecting tooling or planning migration. |
| [FINOS architecture as code](https://github.com/finos/architecture-as-code) and [The Open Group TOGAF](https://www.opengroup.org/togaf) | Machine-readable architecture and an enterprise architecture framework | [Architecture guidance](architecture/architecture-as-code.md); tools and formal framework adoption remain project choices. |
| Gemini research report on 17 standards gaps (December 2026, not published) and the primary sources each guide lists | Starting points for sensitive data, lifecycle, threat modelling, Azure security, language profiles, testing, RAG, AI gateways, agents, licensing, containers, observability, data contracts, events, recovery, releases and generated documents | Research input, not authority: claims were checked against primary sources on 2026-12-09 and each guide cites those sources. Unverified figures (prices, quotas, dates) were dropped or replaced with a pointer to the provider's current page. |

For source-specific references, see the linked guides. Recheck external facts and product capabilities when making a decision; links and platform behaviour can change.

## Expert panel sources

Sources for the [expert panel](baseline/expert-panel.md) and [repository baseline](baseline/index.md). Each was read on 2026-12-08: pages through Firecrawl or Microsoft Learn (this environment's direct network blocks most sites), repositories by `git clone` or `git ls-remote`.

| Source | Used for | What was confirmed |
| --- | --- | --- |
| [OpenSSF Scorecard checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md) | Risk levels for the baseline's workflow and repository checks | 20 checks; Branch-Protection, Token-Permissions, Dependency-Update-Tool High; Dangerous-Workflow Critical |
| [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) | BL-07 to BL-09 | Pin actions to commits, least-privilege tokens, avoid `pull_request_target`/`workflow_run` with untrusted code, OIDC for cloud |
| [About GitHub Advanced Security](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security) and [push protection](https://docs.github.com/en/code-security/concepts/secret-security/about-push-protection) | BL-14, BL-23 | Secret scanning, push protection and code scanning on private repositories need Secret Protection or Code Security, sold only on Team or Enterprise plans; Dependabot alerts are in all plans |
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices), [permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks) | BL-44 and the Claude settings template | Short `CLAUDE.md`, one check command, deny rules and `Stop` hooks; rule syntax |
| [Anthropic: develop tests](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | BL-40 | Success criteria and evaluations before prompt changes |
| [OWASP Top 10:2025](https://owasp.org/Top10/2025/) | Code tier | A03 is Software Supply Chain Failures |
| [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) | BL-24 | ASVS 5.0.0 published 30 May 2025 |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) and [Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) | BL-43 | 2025 LLM list (prompt injection to unbounded consumption); agentic list published December 2025 |
| [NIST SSDF publications](https://csrc.nist.gov/projects/ssdf/publications) and [SP 800-218A](https://csrc.nist.gov/pubs/sp/800/218/a/final) | Security and AI practices | SSDF 1.1 final (Feb 2022); SSDF 1.2 draft (17 Dec 2025); 800-218A final (26 Jul 2024) |
| [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) | AI risk | AI RMF 1.0 (Jan 2023) with a generative AI profile |
| [SLSA](https://slsa.dev/spec/v1.2/) | BL-25 | Version 1.2 is current; Build and Source tracks |
| [Microsoft Learn: Azure Login with OpenID Connect](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect), [budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets), [Well-Architected](https://learn.microsoft.com/en-us/azure/well-architected/) | BL-31, BL-32, cloud design | OIDC federation setup; budget alerts on actual and forecast cost; five pillars |
| [AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) | Cloud design | Framework pillars, used as a cross-check |
| [DORA metrics](https://dora.dev/guides/dora-metrics/) | Platform role | Five metrics: change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate |
| [Google SRE book: SLOs](https://sre.google/sre-book/service-level-objectives/) and [postmortem culture](https://sre.google/sre-book/postmortem-culture/) | BL-50, BL-52 | SLI, SLO and SLA definitions; blameless postmortems |
| [OpenTelemetry](https://opentelemetry.io/docs/) | BL-51 | Vendor-neutral traces, metrics and logs |
| [OpenSSF Concise Guide](https://best.openssf.org/Concise-Guide-for-Developing-More-Secure-Software) | Security role | Includes updating dependencies after a cooldown period, which the Dependabot `cooldown` setting applies |
| [Twelve-Factor config](https://12factor.net/config), [Dev Containers](https://containers.dev/), [EditorConfig](https://editorconfig.org/), [pre-commit](https://pre-commit.com/), [Microsoft engineering fundamentals checklist](https://microsoft.github.io/code-with-engineering-playbook/engineering-fundamentals-checklist/) | Forward-deployed and platform roles | Each page read; used as described in the panel |
| [gitleaks-action](https://github.com/gitleaks/gitleaks-action) v3.0.0 README, [zizmor-action](https://github.com/zizmorcore/zizmor-action) v0.9.2 `action.yml` | Kit workflow | Personal accounts need no gitleaks licence key; `advanced-security` input exists |
| Action commit SHAs in the kit | Kit workflow | Resolved from release tags with `git ls-remote` |
