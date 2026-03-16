# =============================================================================
# Base Resource Group Module
# =============================================================================
# Provisions the foundational resource group for a project environment along
# with the mandatory observability and cost management resources.
#
# Resources created:
#   - Azure Resource Group (with enforced tags)
#   - Log Analytics Workspace (for centralized logging)
#   - Consumption Budget with email alert (default 80% threshold)
#
# Assumptions:
#   - The tagging policy module is sourced from ../../tagging/
#   - One resource group per project per environment
#   - Budget is scoped to the resource group
#
# Usage:
#
#   module "resource_group" {
#     source             = "../modules/base-resource-group"
#     project            = "myapp"
#     environment        = "prod"
#     location           = "eastus"
#     owner              = "backend-team"
#     cost_center        = "eng-platform"
#     managed_by         = "terraform"
#     budget_amount      = 500
#     notification_email = "infra-alerts@example.com"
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
# Resource Group
# -----------------------------------------------------------------------------

resource "azurerm_resource_group" "main" {
  name     = "${var.project}-${var.environment}-rg"
  location = var.location
  tags     = module.tags.tags
}

# -----------------------------------------------------------------------------
# Log Analytics Workspace
# -----------------------------------------------------------------------------

resource "azurerm_log_analytics_workspace" "main" {
  name                = "${var.project}-${var.environment}-law"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  sku                 = "PerGB2018"
  retention_in_days   = var.log_retention_days
  tags                = module.tags.tags
}

# -----------------------------------------------------------------------------
# Budget Alert
# -----------------------------------------------------------------------------

resource "azurerm_consumption_budget_resource_group" "main" {
  name              = "${var.project}-${var.environment}-budget"
  resource_group_id = azurerm_resource_group.main.id

  amount     = var.budget_amount
  time_grain = "Monthly"

  time_period {
    start_date = formatdate("YYYY-MM-01'T'00:00:00Z", timestamp())
  }

  notification {
    enabled        = true
    threshold      = var.budget_threshold_percent
    operator       = "GreaterThanOrEqualTo"
    threshold_type = "Actual"

    contact_emails = [var.notification_email]
  }

  notification {
    enabled        = true
    threshold      = 100
    operator       = "GreaterThanOrEqualTo"
    threshold_type = "Forecasted"

    contact_emails = [var.notification_email]
  }

  lifecycle {
    ignore_changes = [time_period]
  }
}
