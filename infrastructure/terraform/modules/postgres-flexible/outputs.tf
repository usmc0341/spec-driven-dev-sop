# =============================================================================
# PostgreSQL Flexible Server Module -- Outputs
# =============================================================================

output "server_id" {
  description = "The Azure resource ID of the PostgreSQL Flexible Server. Use this for IAM role assignments, diagnostic settings, and private endpoint references."
  value       = azurerm_postgresql_flexible_server.main.id
}

output "server_name" {
  description = "The name of the PostgreSQL Flexible Server. Useful for log queries filtering on resource name and for constructing FQDN references."
  value       = azurerm_postgresql_flexible_server.main.name
}

output "fqdn" {
  description = "The fully qualified domain name of the PostgreSQL server. Use this as the host in application connection strings. Resolves to private IP when accessed through private endpoint."
  value       = azurerm_postgresql_flexible_server.main.fqdn
}

output "connection_string" {
  description = "A ready-to-use PostgreSQL connection string with embedded credentials. Pass this to application configuration via Key Vault secret reference. Never expose in logs or API responses."
  value       = "postgresql://${var.admin_username}:${var.administrator_password}@${azurerm_postgresql_flexible_server.main.fqdn}:5432/postgres?sslmode=require"
  sensitive   = true
}
