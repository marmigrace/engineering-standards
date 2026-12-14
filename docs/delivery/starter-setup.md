# Starter setup

This template provides shared guidance, issue and pull request templates, README and decision-record outlines, and small agent skills. It does not install runtimes, configure repository protections or automatically connect your new project to future template updates.

## Create and customise

1. If this repository is not yet a GitHub template, an administrator must enable **Template repository** in its settings. Then select **Use this template** and create a repository with the visibility you need. A generated repository receives a copy of the files, not a live link.
2. Replace the README introduction with the project's purpose, owner and setup using the [README standard](../documentation/readme-standard.md). Decide which guides and starter skills fit. Keep `AGENTS.md`, `CLAUDE.md` and `.github/copilot-instructions.md` consistent with project-specific instructions.
3. Choose a language and runtime for the project, then document and verify its installation, build, test and lint commands. Add lockfiles and CI appropriate to that stack; none are assumed by this starter.
4. Review the issue and pull request templates in `.github/`. For a public project, an administrator should enable GitHub private vulnerability reporting and confirm the reporting button appears. For a private project or if the button is unavailable, establish and document a working private reporting route. Adapt `SECURITY.md` to the project's actual support and reporting arrangements.
5. Configure access, branch protections and required checks appropriate to the project and available reviewers. Document exceptions and an emergency path. These settings are not copied as repository configuration.
6. If the new repository is public, review all copied content and links for private information and access requirements before publishing.

## Tools and installation

- [Git](https://git-scm.com/downloads) is useful for working with a local clone. Follow the installation instructions for your operating system.
- [GitHub CLI](https://cli.github.com/) is optional for GitHub operations from a terminal. Authenticate using the documented flow if you choose to use it.
- Claude Code and GitHub Copilot are optional. Follow the current [Claude Code](https://github.com/anthropics/claude-code) or [Copilot](https://docs.github.com/en/copilot) setup for your environment and account. Do not assume a subscription, extension, agent or model is installed.
- Install only the runtime, package manager, dependencies and security tools the project actually needs. Record verified versions and commands in the project's README; do not run a blanket installer or commit credentials.
- For Azure infrastructure projects, see [Terraform and Terragrunt on Azure](../cloud/terraform-azure.md) for tool-specific checks and secure state handling.

## Agent entry points

`AGENTS.md` holds shared working instructions. `CLAUDE.md` points Claude to them, and `.github/copilot-instructions.md` does the same for supported Copilot surfaces. Use [Skills and agents](../ai/skills-and-agents.md) and its [skill](https://github.com/marmigrace/engineering-standards/blob/main/templates/skill-template.md) and [agent](https://github.com/marmigrace/engineering-standards/blob/main/templates/agent-template.md) outlines when adding reusable guidance. Shared skills load as Claude Code plugins; [shared skills](../ai/shared-skills.md) lists the groups for each repository type. Availability and loading vary by tool and configuration, so verify them in the target environment.

## Engineering workspace readiness

Use this optional reference profile for a new engineering workspace, short prototype or hackathon. It is guidance, not an additional baseline control. The project and environment owner choose the smallest profile that solves the problem.

### Discover, plan, install and verify

1. Inventory the existing repository instructions, working changes, dev container image, lifecycle commands, runtimes, extensions, package sources, free disk, compute allowance, policies and identity. Use [repository doctor](repository-doctor.md) for repository conformance separately.
2. Agree the selected profiles and required capabilities. Produce a dry-run plan with each missing tool, pinned version, publisher, dependency, installation method, permission, expected cost and rollback. Reuse installed tools and approved registries. Never switch accounts, change machine sizes, settings or spending, or install from a blocked source to work around policy.
3. Put reproducible setup in a reviewed dev container configuration or idempotent scripts, not one-off terminal changes. Keep existing files and corporate base images unless changes are authorised. Pin reviewed features, image digests where available, extension versions where supported, runtimes and project lockfiles. Separate optional installs from core setup. Inspect scripts and dependency lifecycle hooks before execution. Use the [language profiles](language-profiles.md) rather than adding competing formatters or scanners.
4. In Codespaces, inspect effective organisation policy and existing configuration. Select the correct dev container when a repository offers more than one. Use private forwarded ports unless another exposure is explicitly authorised. Keep secrets in the approved secret store; do not print environment dumps or put tokens in dotfiles, build arguments or reports. Save reviewed workspace changes before an authorised rebuild. Files inside `/workspaces` survive a rebuild; changes elsewhere generally do not. This is not a backup or a guarantee against deletion. Keep a known-good commit and test recovery in an authorised disposable environment before rebuilding an active one.
5. Re-inventory, verify versions and dependency resolution, run actual smoke tests in the intended environment and record missing permissions. Keep optional cloud and AI services replaceable with clearly labelled local or mock providers. No deployment, new account or paid model call without approval.

### Reference profiles

| Profile | Example tools and capabilities | Proof beyond presence |
| --- | --- | --- |
| Core | Git, GitHub CLI, Python 3.11+ for the checker, Make and shell utilities | Repository access, supported versions, approved install and recovery |
| Application | Node.js LTS, npm or project package manager, uv, Python, optional .NET; frontend, API and local database | Frozen install, build, test, health endpoint and private browser access |
| AI | Approved assistants and models, portable skills, provider adapters, optional MCP | Discovery, bounded task, denied operation, synthetic model or labelled mock test |
| Azure | Azure CLI, Terraform and optional service-specific tools | Approved sandbox identity, scope and offline plan checks; no apply implied |
| Assurance | Existing language lint, tests, secret and dependency scanning, browser accessibility and AI evaluation | Run the project check command and known failing fixtures |
| Documentation | Markdown, Mermaid or editable diagrams, optional presentation tooling | Render an actual artefact and verify links and claims |
| Hackathon | Core, application, AI, assurance and documentation | One working local starter and a mock demonstration; Azure is separate |

These are reference profiles for a Python and TypeScript workspace, not mandatory technology choices for every repository. The checker inventories a small fixed subset; install project-specific packages in an isolated project environment. Do not install every profile to be ready.

### Assistants, skills and MCP

Keep shared project rules in AGENTS.md. Use small, verified adapters for Copilot instructions and agents, CLAUDE.md and Claude plugins, or GEMINI.md and Gemini CLI skills, depending on the installed surface. Verify the assistant actually discovers the instructions and skill and respects a denial case. Do not assume agents, subagents, model selection, personal credentials, tool approvals or identical file locations are available across clients. See [shared skills](../ai/shared-skills.md) and the [agent harness](../ai/agent-harness.md).

Choose native capabilities before adding MCP servers. Inventory the publisher, version or reviewed remote endpoint, transport, scopes, exposed tools, data destination, trust decision and owner approval. Review workspace trust before starting local servers. A trusted workspace or a read-only tool annotation is not an access boundary. Pin executable packages and image digests; use scoped credentials and restrict egress and writes server-side. Verify a harmless read and an unauthorised operation denial in a synthetic test environment, not a live destructive action. Unavailable servers stay disabled. Use the existing BL-46 check for supported configuration files and review the remaining cases by hand.

The [shared MCP catalogue](../ai/agent-harness.md#shared-mcp-catalogue) describes how to pin the public inventory, apply stricter project rules and verify each client. It does not enable servers.

### Starter kit acceptance

A starter kit is accepted after a clean build from a pinned source, frozen dependency install, working application and health check, a critical user journey, automated positive and negative tests, secret and dependency checks, structured redacted logs and a repeatable local/mock demo. Record supported runtimes, component licences, source commit, dependencies, known limitations, start/stop/reset commands and recovery instructions. Use synthetic data and show simulated results as simulated. For imported assets, obtain source ownership, licence and target-environment approval first. A template alone is not a working solution.

### Read-only workspace doctor

Run from a reviewed clone of this standard with Python 3.11 or newer. Replace the path with the target workspace.

```sh
python3 scripts/workspace_doctor.py ../project --profile hackathon --require-codespaces
python3 scripts/workspace_doctor.py ../project --profile application --inventory-only --json
```

The checker uses only Python's standard library, never executes discovered binaries, makes network calls or changes the workspace. It reports directory and configuration presence, the Codespaces environment signal, free storage and selected command presence. The signal does not establish identity and configuration presence does not establish validity. The separate manual rows are deliberately NOT RUN. Use `--profile azure` only if selected; profiles are additive. Set `--min-free-gib` to the agreed minimum.

JSON uses `workspace-doctor/1`. PASS means only the named check passed. FAIL means observed failure. BLOCKED means it could not be measured. NOT RUN means no evidence was collected. NOT APPLICABLE means the capability is outside the selected scope. Only PASS on every required gate supports a readiness decision. `--inventory-only` returns success for the automated subset, not certification. Without it the checker exits non-zero while required manual gates are unverified; it never silently converts them to pass.

For a readiness handover, add actual smoke-test evidence to the project record: check ID, scope, expected and observed result, command or reviewer, timestamp, source commit and environment, status and sanitised evidence reference. A person verifies effective authorisation, private port access, approved authentication, actual model and MCP access, project tests, rebuild and local/mock recovery. Mark untested or blocked mandatory checks as not ready, even if a weighted score is high. Optional failures may have tested alternatives. Treat the report as a point-in-time record, not permission to deploy.

Sources: [Development Containers](https://containers.dev/), [GitHub Codespaces rebuilds](https://docs.github.com/en/codespaces/developing-in-a-codespace/rebuilding-the-container-in-a-codespace), [Codespaces port visibility policy](https://docs.github.com/en/codespaces/managing-codespaces-for-your-organization/restricting-the-visibility-of-forwarded-ports), [VS Code Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills), [VS Code MCP](https://code.visualstudio.com/docs/agents/run/manage-mcp-servers), [Claude plugin documentation](https://code.claude.com/docs/en/plugins), [Gemini CLI Agent Skills](https://geminicli.com/docs/cli/skills/).

## Keeping projects current

Changes to this template do not reach repositories created from it on their own. Run `scripts/bootstrap.py` from a clone of this repository to see and apply them. It updates only template files nobody has edited and keeps a project's own changes ([recipes](recipes.md#set-up-or-update-a-repository)). GitHub also supports public account-level [default community health files](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file), which are separate from this template.

Existing repositories can align without being recreated: run the [repository doctor](repository-doctor.md) to see the gaps, compare their instructions, templates and documented practices with the relevant guides here, record the gaps and exceptions, and apply agreed changes through their normal review process. If this repository is private, check access to it before relying on links from another project.
