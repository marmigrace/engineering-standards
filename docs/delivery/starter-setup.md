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

## Keeping projects current

Changes to this template do not reach repositories created from it on their own. Run `scripts/bootstrap.py` from a clone of this repository to see and apply them. It updates only template files nobody has edited and keeps a project's own changes ([recipes](recipes.md#set-up-or-update-a-repository)). GitHub also supports public account-level [default community health files](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file), which are separate from this template.

Existing repositories can align without being recreated: run the [repository doctor](repository-doctor.md) to see the gaps, compare their instructions, templates and documented practices with the relevant guides here, record the gaps and exceptions, and apply agreed changes through their normal review process. If this repository is private, check access to it before relying on links from another project.
