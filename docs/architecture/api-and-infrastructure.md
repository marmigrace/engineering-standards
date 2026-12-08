# API and infrastructure design

These are recommended practices where the project has APIs or infrastructure as code. They do not mandate a particular framework, cloud or tool for every repository.

## APIs

- Treat an interface as a contract for its consumers, not a description of internal implementation. Define the intended behaviour, errors, authentication and compatibility expectations before or alongside implementation.
- Review contracts with consumers where practical. Validate the agreed schema and important error and compatibility cases with automated checks when tooling is available.
- Document ownership, versions, breaking changes and migration paths. Avoid exposing secrets or sensitive data in examples.
- When generating API clients, review the generator's support, language coverage and compatibility with the contract. [AutoRest](https://github.com/Azure/autorest) is deprecated; its maintainers recommend evaluating [TypeSpec](https://github.com/microsoft/typespec) for new work. It is not necessarily a drop-in replacement, so assess and test migrations before changing existing clients.

## Infrastructure as code

- Keep infrastructure definitions, reviews and relevant tests in version control. Separate reusable modules from environment-specific composition where it helps clarity and safety.
- Document module inputs, outputs, prerequisites, examples and supported versions. Where the team uses Terraform or Bicep, consider Azure Verified Modules and established tools appropriate to that stack; do not assume every module must follow AVM naming.
- Use a deliberate dependency and provider version strategy, commit lockfiles where supported, and review updates. Version constraints differ between reusable modules and deployed configurations; do not impose one pinning rule on all cases.
- Format and validate changes automatically where practical. Review deployment plans before applying, protect state and credentials, and use least privilege. Do not apply or destroy infrastructure without the required authorisation.
- Use [Azure Quickstart Templates](https://github.com/Azure/azure-quickstart-templates) as examples for ARM and Bicep, not as pre-approved production deployments. Review the sample's permissions, networking, costs, dependencies and current support before adapting it; validate it against the project's controls.

For Azure deployments using Terraform and Terragrunt, see [Terraform and Terragrunt on Azure](../cloud/terraform-azure.md).

Sources: [Zalando's API guidelines](https://github.com/zalando/restful-api-guidelines), [Azure Verified Modules](https://github.com/Azure/Azure-Verified-Modules), and [Terraform best practices](https://github.com/antonbabenko/terraform-best-practices). These are references, not a claim that every rule in them applies here.
