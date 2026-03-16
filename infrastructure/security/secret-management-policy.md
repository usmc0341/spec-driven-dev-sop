---
title: Secret Management Policy
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-environments
owner: "[CUSTOMIZE: security-lead or platform-team]"
---

# Secret Management Policy

## Purpose

Secrets (passwords, API keys, connection strings, tokens, certificates) are the keys
to every system. A single leaked secret can compromise an entire environment. This
policy defines where secrets are stored, how they are accessed, and when they must be
rotated. Violations of this policy are treated as security incidents.

---

## Core Rules

### Rule 1: No Secrets in Source Control

**Absolute prohibition.** No secret, key, password, token, or connection string may
be committed to any git repository, including:

- Application source code
- Infrastructure-as-code (Terraform, Bicep)
- Configuration files (`.env`, `appsettings.json`, `docker-compose.yml`)
- CI/CD pipeline definitions
- Documentation
- Commented-out code

**Enforcement**:

- Pre-commit hooks scan for patterns matching secrets (high-entropy strings, known
  key prefixes like `AKIA`, `sk_live_`, `ghp_`).
- CI pipeline runs a secret scanning step (e.g., `gitleaks`, `trufflehog`) on every
  PR. The PR is blocked if secrets are detected.
- Repository-level secret scanning (GitHub Advanced Security or equivalent) runs
  continuously on the default branch.

**If a secret is accidentally committed**:

1. **Immediately** rotate the compromised secret (do not wait for the PR to be
   reverted).
2. Rewrite git history to remove the secret (`git filter-branch` or BFG Repo-Cleaner).
3. Force-push the cleaned history.
4. Report the incident per the security incident procedure.
5. Post-mortem: identify how the secret bypassed the pre-commit hook.

### Rule 2: No Secrets in Environment Variables (Staging/Production)

In `staging` and `prod` environments, secrets must not be passed as plain environment
variables. Environment variables are visible in process listings, crash dumps, and
container inspection commands.

**Instead**:

- Use **Azure Key Vault references** in Container App secrets:

```hcl
resource "azurerm_container_app" "api" {
  # ...

  secret {
    name                = "db-password"
    key_vault_secret_id = azurerm_key_vault_secret.db_password.versionless_id
    identity            = azurerm_user_assigned_identity.api.id
  }

  template {
    container {
      # ...
      env {
        name        = "DATABASE_PASSWORD"
        secret_name = "db-password"
      }
    }
  }
}
```

- Or use **managed identity** to fetch secrets at runtime from Key Vault (preferred
  for applications that support it).

**Exception for development**: In `dev` environments, environment variables sourced
from `.env` files (which are `.gitignore`d) are acceptable for developer convenience.
`.env` files must never be committed.

### Rule 3: All Secrets in Managed Providers

Every secret used in staging and production must be stored in a managed secret
provider:

| Provider                   | When to Use                                          |
| -------------------------- | ---------------------------------------------------- |
| Azure Key Vault            | Primary: all secrets, keys, and certificates         |
| Azure Container App Secrets| Secondary: references Key Vault secrets               |
| Azure Managed Identity     | Preferred: eliminates the need for stored secrets    |

**Never store secrets in**:

- Terraform state (mark outputs as `sensitive` but do not rely on state encryption
  alone; use Key Vault as the source of truth)
- CI/CD pipeline secret variables (use OIDC/workload identity to access Key Vault
  directly)
- Application databases (except third-party credentials encrypted per
  `credential-encryption-pattern.md`)
- Shared password managers or spreadsheets

### Rule 4: Managed Identity Preferred

Wherever possible, eliminate stored secrets entirely by using Azure Managed Identity:

| Scenario                              | Secret-Based                  | Managed Identity (Preferred)  |
| ------------------------------------- | ----------------------------- | ----------------------------- |
| App accesses Key Vault                | Client ID + Client Secret     | System/User Assigned Identity |
| App accesses PostgreSQL               | Username + Password           | Azure AD auth + MI            |
| App accesses Storage Account          | Storage Account Key           | RBAC + MI                     |
| App accesses Container Registry       | Registry Username + Password  | AcrPull role + MI             |
| CI accesses Azure                     | Service Principal + Secret    | Workload Identity Federation  |

Managed identity eliminates secret storage, rotation, and leakage risk. Every new
integration should use managed identity unless the target service does not support it.

---

## Rotation Schedule

All secrets must be rotated on a defined schedule. Rotation is not optional.

| Secret Type                | Rotation Period | Automation                            |
| -------------------------- | --------------- | ------------------------------------- |
| Database passwords         | 90 days         | Key Vault rotation policy + DB user update automation |
| API keys (first-party)     | 90 days         | Key Vault rotation policy             |
| API keys (third-party)     | 90 days         | Manual rotation + Key Vault update; calendar reminder |
| Signing keys (JWT, etc.)   | 90 days         | Key Vault rotation policy; app supports key overlap |
| Webhook secrets            | 180 days        | Manual rotation + Key Vault update; calendar reminder |
| TLS certificates           | Automated       | Azure-managed certificates auto-renew |
| Service principal secrets  | 90 days         | Migrate to workload identity federation to eliminate |

### Rotation Tracking

- Key Vault secrets and keys with rotation policies are tracked automatically.
- Secrets without automated rotation must have calendar reminders set in
  **[CUSTOMIZE: shared team calendar, PagerDuty schedules, or project management tool]**.
- Monthly audit: query Key Vault for secrets approaching expiry:

```bash
# List secrets expiring within 30 days
az keyvault secret list \
  --vault-name myapp-prod-kv \
  --query "[?attributes.expires && attributes.expires < '$(date -u -d '+30 days' +%Y-%m-%dT%H:%M:%SZ)'].[name,attributes.expires]" \
  --output table
```

---

## Emergency Rotation Procedure

When a secret is suspected or confirmed to be compromised, execute this procedure
immediately. Do not wait for the next scheduled rotation.

### Trigger Conditions

- Secret found in source control
- Secret found in logs
- Secret shared via insecure channel (email, Slack, etc.)
- Unauthorized access detected in audit logs
- Employee with secret access departs the organization
- Third-party vendor reports a breach

### Emergency Rotation Steps

**Time target: complete within 1 hour of detection.**

1. **Notify**: Post in **[CUSTOMIZE: #security-incidents Slack channel]** with:
   - Which secret is compromised
   - How it was exposed
   - Which environments are affected

2. **Generate new secret**:
   - For Key Vault secrets: create a new version of the secret in Key Vault.
   - For database passwords: generate a new password and update the database user.
   - For API keys: generate a new key via the provider's API or console.

3. **Update Key Vault**: Store the new secret value in Key Vault. If the secret is
   referenced by URI without version, applications will automatically pick up the new
   value on next restart/refresh.

4. **Restart affected services**: Force a restart of all applications that consume the
   rotated secret to pick up the new value.

   ```bash
   # Restart Container App to pick up new secrets
   az containerapp revision restart \
     --name myapp-prod-api \
     --resource-group myapp-prod-rg \
     --revision <current-revision>
   ```

5. **Revoke the old secret**:
   - For database passwords: `ALTER USER ... PASSWORD ...` with the new password; old
     password is automatically invalidated.
   - For API keys: revoke the old key via the provider's API. If the provider does not
     support revocation, monitor for unauthorized usage.
   - For Key Vault secrets: disable the old version (do not delete immediately in case
     rollback is needed).

6. **Verify**: Confirm that all services are running with the new secret and that the
   old secret is no longer valid.

7. **Audit**: Check logs for any unauthorized use of the compromised secret during the
   exposure window.

8. **Post-mortem**: Within 48 hours, conduct a review:
   - Root cause of the exposure
   - Duration of exposure
   - Evidence of exploitation
   - Preventive measures to implement
   - Document in **[CUSTOMIZE: incident tracking system]**

---

## Secret Access Audit

### Continuous Monitoring

Key Vault diagnostic settings (configured in the Key Vault Terraform module) log all
secret access events to Log Analytics. Monitor for:

- Access from unexpected IP addresses or identities
- Unusually high frequency of secret reads
- Access to secrets by identities that should not have access

### Audit Query

```kusto
AzureDiagnostics
| where ResourceType == "VAULTS"
| where OperationName has "SecretGet" or OperationName has "SecretList"
| summarize access_count = count() by CallerIPAddress, identity_claim_upn_s, bin(TimeGenerated, 1h)
| where access_count > 100  // [CUSTOMIZE: Set threshold based on normal access patterns]
```

### Access Reviews

- **Quarterly**: Review which identities have Key Vault Secrets User (or higher) role.
  Remove access for identities that no longer need it.
- **On employee departure**: Immediately revoke the departing employee's access to all
  Key Vaults and rotate any secrets they had direct access to.

---

## Development Environment Secrets

For local development:

1. Developers use `.env` files (git-ignored) with development-only secrets.
2. Development secrets must be different from staging/production secrets.
3. Development databases, Key Vaults, and other resources are isolated from
   staging/production (separate resource groups, separate subscriptions if possible).
4. Developers may use Azure CLI authentication (`az login`) to access dev Key Vault
   instead of storing service principal credentials locally.

---

## References

- `infrastructure/security/credential-encryption-pattern.md` -- App-level encryption for stored credentials
- `infrastructure/security/encryption-requirements.md` -- Key management and rotation
- `infrastructure/terraform/modules/key-vault/` -- Key Vault provisioning with security defaults
- `infrastructure/security/network-isolation-requirements.md` -- Network access to Key Vault
