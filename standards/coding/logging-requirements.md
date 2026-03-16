---
title: "Logging Requirements"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the mandatory structured logging fields, event categories, level
  guidelines, and safety rules that every service must follow. Consistent
  logging enables cross-service correlation, automated alerting, and
  forensic investigation during incidents.
---

# Logging Requirements

> **Scope:** Every service, background worker, CLI tool, and scheduled job that
> runs in any environment (local development, staging, production). No
> exceptions.

---

## 1. Required Structured Fields

Every log entry emitted at any level **must** include the following fields. Log
entries missing required fields must be rejected by the logging pipeline or
flagged during CI validation.

| Field            | Type     | Format / Values                        | Population Rule                                                                 |
|------------------|----------|----------------------------------------|---------------------------------------------------------------------------------|
| `timestamp`      | string   | ISO 8601 UTC (`2026-03-16T14:32:07.123Z`) | Set by the logging framework at emission time. Never set manually.              |
| `level`          | string   | `DEBUG` / `INFO` / `WARNING` / `ERROR` | Set by the developer at the call site. See Section 3 for guidelines.            |
| `service`        | string   | Service name from deployment config    | Injected once at logger initialization. Must match the service registry name.   |
| `operation`      | string   | Function, endpoint, or job name        | Set by the developer at the call site. Use dot notation: `auth.validate_token`. |
| `correlation_id` | string   | UUID v4 or propagated trace ID         | Extracted from inbound request header or generated at entry point. Propagated to all downstream calls and spawned background jobs. |
| `outcome`        | string   | `SUCCESS` / `FAILURE` / `PARTIAL`      | Set at the conclusion of the operation. Omit only on DEBUG-level entries that are mid-operation traces. |
| `actor_id`       | string   | User ID, service account ID, or `system` | Set when an authenticated actor is available. Use `system` for background jobs and startup operations. |
| `error_code`     | string   | Machine-readable error code            | Set when `outcome` is `FAILURE` or `PARTIAL`. Must match a code from the service's error catalog. Omit on success. |

### 1.1 Optional Enrichment Fields

These fields are not required on every entry but **must** be present when the
context is available:

| Field             | Type     | When required                                                        |
|-------------------|----------|----------------------------------------------------------------------|
| `duration_ms`     | integer  | On every operation that involves I/O (database, HTTP, queue)         |
| `http_method`     | string   | On every HTTP request log entry                                      |
| `http_path`       | string   | On every HTTP request log entry (path only, no query parameters)     |
| `http_status`     | integer  | On every HTTP response log entry                                     |
| `error_message`   | string   | On FAILURE/PARTIAL outcomes. Must not contain secrets or PII.        |
| `stack_trace`     | string   | On ERROR-level entries in non-production environments only            |
| `target_service`  | string   | On external integration calls                                        |
| `queue_name`      | string   | On message publish/consume operations                                |
| `job_id`          | string   | On background job start/complete/fail entries                        |
| `record_id`       | string   | On data mutation entries (the primary key of the affected record)     |
| `mutation_type`   | string   | `CREATE` / `UPDATE` / `DELETE` on data mutation entries              |

### 1.2 Example Log Entry

```json
{
  "timestamp": "2026-03-16T14:32:07.123Z",
  "level": "INFO",
  "service": "billing-service",
  "operation": "invoices.create",
  "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "outcome": "SUCCESS",
  "actor_id": "usr_8xk2m9",
  "duration_ms": 142,
  "http_method": "POST",
  "http_path": "/api/v1/invoices",
  "http_status": 201,
  "record_id": "inv_3f7a9b2c"
}
```

---

## 2. Required Event Categories

The following categories of events **must** be logged. Missing any of these
categories is a release blocker discovered during the observability checklist
review.

### 2.1 Authentication and Authorization Decisions

Log every authentication and authorization decision, both success and failure.

**Success example:**
```json
{
  "timestamp": "2026-03-16T14:32:07.123Z",
  "level": "INFO",
  "service": "api-gateway",
  "operation": "auth.validate_token",
  "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "outcome": "SUCCESS",
  "actor_id": "usr_8xk2m9",
  "duration_ms": 12
}
```

**Failure example:**
```json
{
  "timestamp": "2026-03-16T14:32:07.456Z",
  "level": "WARNING",
  "service": "api-gateway",
  "operation": "auth.validate_token",
  "correlation_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "outcome": "FAILURE",
  "actor_id": "unknown",
  "error_code": "AUTH_TOKEN_EXPIRED",
  "error_message": "Token expired at 2026-03-16T13:00:00Z",
  "duration_ms": 3
}
```

### 2.2 External Integration Calls

Log the start, success, and failure of every call to an external service or API.
Include `target_service` and `duration_ms` on every entry.

**Start:**
```json
{
  "timestamp": "2026-03-16T14:32:08.000Z",
  "level": "INFO",
  "service": "billing-service",
  "operation": "stripe.create_payment_intent",
  "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "actor_id": "usr_8xk2m9",
  "target_service": "stripe"
}
```

**Success:**
```json
{
  "timestamp": "2026-03-16T14:32:08.350Z",
  "level": "INFO",
  "service": "billing-service",
  "operation": "stripe.create_payment_intent",
  "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "outcome": "SUCCESS",
  "actor_id": "usr_8xk2m9",
  "target_service": "stripe",
  "duration_ms": 350
}
```

**Failure:**
```json
{
  "timestamp": "2026-03-16T14:32:08.350Z",
  "level": "ERROR",
  "service": "billing-service",
  "operation": "stripe.create_payment_intent",
  "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "outcome": "FAILURE",
  "actor_id": "usr_8xk2m9",
  "target_service": "stripe",
  "duration_ms": 5003,
  "error_code": "EXTERNAL_TIMEOUT",
  "error_message": "Stripe API call timed out after 5000ms"
}
```

### 2.3 Data Mutations

Log every create, update, and delete operation on persistent data. Include
`record_id` and `mutation_type`. For critical records (financial transactions,
user permissions, security configurations), log before and after values in a
separate audit trail — not in the application log.

```json
{
  "timestamp": "2026-03-16T14:32:09.000Z",
  "level": "INFO",
  "service": "user-service",
  "operation": "users.update_email",
  "correlation_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "outcome": "SUCCESS",
  "actor_id": "usr_8xk2m9",
  "record_id": "usr_4a5b6c",
  "mutation_type": "UPDATE",
  "duration_ms": 28
}
```

### 2.4 Background Job Execution

Log job start, completion, and failure. Include `job_id` on every entry.

**Start:**
```json
{
  "timestamp": "2026-03-16T15:00:00.000Z",
  "level": "INFO",
  "service": "worker-service",
  "operation": "jobs.send_invoice_emails",
  "correlation_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
  "actor_id": "system",
  "job_id": "job_7x8y9z"
}
```

**Completion:**
```json
{
  "timestamp": "2026-03-16T15:00:14.500Z",
  "level": "INFO",
  "service": "worker-service",
  "operation": "jobs.send_invoice_emails",
  "correlation_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
  "outcome": "SUCCESS",
  "actor_id": "system",
  "job_id": "job_7x8y9z",
  "duration_ms": 14500
}
```

**Failure:**
```json
{
  "timestamp": "2026-03-16T15:00:14.500Z",
  "level": "ERROR",
  "service": "worker-service",
  "operation": "jobs.send_invoice_emails",
  "correlation_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
  "outcome": "FAILURE",
  "actor_id": "system",
  "job_id": "job_7x8y9z",
  "duration_ms": 14500,
  "error_code": "SMTP_CONNECTION_REFUSED",
  "error_message": "Failed to connect to mail relay after 3 retries"
}
```

### 2.5 Schema and Contract Validation Failures

Log every request or message that fails schema validation. These entries are
critical for diagnosing integration issues and detecting malformed input from
clients or upstream services.

```json
{
  "timestamp": "2026-03-16T14:33:00.000Z",
  "level": "WARNING",
  "service": "billing-service",
  "operation": "invoices.create",
  "correlation_id": "e5f6a7b8-c9d0-1234-efab-345678901234",
  "outcome": "FAILURE",
  "actor_id": "usr_8xk2m9",
  "error_code": "SCHEMA_VALIDATION_FAILED",
  "error_message": "Field 'line_items[0].amount' must be a positive number, got -5.00",
  "http_method": "POST",
  "http_path": "/api/v1/invoices",
  "http_status": 422
}
```

---

## 3. Log Level Guidelines

### 3.1 DEBUG

**Use for:** Internal state useful only during active development or when
diagnosing a specific production issue with elevated log levels temporarily
enabled.

**Examples:**
- Variable values at key decision points in an algorithm.
- Cache hit/miss details.
- SQL query parameters (in non-production environments only).
- Intermediate calculation results.

**Rules:**
- DEBUG is **disabled by default** in all non-local environments.
- DEBUG log entries must **never** contain secrets, tokens, or PII.
- Enabling DEBUG in production requires an incident ticket and auto-reverts
  after a configured TTL (maximum 1 hour).

### 3.2 INFO

**Use for:** Normal operational events that confirm the system is behaving
as expected. An operator reviewing INFO logs should see a clear story of
what the system did.

**Examples:**
- Service started and is listening on port 8080.
- Background job `send_invoice_emails` completed successfully in 14.5s.
- External call to Stripe `create_payment_intent` succeeded in 350ms.
- User `usr_8xk2m9` created invoice `inv_3f7a9b2c`.
- Health check passed.
- Configuration loaded from environment `production`.

**Rules:**
- INFO is the default production log level.
- Every request/response cycle should produce at least one INFO entry.
- Do not use INFO for per-iteration logging in tight loops; aggregate instead.

### 3.3 WARNING

**Use for:** Unexpected but handled conditions. Something went wrong, the system
recovered, but an operator should know it happened because repeated occurrences
may indicate a systemic problem.

**Examples:**
- Retrying failed database connection (attempt 2 of 3).
- Falling back to cached exchange rate because the rate API is unreachable.
- Client sent a deprecated API version; request was still processed.
- Authentication token is expired; returning 401.
- Rate limit threshold reached for client IP.
- Request payload failed schema validation; returning 422.

**Rules:**
- WARNING entries must include enough context to diagnose why the warning occurred.
- If a WARNING is expected and routine (e.g., health check probes failing during
  deployment), consider whether it should be INFO instead.

### 3.4 ERROR

**Use for:** Failures that require investigation. Something broke, the system
could not recover, and someone needs to look at it.

**Examples:**
- Unhandled exception in request handler.
- External service (Stripe, SendGrid) returned 500 after all retries exhausted.
- Database connection pool exhausted; requests are being rejected.
- Background job failed permanently after maximum retry attempts.
- Data integrity violation detected (e.g., orphaned foreign key).
- Circuit breaker opened for external dependency.

**Rules:**
- Every ERROR entry must have an `error_code` that maps to a known failure mode.
- ERROR entries should be actionable — reading the entry should tell the operator
  what happened, what the impact is, and where to look next.
- ERROR entries in production trigger alerting (see telemetry requirements).
- Do not use ERROR for expected client errors (invalid input, expired tokens).
  Those are WARNING at most.

---

## 4. Logging Safety Rules

### 4.1 Never Log Secrets

The following must **never** appear in any log entry at any log level:

- Authentication tokens (JWTs, API keys, session tokens, OAuth tokens).
- API keys or secret keys for any service.
- Passwords (plaintext, hashed, or encrypted).
- Private keys, certificates, or signing secrets.
- Database connection strings containing credentials.
- Webhook signing secrets.

**Enforcement:** CI must include a log output scan (e.g., pattern-matching tests
or a dedicated secret scanner) that verifies no test log output contains patterns
matching known secret formats.

### 4.2 Redact PII Per Registry

Personally identifiable information (PII) must be **redacted or masked** before
logging. The PII field registry below defines the minimum set of fields that
require protection:

| PII Field         | Masking Strategy                              | Example Output          |
|-------------------|-----------------------------------------------|-------------------------|
| Email address     | Show first 2 chars + domain                   | `ry***@example.com`     |
| Full name         | Show first initial only                        | `R. M.`                 |
| Phone number      | Show last 4 digits only                        | `***-***-5678`          |
| IP address        | Hash or omit in application logs               | `[ip_redacted]`         |
| Physical address  | Omit entirely from application logs            | `[address_redacted]`    |
| SSN / Tax ID      | Never log under any circumstances              | `[ssn_redacted]`        |
| Date of birth     | Omit entirely from application logs            | `[dob_redacted]`        |
| Credit card number| Never log; if unavoidable, last 4 digits only  | `****-****-****-4242`   |

> **[CUSTOMIZE]** Add project-specific PII fields to this registry based on the
> data your system processes.

### 4.3 Forensic Investigation Balance

Logs must contain **enough** context to reconstruct what happened during an
incident without violating the rules above. Specifically:

- Log the `record_id` (primary key) of affected records so investigators can
  look up details in the database.
- Log the `actor_id` so actions can be attributed.
- Log the `correlation_id` so the full request chain can be reconstructed.
- Log `error_code` and a safe `error_message` (no secrets, no PII) so failure
  modes can be classified without reading source code.
- Log `duration_ms` on I/O operations so performance degradation can be detected.

---

## 5. Correlation ID Propagation

### 5.1 Propagation Chain

```
Inbound request (X-Correlation-Id header or generate new UUID v4)
    │
    ├── Application log entries (correlation_id field)
    │
    ├── Database queries (comment with correlation_id if supported)
    │
    ├── Outbound HTTP calls (X-Correlation-Id header)
    │
    ├── Message queue publishes (correlation_id message attribute)
    │
    ├── Outbound response (X-Correlation-Id response header)
    │
    └── Spawned background jobs (correlation_id job metadata)
```

### 5.2 Rules

- If an inbound request includes `X-Correlation-Id`, use that value.
- If no correlation ID is present, generate a new UUID v4.
- The same correlation ID must appear on **every** log entry, outbound call,
  and published message within the scope of that request.
- Background jobs spawned by a request carry the originating correlation ID
  **and** generate a child span ID for their own operations.

---

## 6. Compliance Verification

| Check                                        | Enforcement point | Blocking? |
|----------------------------------------------|-------------------|:---------:|
| All required fields present in log output    | CI (log schema test) | Yes    |
| No secrets in test log output                | CI (pattern scan)    | Yes    |
| PII fields masked per registry               | CI (log output test) | Yes    |
| Correlation ID propagated end-to-end         | Integration test     | Yes    |
| All required event categories logged         | Code review          | Yes    |
| Log level usage follows guidelines           | Code review          | Yes    |

---

## 7. References

- [Coding Standards](./coding-standards.md)
- [Telemetry Requirements](../observability/telemetry-requirements.md)
- [Structured Log Schema](../observability/structured-log-schema.md)
- [Security Requirements](../security/security-requirements.md)
