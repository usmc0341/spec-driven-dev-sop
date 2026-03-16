# Anti-Pattern: Environment-Variable Credentials

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Avoid Environment-Variable Credentials             |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documents the anti-pattern of storing credentials as plaintext environment variables in non-local environments, explains the exposure vectors, and provides the correct approach using managed secret providers and managed identities. |

---

## What It Looks Like

Credentials (database passwords, API keys, encryption keys, SMTP passwords) are set as plaintext environment variables in staging and production deployment manifests:

```yaml
# kubernetes/deployment-staging.yaml
env:
  - name: DATABASE_PASSWORD
    value: "s3cretP@ssw0rd"
  - name: STRIPE_API_KEY
    value: "sk_live_EXAMPLE_REPLACE_ME"
  - name: ENCRYPTION_KEY
    value: "a1b2c3d4e5f6g7h8i9j0"
```

Or in CI/CD pipeline configuration:

```yaml
# .github/workflows/deploy.yml
env:
  DATABASE_URL: "postgresql://app:s3cretP@ssw0rd@db.example.com/mydb"
  SENDGRID_API_KEY: "SG.xxxxx"
```

Or in application server configuration:

```ini
# /etc/supervisor/conf.d/app.conf
environment=DATABASE_PASSWORD="s3cretP@ssw0rd",API_KEY="live_key_12345"
```

---

## Why It Happens

1. **Simplicity** -- Environment variables are the most straightforward configuration mechanism. Every language and framework supports them natively. No additional SDK or service is required.
2. **Twelve-Factor App misinterpretation** -- The Twelve-Factor App methodology recommends storing config in the environment. Teams interpret this as "put secrets in environment variables" rather than "externalize configuration" (the methodology distinguishes config from secrets).
3. **Infrastructure cost avoidance** -- Managed secret services (Key Vault, Secrets Manager) have costs and require provisioning. Teams skip this step for staging environments and then replicate the pattern to production.
4. **Container platform defaults** -- Kubernetes, Docker Compose, and ECS all make environment variables the most obvious way to pass configuration. Secret-mounting requires additional configuration.

---

## Why It Matters

Plaintext environment variables are exposed through multiple vectors that are hard to monitor and control:

### Exposure Vectors

| Vector | Mechanism | Impact |
|--------|-----------|--------|
| **Error pages** | Many frameworks include environment variables in debug error pages. If debug mode is accidentally enabled in staging/production, every environment variable is displayed. | Full credential exposure to any user who triggers an error. |
| **CI/CD logs** | Build and deployment logs often print environment variable values during debugging, deployment steps, or when a command fails. | Credentials exposed in CI logs visible to all team members and potentially to external log aggregation services. |
| **Process listing** | `ps aux -e` or `/proc/[pid]/environ` on Linux shows environment variables for all processes. Any user with shell access can read them. | Lateral movement: a compromised low-privilege process can read credentials for high-privilege services. |
| **Container inspection** | `docker inspect` and `kubectl describe pod` show environment variables in plaintext. | Any user with container orchestration access can read all credentials. |
| **Core dumps** | Process crash dumps include the environment block. If crash dumps are collected and stored (as they should be for debugging), credentials are in the dump files. | Credentials exposed in crash dump storage, which often has weaker access controls than the secret manager. |
| **Child processes** | Environment variables are inherited by child processes. If the application spawns subprocesses (CLI tools, scripts), those processes inherit all credentials. | Unintended credential access by subprocess code. |
| **Configuration drift** | Environment variables are set in deployment manifests (YAML, JSON) that are committed to version control. Even if the values reference "secret" sources, the plaintext values often appear in configuration history. | Credentials recoverable from version control history. |

### Comparison

| Storage Method | Debug page | CI logs | Process list | Container inspect | Core dump | Rotation |
|----------------|-----------|---------|--------------|-------------------|-----------|----------|
| Plaintext env var | Exposed | Exposed | Exposed | Exposed | Exposed | Manual redeploy |
| Managed secret provider | Not exposed | Not exposed | Not exposed | Not exposed | Not exposed | API call, no redeploy |

---

## Detection

### Static Analysis

Scan deployment manifests for plaintext credential patterns:

```
# Search for likely credential values in deployment files
grep -rn "PASSWORD.*=.*\"" --include="*.yaml" --include="*.yml" --include="*.env"
grep -rn "API_KEY.*=.*\"sk_\|key_\|SG\." --include="*.yaml" --include="*.yml"
grep -rn "SECRET.*=.*\"" --include="*.yaml" --include="*.yml"
```

### CI Gate

Add a pre-commit hook or CI step that rejects deployment manifests containing plaintext values for known credential variable names:

```python
CREDENTIAL_PATTERNS = [
    r'DATABASE_PASSWORD\s*[:=]\s*"(?!vault:|secretref:)',
    r'API_KEY\s*[:=]\s*"(?!vault:|secretref:)',
    r'ENCRYPTION_KEY\s*[:=]\s*"(?!vault:|secretref:)',
    r'SECRET\s*[:=]\s*"(?!vault:|secretref:)',
]
```

### Runtime Audit

At application startup, log a warning (not the value) for any environment variable whose name matches a credential pattern and whose value does not look like a vault reference:

```python
def audit_credential_sources():
    credential_names = ["DATABASE_PASSWORD", "API_KEY", "ENCRYPTION_KEY", "SMTP_PASSWORD"]
    for name in credential_names:
        value = os.environ.get(name, "")
        if value and not value.startswith(("vault:", "arn:aws:secretsmanager:", "@Microsoft.KeyVault(")):
            logger.warning(
                "Potential plaintext credential in environment variable",
                extra={"variable_name": name, "environment": settings.ENVIRONMENT},
            )
```

---

## Fix: Managed Secret Provider

### Primary Approach: Secret Manager at Runtime

Retrieve credentials from a managed secret service at application startup or at the point of use:

```python
# secret_provider.py
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

class VaultSecretProvider:
    def __init__(self, vault_url: str):
        self._client = SecretClient(
            vault_url=vault_url,
            credential=DefaultAzureCredential(),
        )

    def get_secret(self, name: str) -> str:
        secret = self._client.get_secret(name)
        return secret.value

# usage
secret_provider = VaultSecretProvider(settings.VAULT_URL)
database_password = secret_provider.get_secret("database-password")
```

The `VAULT_URL` is the only configuration value stored as an environment variable. It is not a secret (it is a public endpoint URL). The actual credentials are fetched from the vault at runtime.

### Secondary Approach: Managed Identity

For cloud services that support managed identity (Azure Managed Identity, AWS IAM Roles for Service Accounts, GCP Workload Identity), eliminate stored credentials entirely. The application authenticates to dependent services using its platform-assigned identity:

```python
# No password needed -- managed identity authenticates to the database
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
token = credential.get_token("https://ossrdbms-aad.database.windows.net/.default")
connection = psycopg2.connect(
    host=settings.DATABASE_HOST,
    database=settings.DATABASE_NAME,
    user=settings.DATABASE_USER,
    password=token.token,  # Token from managed identity, not a stored secret
)
```

### Kubernetes Secret Mounting (Intermediate)

If a managed secret provider is not yet available, use Kubernetes Secrets mounted as files (not environment variables) as an intermediate step:

```yaml
# kubernetes/deployment.yaml
volumes:
  - name: db-secret
    secret:
      secretName: database-credentials
containers:
  - name: app
    volumeMounts:
      - name: db-secret
        mountPath: /etc/secrets/db
        readOnly: true
```

```python
# Read from mounted file, not environment variable
with open("/etc/secrets/db/password") as f:
    database_password = f.read().strip()
```

File-mounted secrets are not exposed by `docker inspect`, process listings, or environment dumps. However, they are still plaintext on disk within the container, so this is a stepping stone, not the final solution.

---

## Exception: Local Development Only

For local development (`ENVIRONMENT=local`), environment variables are acceptable for credentials because:

- The credentials are for local services (localhost database, mock APIs).
- The credentials have no access to staging or production data.
- Debug pages and process listings are expected in development.

Enforce this exception with a startup validation:

```python
def validate_credential_sources():
    if settings.ENVIRONMENT in ("staging", "production"):
        for name in CREDENTIAL_ENV_VARS:
            value = os.environ.get(name, "")
            if value and not is_vault_reference(value):
                raise SecurityConfigurationError(
                    f"Credential '{name}' must be sourced from the secret provider "
                    f"in {settings.ENVIRONMENT}, not from a plaintext environment variable."
                )
```

---

## Test Requirements

1. **Production startup rejects plaintext credentials** -- Set `ENVIRONMENT=production` and set a credential as a plaintext environment variable (not a vault reference). Attempt to start the application. Verify it raises `SecurityConfigurationError` and does not accept requests.
2. **Vault integration** -- Start the application with `ENVIRONMENT=staging` and credentials sourced from the vault. Verify the application starts successfully and can authenticate to dependent services.
3. **Managed identity authentication** -- For services using managed identity, verify the application can authenticate to the dependent service without any stored credential (no environment variable, no vault secret for that service).
4. **No credential in logs** -- Start the application, trigger an error that would historically have exposed environment variables in the error page or log. Verify no credential value appears in the log output or error response.
5. **Local development allows env vars** -- Set `ENVIRONMENT=local` and set credentials as plaintext environment variables. Start the application. Verify it starts successfully (the exception applies to local only).
6. **CI manifest scanning** -- Submit a deployment manifest with a plaintext credential value. Verify the CI pipeline rejects the manifest before it can be deployed.

---

## Related Documents

- [Credential Encryption Pattern](../patterns/credential-encryption-pattern.md)
- [Infrastructure Launch Checklist](../../checklists/infrastructure-launch-checklist.md)
- [Avoid Auth Disabled by Default](avoid-auth-disabled-default.md)
