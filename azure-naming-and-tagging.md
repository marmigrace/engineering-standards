# Azure naming and tagging

**Status: proposed baseline.** Use this guidance when designing an Azure convention. The exact naming pattern, abbreviations, mandatory tag keys, allowed values and enforcement need an explicit owner decision before they are treated as organisation-wide requirements. Do not infer them from examples or from another organisation.

## Resource names

- Agree a consistent pattern that identifies the resource type, workload, environment, region and instance where useful. Keep it short enough for each resource type.
- Check the current Azure rules for each resource type: length, characters, uniqueness scope and whether a name can be changed differ. Choose names before deployment where renaming may require replacement.
- Use a maintained abbreviation and environment/region code list. Do not put secrets, personal information or sensitive business details in names.
- Example only: `rg-payments-dev-aue-001` might represent a development resource group. This is not an approved naming pattern or region code list.

## Tags

- Define a small, documented set of keys, meanings, owners and allowed values before enforcing it. Candidates include workload, environment, accountable owner and cost allocation. Decide which are mandatory for which resource types.
- Keep secrets, credentials and personal information out of tags. Check what is visible through billing, access and inventory tools.
- Check whether each resource supports tags and how tools handle case. Tags do not automatically inherit from a resource group or subscription; use an explicitly designed and tested policy or automation if inheritance is required.
- Apply tags through the deployment source where practical. Test policy effects and exemptions before enabling enforcement; document how exceptions are approved and reviewed.

## Azure Policy

Use the [Azure Policy built-ins and samples](https://github.com/Azure/azure-policy) to find existing controls before creating custom definitions. Define the requirement, resource scope, parameters, effect and responsible owner; inspect inherited assignments and potential impact on existing resources.

Start with an appropriate non-blocking assessment where feasible, review compliance results and coverage, then test enforcement in a representative non-production scope before wider rollout. Track approved exemptions, expiry and remediation ownership. Some effects require a managed identity and permissions; configure only the access needed and test remediation separately. Policy complements RBAC, pre-deployment checks and security review; it does not replace them.

## Sources

- Microsoft: [naming conventions](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming), [resource naming rules](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-name-rules) and [tagging](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging).
- The private [AI workspace's Azure standards history](https://github.com/marmigrace/aac-ai-workspace/tree/dev/architecture/shared/initiatives/azure-architecture-standards) is historical and was replaced by its current framework; it is not evidence that a naming or tagging scheme was approved here.
