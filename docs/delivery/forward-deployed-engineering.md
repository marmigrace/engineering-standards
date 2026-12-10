# Forward-deployed engineering toolkit

A menu of tools for customer-facing discovery, integration, prototyping, deployment, evaluation and handover. This is a selection guide, not a required stack or an assertion that any tool has been approved, installed or evaluated. The list deliberately mixes MCP servers with libraries, frameworks, hosted services and diagramming tools; MCP compatibility alone does not establish trust or suitability.

Choose the smallest set that meets a customer outcome and their security, privacy, licensing, hosting, support and operational requirements. Check each project's current documentation and release status before adopting it; names and capabilities can change. Keep the decision and project-specific configuration in the customer repository, not in this shared standard.

## Discover — understand the customer

| Tool | Consider it for |
| --- | --- |
| [Firecrawl](https://github.com/firecrawl/firecrawl) | Crawling and extracting public or approved web content for research and retrieval. Check site terms, crawl scope and where content is processed. |
| [MarkItDown](https://github.com/microsoft/markitdown) | Converting supported documents to Markdown for downstream processing. Treat converted content as untrusted and check parser and file-size limits. |
| [Browser Use](https://github.com/browser-use/browser-use) | Automating browser workflows when a scripted or API integration is insufficient. Use a test account and restrict reachable sites and actions. |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Browser automation exposed to an MCP client. Limit browser context, domains and available tools; avoid authenticated production sessions by default. |
| [Exa MCP Server](https://github.com/exa-labs/exa-mcp-server) | Web search and retrieval through Exa. Review the service's data handling, retention and account terms. |

## Connect — integrate with their stack

| Tool | Consider it for |
| --- | --- |
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | Scoped GitHub repository, issue and pull-request workflows. Use a dedicated identity and grant only required repositories and operations. |
| [MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox) | Connecting agents to supported databases through managed tool definitions. Prefer read-only roles and review query boundaries. |
| [AWS MCP](https://github.com/awslabs/mcp) | AWS service integrations. Select a specific server; use short-lived, narrowly scoped IAM credentials and separate read from write access. |
| [Supabase MCP](https://github.com/supabase/mcp) | Supabase project and database workflows. Keep development and production projects separate and constrain database permissions. |
| [dbt MCP](https://github.com/dbt-labs/dbt-mcp) | dbt discovery and workflow integration. Confirm supported dbt deployment, account scopes and whether actions can modify production state. |

## Build — prototype faster

| Tool | Consider it for |
| --- | --- |
| [Anthropic Skills](https://github.com/anthropics/skills) | Reusable Claude task procedures. Review third-party skill content and test it in the target client; skills are instructions, not permission controls. |
| [Context7](https://github.com/upstash/context7) | Retrieving library documentation in coding workflows. Check source freshness and do not treat retrieved text as trusted instructions. |
| [LiteLLM](https://github.com/BerriAI/litellm) | A gateway or proxy for supported model providers. Protect provider keys, restrict model routes and account for logging and retention. |
| [Composio](https://github.com/ComposioHQ/composio) | Connecting agent workflows to external applications. Review each connected app's OAuth scopes, data flow and write capabilities. |
| [FastMCP](https://github.com/jlowin/fastmcp) | Building MCP servers and clients in Python. Use it as development infrastructure; secure each server's tools, dependencies and runtime separately. |

## Ship — deploy into their infrastructure

| Tool | Consider it for |
| --- | --- |
| [Microsoft MCP servers](https://github.com/microsoft/mcp) | Microsoft ecosystem integrations. Select and assess the individual server and its supported identity model. |
| [Cloudflare MCP servers](https://github.com/cloudflare/mcp-server-cloudflare) | Cloudflare product workflows. Scope accounts and zones narrowly; separate inspection from changes. |
| [Kubernetes MCP Server](https://github.com/containers/kubernetes-mcp-server) | Kubernetes or OpenShift operations. Begin with a restricted, non-production context and read-only RBAC; guard deployment and delete actions. |
| [Docker MCP Gateway](https://github.com/docker/mcp-gateway) | Managing and brokering MCP servers in a Docker environment. Review server images, mounts, network access and exposed tools. |
| [Terraform MCP Server](https://github.com/hashicorp/terraform-mcp-server) | Terraform ecosystem assistance. Keep plan and apply distinct; require human review of plans and normal deployment approvals. |

## Prove — evaluate and monitor

| Tool | Consider it for |
| --- | --- |
| [Langfuse](https://github.com/langfuse/langfuse) | Tracing, analytics and evaluation for LLM applications. Minimise or redact prompts, outputs and identifiers in traces. |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | Prompt, model and application evaluations, including security testing. Use approved fixtures and protect evaluation reports. |
| [DeepEval](https://github.com/confident-ai/deepeval) | LLM application evaluation. Define expected outcomes and independent checks; a model judge is not independent assurance. |
| [Phoenix](https://github.com/Arize-ai/phoenix) | LLM observability, tracing and evaluation. Review telemetry storage, access and data retention. |
| [Grafana MCP](https://github.com/grafana/mcp-grafana) | Querying Grafana resources through MCP. Start read-only and constrain accessible folders, data sources and dashboards. |

## Hand off — enable customer ownership

| Tool | Consider it for |
| --- | --- |
| [Spec Kit](https://github.com/github/spec-kit) | Structuring specification-led development. Keep generated specifications reviewed and owned by the customer team. |
| [Excalidraw](https://github.com/excalidraw/excalidraw) and [draw.io](https://github.com/jgraph/drawio) | Version-controlled diagrams with an editable source in the repository: Excalidraw for explanatory figures, draw.io for official architecture artifacts. See [diagrams and drawings](../architecture/diagrams-and-drawings.md). |
| [Atlassian MCP](https://github.com/atlassian/atlassian-mcp-server) | Jira and Confluence workflows. Review site access and OAuth scopes; separate reading from creating or changing records. |
| Google Workspace MCP | Approved Workspace integrations for Drive, Docs, Sheets, Calendar or other required services. Select an implementation deliberately, use Google's supported identity and OAuth scope guidance, and avoid broad domain-wide access unless approved. |
| Slack MCP | Approved Slack integrations for search, messages or workflow actions. Select an implementation deliberately, review bot/app scopes and workspace policies, and default to read-only where possible. |

For Google Workspace, begin with [Google Workspace developer documentation](https://developers.google.com/workspace); for Slack, begin with [Slack API documentation](https://api.slack.com/). These links are platform documentation, not endorsements of a particular MCP server.

## Select and set up safely

1. **Agree the outcome and boundaries.** Identify the customer owner, intended users, systems, data classes, environments, regions, required actions and measurable acceptance criteria. Confirm contractual, regulatory, residency and security constraints before sending customer data to a service.
2. **Shortlist by fit.** Prefer existing supported APIs and deterministic code when they meet the need. For each candidate, review maintainer and release health, licence, dependencies, deployment model, authentication, permissions, data retention, telemetry, cost and support. Name an accountable operator.
3. **Choose the minimum capability.** Map each requirement to a specific tool and the exact actions it needs. Avoid installing overlapping tools “just in case”. Record rejected options and material trade-offs in a lightweight decision record.
4. **Configure a safe test environment.** Pin versions or image digests where supported; use a customer-approved host and network boundary; store credentials in the approved secrets manager; use dedicated identities and short-lived credentials where available. Start with read-only access and test data. Do not commit credentials or personal/customer data to configuration files.
5. **Constrain and verify.** Allowlist required servers, tools, repositories, domains, accounts and resources. Test expected success, denied access, malformed input, timeouts, rate limits, credential revocation and failure recovery. Review logs for sensitive data. Require a human approval and the existing deployment process for consequential changes.
6. **Promote and hand over.** Obtain customer approval before production access. Document the selected versions, configuration location, permissions, data flows, owner, operational runbook, monitoring, update process, rollback and known limitations. Train the customer operator and verify they can revoke access and operate the solution.

### Additional MCP checks

MCP is a connection protocol, not a security certification. Before connecting any server, verify its source, publisher, version, runtime and transport; inspect which tools it exposes and what each can change; and verify how the client handles authentication, consent and logs. A server may execute code, call APIs or send data elsewhere. Do not let untrusted tool output change the task, grant permissions or bypass approval. Keep server permissions enforced by the host system, not just by agent instructions.

Use a separate configuration for each supported client and environment. Do not copy illustrative MCP configuration from the internet without checking its current schema and reviewing every command, package, URL, environment variable and permission. Never put secrets in shared repository configuration. If a capability is unavailable or access is denied, report that explicitly rather than treating it as a successful setup.

### Record lifecycle status accurately

Use distinct statuses in project documentation: **candidate**, **selected**, **configured**, **validated**, and **handed over**. Record evidence for each transition. A list of tool names, a merged configuration or a successful connection test alone does not mean the solution is secure, production-ready or customer-operable.
