# Data Retention Policy

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | Data Retention Policy                              |
| Owner        | Security / Compliance Team [CUSTOMIZE]              |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Define minimum and maximum retention periods for all data categories, PII-specific limits, backup requirements, deletion verification procedures, and compliance obligations so data is retained only as long as necessary and destroyed reliably when its retention window expires. |

---

## 1. Scope

This policy applies to all data stored, processed, or transmitted by any system operated by the organization, including:

- Databases (relational, document, key-value, graph).
- Object/file storage (S3, GCS, Azure Blob, local filesystems [CUSTOMIZE]).
- Log aggregation systems.
- Message queues and event streams.
- Caches and temporary storage.
- Backups and archives.
- Third-party SaaS systems that store organizational data. [CUSTOMIZE: list known vendors]

Data not covered by a specific category below defaults to the **Operational Data** retention period (24 months) until explicitly classified.

---

## 2. Retention Periods by Data Category

### 2.1 Operational Data

| Attribute | Value |
|---|---|
| **Definition** | Data generated during normal application operation that supports current business functions: user records, transaction records, application state, content created by users, service-to-service communication records. |
| **Minimum Retention** | 24 months from creation or last modification. |
| **Maximum Retention** | No hard maximum for non-PII operational data. PII fields within operational data are subject to PII limits (Section 3). |
| **Rationale** | Supports customer service, dispute resolution, business continuity, and trend analysis over a reasonable operational window. |
| **Storage Location** | Primary database(s) + backup. [CUSTOMIZE] |
| **Review Trigger** | If data is not accessed or modified for 18 months, evaluate for archival or deletion. |

### 2.2 Audit Logs

| Attribute | Value |
|---|---|
| **Definition** | Records of who did what, when, and from where. Includes authentication events, authorization decisions, data access logs, administrative actions, configuration changes, and compliance-relevant events. |
| **Minimum Retention** | 36 months from event timestamp. |
| **Maximum Retention** | 60 months, unless regulatory requirements mandate longer. [CUSTOMIZE: regulatory requirements] |
| **Rationale** | Supports security investigations, compliance audits, forensic analysis, and regulatory obligations that may look back 3+ years. |
| **Storage Location** | Append-only audit log store with tamper detection. [CUSTOMIZE: e.g., immutable S3 bucket, dedicated audit database with write-only access] |
| **Integrity** | Audit logs must be stored in a manner that prevents modification or deletion by application code or standard database operations. Only the security team or a dedicated retention automation process may purge expired audit logs. |

### 2.3 Security Logs

| Attribute | Value |
|---|---|
| **Definition** | Logs specifically related to security events: authentication attempts (success and failure), firewall and WAF logs, intrusion detection events, vulnerability scan results, security incident records, access anomaly detections. |
| **Minimum Retention** | 12 months from event timestamp. |
| **Maximum Retention** | 36 months. Extended to 60 months if the log is related to an active or unresolved security investigation. |
| **Rationale** | Supports incident response, threat hunting, forensic analysis, and compliance requirements (SOC 2, ISO 27001, GDPR breach documentation [CUSTOMIZE]). |
| **Storage Location** | Security log aggregation system with restricted access. [CUSTOMIZE] |
| **Access** | Read access limited to security team and authorized incident responders. No application-level access. |

### 2.4 Application Logs (General)

| Attribute | Value |
|---|---|
| **Definition** | Structured log output from application services as defined in `structured-log-schema.md`. Includes INFO, WARN, ERROR, and FATAL log entries. |
| **Minimum Retention** | 12 months for ERROR and FATAL levels. 6 months for WARN level. 3 months for INFO level. |
| **Maximum Retention** | 24 months. |
| **Rationale** | Supports debugging, performance analysis, and incident post-mortems over a reasonable lookback window while managing storage costs. |
| **Storage Location** | Log aggregation system. [CUSTOMIZE: e.g., Elasticsearch, Loki, Datadog Logs] |
| **Tiering** | Logs older than 30 days may be moved to cold storage with slower query performance but lower cost. |

### 2.5 User Content

| Attribute | Value |
|---|---|
| **Definition** | Content created or uploaded by users: documents, files, messages, comments, media, profile information. |
| **Minimum Retention** | Per regulatory requirements. [CUSTOMIZE: e.g., GDPR requires deletion upon valid request; CCPA similar. If no regulatory requirement applies, retain for duration of account plus 90 days after account deletion.] |
| **Maximum Retention** | Account lifetime + 90 days post-deletion, unless legal hold or regulatory requirement mandates longer. [CUSTOMIZE] |
| **Rationale** | Users expect their content to persist while they have an active account. Post-deletion grace period allows for account recovery and legal compliance. |
| **Deletion Trigger** | Account deletion request (user-initiated or admin-initiated), regulatory deletion request (GDPR Art. 17, CCPA [CUSTOMIZE]), or expiration of the post-deletion grace period. |
| **Special Handling** | User content deletion must cascade to all copies: primary storage, CDN caches, search indexes, backup systems (mark for exclusion from future restores). |

### 2.6 Temporary and Cache Data

| Attribute | Value |
|---|---|
| **Definition** | Short-lived data used for performance optimization, session management, or intermediate computation: Redis/Memcached entries, session tokens, temporary file uploads, processing queues, rate limiting counters. |
| **Maximum Retention** | 30 days. Most items should have TTLs measured in minutes to hours. |
| **Minimum Retention** | None. May be evicted at any time. |
| **Rationale** | Temporary data has no long-term value and increases attack surface if retained. Short TTLs limit exposure. |
| **Implementation** | All cache entries **must** have explicit TTL values set. No cache entry may be configured with infinite TTL. Session data TTL must not exceed 24 hours for active sessions and 30 minutes for idle sessions. [CUSTOMIZE: session timeout values] |
| **Monitoring** | Alert if cache storage utilization exceeds 80% or if entries without TTL are detected. |

### 2.7 Metric and Telemetry Data

| Attribute | Value |
|---|---|
| **Definition** | Time-series metrics, distributed traces, and performance telemetry collected by observability systems. |
| **Minimum Retention** | Raw resolution: 30 days. Downsampled (1-minute resolution): 12 months. Downsampled (1-hour resolution): 24 months. |
| **Maximum Retention** | 36 months at any resolution. |
| **Rationale** | Full-resolution data is needed for recent incident investigation. Downsampled data supports capacity planning and long-term trend analysis. |
| **Storage Location** | Metrics backend. [CUSTOMIZE: e.g., Prometheus + Thanos, Datadog, InfluxDB] |

---

## 3. PII Retention Limits

PII fields are subject to stricter retention limits that override the general category limits above. These limits apply regardless of which data category the field belongs to.

| PII Category | Maximum Active Retention | Post-Account-Deletion Retention | Deletion Method |
|---|---|---|---|
| **Email address** | Account lifetime | 90 days then hard delete | Row deletion or column nullification + index rebuild |
| **Phone number** | Account lifetime | 90 days then hard delete | Row deletion or column nullification |
| **Display name** | Account lifetime | 90 days then hard delete | Row deletion or column nullification |
| **Billing address** | Transaction retention period (24 months from transaction) or account lifetime, whichever is longer | 90 days then hard delete | Row deletion or column nullification |
| **IP address** | 12 months from collection | N/A — delete at 12 months regardless of account status | Anonymization (replace last octet with 0) or deletion |
| **Location data** | 6 months from collection | N/A — delete at 6 months regardless of account status | Hard delete |
| **Device identifiers** | Account lifetime | 30 days then hard delete | Hard delete |
| **Behavioral analytics (user-linked)** | 24 months, then anonymize | 30 days then anonymize or delete | Anonymization (strip user linkage) or deletion |
| **Government IDs** (Tier 4 Restricted) | Only as long as legally required for identity verification [CUSTOMIZE] | Hard delete immediately upon account deletion unless legal hold | Cryptographic erasure |
| **Payment card data** (Tier 4 Restricted) | Do not store — delegate to PCI-compliant payment processor. If tokenized reference is stored: account lifetime. | 90 days then hard delete reference | Hard delete of token reference |

**Override Rule:** If a regulatory requirement mandates a longer retention period for specific PII (e.g., tax records requiring 7 years), the regulatory requirement takes precedence. Document the override, the specific regulation, and the extended retention period in the PII Field Registry.

---

## 4. Backup Requirements

### 4.1 Backup Schedule

| Backup Type | Frequency | Scope | Retention |
|---|---|---|---|
| **Full database backup** | Daily at [CUSTOMIZE: time, e.g., 02:00 UTC] | All production databases | 30 days rolling |
| **Incremental/differential backup** | Every 6 hours [CUSTOMIZE] | Changes since last full backup | 7 days rolling |
| **Transaction log / WAL backup** | Continuous (point-in-time recovery) | Database transaction logs | 7 days rolling |
| **Object storage backup** | Daily snapshot or cross-region replication | User-uploaded content, static assets | 30 days rolling |
| **Configuration backup** | On every change (GitOps) + daily snapshot | Infrastructure configuration, secrets vault metadata (not secret values) | 90 days rolling |

### 4.2 Backup Storage

- Backups must be stored in a geographically separate location from the primary data. [CUSTOMIZE: e.g., cross-region S3, separate cloud account]
- Backups must be encrypted at rest using a separate encryption key from the primary data encryption key.
- Backup storage access is restricted to the infrastructure/platform team and automated backup systems. Application code and developers must not have direct access to backup storage.
- Backup encryption keys must be stored in a separate key management system from the primary encryption keys.

### 4.3 Restore Testing

| Test Type | Frequency | Scope | Success Criteria | Owner |
|---|---|---|---|---|
| **Full restore test** | Quarterly | Restore most recent full backup to isolated environment | Data integrity verified, application functional, restore completes within RTO [CUSTOMIZE: RTO target, e.g., 4 hours] | Platform / SRE team |
| **Point-in-time recovery test** | Quarterly (alternating with full restore) | Restore to a specific timestamp within the last 7 days | Correct data state at target timestamp verified | Platform / SRE team |
| **Object storage restore test** | Semi-annually | Restore a sample of user-uploaded content | Files intact, accessible, checksums match | Platform / SRE team |
| **Table-level restore test** | Annually | Restore a single table/collection from backup | Table data matches expected state, no cross-table corruption | Platform / SRE team |

### 4.4 Backup Monitoring

- Alert if any scheduled backup fails to complete.
- Alert if backup size deviates more than 30% from the 7-day rolling average (may indicate data loss or unexpected growth).
- Alert if backup age exceeds 2x the scheduled interval.
- Monthly backup storage cost report reviewed by platform team lead.

---

## 5. Deletion and Purging

### 5.1 Deletion Methods by Sensitivity

| Data Classification | Deletion Method | Verification |
|---|---|---|
| **Public / Internal** | Standard database deletion (DELETE operation). Storage reclaimed by system. | Verify row count reduction. Spot-check query returns no results for deleted records. |
| **Confidential (PII)** | Hard delete from primary storage. Nullify or delete from all replicas, search indexes, and CDN caches. Mark for exclusion from backup restores. | Automated verification script confirms field is null/absent across all known storage locations. Manual audit for first 3 executions of a new deletion pipeline. |
| **Restricted** | Cryptographic erasure (destroy encryption key) where field-level encryption is used. Otherwise, secure overwrite + deletion. | Verify key destruction in KMS audit log. Verify data is unrecoverable by attempting read with old key reference. |

### 5.2 Deletion Verification Process

Every automated deletion process must include:

1. **Pre-deletion snapshot:** Record the count and sample of records to be deleted (without including PII content in the snapshot).
2. **Execution:** Run deletion in batches to avoid database overload. Log each batch with count of records processed.
3. **Post-deletion verification:** Query all known storage locations to confirm deletion. For Confidential/Restricted data, this includes:
   - Primary database
   - Read replicas
   - Search indexes (Elasticsearch, Algolia, etc. [CUSTOMIZE])
   - CDN and application caches
   - Analytics and reporting databases
   - Data warehouse / data lake [CUSTOMIZE]
4. **Verification report:** Automated report generated after each deletion run. Report includes: data category, record count deleted, storage locations verified, any failures, timestamp. Report stored as part of the audit log (36-month retention).
5. **Backup handling:** Deleted data may persist in backups until the backup expires (30-day rolling). For Restricted data subject to regulatory deletion (e.g., GDPR erasure request), document that the data will be purged from backups as they rotate. If earlier purging from backups is required, perform targeted backup redaction. [CUSTOMIZE: backup redaction capability]

### 5.3 Deletion Automation

- Retention-based deletion **must** be automated. Manual deletion is not acceptable for production data at scale.
- Automated deletion jobs run on a schedule [CUSTOMIZE: e.g., daily at 04:00 UTC] and process all records past their retention window.
- Deletion jobs emit metrics: `retention.records_deleted_total` (labels: `category`, `storage`), `retention.deletion_errors_total`, `retention.run_duration_seconds`.
- Alert if deletion job fails to run within 2x its scheduled interval.
- Alert if deletion error rate exceeds 1% of processed records.

---

## 6. Legal Hold

When data is subject to a legal hold (litigation, regulatory investigation, law enforcement request):

1. **Hold activation:** Legal/compliance team notifies engineering with specific data scope (users, date range, data types).
2. **Retention override:** Automated deletion is suspended for data matching the hold scope. Hold scope is stored as a configuration entry in the retention system.
3. **Segregation:** Held data is tagged but not segregated unless counsel requests isolation.
4. **Duration:** Hold remains in effect until explicitly released by the legal/compliance team.
5. **Release:** Upon release, data returns to normal retention schedule. If the retention window has already passed, data enters the next scheduled deletion cycle.
6. **Audit:** All hold activations, modifications, and releases are recorded in the audit log.

---

## 7. Retention Schedule Summary

| Data Category | Min Retention | Max Retention | Deletion Trigger |
|---|---|---|---|
| Operational data | 24 months | No hard max (PII limits apply) | Age + inactivity review at 18 months |
| Audit logs | 36 months | 60 months | Age |
| Security logs | 12 months | 36 months (60 if active investigation) | Age |
| Application logs (ERROR/FATAL) | 12 months | 24 months | Age |
| Application logs (WARN) | 6 months | 24 months | Age |
| Application logs (INFO) | 3 months | 24 months | Age |
| User content | Regulatory minimum [CUSTOMIZE] | Account + 90 days | Account deletion + grace period |
| Temporary / cache | None | 30 days | TTL expiration |
| Metrics (raw) | 30 days | 30 days | Age |
| Metrics (1-min downsampled) | 12 months | 12 months | Age |
| Metrics (1-hr downsampled) | 24 months | 36 months | Age |
| Backups (full) | 30 days rolling | 30 days rolling | Age |
| Backups (incremental) | 7 days rolling | 7 days rolling | Age |
| PII fields | See Section 3 | See Section 3 | See Section 3 |

---

## 8. Compliance and Review

| Activity | Frequency | Owner |
|---|---|---|
| Review retention periods against regulatory changes | Quarterly | Legal / Compliance |
| Verify automated deletion jobs are running and producing verification reports | Monthly | Platform / SRE team |
| Full restore test | Quarterly | Platform / SRE team |
| Audit log integrity verification | Quarterly | Security team |
| PII retention compliance audit | Semi-annually | Security + Compliance |
| Update this policy | Annually or upon regulatory change | Security / Compliance team [CUSTOMIZE] |

---

## 9. Related Documents

- `data-classification-policy.md` — Classification tiers that determine handling and retention rules.
- `pii-field-registry-template.md` — Specific PII fields with per-field retention limits.
- `structured-log-schema.md` — Log schema and PII masking rules.
- Incident response runbook. [CUSTOMIZE: link]
- Disaster recovery plan. [CUSTOMIZE: link]
