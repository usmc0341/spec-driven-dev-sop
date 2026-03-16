# =============================================================================
# Key Vault Module -- Input Variables
# =============================================================================

# -----------------------------------------------------------------------------
# Required Tag Values
# -----------------------------------------------------------------------------

variable "project" {
  type        = string
  description = "Short name of the project or product. Used in resource names and tags. Keep short -- Key Vault names have a 24-character limit."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,18}[a-z0-9])?$", var.project))
    error_message = "project must be lowercase alphanumeric with hyphens, 2-20 chars."
  }
}

variable "environment" {
  type        = string
  description = "Deployment stage. Controls network access defaults (production disables public access)."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "owner" {
  type        = string
  description = "Team or individual responsible for this Key Vault and its contents."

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
  description = "Name of the existing resource group where the Key Vault will be created."
}

variable "location" {
  type        = string
  description = "Azure region for the Key Vault. Must match the resource group location."
}

variable "tenant_id" {
  type        = string
  description = "Azure Active Directory tenant ID. The Key Vault will only accept authentication from identities in this tenant."
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Azure resource ID of the Log Analytics Workspace for diagnostic log ingestion (audit events, policy evaluations)."
}

# -----------------------------------------------------------------------------
# Soft Delete and Purge Protection
# -----------------------------------------------------------------------------

variable "soft_delete_retention_days" {
  type        = number
  description = "Number of days to retain soft-deleted vaults and secrets. Minimum 7, maximum 90. Cannot be changed after vault creation."
  default     = 90

  validation {
    condition     = var.soft_delete_retention_days >= 7 && var.soft_delete_retention_days <= 90
    error_message = "soft_delete_retention_days must be between 7 and 90."
  }
}

# -----------------------------------------------------------------------------
# Network Rules
# -----------------------------------------------------------------------------

variable "allowed_ip_ranges" {
  type        = list(string)
  description = "List of public IP CIDR ranges allowed to access the Key Vault through the firewall. Use sparingly -- prefer VNet integration over IP rules."
  default     = []
}

variable "allowed_subnet_ids" {
  type        = list(string)
  description = "List of Azure subnet resource IDs allowed to access the Key Vault. These subnets must have the Microsoft.KeyVault service endpoint enabled."
  default     = []
}

variable "public_network_access" {
  type        = bool
  description = "Allow public network access to the Key Vault. Forced to false for production regardless of this value. Even when true, network_acls default-deny still applies."
  default     = true
}
