# PII Field Registry Template

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | PII Field Registry Template                        |
| Owner        | Security / Compliance Team [CUSTOMIZE]              |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Maintain a centralized, auditable registry of every personally identifiable information (PII) field in the system, including its classification, logging behavior, API exposure, encryption status, and retention limit, so teams can verify PII handling compliance at a glance and automate enforcement. |

---

## 1. Scope

This registry must contain **every field** across all services, databases, APIs, and log outputs that stores, processes, or transmits personally identifiable information. A field qualifies as PII if it can be used — alone or in combination with other data — to identify, contact, or locate a specific individual.

This registry is the authoritative source for:
- What PII exists in the system and where.
- How each PII field is handled in logs, APIs, storage, and retention.
- Whether handling rules are consistent with the data classification policy.

---

## 2. Registry Maintenance Rules

### 2.1 When to Update the Registry

This registry **must** be updated as part of the same pull request when any of the following occurs:

1. A new PII field is added to any database schema, API payload, configuration, or log output.
2. An existing PII field's handling rules change (e.g., encryption added, log masking updated).
3. A PII field is removed or deprecated.
4. A PII field is exposed through a new API endpoint or reporting system.
5. A PII field's retention period changes.
6. A new service or integration gains access to an existing PII field.

### 2.2 Review Triggers

The full registry must be reviewed:

- **Quarterly:** Security team audits the registry against actual database schemas and API specifications for drift.
- **On regulatory change:** When applicable privacy regulations change (GDPR, CCPA, HIPAA, etc. [CUSTOMIZE]).
- **Post-incident:** After any data exposure or privacy incident, the registry is audited for completeness and accuracy.

### 2.3 Ownership

- **Registry owner:** Security / Compliance team.
- **Per-field owner:** The engineering team that owns the service containing the field.
- **Approval for changes:** Adding or modifying Tier 4 (Restricted) PII fields requires security team approval. Tier 3 (Confidential) PII changes require code reviewer verification that handling rules are implemented correctly.

---

## 3. PII Field Registry

### 3.1 Column Definitions

| Column | Description |
|---|---|
| **Field Name** | The canonical name of the field as it appears in the database schema or API contract. Use dot notation for nested fields (e.g., `address.street`). |
| **Model / Table** | The database table, document collection, or API model where this field resides. Use `{service}.{table}` format for multi-service systems. |
| **Classification** | Data classification tier per `data-classification-policy.md`: Confidential (Tier 3) or Restricted (Tier 4). Public and Internal fields are not PII and do not appear in this registry. |
| **Log Rule** | How this field is handled in structured logs. One of: `MASK` (include with masking applied per `structured-log-schema.md`), `EXCLUDE` (strip entirely before log serialization), `HASH` (include as one-way hash), `SYSTEM_ID_ONLY` (log the system identifier, never the natural value). |
| **API Exposure Rule** | How this field is handled in API responses. One of: `FULL` (return as-is to authorized requesters), `MASK` (return masked value), `OMIT` (never include in API responses), `OWNER_ONLY` (return full value only to the data subject themselves), `ADMIN_ONLY` (return only to admin roles). |
| **Encryption Required** | Whether this field requires encryption beyond infrastructure-level encryption at rest. One of: `STANDARD` (infrastructure encryption at rest sufficient), `COLUMN` (column-level or field-level encryption required), `APPLICATION` (encrypted by application before storage), `KMS` (encrypted with dedicated KMS key, typically for Tier 4). |
| **Retention Limit** | Maximum retention period for this field, after which it must be deleted or anonymized. References the specific limit from `data-retention-policy.md`. |
| **Notes** | Additional context: regulatory basis, masking format, anonymization method, or special handling instructions. |

### 3.2 Registry Table

| Field Name | Model / Table | Classification | Log Rule | API Exposure Rule | Encryption Required | Retention Limit | Notes |
|---|---|---|---|---|---|---|---|
| `email` | `user-service.users` | Confidential | MASK | OWNER_ONLY | COLUMN | Account lifetime + 90 days | Mask format: `j***@example.com`. Used as login identifier. Unique index — handle carefully during deletion (nullify, do not leave orphan constraint). |
| `email` | `notification-service.email_queue` | Confidential | EXCLUDE | OMIT | STANDARD | 30 days (temp/cache) | Transient copy for email delivery. Auto-purged by queue TTL. |
| `display_name` | `user-service.user_profiles` | Confidential | MASK | FULL | STANDARD | Account lifetime + 90 days | Mask format: `J***`. Displayed publicly in UI — classified Confidential because it is user-provided personal data. API returns full value because it is the user's chosen public identifier. |
| `phone_number` | `user-service.users` | Confidential | MASK | OWNER_ONLY | COLUMN | Account lifetime + 90 days | Mask format: `***-***-1234`. Used for MFA. Stored in E.164 format. |
| `ip_address` | `api-gateway.request_logs` | Confidential | MASK (non-security) / FULL (security events) | OMIT | STANDARD | 12 months then anonymize | Mask format for non-security logs: `192.168.1.***`. Full IP retained for security events (auth failures, abuse detection). After 12 months, last octet replaced with `0`. |
| `ip_address` | `security-service.auth_events` | Confidential | FULL | ADMIN_ONLY | STANDARD | 12 months then anonymize | Full IP logged for security investigation. Anonymized at retention limit. |
| `billing_address` | `billing-service.billing_profiles` | Confidential | EXCLUDE | OWNER_ONLY | COLUMN | Transaction retention (24 months) or account lifetime, whichever is longer, + 90 days | Full address. Never logged. API returns only to the owning user. |
| `password_hash` | `user-service.users` | Restricted | EXCLUDE | OMIT | APPLICATION | Account lifetime (rotated on password change) | Bcrypt hash. Never logged, never exposed via API. Old hashes overwritten on password change — no history retained. |
| `ssn` | `[CUSTOMIZE].identity_verifications` | Restricted | EXCLUDE | OMIT | KMS | Only as long as legally required for identity verification [CUSTOMIZE] | Social Security Number. Stored only if required by regulation. Encrypted with dedicated KMS key. Destroyed via cryptographic erasure when no longer needed. |
| `oauth_refresh_token` | `user-service.oauth_tokens` | Restricted | EXCLUDE | OMIT | APPLICATION | Session lifetime (max 30 days) [CUSTOMIZE] | Encrypted at application layer before storage. Revoked and deleted on logout or session expiration. |
| `device_id` | `user-service.user_devices` | Confidential | HASH | OMIT | STANDARD | Account lifetime + 30 days | One-way hash in logs for correlation. Not exposed via API. Used for device recognition / MFA trust. |
| `location_lat_lng` | `[CUSTOMIZE].location_events` | Confidential | EXCLUDE | OWNER_ONLY | COLUMN | 6 months then delete | Precise geolocation. Never logged. API returns only to the data subject. Deleted (not anonymized) at retention limit. |
| `date_of_birth` | `[CUSTOMIZE].user_profiles` | Confidential | EXCLUDE | OWNER_ONLY | COLUMN | Account lifetime + 90 days | Never logged. Used for age verification or personalization. |
| `user_agent` | `api-gateway.request_logs` | Confidential | SYSTEM_ID_ONLY | OMIT | STANDARD | 12 months | Can contribute to fingerprinting. Log a hashed or categorized version (browser family + OS family) rather than raw string. |
| `[CUSTOMIZE: add project-specific PII fields]` | | | | | | | |

---

## 4. Adding a New PII Field — Procedure

When you need to add a new PII field to any system, follow this procedure:

### Step 1: Classify

Use the decision tree in `data-classification-policy.md` Section 4 to determine the classification tier (Confidential or Restricted).

### Step 2: Determine Handling Rules

For each column in the registry, determine the appropriate value:

**Log Rule Decision:**
```
Is the field Restricted (Tier 4)?
├─ YES → EXCLUDE (never log)
└─ NO (Confidential / Tier 3) ↓
   Is the field needed for operational debugging?
   ├─ NO → EXCLUDE
   └─ YES ↓
      Can a masked version serve the debugging need?
      ├─ YES → MASK (define mask format)
      └─ NO ↓
         Can a hashed version serve the debugging need?
         ├─ YES → HASH
         └─ NO → SYSTEM_ID_ONLY (log only the system ID that
                  can be used to look up the value in the
                  primary store by authorized personnel)
```

**API Exposure Rule Decision:**
```
Is the field Restricted (Tier 4)?
├─ YES → OMIT (never expose via API)
└─ NO (Confidential / Tier 3) ↓
   Does the data subject need to see this field?
   ├─ NO → OMIT or ADMIN_ONLY
   └─ YES ↓
      Should other users see this field?
      ├─ NO → OWNER_ONLY
      └─ YES → FULL (but verify this is intentional)
```

**Encryption Decision:**
```
Is the field Restricted (Tier 4)?
├─ YES → KMS or APPLICATION (dedicated key management)
└─ NO (Confidential / Tier 3) ↓
   Does the field contain direct contact information
   (email, phone, address) or financial data?
   ├─ YES → COLUMN (column-level encryption)
   └─ NO → STANDARD (infrastructure encryption at rest is sufficient)
```

### Step 3: Add to Registry

Add a new row to the registry table (Section 3.2) with all columns filled. Include the row addition in the same pull request as the schema/API change.

### Step 4: Implement Handling

- **Logging:** Verify the logging framework's PII scrubber configuration includes the new field with the correct rule. Add a unit test that emits a log entry containing the field and asserts the output matches the rule (masked, excluded, or hashed).
- **API:** Verify the serialization layer applies the exposure rule. Add an API test that requests the field and asserts correct behavior for each role (owner, admin, other user, unauthenticated).
- **Encryption:** Verify the storage layer applies the encryption requirement. For COLUMN/APPLICATION/KMS encryption, add a test that reads the raw storage value and asserts it is not plaintext.
- **Retention:** Verify the retention automation includes the new field in its deletion/anonymization scope.

### Step 5: Review

- Tier 3 (Confidential): Code reviewer verifies handling implementation matches registry entry.
- Tier 4 (Restricted): Security team member must approve the pull request.

---

## 5. Integration with Logging Masking Rules

This registry is the source of truth for the logging framework's PII scrubber configuration. The scrubber must be configured to enforce the `Log Rule` column for every field listed here.

### 5.1 Scrubber Configuration Mapping

| Log Rule | Scrubber Behavior |
|---|---|
| `MASK` | Replace the field value with the masked format specified in the Notes column. If no format is specified, use the default masking format from `structured-log-schema.md` Section 5.2. |
| `EXCLUDE` | Remove the field entirely from the log entry before serialization. If the field appears in the `message` string, redact it. |
| `HASH` | Replace the field value with a one-way hash (SHA-256, truncated to 16 characters). Consistent hashing allows correlation across log entries without exposing the raw value. |
| `SYSTEM_ID_ONLY` | Replace the natural value with the corresponding system identifier (e.g., replace `email` with `user_id`). |

### 5.2 Automated Sync

The scrubber configuration should ideally be generated from this registry to prevent drift. Two approaches:

**Approach A — Build-time generation [RECOMMENDED]:**
A script reads this registry (or a machine-readable version of it) and generates the scrubber configuration file. This runs as part of the CI pipeline. If the registry and scrubber config are out of sync, the build fails.

**Approach B — Runtime configuration:**
The scrubber reads its rules from a configuration store that is updated when the registry changes. A CI check verifies the configuration store matches the registry.

[CUSTOMIZE: select approach and implement]

### 5.3 Testing Requirements

For every PII field in the registry, the following tests must exist:

1. **Masking test:** Emit a log entry containing the field. Assert the serialized output applies the correct log rule.
2. **Message scrubbing test:** Include the PII value in the `message` string of a log entry. Assert the scrubber catches and redacts it.
3. **Error message test:** Throw an exception with the PII value in the exception message. Assert the logged `error_message` field has the value redacted.

Test file location: [CUSTOMIZE: e.g., `tests/logging/pii_scrubber_test.{ext}`]

---

## 6. Integration with Data Retention Automation

The `Retention Limit` column in the registry must be enforced by the automated retention system described in `data-retention-policy.md`.

For each field:
- If the retention limit is tied to account lifetime, the account deletion pipeline must include this field in its deletion cascade.
- If the retention limit is a fixed duration (e.g., "12 months"), the retention automation job must identify records past the limit and delete or anonymize them per the method specified in `data-retention-policy.md` Section 5.
- Anonymization rules: If the retention action is "anonymize" rather than "delete," the anonymization method must be specified in the Notes column (e.g., "replace last octet with 0" for IP addresses, "strip user linkage" for behavioral data).

---

## 7. Audit and Compliance

### 7.1 Quarterly Audit Procedure

1. Export all database schemas and API specifications from production.
2. Scan for fields that match known PII patterns (email format, phone format, name-like fields, address structures).
3. Cross-reference findings against this registry. Flag any field present in schemas but absent from the registry.
4. For each registered field, verify that the actual logging, API, encryption, and retention behavior matches the registry entry.
5. Produce an audit report. Any discrepancies must be resolved within one sprint.

### 7.2 Automated Drift Detection

[CUSTOMIZE: implement one or both of the following]

**Schema scanning:** A CI job or scheduled pipeline scans database migration files and API definition files for new fields matching PII patterns. If a potential PII field is found without a corresponding registry entry, the pipeline fails or raises a warning.

**Runtime log scanning:** A periodic job samples production log output and scans for values matching PII patterns (email regex, phone regex, etc.) that should have been masked or excluded. Findings are reported as P3 security events.

---

## 8. Template for New Entries

Copy this row template when adding a new PII field to the registry:

```markdown
| `{field_name}` | `{service}.{table}` | Confidential / Restricted | MASK / EXCLUDE / HASH / SYSTEM_ID_ONLY | FULL / MASK / OMIT / OWNER_ONLY / ADMIN_ONLY | STANDARD / COLUMN / APPLICATION / KMS | {retention period} | {mask format, regulatory basis, special handling notes} |
```

---

## 9. Related Documents

- `data-classification-policy.md` — Classification tiers and decision tree.
- `data-retention-policy.md` — Retention periods and deletion procedures.
- `structured-log-schema.md` — Log schema, masking formats, and PII handling rules.
- `telemetry-requirements.md` — Ensures telemetry does not leak PII in metric labels or span attributes.
