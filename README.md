<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/engineering-standards-dark.svg">
  <img src="assets/readme/engineering-standards.svg" width="100%" alt="Engineering Standards: practical, cited guidance for software, AI, architecture and delivery. Copy the baseline kit into a repository, adapt it, and run python3 scripts/check.py, which checks sources, secrets, decisions and plain writing before a person reviews.">
</picture>

<h1 align="center">Engineering Standards</h1>

<p align="center">
  <a href="https://github.com/marmigrace/engineering-standards/actions/workflows/standards.yml"><img src="https://github.com/marmigrace/engineering-standards/actions/workflows/standards.yml/badge.svg?branch=main" alt="Standards check status"></a>
  <img src="https://img.shields.io/badge/use%20as-template%20repository-315B72?style=flat-square" alt="Use as a template repository">
  <img src="https://img.shields.io/badge/sources-public%20and%20cited-315B72?style=flat-square" alt="Sources: public and cited">
  <img src="https://img.shields.io/badge/check-python3%20scripts%2Fcheck.py-4B5961?style=flat-square" alt="Check command: python3 scripts/check.py">
</p>

**A checklist for well-run repositories, a script that checks what can be automated, and cited engineering guides for people and coding agents.**

**Status:** Active. The [release history](docs/baseline/releases.md) records each published baseline. Check the version your project pins before applying a change from `main`.

In a [recorded test](docs/reviews/2026-12-expert-review.md#kit-tested-in-a-scratch-repository) on 8 December 2026, a scratch repository was given three mistakes: an action that wasn't pinned to a commit, a workflow with `permissions: write-all` and a committed `.env.prod`. The baseline check caught all three.

Each finding names the rule it broke, such as `BL-08` for the unpinned action. The rules are the [repository baseline](docs/baseline/index.md), a short list of requirements with IDs. The [guides](#guides) cover the wider practice, from AI and architecture to security and delivery, and people and coding agents read the same ones.

A pass covers only what the check inspects, and a person still reviews the rest. To try it, copy the [baseline kit](templates/repo/README.md) into a repository and run `python3 scripts/check.py`.

<p align="center">
  <a href="#start-here">Start here</a> ·
  <a href="#the-repository-baseline">Baseline</a> ·
  <a href="#start-a-new-project">New project</a> ·
  <a href="#guides">Guides</a> ·
  <a href="#contributing-adding-or-changing-a-standard">Contributing</a> ·
  <a href="#licence">Licence</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/readme-flow-dark.excalidraw.svg">
  <img alt="Flow from left to right: copy the baseline kit, adapt it to the project, run python3 scripts/check.py, CI runs the same command and adds the baseline check, and a named person reviews the pull request." src="./docs/diagrams/readme-flow-light.excalidraw.svg">
</picture>

## Start here

- **Change an existing project.** Read its `AGENTS.md` and [follow the contribution steps](docs/start-here.md). The project defines its build commands and records any exceptions.
- **Set up a repository.** [Start a new project](#start-a-new-project), then run the [baseline checks](#the-repository-baseline). The result separates automated findings from checks a person still needs to make.
- **Review a design.** [Follow a payments API change](docs/architecture/architecture-as-code.md#worked-example-removing-a-field). See how a reviewer can trace a decision from the contract to a consumer and its test.
- **Set up an AI assistant.** Use the [agent harness guide](docs/ai/agent-harness.md) for instructions, permissions and checks. Keep project rules in one place.

## The repository baseline

Every repository should meet the baseline. Its requirements come from what forward-deployed, AI, cloud, security, platform and reliability engineers set up. The [expert panel](docs/baseline/expert-panel.md) page lists those roles and their sources, and the [expert review](docs/reviews/2026-12-expert-review.md) records how this repository measured against them and what remains proposed.

The kit's one command runs the check on your machine:

```sh
python3 scripts/check.py
```

To check any repository in CI, use the [baseline GitHub Action](docs/delivery/baseline-action.md), pinned to a commit:

```yaml
      - uses: marmigrace/engineering-standards@<full-commit-sha> # pin the release you reviewed
        with:
          tiers: core,code
```

It annotates each finding on the pull request and writes a job summary listing what a person still needs to review.

## Start a new project

Choose **Use this template** on GitHub to create a repository. The files are copied at creation, so later changes here are not applied to existing projects automatically.

Follow [starter setup](docs/delivery/starter-setup.md), then swap this README's introduction for your project's own purpose and verified setup instructions. Keep the guidance that fits and document project-specific decisions and exceptions.

## Using these standards

- Read the guidance relevant to the task. Apply it where it fits the project's scope and constraints.
- Keep project-specific setup and exceptions in that project's documentation. If local and shared guidance conflict, raise and resolve the conflict explicitly.
- Treat this as a living reference. Recommendations and proposed practices are not proof that controls are implemented or that a project is approved.
- Every cited source is public except where marked (one research note in [sources](docs/sources.md) is unpublished). The standard is generic and does not depend on any employer or client material.

## Guides

Read them here or as a searchable site at **[marmigrace.github.io/engineering-standards](https://marmigrace.github.io/engineering-standards/)**. The [docs workflow](.github/workflows/docs.yml) builds the site from [`docs/`](docs/index.md) with MkDocs Material and publishes it.

| Discipline | Guides |
| --- | --- |
| [Baseline](docs/baseline/index.md) | [Repository baseline](docs/baseline/index.md) · [Expert panel](docs/baseline/expert-panel.md) · [Review personas](docs/baseline/personas.md) · [Releases](docs/baseline/releases.md) · [Baseline kit](templates/repo/README.md) · [Expert review](docs/reviews/2026-12-expert-review.md) |
| [AI](docs/ai/index.md) | [AI development and agents](docs/ai/ai-development.md) · [Skills and agents](docs/ai/skills-and-agents.md) · [Agent harness](docs/ai/agent-harness.md) · [RAG](docs/ai/rag.md) · [AI gateways and guardrails](docs/ai/ai-gateway-and-guardrails.md) · [Production agents](docs/ai/production-agents.md) · [AI content and licensing](docs/ai/ai-content-and-licensing.md) · [Technology and AI value](docs/ai/technology-and-ai-value.md) |
| [Architecture](docs/architecture/index.md) | [Architecture and design](docs/architecture/architecture-design.md) · [Architecture as code and TOGAF](docs/architecture/architecture-as-code.md) · [API and infrastructure design](docs/architecture/api-and-infrastructure.md) · [Events and API versioning](docs/architecture/events-and-apis.md) · [Data contracts](docs/architecture/data-contracts.md) · [Diagrams and drawings](docs/architecture/diagrams-and-drawings.md) |
| [Cloud](docs/cloud/index.md) | [Terraform and Terragrunt on Azure](docs/cloud/terraform-azure.md) · [Terraform and Terragrunt code standard](docs/cloud/terraform-terragrunt-standard.md) · [Azure naming and tagging](docs/cloud/azure-naming-and-tagging.md) · [Azure security baseline](docs/cloud/azure-security-baseline.md) · [Containers](docs/cloud/containers.md) · [Observability](docs/cloud/observability.md) · [Resilience and recovery](docs/cloud/resilience-and-recovery.md) · [FinOps and value](docs/cloud/finops.md) |
| [Security](docs/security/index.md) | [Security and testing](docs/security/security-and-testing.md) · [Sensitive data](docs/security/sensitive-data.md) · [Threat modelling](docs/security/threat-modelling.md) · [Security policy](SECURITY.md) |
| [Delivery](docs/delivery/index.md) | [Starter setup](docs/delivery/starter-setup.md) · [Standards as code](docs/delivery/standards-as-code.md) · [Baseline GitHub Action](docs/delivery/baseline-action.md) · [Baseline drift](docs/delivery/baseline-drift.md) · [Git workflow, issues and pull requests](docs/delivery/development-workflow.md) · [Linked issues](docs/delivery/linked-issues.md) · [Issue and PR templates](docs/delivery/github-templates.md) · [Repository structure](docs/delivery/repository-structure.md) · [Repository lifecycle](docs/delivery/repository-lifecycle.md) · [Language profiles](docs/delivery/language-profiles.md) · [Testing strategy](docs/delivery/testing-strategy.md) · [Releases and changelogs](docs/delivery/releases-and-changelogs.md) · [Git tools](docs/delivery/git-tools.md) · [Naming and versioning](docs/delivery/naming-and-versioning.md) · [Forward-deployed engineering](docs/delivery/forward-deployed-engineering.md) |
| [Documentation](docs/documentation/index.md) | [Writing and documentation](docs/documentation/writing-and-documentation.md) · [README standard](docs/documentation/readme-standard.md) · [Generated documents](docs/documentation/generated-documents.md) |

[Sources](docs/sources.md) lists where these practices came from and further material to review.

## Contributing: adding or changing a standard

Write guidance so someone can act on it: state the expectation, explain important exceptions and include examples only when they clarify the rule. Keep changes focused and distinguish recommendations from established preferences. Update links when documents move.

Guides live in `docs/<discipline>/` and appear on the site through the `nav` in [mkdocs.yml](mkdocs.yml). To change a baseline control, edit [controls.toml](docs/baseline/controls.toml), run `python3 scripts/build_baseline.py` and record the change in [baseline releases](docs/baseline/releases.md).

Raise the work through intake first, then open a pull request that closes the issue, as [Start here](docs/start-here.md) describes. Run the [local standards checks](docs/delivery/standards-as-code.md) before publishing changes to this repository. To preview the site, run `pip install --require-hashes -r requirements-docs.txt`, then `mkdocs serve`.

## Licence

Two licences, split by what the file is, following this standard's own [AI content and licensing](docs/ai/ai-content-and-licensing.md) guidance:

- **Code and templates** (`scripts/`, `tests/`, `actions/`, `action.yml`, `.github/`, `.claude/`, `templates/` and configuration files): [MIT Licence](LICENSE). Copy the templates into your repository without attribution.
- **Documentation** (`docs/`, this README and other prose): [CC BY 4.0](LICENSE-DOCS). Copy and adapt it, and credit "Marmi Richardson, engineering-standards" with a link.
- **Personal images** (`assets/readme/`, including the avatar, banners and social preview): all rights reserved. Neither licence covers them, so replace them in any copy.

Versions published before 9 December 2026 were released under MIT in full and stay available under MIT.

---

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a> <img src="assets/readme/obie-and-yuki.jpg" height="120" alt="Watercolour of Yuki, a cream long-haired dachshund with red speckles, and Obie, a black and tan long-haired dachshund, beside a code review with a pawprint stamp. AI-generated with Gemini."><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>. Reviewed by Yuki and Obie, mostly for snacks. Dog illustration AI-generated with Gemini.</sub></p>
