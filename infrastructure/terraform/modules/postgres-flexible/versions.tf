# =============================================================================
# PostgreSQL Flexible Server Module -- Version Constraints
# =============================================================================

terraform {
  required_version = ">= 1.5.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.20.0" # [CUSTOMIZE: Pin to the exact version used across your organization]
    }
  }
}
