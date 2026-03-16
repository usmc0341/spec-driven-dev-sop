---
title: Resource Naming Conventions
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-cloud-resources
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# Resource Naming Conventions

## Purpose

Consistent naming removes guesswork from every operational task -- log searches,
incident triage, cost analysis, access reviews, and deployment verification. When you
see a resource name, you should immediately know which project owns it, which
environment it belongs to, and what role it plays.

---

## Base Pattern

```
{project}-{environment}-{service-or-resource-type}
```

| Segment          | Description                                             | Rules                                                |
| ---------------- | ------------------------------------------------------- | ---------------------------------------------------- |
| `project`        | Short name of the product or project                    | Lowercase, hyphens, max 20 chars                     |
| `environment`    | Deployment stage                                        | Enum: `dev`, `staging`, `prod`                       |
| `service-or-resource-type` | Suffix identifying the resource kind or service name | See resource-specific suffixes below          |

### Examples

```
myapp-prod-rg
myapp-staging-cae
myapp-dev-api
myapp-prod-db
myapp-prod-kv
```

---

## Resource-Specific Suffixes

Each Azure resource type (or equivalent in other clouds) uses a standardized suffix.
This table is the authoritative reference.

| Resource Type                   | Suffix Pattern              | Full Example                          | Character Budget Notes         |
| ------------------------------- | --------------------------- | ------------------------------------- | ------------------------------ |
| Resource Group                  | `-rg`                       | `myapp-prod-rg`                       | Max 90 chars (Azure limit)     |
| Container App Environment       | `-cae`                      | `myapp-prod-cae`                      | Max 60 chars                   |
| Container App (per service)     | `-{service}`                | `myapp-prod-api`                      | Max 32 chars (Azure limit)     |
| PostgreSQL Flexible Server      | `-db`                       | `myapp-prod-db`                       | Max 63 chars, no consecutive hyphens |
| Key Vault                       | `-kv`                       | `myapp-prod-kv`                       | Max 24 chars (Azure limit)     |
| Log Analytics Workspace         | `-law`                      | `myapp-prod-law`                      | Max 63 chars                   |
| Application Insights            | `-ai`                       | `myapp-prod-ai`                       | Max 255 chars                  |
| Alert Rule (per service/cond.)  | `-{service}-{condition}`    | `myapp-prod-api-5xx`                  | Max 260 chars                  |
| Storage Account                 | `{project}{env}st`          | `myappprodst`                         | Max 24 chars, no hyphens       |
| Virtual Network                 | `-vnet`                     | `myapp-prod-vnet`                     | Max 64 chars                   |
| Subnet                          | `-snet-{purpose}`           | `myapp-prod-snet-apps`               | Max 80 chars                   |
| Private Endpoint                | `-pe-{target}`              | `myapp-prod-pe-db`                    | Max 80 chars                   |
| Managed Identity                | `-id-{purpose}`             | `myapp-prod-id-api`                   | Max 128 chars                  |
| Budget                          | `-budget`                   | `myapp-prod-budget`                   | Max 63 chars                   |
| Action Group                    | `-ag-{purpose}`             | `myapp-prod-ag-oncall`               | Max 260 chars                  |

### Special Cases

**Storage Accounts** cannot contain hyphens. Use concatenation without separators:
`{project}{env}st`. If the result exceeds 24 characters, truncate the project name
and append a short hash if needed for uniqueness.

**Key Vaults** have a strict 24-character limit. If `{project}-{env}-kv` exceeds 24
characters, abbreviate the project name. Document the abbreviation in the project's
infrastructure README.

---

## Character Limit Quick Reference

When constructing names, always verify against the most restrictive limit in the
chain:

| Constraint Source        | Limit      | Notes                                           |
| ------------------------ | ---------- | ----------------------------------------------- |
| Azure Key Vault name     | 24 chars   | Most restrictive Azure resource                  |
| Azure Container App name | 32 chars   | Includes the full name, not just suffix          |
| Kubernetes labels        | 63 chars   | Relevant if names are propagated to K8s labels   |
| Azure PostgreSQL name    | 63 chars   | Globally unique within Azure                     |
| Azure Resource Group     | 90 chars   | Rarely a concern                                 |
| DNS hostname segments    | 63 chars   | Applies when names become DNS entries            |

**Rule of thumb**: keep the full resource name under 63 characters unless the specific
resource type has a tighter limit (Key Vault, Storage Account, Container App).

---

## Why Consistent Naming Enables Log Correlation

### The Problem Without Conventions

When resources are named inconsistently (`my-app-production-database`,
`MyApp_Staging_API`, `app-kv-1`), every log query requires per-resource knowledge of
how it was named. Dashboards break when someone renames a resource. Alert rules target
the wrong resource after a deployment.

### How Naming Solves This

1. **Predictable log queries**: If you know the project is `myapp` and the environment
   is `prod`, you can construct the database resource name (`myapp-prod-db`) without
   looking it up. Log Analytics queries become templatable:

   ```kusto
   AzureDiagnostics
   | where Resource == "myapp-prod-db"
   | where Category == "PostgreSQLLogs"
   ```

2. **Cross-resource correlation**: A single query can pull logs from the API, database,
   and Key Vault for the same project and environment by filtering on the shared prefix:

   ```kusto
   AzureDiagnostics
   | where Resource startswith "myapp-prod"
   ```

3. **Alert rule targeting**: Alert rules reference resource names. Consistent naming
   means alert Terraform modules can construct target resource names from the same
   `project` and `environment` variables, without passing explicit resource IDs.

4. **Incident triage speed**: When an alert fires for `myapp-prod-api-5xx`, the on-call
   engineer immediately knows the project, environment, service, and condition without
   consulting a lookup table.

5. **Cost attribution**: Azure Cost Management can group by resource name prefix,
   complementing tag-based cost allocation.

---

## Naming in Terraform

All Terraform modules in this repository accept `project` and `environment` as input
variables and construct resource names internally using the base pattern. Callers
should never pass a raw resource name -- only the project and environment.

```hcl
module "resource_group" {
  source      = "../modules/base-resource-group"
  project     = var.project       # e.g., "myapp"
  environment = var.environment   # e.g., "prod"
  # The module internally names the resource group "myapp-prod-rg"
}
```

This ensures every resource provisioned through the standard modules follows naming
conventions automatically. Manual resource creation outside of Terraform must still
follow these conventions -- see `infrastructure/tagging/tagging-policy.md` for
enforcement of the `managed-by` tag that tracks this.

---

## Validation

Naming compliance is validated at two levels:

1. **Terraform module level**: Modules construct names from validated inputs. The
   `project` and `environment` variables include validation rules that reject values
   not matching `^[a-z0-9]([a-z0-9-]{0,18}[a-z0-9])?$` (project) and the environment
   enum.

2. **CI pipeline level**: A post-plan step can optionally scan the plan JSON for
   resource names that deviate from the pattern. This catches resources created outside
   of standard modules.

---

## References

- `infrastructure/tagging/tagging-policy.md` -- Tag requirements that complement naming
- `infrastructure/terraform/terraform-standards.md` -- Module structure standards
- `infrastructure/terraform/outputs-conventions.md` -- How module outputs expose names
