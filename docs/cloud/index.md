# Cloud and FinOps

Deploy infrastructure as reviewed code, sign in without long-lived secrets and know what it costs before it runs.

**Baseline controls:** [Cloud tier](../baseline/index.md#cloud-repositories-that-deploy-infrastructure): BL-30 to BL-37; [BL-27](../baseline/index.md#bl-27-container-images) for containers and [BL-50 to BL-52](../baseline/index.md#operations-services-people-depend-on) for operations

<div class="grid cards" markdown>

-   :material-cloud-outline: **[Terraform and Terragrunt on Azure](terraform-azure.md)**

    ---

    Secure state, validation and deployment practices.

-   :material-code-braces: **[Terraform and Terragrunt code standard](terraform-terragrunt-standard.md)**

    ---

    Naming, file layout, variables, module versions, catalog and live repositories, and CI checks.

-   :material-cloud-outline: **[Azure naming and tagging](azure-naming-and-tagging.md)**

    ---

    Resource naming and metadata practices.

-   :material-cloud-outline: **[FinOps and value](finops.md)**

    ---

    Cost estimates, allocation, AI spend and measurable outcomes.

-   :material-shield-lock-outline: **[Azure workload security baseline](azure-security-baseline.md)**

    ---

    Identity, secrets, network, posture and logging on a small budget, with a proportionate Essential Eight mapping.

-   :material-docker: **[Containers and dev containers](containers.md)**

    ---

    Small non-root images, digest and SHA pinning, SBOMs and scanning, and Codespaces within quota.

-   :material-chart-line: **[Observability](observability.md)**

    ---

    Logs, metrics and traces, OpenTelemetry GenAI conventions, symptom alerts and telemetry cost.

-   :material-backup-restore: **[Resilience, backup and recovery](resilience-and-recovery.md)**

    ---

    Recovery tiers, off-GitHub backups, protected state and tested restores.

</div>
