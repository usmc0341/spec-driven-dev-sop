# Idempotency Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Idempotency Pattern                                |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for ensuring that retried write operations produce the same outcome as the original request, preventing duplicate records, double charges, or inconsistent state. |

---

## Problem

Clients retry failed or timed-out write requests (POST, PUT, PATCH) due to network interruptions, load-balancer retries, or application-level retry policies. Without idempotency handling, each retry creates a duplicate resource, applies a duplicate mutation, or triggers a duplicate side effect (e.g., sending a second payment, creating a second subscription, emitting a second event).

### Symptoms

- Duplicate rows in the database with identical business payloads but different primary keys.
- Financial ledger entries appearing twice for the same transaction.
- Downstream systems receiving duplicate event notifications.
- Customer complaints about double charges or duplicate emails.

---

## When to Use

Apply this pattern to every write endpoint that meets any of the following criteria:

1. **Creates a resource** -- POST endpoints that insert new records.
2. **Triggers a side effect** -- Operations that send emails, enqueue jobs, initiate payments, or call external APIs.
3. **Is exposed to unreliable networks** -- Any endpoint callable from mobile clients, webhook senders, or inter-service calls over the network.

Do **not** use this pattern for naturally idempotent operations (PUT that replaces the full resource, DELETE by ID) unless they trigger non-idempotent side effects.

---

## Implementation

### Step 1: Caller Generates a Unique Idempotency Key

The client generates a UUID v4 (or equivalent universally unique identifier) and sends it in a request header:

```
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
```

The key must be unique per logical operation. If the client retries the same logical operation, it resends the same key. If the client initiates a new operation, it generates a new key.

### Step 2: Server Checks for Existing Key

Before executing business logic, the server queries the idempotency store:

```
SELECT status, response_code, response_body
FROM idempotency_keys
WHERE key = :idempotency_key
  AND endpoint = :endpoint
FOR UPDATE;
```

The `FOR UPDATE` lock prevents a race condition where two concurrent retries both see "no existing key" and both proceed.

Three outcomes:

| Existing Record Status | Server Action |
|------------------------|---------------|
| Not found              | Proceed to Step 3 (create record, execute operation). |
| `processing`           | Return 409 Conflict ("Request is currently being processed"). |
| `completed`            | Return the cached response (Step 5). |

### Step 3: Create Idempotency Record and Execute Operation

Within a single database transaction:

1. Insert the idempotency record with status `processing`:

```sql
INSERT INTO idempotency_keys (key, endpoint, status, created_at)
VALUES (:key, :endpoint, 'processing', NOW());
```

2. Execute the business logic (create resource, trigger side effect).
3. If the business logic succeeds, update the record to `completed` with the response (Step 4).
4. If the business logic fails, delete the idempotency record (allowing the client to retry).

### Step 4: Store the Result

After successful execution, store the response alongside the idempotency record:

```sql
UPDATE idempotency_keys
SET status = 'completed',
    response_code = :http_status,
    response_body = :serialized_response,
    completed_at = NOW()
WHERE key = :key AND endpoint = :endpoint;
```

### Step 5: Return Cached Response on Duplicate

When a duplicate request arrives and the record status is `completed`, return the stored response verbatim -- same HTTP status code and response body. The client cannot distinguish this from a fresh response.

---

## Key Storage

### Schema

```sql
CREATE TABLE idempotency_keys (
    key          UUID         NOT NULL,
    endpoint     VARCHAR(255) NOT NULL,
    status       VARCHAR(20)  NOT NULL DEFAULT 'processing',
    response_code INTEGER,
    response_body JSONB,
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    PRIMARY KEY (key, endpoint)
);

CREATE INDEX idx_idempotency_keys_created ON idempotency_keys (created_at);
```

### Retention

Idempotency records should be retained for a period that exceeds the maximum client retry window. Recommended: 24 hours for synchronous APIs, 7 days for webhook-triggered operations. A scheduled cleanup job deletes records older than the retention period.

### Storage Backend

Use the same database as the business data to enable transactional guarantees (Steps 3 and 4 in the same transaction). If the business data store does not support transactions with the idempotency store, use a distributed lock (Redis SETNX with TTL) as a fallback, accepting the risk of a narrow race window.

---

## Row-Level Locking

The `SELECT ... FOR UPDATE` in Step 2 is critical. Without it, two concurrent requests with the same idempotency key can both read "not found" and both proceed, defeating the pattern. The lock must be held for the duration of the business logic execution within the transaction.

If the business logic is long-running (> 5 seconds), consider an optimistic approach: insert the idempotency record first (Step 3), catch the unique-constraint violation on duplicate insert, and treat the violation as a "duplicate detected" signal.

---

## Test Requirements

1. **Happy path** -- Send a request with an idempotency key; verify the resource is created and the idempotency record is stored with status `completed`.
2. **Duplicate detection** -- Send the same request twice with the same key; verify the resource is created only once and both responses are identical (same status code, same body).
3. **Concurrent duplicate** -- Send two requests with the same key simultaneously (within the same millisecond); verify only one succeeds and the other receives either the cached response or a 409 Conflict.
4. **Failed operation retry** -- Send a request that triggers a business logic failure; verify the idempotency record is deleted (or marked failed); send the same key again and verify the operation is re-attempted.
5. **Different key, same payload** -- Send the same business payload with two different idempotency keys; verify two separate resources are created (the key, not the payload, determines uniqueness).
6. **Expired key** -- After the retention period, send a request with a previously used key; verify the operation is treated as new.
7. **Missing key header** -- Send a request without the idempotency key header to a required-idempotency endpoint; verify a 400 Bad Request response.

---

## Related Documents

- [Row-Level Locking Pattern](row-level-locking-pattern.md)
- [Contract-First Pattern](contract-first-pattern.md)
- [Audit Append-Only Pattern](audit-append-only-pattern.md)
