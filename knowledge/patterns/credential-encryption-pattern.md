# Credential Encryption Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Credential Encryption Pattern                      |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for encrypting third-party credentials stored in the application database so they are not readable from logs, API responses, or direct database access. |

---

## Problem

The application stores third-party credentials (OAuth tokens, API keys, webhook secrets, SMTP passwords) in its database so it can act on behalf of users or integrations. If these credentials are stored in plaintext, they are exposed through multiple vectors:

- **Database breach** -- An attacker who gains read access to the database obtains every stored credential.
- **Log exposure** -- ORM debug logging, slow-query logs, or error tracebacks may serialize the credential column into log output.
- **API response leak** -- A serialization misconfiguration (e.g., missing field exclusion) returns the credential in an API response body.
- **Backup exposure** -- Database backups contain plaintext credentials, expanding the attack surface to backup storage.

### Symptoms

- Credential values visible in application logs.
- API responses containing fields like `access_token` or `api_key` with plaintext values.
- Security audit findings flagging plaintext secrets in the database.
- Incident response revealing that a database dump exposed third-party credentials.

---

## When to Use

Apply this pattern whenever the application stores a credential that:

1. Belongs to a third party (OAuth tokens, API keys, webhook signing secrets).
2. Must be retrievable in plaintext by the application at runtime (ruling out one-way hashing).
3. Resides in the application's own database (not in an external vault).

If the credential can be stored exclusively in an external secret manager (Key Vault, Secrets Manager) and retrieved at runtime, prefer that approach over database encryption. This pattern is for cases where per-user or per-integration credentials must live in relational storage.

---

## Implementation

### Encryption Algorithm

Use Fernet symmetric encryption (AES-128-CBC with HMAC-SHA256 authentication, as implemented in the `cryptography` library for Python or equivalent in other languages). Fernet provides:

- Authenticated encryption (ciphertext tampering is detected).
- Timestamp embedded in the token (supports key rotation detection).
- Base64-encoded output (safe for text columns).

### Encryption Key Source

The Fernet encryption key is derived from the application's secret, which is stored in the secret management provider (Key Vault, Secrets Manager), **never** in the codebase, environment variables, or database.

```python
from cryptography.fernet import Fernet
import base64
import hashlib

def derive_fernet_key(app_secret: str) -> bytes:
    """Derive a 32-byte Fernet key from the application secret."""
    key_bytes = hashlib.sha256(app_secret.encode()).digest()
    return base64.urlsafe_b64encode(key_bytes)

fernet = Fernet(derive_fernet_key(app_secret))
```

### Encrypt on Write

Every code path that stores a third-party credential encrypts the value before writing to the database:

```python
def store_credential(user_id: int, provider: str, plaintext_token: str) -> None:
    encrypted = fernet.encrypt(plaintext_token.encode()).decode()
    db.execute(
        "UPDATE integrations SET encrypted_token = :token WHERE user_id = :uid AND provider = :prov",
        {"token": encrypted, "uid": user_id, "prov": provider},
    )
```

The database column is named `encrypted_token` (not `token`) to make the encryption expectation explicit in the schema.

### Decrypt on Read

Every code path that needs the plaintext credential decrypts it at the point of use and does not store the decrypted value in any long-lived variable, cache, or data structure:

```python
def get_credential(user_id: int, provider: str) -> str:
    row = db.execute(
        "SELECT encrypted_token FROM integrations WHERE user_id = :uid AND provider = :prov",
        {"uid": user_id, "prov": provider},
    ).fetchone()
    return fernet.decrypt(row.encrypted_token.encode()).decode()
```

### Never in API Responses

The credential field must be excluded from all API serialization. In Pydantic models, use `exclude=True` on the field. In other frameworks, use the equivalent mechanism. The API may return a boolean `has_credential` field or a masked value (`****abcd`) but never the plaintext or ciphertext.

```python
class IntegrationResponse(BaseModel):
    provider: str
    has_credential: bool

    class Config:
        # encrypted_token is never included in serialization
        fields = {"encrypted_token": {"exclude": True}}
```

### Never in Logs

Configure the ORM and logging framework to redact or exclude the credential column:

1. **ORM level** -- Mark the column as `deferred` or `write_only` so lazy loading does not pull it into `repr()` or `__str__()` output.
2. **Log filter** -- Add a log filter that redacts values matching the Fernet token pattern (`gAAAAA...`) or any known credential field names.
3. **Error serializer** -- Configure the error reporting tool (Sentry, Bugsnag) to scrub fields named `*token*`, `*secret*`, `*key*`, `*password*`.

---

## Key Rotation

### Procedure

1. Generate a new application secret in the secret manager.
2. Deploy the application with both the old and new secrets available (dual-read capability).
3. Run a migration job that reads each encrypted credential, decrypts with the old key, re-encrypts with the new key, and updates the row.
4. After the migration completes and is verified, remove the old secret from the secret manager.
5. Deploy the application with only the new secret.

### Implementation

Use Fernet's `MultiFernet` class to support decryption with multiple keys during the rotation window:

```python
from cryptography.fernet import Fernet, MultiFernet

old_fernet = Fernet(derive_fernet_key(old_secret))
new_fernet = Fernet(derive_fernet_key(new_secret))
multi = MultiFernet([new_fernet, old_fernet])

# Decrypt works with either key
plaintext = multi.decrypt(encrypted_token.encode()).decode()

# Encrypt always uses the first (new) key
new_encrypted = multi.encrypt(plaintext.encode()).decode()
```

### Rotation Frequency

Rotate the encryption key at least annually, or immediately if the key may have been compromised. Document the rotation schedule in the operational runbook.

---

## Test Requirements

1. **Encrypt-decrypt round trip** -- Encrypt a known plaintext credential; decrypt the result; verify the output matches the original plaintext.
2. **Ciphertext differs from plaintext** -- Store a credential; read the raw database column; verify the stored value does not contain the plaintext.
3. **API response exclusion** -- Call the API endpoint that returns the integration resource; verify the response body does not contain the credential in plaintext or ciphertext form.
4. **Log redaction** -- Trigger an operation that touches the credential (store, read, error); capture log output; verify the credential does not appear in any log line.
5. **Key rotation** -- Encrypt a credential with key A; configure the application with keys B and A (B primary); decrypt the credential; verify success. Re-encrypt with key B; remove key A; decrypt; verify success.
6. **Tampered ciphertext** -- Modify one byte of a stored ciphertext; attempt to decrypt; verify the application raises an authentication error (InvalidToken), not a data corruption error.
7. **Wrong key rejection** -- Encrypt a credential with key A; attempt to decrypt with key C (unrelated); verify the application raises an error.

---

## Related Documents

- [Avoid Environment-Variable Credentials](../anti-patterns/avoid-env-var-credentials.md)
- [Audit Append-Only Pattern](audit-append-only-pattern.md)
