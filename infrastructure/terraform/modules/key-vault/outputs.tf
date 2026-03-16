# =============================================================================
# Key Vault Module -- Outputs
# =============================================================================

output "key_vault_id" {
  description = "The Azure resource ID of the Key Vault. Use this for IAM role assignments (e.g., granting Key Vault Secrets User to a managed identity) and for referencing the vault in other resources."
  value       = azurerm_key_vault.main.id
}

output "key_vault_name" {
  description = "The name of the Key Vault. Useful for log queries, Azure CLI commands, and constructing Key Vault secret references in application configuration."
  value       = azurerm_key_vault.main.name
}

output "key_vault_uri" {
  description = "The URI of the Key Vault (e.g., https://myapp-prod-kv.vault.azure.net/). Use this as the vault_url in application SDK clients and for Key Vault secret URI construction."
  value       = azurerm_key_vault.main.vault_uri
}
