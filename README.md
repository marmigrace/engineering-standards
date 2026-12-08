<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/engineering-standards-dark.svg">
  <img src="assets/readme/engineering-standards.svg" width="100%" alt="Engineering Standards: practical guidance for software, AI, architecture and delivery. Read the relevant guide, adapt it to project context, and verify what the evidence supports.">
</picture>

<h1 align="center">Engineering Standards</h1>

<p align="center">
  <a href="https://github.com/marmigrace/engineering-standards/actions/workflows/standards.yml"><img src="https://github.com/marmigrace/engineering-standards/actions/workflows/standards.yml/badge.svg?branch=main" alt="Standards check status"></a>
  <img src="https://img.shields.io/badge/use%20as-template%20repository-315B72?style=flat-square" alt="Use as a template repository">
  <img src="https://img.shields.io/badge/sources-public%20and%20cited-315B72?style=flat-square" alt="Sources: public and cited">
  <img src="https://img.shields.io/badge/check-python3%20scripts%2Fcheck.py-4B5961?style=flat-square" alt="Check command: python3 scripts/check.py">
</p>

```mermaid
flowchart LR
    A["Copy the<br/>baseline kit"] --> B["Adapt to the<br/>project"]
    B --> C["Run<br/>python3 scripts/check.py"]
    C --> D["CI runs the<br/>same checks"]
    D --> E(["A named person<br/>reviews the PR"])
    classDef step fill:#F3F1EA,stroke:#315B72,color:#1C2429
    classDef done fill:#E2F2EA,stroke:#2E7D5B,color:#1C2429
    class A,B,C,D step
    class E done
```

A shared home for engineering standards, project conventions and working preferences that can carry across repositories, including AI development and architecture.

## Start here: the repository baseline

Every repository should meet the [repository baseline](repo-baseline.md): a short list of requirements with IDs, drawn from what forward-deployed, AI, cloud, security, platform and reliability engineers set up (see the [expert panel](expert-panel.md) and its sources). Copy the [baseline kit](templates/repo/README.md) into a repository and run:

```sh
python3 scripts/check.py
```

The [expert review](reviews/2026-12-expert-review.md) records how this repository measured against the panel and what remains proposed.

## Start a new project

After a repository administrator enables **Template repository** in Settings, use **Use this template** on GitHub to create a repository. The files are copied at creation; later changes here are not automatically applied to existing projects. If this repository is private, users and agents need access to it to create a repository from it.

Follow [starter setup](starter-setup.md), then replace this introduction with your project's purpose and verified setup instructions. Keep the guidance that fits and document project-specific decisions and exceptions.

## Purpose

This repository is a starting point for how we plan, build, review, test, document and maintain software and AI-assisted systems. Link to it from project repositories so contributors and coding agents can find shared guidance without copying it everywhere.

## Using these standards

- Read the guidance relevant to the task. Apply it where it fits the project's scope and constraints.
- Keep project-specific setup and exceptions in that project's documentation. If local and shared guidance conflict, raise and resolve the conflict explicitly.
- Treat this as a living reference. Recommendations and proposed practices are not proof that controls are implemented or that a project is approved.
- Every cited source is public. The standard is generic and does not depend on any employer or client material.

## Guides

### Baseline

- [Repository baseline](repo-baseline.md) — the requirements every repository meets, by tier, and how each is checked.
- [Expert panel](expert-panel.md) — what each engineering role sets up, with sources.
- [Baseline kit](templates/repo/README.md) — files to copy into a repository.

### AI and architecture

- [AI development and agents](ai-development.md) — grounded outputs, permissions, evaluation and Claude/Copilot guidance.
- [Skills and agents](skills-and-agents.md) — reusable task procedures, agent definitions, permissions, evaluation and packaging.
- [Forward-deployed engineering toolkit](forward-deployed-engineering.md) — choose and safely roll out customer-fit tools across discovery, integration, delivery, evaluation and handover.
- [Architecture and design](architecture-design.md) — decisions, evidence, trade-offs and practical guardrails.
- [Architecture as code and TOGAF](architecture-as-code.md) — versioned architecture, governance and tailored framework use.
- [API and infrastructure design](api-and-infrastructure.md) — contract-first APIs and reusable infrastructure.

### Build, secure, and operate

- [FinOps and value](finops.md) — cost estimates, allocation, AI spend and measurable outcomes.
- [Technology value and AI value](technology-and-ai-value.md) — outcomes, evidence and decision-ready comparisons.
- [Azure naming and tagging](azure-naming-and-tagging.md) — proposed resource naming and metadata practices.
- [Terraform and Terragrunt on Azure](terraform-azure.md) — secure state, validation and deployment practices.
- [Diagrams and drawings](diagrams-and-drawings.md) — editable sources, accessibility and review.
- [Naming and versioning](naming-and-versioning.md) — files, documents and software releases.
- [Security and testing](security-and-testing.md) — practical delivery safeguards and evidence.
- [Security policy](SECURITY.md) — private vulnerability reporting.

### Document and collaborate

- [Writing and documentation](writing-and-documentation.md) — clear, accurate writing for the reader's task.
- [README standard](readme-standard.md) — the project front door and an adaptable starter.
- [Git workflow, issues and pull requests](development-workflow.md) — recommended collaboration and review practices with sources.
- [Git tools and practices](git-tools.md) — optional Git add-ons and safe ways to use them.
- [Issue and pull request templates](github-templates.md) — reusable starters and guidance for adapting them to a project.
- [Source collection](sources.md) — where these practices came from and further material to review.

## Adding or changing a standard

Write guidance so someone can act on it: state the expectation, explain important exceptions and include examples only when they clarify the rule. Keep changes focused, distinguish recommendations from established preferences, and update links when documents move.

Run the [local standards checks](standards-as-code.md) before publishing changes to this repository.
