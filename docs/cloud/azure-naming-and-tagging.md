# Azure naming and tagging

**Status: adopted (December 2026).** Azure resources follow the Microsoft Cloud Adoption Framework (CAF) [naming convention](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming) and its official [resource abbreviations](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations), with the choices below. Where this page is silent, follow CAF.

## Resource names

**Pattern:** `<abbreviation>-<workload>-<environment>-<region>-<instance>`, lowercase, separated by hyphens, in that order.

| Component | Rule | Examples |
| --- | --- | --- |
| Abbreviation | The CAF abbreviation for the resource type, exactly as listed. Do not invent one; if CAF has none, record the one you use in the repository's decision records | `rg`, `vnet`, `kv`, `st`, `func`, `log` |
| Workload | Short name of the workload or project, constant for its life | `payments`, `notes` |
| Environment | One of the CAF values | `prod`, `dev`, `qa`, `stage`, `test` |
| Region | The Azure region name, as CAF's examples use it. Include it only when the workload runs in more than one region or the resource is regional by design, such as a virtual network | `australiaeast`, `australiasoutheast` |
| Instance | Three digits, only when more than one resource of the type shares the other components | `001`, `002` |

- Examples: `rg-payments-dev`, `kv-payments-prod`, `vnet-payments-prod-australiaeast-001`.
- **Names without hyphens.** Resources whose names cannot contain hyphens, such as storage accounts and container registries, drop the separators and keep the same order: `stpaymentsprod001`, `crpaymentsprod`. Check the length limit for each type in the [resource naming rules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-name-rules) before choosing a workload name.
- Names are permanent for most resource types, so put only what does not change in a name and everything else in tags.
- Never put secrets, personal information or confidential business details in names or tags: Microsoft does not treat them as customer data.

## Tags

Tag keys are lowercase (keys are case-insensitive, values are case-sensitive), and values use the casing shown. The keys come from the CAF [tagging strategy](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) examples.

| Key | Required | Meaning | Values |
| --- | --- | --- | --- |
| `app` | Yes | Workload, the same as in the name | `payments` |
| `env` | Yes | Environment | `prod`, `dev`, `qa`, `stage`, `test` |
| `opsteam` | Yes | Accountable owner: the person or team that is called | `marmigrace` |
| `costcenter` | Yes | Cost allocation: who pays; for a personal project, the project name | `payments` |
| `repo` | Yes | The repository that deploys it | `https://github.com/OWNER/NAME` |
| `criticality` | When it matters | Business criticality | `low`, `medium`, `mission-critical` |
| `confidentiality` | When it holds data | Data classification | `public`, `private` |

- Apply tags in the deployment source (Terraform), not by hand in the portal.
- Tags do not automatically inherit from a resource group or subscription. Use Azure Policy or Cost Management [tag inheritance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/enable-tag-inheritance) if you need it, and test it first.
- Check [tag support](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/tag-support) for each resource type; not every type takes tags.

## Azure Policy

Use the [Azure Policy built-ins and samples](https://github.com/Azure/azure-policy) to find existing controls before creating custom definitions. Define the requirement, resource scope, parameters, effect and responsible owner; inspect inherited assignments and potential impact on existing resources.

Start with an appropriate non-blocking assessment where feasible, review compliance results and coverage, then test enforcement in a representative non-production scope before wider rollout. Track approved exemptions, expiry and remediation ownership. Some effects require a managed identity and permissions; configure only the access needed and test remediation separately. Policy complements RBAC, pre-deployment checks and security review; it does not replace them.

## Sources

- Microsoft: [naming conventions](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming), [resource naming rules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-name-rules) and [tagging](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging).
