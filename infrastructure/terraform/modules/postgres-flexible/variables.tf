# =============================================================================
# PostgreSQL Flexible Server Module -- Input Variables
# =============================================================================

# -----------------------------------------------------------------------------
# Required Tag Values
# -----------------------------------------------------------------------------

variable "project" {
  type        = string
  description = "Short name of the project or product. Used in resource names and tags."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,18}[a-z0-9])?$", var.project))
    error_message = "project must be lowercase alphanumeric with hyphens, 2-20 chars."
  }
}

variable "environment" {
  type        = string
  description = "Deployment stage. Controls backup policy, network isolation, and geo-redundancy enforcement."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "owner" {
  type        = string
  description = "Team or individual responsible for this database server."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.owner))
    error_message = "owner must be lowercase alphanumeric with hyphens, max 63 chars."
  }
}

variable "cost_center" {
  type        = string
  description = "Finance cost-center code for billing allocation."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.cost_center))
    error_message = "cost_center must be lowercase alphanumeric with hyphens, max 63 chars."
  }
}

variable "managed_by" {
  type        = string
  description = "IaC tool managing this resource."
  default     = "terraform"

  validation {
    condition     = contains(["terraform", "bicep", "pulumi", "manual"], var.managed_by)
    error_message = "managed_by must be one of: terraform, bicep, pulumi, manual."
  }
}

# -----------------------------------------------------------------------------
# Resource Configuration
# -----------------------------------------------------------------------------

variable "resource_group_name" {
  type        = string
  description = "Name of the existing resource group where the PostgreSQL server will be created."
}

variable "location" {
  type        = string
  description = "Azure region for the PostgreSQL server. Must match the resource group location."
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Azure resource ID of the Log Analytics Workspace for diagnostic log ingestion."
}

# -----------------------------------------------------------------------------
# Server Configuration
# -----------------------------------------------------------------------------

variable "sku_name" {
  type        = string
  description = "Azure PostgreSQL Flexible Server SKU defining compute tier and size. Examples: B_Standard_B1ms (burstable dev), GP_Standard_D2s_v3 (general purpose), MO_Standard_E4s_v3 (memory optimized)."
  default     = "B_Standard_B1ms"
}

variable "postgresql_version" {
  type        = string
  description = "PostgreSQL major version. Use the latest stable version unless application compatibility requires otherwise."
  default     = "16"

  validation {
    condition     = contains(["13", "14", "15", "16"], var.postgresql_version)
    error_message = "postgresql_version must be one of: 13, 14, 15, 16."
  }
}

variable "storage_mb" {
  type        = number
  description = "Storage size in megabytes for the PostgreSQL server. Minimum 32768 (32 GB). Cannot be decreased after creation."
  default     = 32768

  validation {
    condition     = var.storage_mb >= 32768
    error_message = "storage_mb must be at least 32768 (32 GB)."
  }
}

variable "availability_zone" {
  type        = string
  description = "Availability zone for the server (1, 2, or 3). Set to null for no zone preference."
  default     = null
}

# -----------------------------------------------------------------------------
# Backup Configuration
# -----------------------------------------------------------------------------

variable "backup_retention_days" {
  type        = number
  description = "Number of days to retain database backups. Organizational minimum is 7 days. Recommended: 7 for dev, 14 for staging, 35 for prod."
  default     = 7

  validation {
    condition     = var.backup_retention_days >= 7 && var.backup_retention_days <= 35
    error_message = "backup_retention_days must be between 7 and 35."
  }
}

variable "geo_redundant_backup" {
  type        = bool
  description = "Enable geo-redundant backup. Enforced as true for production environments. Stores backup copies in the Azure paired region."
  default     = false
}

# -----------------------------------------------------------------------------
# Authentication
# -----------------------------------------------------------------------------

variable "admin_username" {
  type        = string
  description = "Administrator login name for the PostgreSQL server. Cannot be 'admin', 'azure_superuser', 'root', or other reserved names."

  validation {
    condition     = !contains(["admin", "azure_superuser", "root", "postgres", "azure_pg_admin"], var.admin_username)
    error_message = "admin_username cannot be a reserved PostgreSQL username (admin, azure_superuser, root, postgres, azure_pg_admin)."
  }
}

variable "administrator_password" {
  type        = string
  description = "Administrator password for the PostgreSQL server. Must be at least 8 characters with a mix of uppercase, lowercase, and digits. Source this from Key Vault; never hard-code."
  sensitive   = true

  validation {
    condition     = length(var.administrator_password) >= 8
    error_message = "administrator_password must be at least 8 characters."
  }
}

# -----------------------------------------------------------------------------
# Networking
# -----------------------------------------------------------------------------

variable "subnet_id" {
  type        = string
  description = "Azure resource ID of the subnet for private endpoint connectivity. Required for production. Set to null to skip private endpoint creation (dev only)."
  default     = null
}

variable "private_dns_zone_id" {
  type        = string
  description = "Azure resource ID of the private DNS zone for PostgreSQL (e.g., privatelink.postgres.database.azure.com). Required when subnet_id is provided."
  default     = null
}

variable "public_network_access" {
  type        = bool
  description = "Allow public network access. Forced to false for production regardless of this value. Only applicable to dev/staging."
  default     = false
}
