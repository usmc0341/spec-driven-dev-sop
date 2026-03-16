---
title: Terraform Standards
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-terraform-code
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# Terraform Standards

## Purpose

These standards ensure that all Terraform code in this organization is consistent,
reviewable, safe to apply, and maintainable by any team member. Every rule here exists
because its absence has caused real incidents or significant wasted time in
infrastructure management.

---

## Module Boundaries

### Each Logical Unit Gets Its Own Module

A module encapsulates a single logical unit of infrastructure. A "logical unit" is a
resource or tightly coupled set of resources that are always created, updated, and
destroyed together.

Good module boundaries:

- `base-resource-group` -- Resource group + Log Analytics Workspace + budget alert
- `container-app-env` -- Container Apps Environment + diagnostic settings
- `postgres-flexible` -- PostgreSQL Flexible Server + private endpoint + diagnostics
- `key-vault` -- Key Vault + network rules + diagnostics

Bad module boundaries:

- `everything` -- One module for all project infrastructure
- `networking-and-database` -- Unrelated resources coupled together
- `container-app-with-secrets-and-database` -- Too many concerns

### Reusable and Parameterized

Every module must be parameterized through input variables. Hard-coded values are
prohibited except for:

- Boolean flags that enforce security policy (e.g., `purge_protection_enabled = true`)
- Organizational constants documented in the module header

### Local Modules First

Use local modules (relative path source) before considering external registries.

```hcl
# Preferred: local module
module "resource_group" {
  source = "../modules/base-resource-group"
  # ...
}

# Only when no local module exists and the external module is vetted:
module "external" {
  source  = "registry.terraform.io/hashicorp/consul/aws"
  version = "0.12.0"  # Exact version pinned
}
```

External modules must be version-pinned to an exact version (no ranges) and reviewed
before adoption.

---

## State Management

### Remote State from Day One

**Never use local state.** Remote state must be configured before the first resource is
created. This is not negotiable -- local state files get lost, cannot be shared, and
do not support locking.

```hcl
# [CUSTOMIZE: Adjust backend to your provider -- azurerm, s3, gcs, etc.]
terraform {
  backend "azurerm" {
    resource_group_name  = "[CUSTOMIZE: state-rg-name]"
    storage_account_name = "[CUSTOMIZE: state-storage-account]"
    container_name       = "tfstate"
    key                  = "{project}-{environment}.tfstate"
  }
}
```

### Configured Before Resources

The backend configuration must be committed and applied (`terraform init`) before any
resource-creating code is added. The first PR for a new environment should contain only
the backend configuration and provider setup.

### Locking Enabled

State locking must be enabled. For Azure, this means using blob storage with lease
locking (default with azurerm backend). For AWS, this means a DynamoDB table alongside
S3. Verify locking is active by checking `terraform init` output for
"Successfully configured the backend" with locking confirmation.

---

## Workspace Strategy

Use **separate state files per environment**, not Terraform workspaces. Each
environment (`dev`, `staging`, `prod`) has its own root module directory or its own
backend key.

```
environments/
  dev/
    main.tf       # Calls shared modules with dev-specific variables
    backend.tf    # Points to dev state file
    terraform.tfvars
  staging/
    main.tf
    backend.tf
    terraform.tfvars
  prod/
    main.tf
    backend.tf
    terraform.tfvars
```

Rationale: Terraform workspaces share the same configuration and make it too easy to
accidentally apply prod changes from a dev context. Separate directories make the
environment explicit in every command.

---

## Provider Version Pinning

Pin providers to **exact versions**. No pessimistic constraints (`~>`), no ranges.

```hcl
terraform {
  required_version = ">= 1.5.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.20.0"  # Exact version, updated via dedicated PRs
    }
  }
}
```

Provider upgrades are performed as dedicated PRs with:

1. Changelog review for breaking changes.
2. `terraform plan` on dev environment first.
3. Successful apply on dev before merging to staging/prod.

---

## Required Files Per Module

Every module directory must contain these files:

| File            | Purpose                                                 |
| --------------- | ------------------------------------------------------- |
| `main.tf`       | Resource definitions                                    |
| `variables.tf`  | All input variable declarations with descriptions       |
| `outputs.tf`    | All output declarations with descriptions               |
| `versions.tf`   | Terraform version constraint and required providers     |

Optional but recommended:

| File            | Purpose                                                 |
| --------------- | ------------------------------------------------------- |
| `locals.tf`     | Complex local value computations (if main.tf is crowded)|
| `data.tf`       | Data source lookups (if more than two)                  |

Files that must **never** exist in a reusable module:

| File            | Reason                                                  |
| --------------- | ------------------------------------------------------- |
| `backend.tf`    | Only in root modules / environment directories          |
| `provider.tf`   | Providers are configured in root modules, not children  |
| `terraform.tfvars` | Variable values belong in the calling root module    |

---

## Formatting and Validation in CI

Every infrastructure PR must pass these checks before merge:

### terraform fmt

```bash
terraform fmt -check -recursive
```

Fails if any file is not formatted. Developers should run `terraform fmt` locally
before committing.

### terraform validate

```bash
terraform validate
```

Fails if any configuration is syntactically invalid or has type errors.

### CI Pipeline Example

```yaml
# [CUSTOMIZE: Adjust to your CI system]
infra-checks:
  steps:
    - name: Setup Terraform
      uses: hashicorp/setup-terraform@v3
      with:
        terraform_version: "1.5.7"  # [CUSTOMIZE: match your version]

    - name: Format Check
      run: terraform fmt -check -recursive

    - name: Initialize
      run: terraform init -backend=false

    - name: Validate
      run: terraform validate

    - name: Plan
      run: terraform plan -detailed-exitcode -out=tfplan
      env:
        ARM_CLIENT_ID: ${{ secrets.ARM_CLIENT_ID }}
        # [CUSTOMIZE: Add remaining auth env vars]
```

---

## Plan Review Before Apply

No `terraform apply` happens without a reviewed plan.

### For Pull Requests

1. `terraform plan` runs automatically on every PR that touches `infrastructure/`.
2. The plan output is posted as a PR comment (see
   `infrastructure/observability/drift-detection-pipeline.md`).
3. A team member reviews the plan diff and approves the PR.
4. Merge triggers apply (or apply is manual, depending on environment).

### For Production

Production applies require:

1. Successful plan on staging with the same module versions.
2. PR approval from at least **[CUSTOMIZE: 1 or 2]** reviewers.
3. Plan output reviewed for unexpected resource destruction or replacement.
4. Apply executed through CI, never from a developer's workstation.

### Dangerous Operations

If a plan shows any of the following, it requires additional review from
**[CUSTOMIZE: infra-lead or senior engineer]**:

- Resource destruction (`-` in plan output)
- Resource replacement (`-/+` or `~` with `forces replacement`)
- Changes to state backend configuration
- Provider version changes
- More than 20 resource changes in a single plan

---

## Module Documentation

Each module must include a comment header in `main.tf` with:

1. One-sentence description of what the module provisions.
2. List of resources created.
3. Any important assumptions or constraints.
4. Usage example.

Variable descriptions must be complete sentences that explain what the value controls,
not just repeat the variable name.

```hcl
# Bad
variable "sku_name" {
  description = "SKU name"
}

# Good
variable "sku_name" {
  description = "Azure PostgreSQL Flexible Server SKU defining compute tier and size (e.g., B_Standard_B1ms for burstable, GP_Standard_D2s_v3 for general purpose)."
}
```

---

## References

- `infrastructure/tagging/tagging-policy.md` -- Tag enforcement for all resources
- `infrastructure/tagging/naming-conventions.md` -- Resource naming patterns
- `infrastructure/terraform/outputs-conventions.md` -- Output standards
- `infrastructure/observability/drift-detection-pipeline.md` -- Plan-as-PR-comment workflow
