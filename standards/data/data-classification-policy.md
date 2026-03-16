# Data Classification Policy

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | Data Classification Policy                         |
| Owner        | Security / Compliance Team [CUSTOMIZE]              |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Establish a four-tier data classification system with handling rules for storage, transmission, logging, and access control so that all data is treated proportionally to its sensitivity throughout its lifecycle. |

---

## 1. Scope

This policy applies to **all data** created, received, stored, processed, or transmitted by any system, service, or team member within the organization. Every data field introduced into any schema, API, log entry, or configuration file must be classified under one of the four tiers defined below **before** it reaches a staging or production environment.

---

## 2. Classification Tiers

### Tier 1 — Public

| Attribute | Specification |
|---|---|
| **Definition** | Data explicitly intended for unrestricted public access. Disclosure carries no business, legal, or privacy risk. |
| **Examples** | Marketing copy, public API documentation, published blog posts, open-source code, public status page content, product release notes. |
| **Storage** | No special encryption requirements beyond infrastructure defaults. May reside in public-facing storage (CDN, public S3 buckets). |
| **Transmission** | HTTPS preferred but not strictly required for read-only public content served via CDN. |
| **Logging** | May appear in logs without restriction. |
| **Access Control** | No authentication required for read access. Write access restricted to content owners. |
| **Retention** | Per operational needs; no mandatory minimum. |

### Tier 2 — Internal

| Attribute | Specification |
|---|---|
| **Definition** | Data intended for use within the organization. Disclosure would not cause significant harm but is not intended for public consumption. |
| **Examples** | Internal Slack messages, engineering design documents, non-sensitive configuration values, internal dashboards, team meeting notes, non-PII analytics data, internal tooling URLs. |
| **Storage** | Encrypted at rest (AES-256 or equivalent). Stored only in organization-managed systems. No public-facing storage. |
| **Transmission** | TLS 1.2+ required for all transmission. |
| **Logging** | May appear in internal logs. Must not appear in client-facing error messages or public API responses. |
| **Access Control** | Requires organizational authentication (SSO). Available to all authenticated employees by default. Specific resources may have team-level restrictions. |
| **Retention** | Per operational needs; subject to data retention policy minimums for operational data (24 months). |

### Tier 3 — Confidential

| Attribute | Specification |
|---|---|
| **Definition** | Sensitive business or personal data whose unauthorized disclosure could cause material harm to the organization, its partners, or its users. Includes most PII and sensitive business data. |
| **Examples** | User email addresses, user display names, phone numbers, IP addresses, billing addresses, usage analytics linked to identifiable users, business financial reports, contract terms, partner integration credentials (not secrets — those are Restricted), salary data, customer lists. |
| **Storage** | Encrypted at rest (AES-256 or equivalent) with access-controlled key management. Database-level or column-level encryption for PII fields. Stored only in designated data stores with audit logging enabled. |
| **Transmission** | TLS 1.2+ required. End-to-end encryption required for cross-network transmission. API responses containing Confidential data must be served only over authenticated, encrypted channels. |
| **Logging** | **Must be masked or excluded** from all log entries per the masking rules in `structured-log-schema.md`. Never logged in plaintext. System identifiers (user_id, tenant_id) are acceptable; natural identifiers (email, name, phone) are not. |
| **Access Control** | Requires authentication + explicit authorization. Role-based access control (RBAC) required. Access grants follow least-privilege principle and must be reviewed quarterly. Access logs must be retained for audit. |
| **Retention** | Subject to data retention policy. PII fields have specific retention limits defined in `pii-field-registry-template.md`. |

### Tier 4 — Restricted

| Attribute | Specification |
|---|---|
| **Definition** | Highly sensitive data whose unauthorized disclosure would cause severe harm: legal liability, regulatory penalties, critical security breach, or significant financial loss. |
| **Examples** | Passwords and password hashes, API secret keys, encryption keys, access tokens, refresh tokens, session secrets, Social Security Numbers, government-issued ID numbers, full credit card numbers (PAN), bank account numbers, health records (PHI), biometric data, cryptographic private keys, database connection strings with credentials. |
| **Storage** | Encrypted at rest with dedicated key management (HSM or managed KMS [CUSTOMIZE]). Secrets must be stored in a dedicated secrets manager (e.g., HashiCorp Vault, AWS Secrets Manager [CUSTOMIZE]) — never in source code, configuration files, or environment variables in plaintext. PAN data must comply with PCI DSS requirements. PHI must comply with HIPAA requirements [CUSTOMIZE: applicable regulations]. |
| **Transmission** | TLS 1.3 preferred, TLS 1.2 minimum. End-to-end encryption required. Secrets must never appear in URLs, query parameters, or HTTP headers other than designated authorization headers. |
| **Logging** | **Absolutely prohibited** in any log entry, trace attribute, metric label, error message, or debug output. If accidentally logged, trigger an immediate security incident for log purging. |
| **Access Control** | Requires authentication + explicit authorization + need-to-know justification. Access requires approval from security team or data owner. Access is time-limited where possible. All access is logged and audited. Break-glass procedures for emergency access must be documented. |
| **Retention** | Minimum retention as required by regulation. Maximum retention limited to operational necessity. Destroyed via cryptographic erasure or secure deletion with verification. |

---

## 3. Classification Summary Matrix

| Handling Aspect | Public | Internal | Confidential | Restricted |
|---|---|---|---|---|
| **Encryption at Rest** | Infrastructure default | AES-256 | AES-256 + key management | AES-256 + dedicated KMS/HSM |
| **Encryption in Transit** | HTTPS preferred | TLS 1.2+ | TLS 1.2+ E2E | TLS 1.3 preferred, 1.2 min, E2E |
| **Logging** | Unrestricted | Internal logs only | Masked or excluded | Prohibited |
| **Access Control** | None (read) | Org authentication | RBAC + least privilege | RBAC + need-to-know + approval |
| **Audit Logging** | Not required | Recommended | Required | Required + real-time monitoring |
| **Retention** | As needed | 24 mo operational | Per retention policy + PII limits | Regulatory minimum, destroy when possible |
| **Incident on Exposure** | No action | Internal notification | Security incident (P3) | Security incident (P1), regulatory notification if applicable |

---

## 4. Classification Decision Tree

Use this flowchart to classify any new data field or data set.

```
START: New data field or data set to classify
│
├─ Q1: Is this data explicitly intended for public consumption?
│  ├─ YES → TIER 1: PUBLIC
│  └─ NO ↓
│
├─ Q2: Does this data contain authentication secrets, cryptographic
│       keys, government IDs, payment card numbers, health records,
│       or biometric data?
│  ├─ YES → TIER 4: RESTRICTED
│  └─ NO ↓
│
├─ Q3: Does this data contain personally identifiable information (PII)
│       that could be used to identify, contact, or locate a specific
│       individual? (email, phone, name, address, IP address, device ID,
│       user-linked analytics, location data)
│  ├─ YES → TIER 3: CONFIDENTIAL
│  └─ NO ↓
│
├─ Q4: Does this data contain sensitive business information?
│       (financial reports, contracts, partner terms, salary data,
│        customer lists, competitive intelligence, unreleased product plans)
│  ├─ YES → TIER 3: CONFIDENTIAL
│  └─ NO ↓
│
├─ Q5: Is this data intended only for internal organizational use?
│  ├─ YES → TIER 2: INTERNAL
│  └─ NO ↓
│
└─ DEFAULT → TIER 2: INTERNAL
   (When in doubt, classify as Internal. Reclassify during review.)
```

**Escalation Rule:** If you are uncertain whether data belongs in Tier 3 or Tier 4, classify it as Tier 4 (Restricted) and request a review from the security team. It is always safer to over-classify and downgrade after review than to under-classify.

---

## 5. Classification Examples by Tier

### Tier 1 — Public

| Data | Rationale |
|---|---|
| API documentation published on docs site | Intentionally public, no sensitive content |
| Product changelog | Public-facing, no user data |
| Open-source library code | Licensed for public use |
| Public status page incident updates | Intentionally shared with all users |

### Tier 2 — Internal

| Data | Rationale |
|---|---|
| Sprint planning board content | Internal process, no user data |
| Internal wiki articles on architecture | Helpful internally, no external relevance |
| Non-PII aggregate analytics (e.g., "1000 users signed up this week") | Aggregated, non-identifying |
| Internal tool URLs and configurations (non-secret) | Organizational convenience, not harmful if exposed |

### Tier 3 — Confidential

| Data | Rationale |
|---|---|
| User email address | PII — can identify and contact an individual |
| User display name | PII — can identify an individual |
| IP address | PII under GDPR and other regulations |
| Phone number | PII — can identify and contact an individual |
| User billing address | PII — can locate an individual |
| Partner contract terms | Sensitive business data |
| Revenue reports by customer | Sensitive business data + could expose customer info |
| User activity logs (linked to user ID) | Behavioral PII — reveals individual activity patterns |

### Tier 4 — Restricted

| Data | Rationale |
|---|---|
| Bcrypt password hashes | Authentication material — exposure enables attacks |
| OAuth client secrets | Authentication material — exposure grants unauthorized access |
| JWT signing keys | Cryptographic material — exposure allows token forgery |
| Full credit card number (PAN) | PCI DSS regulated payment data |
| Social Security Number | Government-issued identifier, high fraud risk |
| Database connection string with password | Infrastructure credential — exposure enables data breach |
| User health records | HIPAA-regulated data [CUSTOMIZE: if applicable] |
| Encryption private keys | Cryptographic material — exposure compromises all encrypted data |

---

## 6. New Data Field Review Process

### 6.1 Review Triggers

A data classification review is **required** when any of the following occurs:

1. A new field is added to any database schema, API request/response, configuration, or log output.
2. An existing field's usage changes (e.g., an internal field is now exposed via API).
3. A new external data source or integration is introduced.
4. Data is being moved to a new storage system or environment.
5. A data field's retention period is being changed.
6. Regulatory requirements change for the organization's jurisdiction. [CUSTOMIZE: applicable jurisdictions]

### 6.2 Review Process

1. **Developer** classifies the new field using the decision tree (Section 4) and documents the classification in the pull request.
2. **Code Reviewer** verifies the classification during code review. For Tier 3 and Tier 4 data, the reviewer must explicitly approve the classification and handling implementation.
3. **Security Review** (Tier 4 only): New Restricted data fields require approval from a security team member before merge. The security reviewer verifies encryption, access control, logging exclusion, and retention compliance.
4. **PII Registry Update**: If the field is PII (Tier 3 or Tier 4), the developer must add it to the PII Field Registry (`pii-field-registry-template.md`) as part of the same pull request.

### 6.3 Periodic Review

All data classifications are reviewed quarterly by the security team. The review verifies:

- [ ] All data fields in production schemas are classified.
- [ ] Handling rules match the current classification tier.
- [ ] No Tier 3/4 data appears in logs without masking.
- [ ] Access controls are enforced per tier requirements.
- [ ] Retention limits are being applied correctly.
- [ ] No classification downgrades have occurred without security approval.

---

## 7. Enforcement

| Violation | Response |
|---|---|
| Restricted data logged in plaintext | P1 security incident. Immediate log purging. Post-incident review. |
| Confidential data in logs without masking | P3 security incident. Fix within 24 hours. |
| Restricted data in source code | Block merge. Remove from Git history if already committed. |
| Unclassified data field in production schema | Flag in next quarterly review. Must be classified within one sprint. |
| Confidential/Restricted data in public storage | P1 security incident. Immediate access revocation and investigation. |

---

## 8. Related Documents

- `structured-log-schema.md` — Log masking rules and PII handling.
- `pii-field-registry-template.md` — Registry of all PII fields with handling rules.
- `data-retention-policy.md` — Retention periods by data category.
- Security incident response runbook. [CUSTOMIZE: link]
