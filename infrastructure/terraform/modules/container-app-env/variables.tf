# =============================================================================
# Container App Environment Module -- Input Variables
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
  description = "Deployment stage. Controls naming, tagging, and security defaults (e.g., prod enforces internal-only ingress)."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "owner" {
  type        = string
  description = "Team or individual responsible for this Container App Environment."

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
  description = "Name of the existing resource group where the Container App Environment will be created."
}

variable "location" {
  type        = string
  description = "Azure region for the Container App Environment (e.g., eastus, westeurope). Must match the resource group location."
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Azure resource ID of the Log Analytics Workspace for log ingestion. Provisioned by the base-resource-group module."
}

# -----------------------------------------------------------------------------
# Networking
# -----------------------------------------------------------------------------

variable "internal_only" {
  type        = bool
  description = "When true, the environment's load balancer is internal-only (not reachable from public internet). Enforced as true for production environments."
  default     = true
}

variable "infrastructure_subnet_id" {
  type        = string
  description = "Azure resource ID of the subnet delegated to the Container App Environment for VNet integration. Set to null to skip VNet integration (not recommended for production)."
  default     = null
}
