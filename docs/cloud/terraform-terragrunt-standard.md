# Terraform and Terragrunt code standard

How to name, lay out, version and check Terraform and Terragrunt code. Each rule has an ID and says how it is checked, so a review comment can cite `TF-04` and a linter configuration can map back to it. For state, identity and deployment practices, see [Terraform and Terragrunt on Azure](terraform-azure.md); for resource names inside Azure, see [Azure naming and tagging](azure-naming-and-tagging.md).

The rules adapt four public sources, listed under [Sources](#sources). Where the sources disagree, the rule says which one it follows and why. Examples use the `azurerm` provider.

**Checked by:** `fmt` is `terraform fmt -check -recursive`; `validate` is `terraform validate`; TFLint names a rule from the [Terraform ruleset](https://github.com/terraform-linters/tflint-ruleset-terraform/blob/main/docs/rules/README.md); BL-35 is the [baseline check](../baseline/index.md#bl-35-no-committed-state-and-pinned-module-sources); Review means a person checks it.

## Naming

| ID | Rule | Checked by |
| --- | --- | --- |
| TF-01 | Use `snake_case` (lowercase letters, digits and underscores) for every Terraform name: resources, data sources, variables, locals, outputs and module calls. Use hyphens only inside values that people read, such as Azure resource names, and not where the resource type forbids them: [storage account names](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules#microsoftstorage) allow only lowercase letters and digits. | TFLint `terraform_naming_convention` |
| TF-02 | Do not repeat the resource type, in full or in part, in the resource name. Use a singular, descriptive noun. | Review |
| TF-03 | Name a resource `this` when it is the only one of its type in the module, or when no more descriptive name fits. | Review |
| TF-04 | Name module repositories `terraform-<PROVIDER>-<NAME>`, with `<PROVIDER>` in lowercase, for example `terraform-azurerm-network`. `<NAME>` can contain hyphens. | Review |
| TF-05 | Name outputs `{name}_{type}_{attribute}`, where `{type}` drops the provider prefix, and use a plural name when the value is a list. Drop `this_` from the name. | Review |
| TF-06 | Give booleans positive names, such as `encryption_enabled`, never `encryption_disabled`. | Review |
| TF-07 | Put the unit in numeric names, such as `log_retention_days` or `ram_size_gb`. Where the provider already names the argument, keep its name (`azurerm` uses `disk_size_gb`). | Review |

```hcl
# Good: the address already says it is a storage account.
resource "azurerm_storage_account" "audit_logs" {}

# Bad: repeats the type (TF-02) and uses a hyphen (TF-01).
resource "azurerm_storage_account" "audit-logs-storage-account" {}

# The module's only resource group (TF-03).
resource "azurerm_resource_group" "this" {}

# {name}_{type}_{attribute} (TF-05).
output "audit_logs_storage_account_id" {}
```

Why `this` and not `main`: the community guide uses `this`; the archived AWS guide uses `main`. Either works; one name across all repositories is what matters, so this standard uses `this`. An existing codebase that uses `main` throughout can record that as a project exception.

## File layout

| ID | Rule | Checked by |
| --- | --- | --- |
| TF-10 | Every module uses the same file names: `main.tf` (resources and data sources), `variables.tf`, `outputs.tf`, `locals.tf` (locals used across files), `providers.tf` (provider blocks), `terraform.tf` (`required_version` and `required_providers`) and `backend.tf` (backend configuration). Omit a file that would be empty. | TFLint `terraform_standard_module_structure` (variables and outputs); Review |
| TF-11 | Sort variable blocks in `variables.tf` and output blocks in `outputs.tf` alphabetically. | Review |
| TF-12 | Only root modules configure providers and backends. A reusable module declares `required_providers` with a minimum version but no `provider` or `backend` block. | Review |
| TF-13 | Split `main.tf` by logical group (`network.tf`, `storage.tf`) only when it is hard to navigate. A reader must still be able to guess which file holds a resource. | Review |
| TF-14 | Keep local child modules in `modules/<module_name>/` and examples in `examples/`. | Review |
| TF-15 | Use `#` for comments, not `//` or `/* */`. | TFLint `terraform_comment_syntax` |

The archived AWS guide puts `required_providers` in `versions.tf`. This standard follows the HashiCorp style guide's `terraform.tf`; rename an existing `versions.tf` when you next change it.

## Block layout

| ID | Rule | Checked by |
| --- | --- | --- |
| TF-20 | Format with `terraform fmt` and commit the result. | `fmt` |
| TF-21 | In a resource, put `count` or `for_each` first, followed by a blank line; then plain arguments; then nested blocks; then `tags`, `depends_on` and `lifecycle`, in that order, each separated by one blank line. | Review |
| TF-22 | For a conditional resource, use a boolean variable in `count` (`var.x_enabled ? 1 : 0`) rather than `length(...)`. Prefer `for_each` over `count` when instances differ by more than an index. | Review |

```hcl
resource "azurerm_storage_account" "audit_logs" {
  count = var.audit_logs_enabled ? 1 : 0

  name                     = var.storage_account_name
  resource_group_name      = azurerm_resource_group.this.name
  location                 = azurerm_resource_group.this.location
  account_tier             = "Standard"
  account_replication_type = "ZRS"
  min_tls_version          = "TLS1_2"

  blob_properties {
    delete_retention_policy {
      days = var.blob_retention_days
    }
  }

  tags = var.tags

  depends_on = [azurerm_role_assignment.deployer]

  lifecycle {
    prevent_destroy = true
  }
}
```

The HashiCorp style guide places `lifecycle` before `depends_on` and does not mention `tags`; the community guide puts `tags` last among the real arguments, then `depends_on`, then `lifecycle`. This standard follows the community guide, because `tags` is the argument most often added later and reviewers look for it in one place.

## Variables and outputs

| ID | Rule | Checked by |
| --- | --- | --- |
| TF-30 | Every variable has a `type` and a `description`. | TFLint `terraform_typed_variables`, `terraform_documented_variables` |
| TF-31 | Order variable arguments: `type`, `description`, `default`, `nullable`, `sensitive`, then `validation` blocks. | Review |
| TF-32 | Set `nullable = false` on a variable that must never be null, so a caller who passes `null` gets the default instead. | Review |
| TF-33 | Expose only what varies. Give a default for values that do not change between environments, such as a retention period. Give no default for values that do, such as a subscription ID, so the caller must set them. Use a local for a constant that callers should not change. | Review |
| TF-34 | Use plural names for `list` and `map` variables. Prefer simple types; use `object({...})` only when each key needs its own constraint. | Review |
| TF-35 | Every output has a `description`. Order output arguments: `type` (where your minimum Terraform version supports it), `description`, `value`, `sensitive`. | TFLint `terraform_documented_outputs`; Review |
| TF-36 | Output a resource attribute, never an input variable passed straight through, so Terraform keeps the dependency between the module's resources and its callers. Give every resource in a shared module at least one output. | Review |
| TF-37 | Mark secrets `sensitive = true`, and remember that the value is still stored in state in plain text. Remove variables, locals and data sources that nothing uses. | TFLint `terraform_unused_declarations`; Review |

```hcl
variable "blob_retention_days" {
  type        = number
  description = "Days to keep deleted blobs before they are purged."
  default     = 30
  nullable    = false

  validation {
    condition     = var.blob_retention_days >= 7 && var.blob_retention_days <= 365
    error_message = "blob_retention_days must be between 7 and 365."
  }
}

variable "subscription_id" {
  type        = string
  description = "Subscription to deploy into. Set per environment; no default."
}

output "audit_logs_storage_account_id" {
  description = "Resource ID of the audit log storage account."
  value       = azurerm_storage_account.audit_logs[0].id
}
```

The community guide orders `description` before `type`; this standard follows the HashiCorp style guide, which puts `type` first. `terraform fmt` accepts either.

## Versions and module sources

| ID | Rule | Checked by |
| --- | --- | --- |
| TF-40 | Set `required_version` and a version constraint for every provider in `required_providers`. Commit `.terraform.lock.hcl` for root configurations. | TFLint `terraform_required_version`, `terraform_required_providers`; [BL-30](../baseline/index.md#bl-30-infrastructure-as-code) |
| TF-41 | Release your own modules with [semantic version](https://semver.org/) tags (`v1.2.0`) and protect those tags with a ruleset that blocks updates and deletion. Without that protection a Git tag can be moved, so it is not immutable. | Review |
| TF-42 | Pin every Git module source, in Terraform and in Terragrunt, with `?ref=`: a protected release tag for your own catalog, a full commit SHA with a version comment for a third-party module. Never use a branch. Pin registry modules with `version`. | BL-35 (Git sources); TFLint `terraform_module_pinned_source`, `terraform_module_version` |
| TF-43 | Never commit state (`*.tfstate`, `*.tfstate.backup`) or saved plan files (`*.tfplan`). | BL-35; `.gitignore` |

```hcl
# Your catalog: a protected release tag.
module "network" {
  source = "git::https://github.com/example-org/terraform-azurerm-network.git?ref=v1.4.0"
}

# A third-party module: a full commit SHA, with the tag it came from.
module "naming" {
  source = "git::https://github.com/example-org/terraform-azurerm-naming.git?ref=0123456789abcdef0123456789abcdef01234567" # v0.4.2
}
```

Pinning third-party code to a commit SHA follows the same reasoning as [BL-08](../baseline/index.md#bl-08-actions-pinned-to-shas) for GitHub Actions and Checkov's `CKV_TF_1`, which the archived AWS guide cites.

## Terragrunt

| ID | Rule | Checked by |
| --- | --- | --- |
| TG-01 | Keep reusable modules, units and stacks in a versioned catalog repository and deployments in a separate live repository. Each environment pins its own catalog version, so `v2.0.0` can run in non-production while production stays on `v1.4.0`. | Review |
| TG-02 | Lay out the catalog as `modules/` (plain Terraform modules), `units/` (one Terragrunt deployment of one module, a `terragrunt.hcl`), `stacks/` (units deployed together, a `terragrunt.stack.hcl`), `examples/` and `test/`. | Review |
| TG-03 | Lay out the live repository by subscription, region and environment. Put shared values in the folder they apply to (`subscription.hcl`, `region.hcl`, `env.hcl`) and read them from `root.hcl`, so each unit's `terragrunt.hcl` holds only what is specific to it. | Review |
| TG-04 | Name the shared root configuration `root.hcl`, not `terragrunt.hcl`, and include it with `find_in_parent_folders("root.hcl")`. | Review; Terragrunt strict control `root-terragrunt-hcl` |
| TG-05 | Pin catalog sources in `terraform { source = ... }` and `unit` and `stack` blocks with `?ref=`, as in TF-42. | BL-35 |
| TG-06 | Generate the provider and backend blocks once in `root.hcl`, with an Azure state key derived from the folder path (`path_relative_to_include()`). Use Entra ID (`use_azuread_auth = true`) rather than storage account keys for state access. | Review |
| TG-07 | Format Terragrunt files with `terragrunt hcl fmt --check` ([reference](https://docs.terragrunt.com/reference/cli/commands/hcl/fmt/), checked 2026-12-09). | Terragrunt |

```text
infrastructure-live/
├── root.hcl                      # provider, backend, catalog settings
├── non-prod/
│   ├── subscription.hcl          # subscription ID and name
│   └── australiaeast/
│       ├── region.hcl            # location = "australiaeast"
│       └── dev/
│           ├── env.hcl           # environment = "dev"
│           └── app-foundation/
│               └── terragrunt.stack.hcl
└── prod/
    ├── subscription.hcl
    └── australiaeast/
        └── ...
```

```hcl
# non-prod/australiaeast/dev/app-foundation/terragrunt.stack.hcl
unit "storage_account" {
  source = "git::https://github.com/example-org/infrastructure-catalog.git//units/azure/storage-account?ref=v2.0.0"
  path   = "storage-account"

  values = {
    name     = "examplestdev001"
    location = "australiaeast"
  }
}
```

Gruntwork's live example uses `account.hcl` and `region.hcl`, with one account per environment. On Azure the equivalent of an AWS account is a subscription; add `env.hcl` when a subscription holds more than one environment. The catalog example needs Terragrunt 1.2 or newer for `expansion` blocks and the `enabled` attribute; record the Terragrunt version a project supports.

## Checks in CI

Run these on every pull request that changes Terraform or Terragrunt files, before merge, and in `scripts/check.py` so a contributor can run the same commands locally:

1. `terraform fmt -check -recursive` and `terragrunt hcl fmt --check`.
2. `terraform init -backend=false` then `terraform validate` in each module and example. Validation does not need cloud credentials or state.
3. `tflint --init` then `tflint --recursive`, with the configuration below.
4. The baseline check, which covers BL-35.

```hcl
# .tflint.hcl
plugin "terraform" {
  enabled = true
  preset  = "all"
}

plugin "azurerm" {
  enabled = true
  version = "0.33.0"
  source  = "github.com/terraform-linters/tflint-ruleset-azurerm"
}
```

`preset = "all"` turns on the naming, documentation and module structure rules mapped above, which the `recommended` preset leaves off. The `azurerm` ruleset finds invalid values, such as unknown VM sizes, that `terraform validate` cannot. Check the current ruleset version before you copy this.

Keep Actions minutes low: run these jobs only when `**/*.tf`, `**/*.hcl` or `.tflint.hcl` change (a `paths` filter), cache the TFLint plugin folder, and do not run `plan` against cloud state on every push. Planning and applying follow [BL-33](../baseline/index.md#bl-33-reviewed-plans-gated-applies).

## Sources

Each was read on 2026-12-09, repositories by `git clone` and pages through Firecrawl.

- [HashiCorp Terraform style guide](https://developer.hashicorp.com/terraform/language/style) and [output block reference](https://developer.hashicorp.com/terraform/language/block/output): file names, argument order, `type` and `description` on variables and outputs, version pinning, `terraform-<PROVIDER>-<NAME>`, `.gitignore`.
- [antonbabenko/terraform-best-practices](https://github.com/antonbabenko/terraform-best-practices) (Apache 2.0): snake_case, no repeated type, `this`, `tags`/`depends_on`/`lifecycle` placement, positive booleans, `nullable = false`, `{name}_{type}_{attribute}` outputs.
- [aws-samples/aws-terraform-best-practices](https://github.com/aws-samples/aws-terraform-best-practices) (CC BY-SA 4.0, archived; AWS now points to its [Prescriptive Guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/introduction.html)): units in numeric names, defaults only for environment-independent values, outputs from resource attributes, commit SHA pinning for public modules.
- [gruntwork-io/terragrunt-infrastructure-catalog-example](https://github.com/gruntwork-io/terragrunt-infrastructure-catalog-example) and [terragrunt-infrastructure-live-stacks-example](https://github.com/gruntwork-io/terragrunt-infrastructure-live-stacks-example): `modules/`, `units/`, `stacks/`, `examples/`, `test/`; `account.hcl` and `region.hcl`; Azure units and an `azurerm` backend with Entra ID.
- [Terragrunt: migrating from root terragrunt.hcl](https://docs.terragrunt.com/migrate/migrating-from-root-terragrunt-hcl/): `root.hcl` naming.
- [TFLint Terraform ruleset](https://github.com/terraform-linters/tflint-ruleset-terraform) and [azurerm ruleset](https://github.com/terraform-linters/tflint-ruleset-azurerm): rule names and presets.
