# Terraform and Terragrunt on Azure

Recommended practices for projects that actually use these tools. Select versions, baselines, environments and approval requirements per project; this starter does not install or configure them. For naming, file layout, variables, module versions and CI checks, see the [Terraform and Terragrunt code standard](terraform-terragrunt-standard.md).

## Structure and versions

- Keep reusable Terraform modules separate from environment-specific composition. Use Terragrunt where its orchestration and dependency handling solve a real need; document the units, dependencies and deployment order.
- Record supported Terraform, Terragrunt and provider versions. Use deliberate version constraints, review upgrades, and commit Terraform provider lock files for deployed root configurations. Pin remote module sources to reviewed versions or immutable revisions.
- Consider [Azure Verified Modules](https://github.com/Azure/Azure-Verified-Modules) where they meet the requirement. Check module maturity, version, behaviour and licensing rather than assuming every module is suitable.

## State and access

- Store state remotely in a secured backend with appropriate locking, access control, recovery and retention. Use separate state and permissions for environments and workloads as appropriate; test recovery and migration procedures.
- Terraform state, plan files and JSON exports can contain secrets even when values are marked sensitive. Do not commit or publish them. Limit access and retention; `.gitignore` is only a safeguard, not a secrets scanner.
- Prefer short-lived federated identities for CI where supported, with least-privilege Azure roles and environment-scoped access. Keep credentials out of configuration, command arguments, logs and examples.

## Validation and deployment

- Run formatting and validation for the relevant Terraform roots and Terragrunt configuration, plus a suitable IaC security scanner. Record the exact commands and tool versions in each project; account for module downloads and backend setup.
- Review a plan for the correct subscription, environment, state and source revision before deployment. An approved plan can become stale; generate and approve a new one if material inputs or state change. Restrict plan artefact access. Apply or destroy only with the required authorisation.
- Use Azure Policy for agreed deployed-resource guardrails and exceptions. For Bicep or ARM projects, PSRule for Azure can check templates before deployment. Its [Terraform plan expansion](https://github.com/Azure/PSRule.Rules.Azure/blob/main/docs/using-terraform.md) is experimental and currently supports AzAPI resources, not AzureRM resources; it is not a complete Terraform security gate. Confirm current support before adopting it.
- Consider [Azure Governed Pipelines](https://github.com/Azure/AzureGovernedPipelines) as a reference for Azure Pipelines. Its README describes the project as in development and GitHub Actions support as future work; do not assume it is a ready-made GitHub Actions control.

## References

- [Terraform AzureRM provider](https://github.com/hashicorp/terraform-provider-azurerm) and [Terraform Azure storage backend](https://developer.hashicorp.com/terraform/language/settings/backends/azurerm).
- [Terragrunt documentation](https://docs.terragrunt.com/), [Azure Policy](https://github.com/Azure/azure-policy) and [PSRule for Azure](https://github.com/Azure/PSRule.Rules.Azure).
