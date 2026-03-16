# =============================================================================
# Base Resource Group Module -- Input Variables
# =============================================================================

# -----------------------------------------------------------------------------
# Required Tag Values
# -----------------------------------------------------------------------------

variable "project" {
  type        = string
  description = "Short name of the project or product. Used in resource names and tags. Lowercase, hyphens only, max 20 chars recommended."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,18}[a-z0-9])?$", var.project))
    error_message = "project must be lowercase alphanumeric with hyphens, 2-20 chars, must not start or end with a hyphen."
  }
}

variable "environment" {
  type        = string
  description = "Deployment stage for this resource group. Controls naming, tagging, and environment-specific defaults."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "owner" {
  type        = string
  description = "Team or individual responsible for this resource group and its contents. Used in tags for operational ownership."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.owner))
    error_message = "owner must be lowercase alphanumeric with hyphens, max 63 chars."
  }
}

variable "cost_center" {
  type        = string
  description = "Finance cost-center code for billing allocation. All resources in this group inherit this cost center."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.cost_center))
    error_message = "cost_center must be lowercase alphanumeric with hyphens, max 63 chars."
  }
}

variable "managed_by" {
  type        = string
  description = "IaC tool managing this resource group. Should be 'terraform' for resources provisioned by this module."
  default     = "terraform"

  validation {
    condition     = contains(["terraform", "bicep", "pulumi", "manual"], var.managed_by)
    error_message = "managed_by must be one of: terraform, bicep, pulumi, manual."
  }
}

# -----------------------------------------------------------------------------
# Location
# -----------------------------------------------------------------------------

variable "location" {
  type        = string
  description = "Azure region for all resources in this group (e.g., eastus, westeurope). All child resources inherit this location."
}

# -----------------------------------------------------------------------------
# Budget Configuration
# -----------------------------------------------------------------------------

variable "budget_amount" {
  type        = number
  description = "Monthly budget amount in the subscription's currency (e.g., USD). Alerts fire when actual or forecasted spend crosses the threshold percentage of this amount."
  default     = 500

  validation {
    condition     = var.budget_amount > 0
    error_message = "budget_amount must be a positive number."
  }
}

variable "budget_threshold_percent" {
  type        = number
  description = "Percentage of budget_amount at which the first alert notification fires. Recommended: 80."
  default     = 80

  validation {
    condition     = var.budget_threshold_percent > 0 && var.budget_threshold_percent <= 100
    error_message = "budget_threshold_percent must be between 1 and 100."
  }
}

variable "notification_email" {
  type        = string
  description = "Email address that receives budget alert notifications. Use a team distribution list, not an individual address."

  validation {
    condition     = can(regex("^[^@]+@[^@]+\\.[^@]+$", var.notification_email))
    error_message = "notification_email must be a valid email address."
  }
}

# -----------------------------------------------------------------------------
# Log Analytics Configuration
# -----------------------------------------------------------------------------

variable "log_retention_days" {
  type        = number
  description = "Number of days to retain logs in the Log Analytics Workspace. Minimum 30 for compliance, 90 recommended for production."
  default     = 30

  validation {
    condition     = var.log_retention_days >= 30 && var.log_retention_days <= 730
    error_message = "log_retention_days must be between 30 and 730."
  }
}
