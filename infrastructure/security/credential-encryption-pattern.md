---
title: Credential Encryption Pattern
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory-when-applicable
applies_to: applications-storing-third-party-credentials
owner: "[CUSTOMIZE: security-lead or backend-lead]"
---

# Credential Encryption Pattern

## Purpose

When an application stores third-party credentials (OAuth access/refresh tokens, API
keys for external services, webhook signing secrets), those credentials must be
encrypted at the application level before being written to the database. This document
defines when to use application-level encryption versus Key Vault, and provides the
implementation pattern.

---

## When to Use Application-Level Encryption vs Key Vault

### Use Key Vault When:

- The application itself needs a secret to operate (database password, signing key,
  internal API key).
- The secret is shared across multiple services.
- The number of secrets is small and relatively static (tens, not thousands).
- The secret is not user-specific or tenant-specific.

**Examples**: Database connection strings, JWT signing keys, third-party API keys that
the application uses directly.

### Use Application-Level Encryption When:

- The application stores credentials **on behalf of users or external integrations**.
- The number of credentials scales with users/integrations (potentially thousands).
- Credentials are per-user or per-tenant, not per-application.
- Credentials need to be retrieved and decrypted by the application at runtime to make
  API calls on behalf of the user.

**Examples**: User OAuth tokens for GitHub/Slack/Salesforce integrations, per-customer
webhook signing secrets, per-tenant API keys for external billing providers.

### Why Not Just Use Key Vault for Everything?

Key Vault has transaction limits (currently 4,000 operations per 10 seconds per vault
for standard tier). An application that stores thousands of user credentials and
retrieves them on every request would exceed these limits. Additionally, Key Vault
operations have latency (~20-50ms per operation), which compounds when fetching
multiple secrets per request.

Application-level encryption stores the encrypted credential in the database (which
the application already queries) and only requires Key Vault for the master encryption
key -- a single, cacheable secret.

---

## Encryption Pattern

### Algorithm Selection

| Algorithm   | Use Case                                             | Notes                        |
| ----------- | ---------------------------------------------------- | ---------------------------- |
| Fernet      | Default choice for most applications                 | Symmetric, authenticated, timestamp-based. Built into Python cryptography library. |
| AES-256-GCM | When Fernet is not available in your language/framework | Symmetric, authenticated encryption with associated data (AEAD). |

**Do not use**: AES-CBC without HMAC, AES-ECB (insecure), RSA for bulk data
encryption, custom/homegrown encryption.

### Architecture

```
                    Key Vault
                       |
                  Master Key
                       |
              Key Derivation (HKDF)
                       |
                  Derived Key
                    /      \
               Encrypt    Decrypt
                /              \
     Plaintext Token    Encrypted Token
         (in memory)      (in database)
```

1. **Master secret** is stored in Key Vault.
2. At application startup, the master secret is fetched from Key Vault and cached in
   memory (never written to disk or logs).
3. A **derived key** is produced from the master secret using HKDF (HMAC-based
   Key Derivation Function) with a unique context per credential type.
4. The derived key encrypts/decrypts credentials using Fernet or AES-256-GCM.

### Implementation: Python with Fernet

```python
"""
Credential encryption module.

Usage:
    from credential_encryption import CredentialEncryptor

    encryptor = CredentialEncryptor(master_key=os.environ["CREDENTIAL_MASTER_KEY"])

    # Encrypt before database insert
    encrypted = encryptor.encrypt(plaintext_token)
    db.execute("INSERT INTO oauth_tokens (user_id, token) VALUES (%s, %s)", [user_id, encrypted])

    # Decrypt after database fetch
    row = db.execute("SELECT token FROM oauth_tokens WHERE user_id = %s", [user_id])
    plaintext_token = encryptor.decrypt(row["token"])
"""

import base64
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes


class CredentialEncryptor:
    """Encrypts and decrypts credentials using Fernet with a derived key.

    The master key should be sourced from Key Vault at application startup.
    It is used to derive a Fernet-compatible key via HKDF.
    """

    def __init__(self, master_key: str, context: str = "credential-encryption"):
        """
        Args:
            master_key: Base64-encoded master secret from Key Vault.
                        Must be at least 32 bytes when decoded.
            context: Key derivation context. Use different contexts for different
                     credential types to produce isolated derived keys.
        """
        master_bytes = base64.urlsafe_b64decode(master_key.encode())
        if len(master_bytes) < 32:
            raise ValueError("Master key must be at least 32 bytes.")

        # Derive a Fernet-compatible key from the master key.
        # HKDF produces a deterministic derived key, so the same master key +
        # context always produces the same derived key (necessary for decryption).
        derived_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,  # Salt is not needed when the master key has sufficient entropy
            info=context.encode(),
        ).derive(master_bytes)

        fernet_key = base64.urlsafe_b64encode(derived_key)
        self._fernet = Fernet(fernet_key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt a plaintext credential.

        Returns:
            Base64-encoded ciphertext string, safe for database storage.
        """
        if not plaintext:
            raise ValueError("Cannot encrypt empty credential.")
        token = self._fernet.encrypt(plaintext.encode("utf-8"))
        return token.decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt an encrypted credential.

        Returns:
            The original plaintext credential.

        Raises:
            InvalidToken: If the ciphertext was tampered with, the key is wrong,
                          or the token is corrupted.
        """
        if not ciphertext:
            raise ValueError("Cannot decrypt empty ciphertext.")
        plaintext = self._fernet.decrypt(ciphertext.encode("utf-8"))
        return plaintext.decode("utf-8")
```

### Implementation: AES-256-GCM (Language-Agnostic Pattern)

For languages where Fernet is not available, use AES-256-GCM directly:

```python
"""
AES-256-GCM credential encryption (alternative to Fernet).
"""

import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes


class AESCredentialEncryptor:
    """Encrypts and decrypts credentials using AES-256-GCM."""

    NONCE_SIZE = 12  # 96-bit nonce recommended for GCM

    def __init__(self, master_key: str, context: str = "credential-encryption"):
        master_bytes = base64.urlsafe_b64decode(master_key.encode())
        if len(master_bytes) < 32:
            raise ValueError("Master key must be at least 32 bytes.")

        derived_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=context.encode(),
        ).derive(master_bytes)

        self._aesgcm = AESGCM(derived_key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt with a random nonce. Nonce is prepended to ciphertext."""
        nonce = os.urandom(self.NONCE_SIZE)
        ciphertext = self._aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        # Prepend nonce to ciphertext for storage
        combined = nonce + ciphertext
        return base64.urlsafe_b64encode(combined).decode("utf-8")

    def decrypt(self, encoded: str) -> str:
        """Decrypt. Expects nonce prepended to ciphertext."""
        combined = base64.urlsafe_b64decode(encoded.encode("utf-8"))
        nonce = combined[: self.NONCE_SIZE]
        ciphertext = combined[self.NONCE_SIZE :]
        plaintext = self._aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")
```

---

## Database Schema Pattern

The encrypted credential column stores the base64-encoded ciphertext. Add a
`key_version` column to support key rotation.

```sql
CREATE TABLE oauth_tokens (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider        TEXT NOT NULL,               -- e.g., 'github', 'slack'
    access_token    TEXT NOT NULL,               -- encrypted ciphertext
    refresh_token   TEXT,                        -- encrypted ciphertext (nullable)
    key_version     INTEGER NOT NULL DEFAULT 1,  -- tracks which encryption key was used
    expires_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),

    UNIQUE (user_id, provider)
);

-- Index for rotation queries (find tokens encrypted with old key)
CREATE INDEX idx_oauth_tokens_key_version ON oauth_tokens(key_version);
```

---

## Invariant Rules

### Encrypt Before Insert

The credential must be encrypted **before** the database INSERT or UPDATE statement.
Never store plaintext, even temporarily.

```python
# Correct
encrypted_token = encryptor.encrypt(oauth_response["access_token"])
db.execute("INSERT INTO oauth_tokens (user_id, provider, access_token) VALUES (%s, %s, %s)",
           [user_id, "github", encrypted_token])

# WRONG -- plaintext hits the database
db.execute("INSERT INTO oauth_tokens (user_id, provider, access_token) VALUES (%s, %s, %s)",
           [user_id, "github", oauth_response["access_token"]])
```

### Decrypt After Fetch

The credential is decrypted in application memory after being read from the database.
The plaintext exists only in the variable scope of the function using it.

```python
row = db.execute("SELECT access_token, key_version FROM oauth_tokens WHERE user_id = %s AND provider = %s",
                 [user_id, "github"])
plaintext_token = encryptor.decrypt(row["access_token"])
# Use plaintext_token for the API call, then let it go out of scope
```

### Never in API Responses

Decrypted credentials must never appear in API responses, even to the user who owns
them. If the API needs to indicate that a credential exists, return metadata only:

```json
{
  "provider": "github",
  "connected": true,
  "connected_at": "2026-03-16T10:30:00Z",
  "expires_at": "2026-06-14T10:30:00Z"
}
```

### Never in Logs

Credentials (plaintext or ciphertext) must never be logged. Ensure that:

- Structured log serializers exclude credential fields.
- ORM/query loggers do not log parameter values for credential columns.
- Error handlers do not include credential values in exception context.

```python
# Configure structlog to redact sensitive fields
def redact_sensitive(logger, method_name, event_dict):
    for key in ["access_token", "refresh_token", "password", "secret", "credential"]:
        if key in event_dict:
            event_dict[key] = "[REDACTED]"
    return event_dict
```

---

## Key Rotation Procedure

When the master encryption key is rotated, existing encrypted credentials must be
re-encrypted with the new key. This is a background process, not an instant cutover.

### Steps

1. **Generate new master key** in Key Vault (new version of the existing secret).

2. **Update application configuration** to include both old and new master keys:
   ```python
   # Application supports multiple key versions for decryption
   encryptors = {
       1: CredentialEncryptor(master_key=old_key, context="credential-encryption"),
       2: CredentialEncryptor(master_key=new_key, context="credential-encryption"),
   }
   CURRENT_KEY_VERSION = 2
   ```

3. **Deploy application** with dual-key support. New encryptions use key version 2.
   Decryptions use the `key_version` column to select the correct decryptor.

4. **Run re-encryption migration** as a background job:
   ```python
   # Re-encrypt all credentials still using the old key version
   rows = db.execute("SELECT id, access_token, refresh_token FROM oauth_tokens WHERE key_version = 1")
   for row in rows:
       plaintext_access = encryptors[1].decrypt(row["access_token"])
       new_access = encryptors[2].encrypt(plaintext_access)

       plaintext_refresh = encryptors[1].decrypt(row["refresh_token"]) if row["refresh_token"] else None
       new_refresh = encryptors[2].encrypt(plaintext_refresh) if plaintext_refresh else None

       db.execute(
           "UPDATE oauth_tokens SET access_token = %s, refresh_token = %s, key_version = 2 WHERE id = %s",
           [new_access, new_refresh, row["id"]],
       )
   ```

5. **Verify** all rows have `key_version = 2`:
   ```sql
   SELECT count(*) FROM oauth_tokens WHERE key_version != 2;
   -- Must return 0
   ```

6. **Remove old key** from application configuration in the next deployment.

7. **Disable old key version** in Key Vault after the deployment is confirmed stable.

---

## Testing

### Unit Tests

```python
def test_encrypt_decrypt_roundtrip():
    """Encrypted credential can be decrypted back to original."""
    master_key = base64.urlsafe_b64encode(os.urandom(32)).decode()
    encryptor = CredentialEncryptor(master_key=master_key)

    plaintext = "ghp_abcdef1234567890"
    ciphertext = encryptor.encrypt(plaintext)

    assert ciphertext != plaintext  # Encrypted value differs from plaintext
    assert encryptor.decrypt(ciphertext) == plaintext  # Roundtrip succeeds


def test_different_contexts_produce_different_ciphertexts():
    """Different contexts produce different derived keys."""
    master_key = base64.urlsafe_b64encode(os.urandom(32)).decode()
    enc_a = CredentialEncryptor(master_key=master_key, context="oauth-tokens")
    enc_b = CredentialEncryptor(master_key=master_key, context="webhook-secrets")

    plaintext = "test-secret"
    # enc_b cannot decrypt what enc_a encrypted
    with pytest.raises(InvalidToken):
        enc_b.decrypt(enc_a.encrypt(plaintext))


def test_tampered_ciphertext_rejected():
    """Tampered ciphertext is detected and rejected."""
    master_key = base64.urlsafe_b64encode(os.urandom(32)).decode()
    encryptor = CredentialEncryptor(master_key=master_key)

    ciphertext = encryptor.encrypt("valid-token")
    tampered = ciphertext[:-4] + "XXXX"  # Corrupt the last 4 chars
    with pytest.raises(InvalidToken):
        encryptor.decrypt(tampered)


def test_empty_plaintext_rejected():
    """Empty string encryption is rejected."""
    master_key = base64.urlsafe_b64encode(os.urandom(32)).decode()
    encryptor = CredentialEncryptor(master_key=master_key)
    with pytest.raises(ValueError):
        encryptor.encrypt("")
```

---

## References

- `infrastructure/security/secret-management-policy.md` -- Overall secret management rules
- `infrastructure/security/encryption-requirements.md` -- Encryption standards and key rotation
- `infrastructure/terraform/modules/key-vault/` -- Key Vault for master key storage
