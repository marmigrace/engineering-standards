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
