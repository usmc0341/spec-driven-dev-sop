# =============================================================================
# Tagging Policy Module
# =============================================================================
# Reusable Terraform module that enforces the organization's required tagging
# policy. Every root module must invoke this module and pass the resulting
# tag map to all resources.
#
# Enforcement: lifecycle preconditions validate that all required tags are
# present and conform to value conventions. If any check fails, terraform plan
# exits with a clear error message.
#
# Usage:
#
#   module "tags" {
#     source       = "../../tagging"
#     project      = "myapp"
#     environment  = "prod"
#     owner        = "backend-team"
#     cost_center  = "eng-platform"
#     managed_by   = "terraform"
#
#     # Optional recommended tags
#     version             = "1.4.2"
#     created_at          = "2026-03-16"
#     data_classification = "confidential"
#
#     # Optional extra tags for resource-specific needs
#     extra_tags = {
#       service = "api"
#     }
#   }
#
#   resource "azurerm_resource_group" "main" {
#     name     = "myapp-prod-rg"
#     location = "eastus"
#     tags     = module.tags.tags
#   }
#
# =============================================================================

terraform {
  required_version = ">= 1.5.0"
}

# -----------------------------------------------------------------------------
# Required Tag Variables
# -----------------------------------------------------------------------------

variable "project" {
  type        = string
  description = "Short name of the project or product. Lowercase, hyphens, max 63 chars."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.project))
    error_message = "project must be lowercase alphanumeric with hyphens, max 63 chars, must not start or end with a hyphen."
  }
}

variable "environment" {
  type        = string
  description = "Deployment stage. Must be one of: dev, staging, prod."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "owner" {
  type        = string
  description = "Team or individual responsible for the resource. Lowercase with hyphens."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.owner))
    error_message = "owner must be lowercase alphanumeric with hyphens, max 63 chars, must not start or end with a hyphen."
  }
}

variable "cost_center" {
  type        = string
  description = "Finance cost-center code for billing allocation. Lowercase with hyphens."

  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.cost_center))
    error_message = "cost_center must be lowercase alphanumeric with hyphens, max 63 chars, must not start or end with a hyphen."
  }
}

variable "managed_by" {
  type        = string
  description = "IaC tool or process managing this resource. Must be one of: terraform, bicep, pulumi, manual."

  validation {
    condition     = contains(["terraform", "bicep", "pulumi", "manual"], var.managed_by)
    error_message = "managed_by must be one of: terraform, bicep, pulumi, manual."
  }
}

# -----------------------------------------------------------------------------
# Recommended Tag Variables (optional)
# -----------------------------------------------------------------------------

variable "version" {
  type        = string
  description = "Application or module version deployed (semver recommended). Leave empty to omit."
  default     = ""
}

variable "created_at" {
  type        = string
  description = "ISO-8601 date the resource was first provisioned (YYYY-MM-DD). Leave empty to omit."
  default     = ""

  validation {
    condition     = var.created_at == "" || can(regex("^\\d{4}-\\d{2}-\\d{2}$", var.created_at))
    error_message = "created_at must be in YYYY-MM-DD format or empty."
  }
}

variable "data_classification" {
  type        = string
  description = "Data sensitivity level. Must be one of: public, internal, confidential, restricted. Leave empty to omit."
  default     = ""

  validation {
    condition     = var.data_classification == "" || contains(["public", "internal", "confidential", "restricted"], var.data_classification)
    error_message = "data_classification must be one of: public, internal, confidential, restricted, or empty."
  }
}

# -----------------------------------------------------------------------------
# Extra Tags (for resource-specific overrides)
# -----------------------------------------------------------------------------

variable "extra_tags" {
  type        = map(string)
  description = "Additional tags to merge into the tag map. Must not override required tag keys."
  default     = {}
}

# -----------------------------------------------------------------------------
# Local Validation and Tag Assembly
# -----------------------------------------------------------------------------

locals {
  # Assemble required tags -- these are always present.
  required_tags = {
    project     = var.project
    environment = var.environment
    owner       = var.owner
    cost-center = var.cost_center
    managed-by  = var.managed_by
  }

  # Assemble recommended tags -- only include if non-empty.
  recommended_tags = merge(
    var.version != "" ? { version = var.version } : {},
    var.created_at != "" ? { created-at = var.created_at } : {},
    var.data_classification != "" ? { data-classification = var.data_classification } : {},
  )

  # Final merged tag map: required + recommended + extra.
  # Required tags take precedence if extra_tags tries to override them.
  all_tags = merge(var.extra_tags, local.recommended_tags, local.required_tags)
}

# -----------------------------------------------------------------------------
# Precondition Enforcement
# -----------------------------------------------------------------------------
# We use a null_resource with lifecycle preconditions to produce clear error
# messages at plan time. This resource creates nothing -- it exists solely for
# validation.

resource "terraform_data" "tag_enforcement" {
  lifecycle {
    precondition {
      condition     = length(var.project) > 0
      error_message = "TAGGING POLICY VIOLATION: 'project' tag is required and must not be empty."
    }

    precondition {
      condition     = length(var.environment) > 0
      error_message = "TAGGING POLICY VIOLATION: 'environment' tag is required and must not be empty."
    }

    precondition {
      condition     = length(var.owner) > 0
      error_message = "TAGGING POLICY VIOLATION: 'owner' tag is required and must not be empty."
    }

    precondition {
      condition     = length(var.cost_center) > 0
      error_message = "TAGGING POLICY VIOLATION: 'cost_center' tag is required and must not be empty."
    }

    precondition {
      condition     = length(var.managed_by) > 0
      error_message = "TAGGING POLICY VIOLATION: 'managed_by' tag is required and must not be empty."
    }

    # Ensure extra_tags do not attempt to override required tag keys.
    precondition {
      condition     = length(setintersection(keys(var.extra_tags), keys(local.required_tags))) == 0
      error_message = "TAGGING POLICY VIOLATION: extra_tags must not override required tag keys (project, environment, owner, cost-center, managed-by)."
    }
  }
}

# -----------------------------------------------------------------------------
# Outputs
# -----------------------------------------------------------------------------

output "tags" {
  description = "Complete tag map containing all required, recommended, and extra tags. Pass this to every resource's tags argument."
  value       = local.all_tags
}

output "required_tags" {
  description = "Map containing only the required tags."
  value       = local.required_tags
}

output "project" {
  description = "The validated project name, useful for constructing resource names."
  value       = var.project
}

output "environment" {
  description = "The validated environment name, useful for constructing resource names."
  value       = var.environment
}
