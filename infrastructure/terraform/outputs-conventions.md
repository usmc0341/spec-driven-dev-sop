---
title: Terraform Output Conventions
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-terraform-modules
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# Terraform Output Conventions

## Purpose

Outputs are the public API of a Terraform module. Inconsistent outputs force callers
to read module internals to figure out what is available, leading to hard-coded IDs,
fragile references, and wasted time. These conventions ensure every module exposes a
predictable, documented interface.

---

## Universal Outputs

Every module that creates a primary resource must expose at minimum:

| Output Key        | Description                                            | Example Value                                    |
| ----------------- | ------------------------------------------------------ | ------------------------------------------------ |
| `resource_id`     | The Azure resource ID (or cloud-equivalent) of the primary resource | `/subscriptions/.../resourceGroups/myapp-prod-rg` |
| `resource_name`   | The name of the primary resource                       | `myapp-prod-rg`                                  |

If a module creates multiple primary resources of the same type, use a descriptive
prefix: `server_id`, `server_name`, `workspace_id`, `workspace_name`.

---

## Connection Module Outputs

Modules that provision resources other modules connect to (databases, messaging,
caches, Key Vaults) must expose connection information:

| Output Key            | When Required                                     | Notes                                           |
| --------------------- | ------------------------------------------------- | ----------------------------------------------- |
| `endpoint`            | Any resource with a network endpoint              | FQDN or URL, not IP address                     |
| `connection_string`   | Databases, storage, messaging                     | Full connection string ready for app consumption |
| `primary_key`         | Resources with key-based auth (if applicable)     | Mark as `sensitive = true`                       |

---

## Output Requirements

### Every Output Must Have a Description

Descriptions are mandatory. They must explain what the value is, not just echo the
output name.

```hcl
# Bad -- description repeats the name
output "resource_group_id" {
  description = "Resource group ID"
  value       = azurerm_resource_group.main.id
}

# Good -- description explains what it is and how to use it
output "resource_group_id" {
  description = "The Azure resource ID of the project resource group. Use this to scope child resources to this group."
  value       = azurerm_resource_group.main.id
}
```

### Sensitive Outputs Must Be Marked

Any output that contains a secret, key, password, or connection string with embedded
credentials must use `sensitive = true`.

```hcl
output "connection_string" {
  description = "PostgreSQL connection string including credentials. Use for application database configuration."
  value       = "postgresql://${var.admin_username}:${var.administrator_password}@${azurerm_postgresql_flexible_server.main.fqdn}:5432/postgres?sslmode=require"
  sensitive   = true
}

output "log_analytics_workspace_key" {
  description = "Primary shared key for the Log Analytics Workspace. Required by Container Apps Environment for log ingestion."
  value       = azurerm_log_analytics_workspace.main.primary_shared_key
  sensitive   = true
}
```

Terraform will redact sensitive outputs from CLI output and plan display. Callers can
still reference them in configuration.

### Use Module Output References, Not Hard-Coded IDs

Never hard-code a resource ID that another module outputs. Always reference the module
output.

```hcl
# Bad -- hard-coded resource ID
resource "azurerm_container_app_environment" "main" {
  log_analytics_workspace_id = "/subscriptions/xxx/resourceGroups/myapp-prod-rg/providers/..."
}

# Good -- module output reference
resource "azurerm_container_app_environment" "main" {
  log_analytics_workspace_id = module.resource_group.log_analytics_workspace_id
}
```

Hard-coded IDs break when the referenced resource is recreated, moved, or when
deploying to a different environment.

---

## Naming Patterns by Module Type

### Resource Group Modules

```hcl
output "resource_group_name" { }
output "resource_group_id" { }
output "log_analytics_workspace_id" { }
output "log_analytics_workspace_key" { sensitive = true }
```

### Database Modules

```hcl
output "server_id" { }
output "server_name" { }
output "fqdn" { }
output "connection_string" { sensitive = true }
```

### Container / Compute Modules

```hcl
output "container_app_environment_id" { }
output "container_app_environment_name" { }
output "default_domain" { }
```

### Secret / Key Management Modules

```hcl
output "key_vault_id" { }
output "key_vault_name" { }
output "key_vault_uri" { }
```

---

## Output Composition in Root Modules

Root modules (environment directories) should re-export relevant child module outputs
so that other systems (CI pipelines, other Terraform configurations) can consume them
without reaching into child module internals.

```hcl
# environments/prod/outputs.tf

output "resource_group_name" {
  description = "The production resource group name."
  value       = module.resource_group.resource_group_name
}

output "api_fqdn" {
  description = "The production API fully qualified domain name."
  value       = module.container_app_env.default_domain
}

output "database_connection_string" {
  description = "The production database connection string."
  value       = module.postgres.connection_string
  sensitive   = true
}
```

---

## Validation Checklist

Before merging a module PR, verify:

- [ ] Every created resource has at least `resource_id` and `resource_name` outputs
      (or equivalently named outputs for multi-resource modules).
- [ ] Connection resources expose `endpoint`, `connection_string`, or both.
- [ ] Every output has a non-trivial `description`.
- [ ] Sensitive outputs are marked `sensitive = true`.
- [ ] No hard-coded IDs appear in any module that references another module's resources.
- [ ] Root module re-exports outputs needed by CI or other configurations.

---

## References

- `infrastructure/terraform/terraform-standards.md` -- Module structure and file requirements
- `infrastructure/tagging/naming-conventions.md` -- How resource names are constructed
