# =============================================================================
# Base Resource Group Module -- Outputs
# =============================================================================

output "resource_group_name" {
  description = "The name of the provisioned resource group. Use this to scope child resources (container apps, databases, key vaults) to this group."
  value       = azurerm_resource_group.main.name
}

output "resource_group_id" {
  description = "The Azure resource ID of the provisioned resource group. Use this for IAM role assignments and resource references that require the full resource ID."
  value       = azurerm_resource_group.main.id
}

output "log_analytics_workspace_id" {
  description = "The Azure resource ID of the Log Analytics Workspace. Pass this to diagnostic settings, Container App Environments, and Application Insights instances to centralize log ingestion."
  value       = azurerm_log_analytics_workspace.main.id
}

output "log_analytics_workspace_key" {
  description = "The primary shared key for the Log Analytics Workspace. Required by some integrations (e.g., Container Apps Environment) that authenticate via shared key rather than managed identity."
  value       = azurerm_log_analytics_workspace.main.primary_shared_key
  sensitive   = true
}
