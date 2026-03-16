# =============================================================================
# Container App Environment Module
# =============================================================================
# Provisions an Azure Container Apps Environment with integrated logging,
# diagnostic settings, and security-default configuration.
#
# Resources created:
#   - Azure Container App Environment (with Log Analytics integration)
#   - Diagnostic Settings (sends environment logs to Log Analytics)
#
# Assumptions:
#   - A Log Analytics Workspace already exists (provisioned by base-resource-group)
#   - The resource group already exists
#   - Internal-only ingress is the default; set internal_only = false to allow
#     external traffic at the environment level
#
# Usage:
#
#   module "container_app_env" {
#     source                     = "../modules/container-app-env"
#     project                    = "myapp"
#     environment                = "prod"
#     resource_group_name        = module.resource_group.resource_group_name
#     location                   = "eastus"
#     log_analytics_workspace_id = module.resource_group.log_analytics_workspace_id
#     owner                      = "backend-team"
#     cost_center                = "eng-platform"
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
# Container App Environment
# -----------------------------------------------------------------------------

resource "azurerm_container_app_environment" "main" {
  name                       = "${var.project}-${var.environment}-cae"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  log_analytics_workspace_id = var.log_analytics_workspace_id

  # Internal-only by default: container apps in this environment are not
  # reachable from the public internet unless explicitly overridden.
  internal_load_balancer_enabled = var.internal_only

  # Infrastructure subnet for VNet integration (optional but recommended for prod)
  infrastructure_subnet_id = var.infrastructure_subnet_id

  tags = module.tags.tags

  lifecycle {
    precondition {
      condition     = var.environment != "prod" || var.internal_only == true
      error_message = "Production Container App Environments must use internal-only ingress. Set internal_only = true or use a non-production environment."
    }
  }
}

# -----------------------------------------------------------------------------
# Diagnostic Settings
# -----------------------------------------------------------------------------

resource "azurerm_monitor_diagnostic_setting" "container_app_env" {
  name                       = "${var.project}-${var.environment}-cae-diag"
  target_resource_id         = azurerm_container_app_environment.main.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "ContainerAppConsoleLogs"
  }

  enabled_log {
    category = "ContainerAppSystemLogs"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}
