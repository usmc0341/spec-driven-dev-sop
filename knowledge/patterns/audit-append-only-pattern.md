# Audit Append-Only Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Audit Append-Only Pattern                          |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for maintaining an immutable, append-only audit log that supports compliance, incident investigation, and operational accountability. |

---

## Problem

Audit logs that permit UPDATE or DELETE operations are not trustworthy. An attacker who gains write access to the audit table can erase evidence of their actions. An application bug can accidentally overwrite audit records. A well-intentioned "correction" can destroy the original record, breaking the chain of evidence. The result is an audit trail that cannot be relied upon for compliance audits, forensic investigations, or dispute resolution.

### Symptoms

- Compliance auditors flag the audit system as non-compliant because records can be modified.
- Incident investigations discover gaps in the audit trail where records were deleted or overwritten.
- Audit entries show "system" or "unknown" as the actor, making attribution impossible.
- Corrections to audit data overwrite the original entry, losing the original record.

---

## When to Use

Apply this pattern to every audit log that serves one or more of the following purposes:

1. **Compliance** -- Regulatory requirements mandate an immutable record of data access, modification, or system events (SOC 2, HIPAA, GDPR Article 30, PCI DSS).
2. **Incident investigation** -- The organization needs a reliable timeline of events for post-incident forensics.
3. **Operational accountability** -- Business processes require attribution of actions to specific users for dispute resolution or internal governance.

---

## Rules

### Rule 1: No UPDATE or DELETE on Audit Records

The audit table must not permit UPDATE or DELETE operations from any application code path. This is enforced at the database level, not just at the application level.

### Rule 2: Corrections via Append

When an audit entry needs to be corrected (e.g., misclassified action, incorrect metadata), the correction is recorded as a new audit entry that references the original entry's ID. The original entry remains unchanged.

```json
{
  "audit_id": "evt-00457",
  "correlation_id": "corr-00123",
  "action": "CORRECTION",
  "corrects_audit_id": "evt-00342",
  "correction_reason": "Original entry misclassified action as DELETE; actual action was SOFT_DELETE",
  "actor_id": "user-789",
  "timestamp": "2026-03-15T14:22:00Z"
}
```

### Rule 3: Required Fields

Every audit entry must contain the following fields:

| Field            | Type        | Description                                                  |
|------------------|-------------|--------------------------------------------------------------|
| `audit_id`       | UUID / ULID | Unique identifier for this audit entry.                      |
| `correlation_id` | UUID / ULID | Request-scoped identifier linking related audit entries and log events. |
| `actor_id`       | String      | The authenticated identity of the user or service that performed the action. Must be a real user identity, not "system" or a service name (see Rule 4). |
| `timestamp`      | ISO 8601    | Server-side timestamp (UTC) of when the action occurred. Must be assigned by the server, not the client. |
| `action`         | String      | The action performed, from a controlled vocabulary (e.g., CREATE, READ, UPDATE, DELETE, LOGIN, LOGOUT, EXPORT, CORRECTION). |
| `resource_type`  | String      | The type of resource acted upon (e.g., "order", "user", "integration"). |
| `resource_id`    | String      | The identifier of the specific resource acted upon.          |
| `outcome`        | String      | The result of the action: SUCCESS, FAILURE, DENIED.          |
| `metadata`       | JSONB       | Additional context (e.g., changed fields, request source IP, user agent). |

### Rule 4: Actor Attribution Must Be Real User

The `actor_id` field must contain the authenticated user's identity (user ID, email, or SSO subject). It must never be:

- "system"
- The service name (e.g., "order-service")
- "unknown" or empty
- A service account identity when the action was initiated by a human user

For actions initiated by automated processes (scheduled jobs, system health checks), the `actor_id` should identify the specific automated process (e.g., "scheduler:daily-cleanup") and the `metadata` should indicate that the action was automated.

For actions initiated by a human through an API, the `actor_id` must be the authenticated human user, even if the request passes through multiple services. The originating user identity must be propagated through the call chain.

---

## Database Enforcement

### Option A: Database Permissions (Preferred)

Create a dedicated database role for audit writes that has only INSERT permission on the audit table. Revoke UPDATE and DELETE from all roles including the application's primary role.

```sql
-- Create the audit table
CREATE TABLE audit_log (
    audit_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    correlation_id UUID NOT NULL,
    actor_id       VARCHAR(255) NOT NULL,
    timestamp      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    action         VARCHAR(50) NOT NULL,
    resource_type  VARCHAR(100) NOT NULL,
    resource_id    VARCHAR(255) NOT NULL,
    outcome        VARCHAR(20) NOT NULL,
    metadata       JSONB DEFAULT '{}',
    corrects_audit_id UUID REFERENCES audit_log(audit_id)
);

-- Revoke destructive permissions from application role
REVOKE UPDATE, DELETE ON audit_log FROM app_role;

-- Grant only INSERT and SELECT
GRANT INSERT, SELECT ON audit_log TO app_role;
```

### Option B: Database Trigger (Defense in Depth)

Add a trigger that prevents UPDATE and DELETE even from privileged roles:

```sql
CREATE OR REPLACE FUNCTION prevent_audit_modification()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Audit log records cannot be modified or deleted. Use a CORRECTION entry instead.';
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER audit_log_immutable
    BEFORE UPDATE OR DELETE ON audit_log
    FOR EACH ROW
    EXECUTE FUNCTION prevent_audit_modification();
```

### Option C: Append-Only Table (Database-Specific)

Some databases support append-only or immutable table configurations natively. Use these features where available (e.g., TimescaleDB hypertables with retention policies, or cloud-native audit services).

### Recommended Approach

Use Option A (permission-based) as the primary control and Option B (trigger-based) as defense in depth. Both together ensure that neither application code nor direct database access can modify audit records.

---

## Indexing and Retention

### Required Indexes

```sql
CREATE INDEX idx_audit_log_correlation ON audit_log (correlation_id);
CREATE INDEX idx_audit_log_actor ON audit_log (actor_id, timestamp);
CREATE INDEX idx_audit_log_resource ON audit_log (resource_type, resource_id, timestamp);
CREATE INDEX idx_audit_log_timestamp ON audit_log (timestamp);
```

### Retention Policy

- **Hot storage** (fast query): minimum 90 days.
- **Warm storage** (queryable archive): minimum 1 year.
- **Cold storage** (compliance archive): per regulatory requirement (typically 5-7 years).

Retention is implemented via table partitioning (e.g., monthly partitions) and partition rotation to warm/cold storage. Partitions are never dropped within the compliance retention window.

---

## Test Requirements

1. **Append-only enforcement** -- Attempt to UPDATE an audit record; verify the database rejects the operation with an error. Attempt to DELETE an audit record; verify the database rejects the operation with an error.
2. **Required fields validation** -- Insert an audit entry missing each required field one at a time; verify the database or application rejects the insert with a specific error for each missing field.
3. **Correction via append** -- Insert an original audit entry; insert a correction entry referencing the original; verify the original entry is unchanged and the correction entry exists with a valid `corrects_audit_id`.
4. **Actor attribution** -- Trigger an audited action with an authenticated user; verify the `actor_id` field contains the user's identity, not "system" or the service name.
5. **Correlation ID propagation** -- Make a request that triggers multiple audited actions; verify all resulting audit entries share the same `correlation_id`.
6. **Timestamp server-assigned** -- Insert an audit entry with a client-provided timestamp field; verify the stored timestamp is the server-assigned value, not the client-provided value.
7. **Outcome recording** -- Trigger a successful action and a denied action; verify the audit entries have `outcome` values of "SUCCESS" and "DENIED" respectively.
8. **Query by resource** -- Insert multiple audit entries for different resources; query by `resource_type` and `resource_id`; verify only the matching entries are returned, ordered by timestamp.

---

## Related Documents

- [Avoid Generic Actor Attribution](../anti-patterns/avoid-generic-actor-attribution.md)
- [Idempotency Pattern](idempotency-pattern.md)
- [Credential Encryption Pattern](credential-encryption-pattern.md)
