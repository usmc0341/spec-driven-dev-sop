# =============================================================================
# Key Vault Module
# =============================================================================
# Provisions an Azure Key Vault with RBAC authorization, enforced soft delete,
# enforced purge protection, network default-deny rules, and diagnostic settings.
#
# Resources created:
#   - Azure Key Vault (RBAC auth, soft delete, purge protection)
#   - Diagnostic Settings (sends vault audit logs to Log Analytics)
#
# Security decisions (non-negotiable):
#   - Authorization: RBAC only. Access policies are disabled. This ensures all
#     secret/key/certificate access is governed by Azure IAM roles, which are
#     auditable and follow least-privilege patterns.
#   - Soft delete: Always enabled (Azure default since Feb 2025, enforced here).
#     Deleted vaults and secrets are recoverable for the retention period.
#   - Purge protection: Always enabled. Prevents permanent deletion of soft-deleted
#     items, even by administrators. Required for compliance.
#   - Network rules: Default deny. Allowed networks must be explicitly listed.
#
# Usage:
#
#   module "key_vault" {
#     source                     = "../modules/key-vault"
#     project                    = "myapp"
#     environment                = "prod"
#     resource_group_name        = module.resource_group.resource_group_name
#     location                   = "eastus"
#     log_analytics_workspace_id = module.resource_group.log_analytics_workspace_id
#     owner                      = "backend-team"
#     cost_center                = "eng-platform"
#     tenant_id                  = data.azurerm_client_config.current.tenant_id
#   }
#
# =============================================================================

# -----------------------------------------------------------------------------
# Tags
# -----------------------------------------------------------------------------

module "tags" {
  source      = "../../../tagging"
  project     = var.project
  environment = var.environment
  owner       = var.owner
  cost_center = var.cost_center
  managed_by  = var.managed_by
}

# -----------------------------------------------------------------------------
# Key Vault
# -----------------------------------------------------------------------------

resource "azurerm_key_vault" "main" {
  name                = "${var.project}-${var.environment}-kv"
  location            = var.location
  resource_group_name = var.resource_group_name
  tenant_id           = var.tenant_id

  sku_name = "standard"

  # RBAC authorization (not access policies)
  enable_rbac_authorization = true

  # Soft delete and purge protection -- enforced, not configurable.
  # These protect against accidental or malicious permanent deletion.
  soft_delete_retention_days = var.soft_delete_retention_days
  purge_protection_enabled   = true

  # Network rules: default deny
  network_acls {
    default_action             = "Deny"
    bypass                     = "AzureServices"
    ip_rules                   = var.allowed_ip_ranges
    virtual_network_subnet_ids = var.allowed_subnet_ids
  }

  # Public network access control
  public_network_access_enabled = var.environment == "prod" ? false : var.public_network_access

  tags = module.tags.tags

  lifecycle {
    # Purge protection and soft delete cannot be disabled after creation.
    # This prevents accidental configuration drift.
    prevent_destroy = true
  }
}

# -----------------------------------------------------------------------------
# Diagnostic Settings
# -----------------------------------------------------------------------------

resource "azurerm_monitor_diagnostic_setting" "key_vault" {
  name                       = "${var.project}-${var.environment}-kv-diag"
  target_resource_id         = azurerm_key_vault.main.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "AuditEvent"
  }

  enabled_log {
    category = "AzurePolicyEvaluationDetails"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}
