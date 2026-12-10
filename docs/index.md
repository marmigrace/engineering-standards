---
hide:
  - navigation
  - toc
---

# Engineering Standards

A cross-discipline engineering standard for repositories that build software, cloud infrastructure and AI features. It gives every repository one short [baseline](baseline/index.md) of controls with stable IDs, guides for each discipline, and copyable templates, with public sources for each recommendation.

[Start here](start-here.md){ .md-button .md-button--primary } [Read the baseline](baseline/index.md){ .md-button } [Use the template](https://github.com/marmigrace/engineering-standards){ .md-button }

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./diagrams/site-home-flow-dark.excalidraw.svg">
  <img alt="A loop of four steps: read the baseline and the guide for your discipline, adapt it and record exceptions by ID, verify with python3 scripts/check.py, then review the items a person must confirm. The next change starts the loop again." src="./diagrams/site-home-flow-light.excalidraw.svg">
</picture>

Copy the [baseline kit](https://github.com/marmigrace/engineering-standards/blob/main/templates/repo/README.md) into a repository, then run the one check command:

```sh
python3 scripts/check.py
```

It fails when an automatically checked control is not met. Controls marked Review or Setting still need a person, and a passing check is evidence only of what it inspects.

## Disciplines

<div class="grid cards" markdown>

-   :material-check-decagram-outline: **[Repository baseline](baseline/index.md)**

    ---

    58 controls in five tiers, each with an ID, a check method and a [release history](baseline/releases.md).

-   :material-account-group-outline: **[Expert panel](baseline/expert-panel.md)**

    ---

    What forward-deployed, AI, cloud, security, platform and reliability engineers set up, with sources.

-   :material-robot-outline: **[AI engineering](ai/index.md)**

    ---

    Grounded outputs, permissions, evaluation, skills and agents.

-   :material-sitemap-outline: **[Architecture](architecture/index.md)**

    ---

    Decisions, architecture as code, API contracts and diagrams.

-   :material-cloud-outline: **[Cloud and FinOps](cloud/index.md)**

    ---

    Terraform, naming and tagging, and cost before deployment.

-   :material-shield-check-outline: **[Security and testing](security/index.md)**

    ---

    Delivery safeguards and the evidence that they work.

-   :material-rocket-launch-outline: **[Delivery](delivery/index.md)**

    ---

    Starter setup, Git workflow, standards as code and forward-deployed work.

-   :material-file-document-edit-outline: **[Documentation](documentation/index.md)**

    ---

    Writing for the reader and a README standard.

</div>

## Principles

- **Deterministic before judgement.** Anything a script can check reliably is checked by a script; a person reviews context, trade-offs and approval.
- **Evidence, not claims.** Every recommendation links a public [source](sources.md), and a review records what was inspected.
- **Adapt, then record.** Projects apply what fits and record exceptions by control ID, with a reason.
- **Generic and public.** Nothing here depends on any employer or client material.
