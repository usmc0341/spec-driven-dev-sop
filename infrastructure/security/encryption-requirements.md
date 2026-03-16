---
title: Encryption Requirements
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-data-storage-and-transmission
owner: "[CUSTOMIZE: security-lead or platform-team]"
---

# Encryption Requirements

## Purpose

All data must be encrypted at rest and in transit. This document specifies the minimum
encryption standards for each tier, the key management policy, and the rotation
schedule. These requirements apply to all environments unless explicitly noted.

---

## Encryption at Rest

### Baseline: All Storage Encrypted

Every Azure resource that stores data uses encryption at rest by default (Azure
Storage Service Encryption, Transparent Data Encryption for databases, etc.). This
baseline is non-negotiable and is enforced by Azure platform policy.

**Verification**: Confirm that no resource has encryption disabled. Azure Policy can
enforce this at the subscription level.

### Confidential Data: Customer-Managed Keys (Production)

For resources storing data classified as `confidential` or `restricted` (per the
`data-classification` tag), production environments must use customer-managed keys
(CMK) stored in Key Vault instead of platform-managed keys.

| Data Classification | Dev           | Staging       | Production                    |
| ------------------- | ------------- | ------------- | ----------------------------- |
| `public`            | Platform key  | Platform key  | Platform key                  |
| `internal`          | Platform key  | Platform key  | Platform key                  |
| `confidential`      | Platform key  | Platform key  | **Customer-managed key (CMK)**|
| `restricted`        | CMK recommended | CMK required | **Customer-managed key (CMK)**|

### CMK Implementation

```hcl
# Key Vault key for CMK
resource "azurerm_key_vault_key" "encryption" {
  name         = "${var.project}-${var.environment}-encryption-key"
  key_vault_id = module.key_vault.key_vault_id
  key_type     = "RSA"
  key_size     = 2048

  key_opts = ["decrypt", "encrypt", "wrapKey", "unwrapKey"]

  rotation_policy {
    automatic {
      time_before_expiry = "P30D"
    }
    expire_after         = "P365D"
    notify_before_expiry = "P30D"
  }
}

# Example: PostgreSQL with CMK
resource "azurerm_postgresql_flexible_server" "main" {
  # ... other configuration ...

  customer_managed_key {
    key_vault_key_id                  = azurerm_key_vault_key.encryption.id
    primary_user_assigned_identity_id = azurerm_user_assigned_identity.encryption.id
  }
}
```

### Application-Level Encryption for Stored Third-Party Credentials

When the application stores third-party credentials (OAuth tokens, API keys for
external services, webhook secrets), these must be encrypted at the application level
**before** being written to the database, even though the database itself is encrypted
at rest.

**Rationale**: Database-level encryption protects against disk theft and unauthorized
storage access. Application-level encryption protects against:

- SQL injection that reads credential columns
- Database backup exposure
- Database admin access (DBAs can read plaintext columns)
- Log/audit systems that capture query results

See `infrastructure/security/credential-encryption-pattern.md` for the implementation
pattern.

---

## Encryption in Transit

### TLS Version Requirements

| Context                     | Minimum Version | Preferred Version | Notes                      |
| --------------------------- | --------------- | ----------------- | -------------------------- |
| Public-facing endpoints     | TLS 1.2         | TLS 1.3           | Enforced at load balancer  |
| Internal service-to-service | TLS 1.2         | TLS 1.3           | Required in staging & prod |
| Database connections        | TLS 1.2         | TLS 1.2           | Azure default, verify `sslmode=require` |
| Key Vault access            | TLS 1.2         | TLS 1.3           | Azure enforced             |

### TLS Required: Internal Communication in Staging and Production

In `staging` and `prod` environments, all internal service-to-service communication
must use TLS. Plaintext HTTP between services is prohibited even within a VNet.

**Rationale**: VNet encryption protects against network-level eavesdropping, but TLS
provides authentication (via certificates) and integrity in addition to
confidentiality. Defense in depth means not relying on a single network boundary.

**Implementation**:

- Container Apps in Azure Container App Environment support automatic TLS for
  internal communication when ingress is configured with `transport = "auto"`.
- Application code must use `https://` for all internal service URLs.
- Connection strings for databases must include `sslmode=require` (PostgreSQL) or
  equivalent.

```python
# PostgreSQL connection with TLS enforcement
DATABASE_URL = "postgresql://user:pass@myapp-prod-db.postgres.database.azure.com:5432/appdb?sslmode=require"
```

### TLS in Development

TLS is recommended but not strictly required for internal dev communication. However,
all external-facing dev endpoints must use TLS (provided by Azure Container Apps
automatically).

### Certificate Management

- **Public endpoints**: Use managed certificates (Azure-managed TLS via Front Door or
  Container Apps custom domains). No manual certificate management.
- **Internal endpoints**: Use Azure Container Apps built-in mTLS or managed identity
  authentication. Avoid self-signed certificates.
- **Custom domains**: Certificate renewal must be automated. Manual renewal is a
  single point of failure.

---

## Key Management

### All Keys in Key Vault

Encryption keys, signing keys, and certificates must be stored in Azure Key Vault.
Keys must never exist:

- In source control (obviously)
- In environment variables
- In application configuration files
- On developer workstations (except for local development keys that are different
  from staging/production keys)
- In CI/CD pipeline secrets (CI should use managed identity to access Key Vault)

### Key Rotation Schedule

| Key Type                    | Rotation Period | Notes                                |
| --------------------------- | --------------- | ------------------------------------ |
| Data-at-rest encryption keys| Annually (365 days) | CMK rotation via Key Vault rotation policy |
| Signing keys (JWT, webhooks)| 90 days         | Must support key overlap during rotation |
| TLS certificates            | Automated       | Use managed certificates; manual certs renew at 60 days before expiry |
| Database encryption keys    | Annually        | TDE key rotation via Azure automation |

### Key Rotation Implementation

Key rotation must be automated via Key Vault rotation policies where possible:

```hcl
resource "azurerm_key_vault_key" "signing" {
  name         = "${var.project}-${var.environment}-signing-key"
  key_vault_id = module.key_vault.key_vault_id
  key_type     = "RSA"
  key_size     = 2048
  key_opts     = ["sign", "verify"]

  rotation_policy {
    automatic {
      time_before_expiry = "P30D"
    }
    expire_after         = "P90D"
    notify_before_expiry = "P14D"
  }
}
```

For keys that cannot use automated rotation (e.g., third-party API keys), implement
a scheduled reminder and manual rotation procedure documented in the project's
operational runbook.

### Key Overlap During Rotation

When rotating signing keys, the application must support a grace period where both
the old and new key are valid:

1. New key is generated and added to Key Vault.
2. Application begins signing with the new key.
3. Application continues to **verify** with both old and new key.
4. After the overlap period (recommended: 2x the longest token/signature lifetime),
   the old key is disabled.
5. After the soft-delete retention period, the old key is purged.

---

## Compliance Verification

### Before Production Deployment

- [ ] All databases enforce `sslmode=require` in connection strings
- [ ] All internal service URLs use `https://`
- [ ] Confidential data resources use customer-managed keys
- [ ] Application-level encryption is implemented for stored third-party credentials
- [ ] Key Vault stores all encryption and signing keys
- [ ] Key rotation policies are configured in Key Vault
- [ ] TLS 1.2 minimum is enforced on all public endpoints
- [ ] No plaintext HTTP endpoints exist in staging or production

### Periodic Review

- **Monthly**: Verify no keys are approaching expiry without rotation policy.
  Query Key Vault for keys expiring within 30 days.
- **Quarterly**: Audit data classification tags and verify CMK usage matches
  classification requirements.
- **Annually**: Review encryption standards against current best practices and
  update TLS version requirements if needed.

---

## References

- `infrastructure/security/credential-encryption-pattern.md` -- Application-level encryption pattern
- `infrastructure/security/secret-management-policy.md` -- Secret storage and rotation
- `infrastructure/terraform/modules/key-vault/` -- Key Vault with enforced security settings
- `infrastructure/security/network-isolation-requirements.md` -- Network controls complement encryption
