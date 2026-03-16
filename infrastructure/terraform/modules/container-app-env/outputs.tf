# =============================================================================
# Container App Environment Module -- Outputs
# =============================================================================

output "container_app_environment_id" {
  description = "The Azure resource ID of the Container App Environment. Use this when creating Container Apps that belong to this environment."
  value       = azurerm_container_app_environment.main.id
}

output "container_app_environment_name" {
  description = "The name of the Container App Environment. Useful for log queries and cross-referencing in Azure Portal."
  value       = azurerm_container_app_environment.main.name
}

output "default_domain" {
  description = "The default domain suffix assigned to the Container App Environment. Container Apps in this environment are reachable at {app-name}.{default_domain}."
  value       = azurerm_container_app_environment.main.default_domain
}
