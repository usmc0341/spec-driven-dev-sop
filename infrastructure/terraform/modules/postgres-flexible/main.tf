# =============================================================================
# PostgreSQL Flexible Server Module
# =============================================================================
# Provisions an Azure Database for PostgreSQL Flexible Server with security,
# backup, networking, and observability defaults enforced by policy.
#
# Resources created:
#   - PostgreSQL Flexible Server (with encryption at rest, backup retention)
#   - Private Endpoint (for network-isolated access)
#   - Private DNS Zone Virtual Network Link (for private endpoint resolution)
#   - Diagnostic Settings (sends server logs to Log Analytics)
#
# Assumptions:
#   - A resource group and Log Analytics Workspace already exist
#   - For production: geo-redundant backup is enforced
#   - For production: private endpoint is required (public access disabled)
#   - Admin credentials are passed as variables (store the password in Key Vault
#     and reference it; never hard-code in tfvars)
#
# Usage:
#
#   module "postgres" {
#     source                     = "../modules/postgres-flexible"
#     project                    = "myapp"
#     environment                = "prod"
#     resource_group_name        = module.resource_group.resource_group_name
#     location                   = "eastus"
#     log_analytics_workspace_id = module.resource_group.log_analytics_workspace_id
#     owner                      = "backend-team"
#     cost_center                = "eng-platform"
#     admin_username             = "pgadmin"
#     administrator_password     = var.db_password  # From Key Vault or secret
#     sku_name                   = "GP_Standard_D2s_v3"
#     storage_mb                 = 65536
#     subnet_id                  = module.network.db_subnet_id
#     private_dns_zone_id        = module.network.postgres_dns_zone_id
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
# PostgreSQL Flexible Server
# -----------------------------------------------------------------------------

resource "azurerm_postgresql_flexible_server" "main" {
  name                = "${var.project}-${var.environment}-db"
  resource_group_name = var.resource_group_name
  location            = var.location

  administrator_login    = var.admin_username
  administrator_password = var.administrator_password

  sku_name   = var.sku_name
  version    = var.postgresql_version
  storage_mb = var.storage_mb
  zone       = var.availability_zone

  # Backup configuration
  backup_retention_days        = var.backup_retention_days
  geo_redundant_backup_enabled = var.geo_redundant_backup

  # Network: when using private endpoint, public access must be disabled
  public_network_access_enabled = var.environment == "prod" ? false : var.public_network_access

  # Storage encryption at rest uses platform-managed keys by default.
  # For customer-managed keys, see infrastructure/security/encryption-requirements.md

  tags = module.tags.tags

  lifecycle {
    precondition {
      condition     = var.backup_retention_days >= 7
      error_message = "Backup retention must be at least 7 days per organizational policy."
    }

    precondition {
      condition     = var.environment != "prod" || var.geo_redundant_backup == true
      error_message = "Production databases must have geo-redundant backup enabled."
    }

    precondition {
      condition     = var.environment != "prod" || var.subnet_id != null
      error_message = "Production databases must use a private endpoint (subnet_id is required)."
    }

    prevent_destroy = true
  }
}

# -----------------------------------------------------------------------------
# Private Endpoint (when subnet is provided)
# -----------------------------------------------------------------------------

resource "azurerm_private_endpoint" "postgres" {
  count = var.subnet_id != null ? 1 : 0

  name                = "${var.project}-${var.environment}-pe-db"
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.subnet_id

  private_service_connection {
    name                           = "${var.project}-${var.environment}-psc-db"
    private_connection_resource_id = azurerm_postgresql_flexible_server.main.id
    is_manual_connection           = false
    subresource_names              = ["postgresqlServer"]
  }

  dynamic "private_dns_zone_group" {
    for_each = var.private_dns_zone_id != null ? [1] : []
    content {
      name                 = "default"
      private_dns_zone_ids = [var.private_dns_zone_id]
    }
  }

  tags = module.tags.tags
}

# -----------------------------------------------------------------------------
# Diagnostic Settings
# -----------------------------------------------------------------------------

resource "azurerm_monitor_diagnostic_setting" "postgres" {
  name                       = "${var.project}-${var.environment}-db-diag"
  target_resource_id         = azurerm_postgresql_flexible_server.main.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "PostgreSQLLogs"
  }

  enabled_log {
    category = "PostgreSQLFlexSessions"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}
