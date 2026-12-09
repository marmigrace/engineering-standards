# Azure workload security baseline

A security baseline for small Azure workloads, such as personal labs, demos and reference implementations, that must stay inside a tight monthly budget. It applies the Microsoft cloud security benchmark proportionately: identity first, then data, then network, and only the paid controls the budget allows.

**Baseline controls:** [BL-31](../baseline/index.md#bl-31-keyless-cloud-sign-in) (keyless CI sign-in), [BL-32](../baseline/index.md#bl-32-budget-before-deployment) (budget) and [BL-36](../baseline/index.md#bl-36-workload-security-baseline) (this page, checked in review). For Terraform layout and state, see [Terraform on Azure](terraform-azure.md).

## Identity: no static secrets

- Use managed identities for Azure-to-Azure access and GitHub OpenID Connect (workload identity federation) for CI. No client secrets in GitHub.
- Turn off key-based access where the service supports Entra ID: `shared_access_key_enabled = false` on storage accounts, and disable local (key) authentication on Cosmos DB, Service Bus, Event Hubs and Azure AI services; each `azurerm` resource names the argument differently. Check the client libraries you use support Entra ID first.
- Grant data-plane roles (for example Storage Blob Data Reader) at the narrowest scope. Keep no standing Owner role on the account you use day to day.
- Protect the Entra ID and GitHub accounts that can change the workload with phishing-resistant MFA (passkeys or FIDO2 keys).

## Secrets that remain

- Keep them in Key Vault with the Azure RBAC permission model (`rbac_authorization_enabled`, formerly `enable_rbac_authorization`, in `azurerm`), not access policies. Grant `Key Vault Secrets User` to the identity that reads a secret.
- Soft delete is always on. Enable purge protection for vaults that hold anything you cannot recreate; it cannot be disabled by anyone once on, and it blocks reuse of the vault name until the retention period ends ([Key Vault recovery](https://learn.microsoft.com/azure/key-vault/general/key-vault-recovery)). Leave it off on throwaway labs. With it off, the `azurerm` provider purges a destroyed vault by default (`purge_soft_delete_on_destroy` in the `key_vault` block of `features`, see the [features block guide](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/guides/features-block)), so the name can be reused; otherwise add a unique suffix to the name.

## Network on a small budget

Private endpoints, NAT gateways and Azure Firewall are billed by the hour whether or not traffic flows. A private endpoint costs about US$0.01 an hour, roughly US$7.30 a month each, before data processing and a private DNS zone ([Private Link pricing](https://azure.microsoft.com/pricing/details/private-link/), checked 2026-12-09), so one endpoint can use more than half of a small monthly budget; price it in your own currency first. A NAT gateway or firewall can exceed a whole small budget within days to weeks. So:

- Default to Entra ID authentication plus the service firewall (IP allow-list or service endpoints).
- Use private endpoints for short-lived demonstrations that are destroyed with the rest of the stack, or when the workload genuinely needs them, and price them first.
- Never leave hourly network resources running unattended; tear down with `terraform destroy` and keep budget alerts (BL-33) at roughly half and most of the limit.

## Posture and policy

- Keep Microsoft Defender for Cloud on **Foundational CSPM** (free). It scores the subscription against the Microsoft cloud security benchmark. Do not enable paid Defender plans (Servers, Containers, Storage, Databases, Key Vault, AI services) on a budget subscription unless you have priced them.
- Assign free built-in Azure Policy definitions at subscription scope: secure transfer (HTTPS only) for storage, minimum TLS 1.2, no anonymous blob access, and allowed locations (for example `australiaeast` and `australiasoutheast`). Start with `Audit`, then `Deny` once the workload passes.

## Logging within the free allowances

- The Activity log is kept for 90 days at no cost; send it to a workspace only if you need longer.
- Log Analytics includes a free monthly ingestion allowance per billing account, and 31 days of Analytics retention is included in the ingestion price ([retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)). Set a daily cap on lab workspaces; it does not cover Auxiliary tables ([daily cap](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap)). See [observability](observability.md#keep-telemetry-within-budget) for sampling.

## Scan infrastructure code before apply

Run an IaC scanner in the [BL-04](../baseline/index.md#bl-04-one-check-command) check command so findings appear before `terraform apply`:

```sh
checkov -d . --framework terraform --compact --quiet
# or
trivy config --severity HIGH,CRITICAL --exit-code 1 .
```

Pin the scanner: a pip version for Checkov, or a release binary checked against its SHA-256. Pin any scanner Action to a full commit SHA ([BL-08](../baseline/index.md#bl-08-actions-pinned-to-shas)); see [containers](containers.md#pin-everything-by-digest-or-sha) for why. Use `conftest` (Open Policy Agent) only for rules the scanners cannot express.

## Australian frameworks, proportionately

ASD designed the Essential Eight to protect organisations' internet-connected information technology networks, and says its principles may be applied to other environments ([maturity model FAQ](https://www.cyber.gov.au/publication/essential-eight-maturity-model-faq)). We found no ASD mapping for cloud-only personal workloads (checked 2026-12-09), so the mapping below is engineering judgement, not an ASD position.

| Essential Eight strategy | For a cloud-only workload |
| --- | --- |
| Multi-factor authentication | Phishing-resistant MFA on Entra ID and GitHub |
| Patch applications and operating systems | Managed PaaS runtimes, Dependabot ([BL-10](../baseline/index.md#bl-10-automated-dependency-updates)) and supported runtimes ([BL-28](../baseline/index.md#bl-28-supported-runtimes)) |
| Restrict administrative privileges | No standing Owner; least-privilege RBAC; OIDC for CI |
| Regular backups | [Resilience and recovery](resilience-and-recovery.md) with a tested restore |
| Application control, Office macros, user application hardening | Apply to your workstation, not to Azure PaaS |

Use the ISM as a reference catalogue when a workload needs a specific control; do not claim ISM compliance for a personal workload.

## Sources

Read on 2026-12-09, Microsoft pages through Microsoft Learn.

- [Microsoft cloud security benchmark](https://learn.microsoft.com/en-us/security/benchmark/azure/introduction) and the [Azure Well-Architected Framework security pillar](https://learn.microsoft.com/en-us/azure/well-architected/security/).
- [Defender for Cloud: Foundational CSPM](https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-cloud-security-posture-management) (free) and [Key Vault RBAC](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide).
- [Azure Monitor Logs cost calculations](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs) and [Activity log retention](https://learn.microsoft.com/en-us/azure/azure-monitor/platform/activity-log).
- ASD [Essential Eight maturity model](https://www.cyber.gov.au/resources-business-and-government/essential-cyber-security/essential-eight/essential-eight-maturity-model) and [Information Security Manual](https://www.cyber.gov.au/resources-business-and-government/essential-cyber-security/ism).
- [Checkov](https://github.com/bridgecrewio/checkov) and [Trivy](https://github.com/aquasecurity/trivy) (Apache 2.0).
