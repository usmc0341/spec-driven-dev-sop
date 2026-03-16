# Sync Cycle Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Sync Cycle Pattern                                 |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for centralizing data synchronization logic into a single authoritative module, preventing divergence when sync is triggered from multiple entry points (scheduler, webhook, manual API call, worker). |

---

## Problem

Data synchronization between the application and an external system (third-party API, partner database, file drop) is invoked from multiple entry points:

- A scheduled worker (cron/timer) runs sync every N minutes.
- A webhook handler triggers sync when the external system sends a notification.
- An admin API endpoint triggers sync on demand.
- A retry queue re-drives failed sync attempts.

When each entry point implements its own sync logic -- even if initially copy-pasted from a common source -- the implementations diverge over time. Bug fixes are applied to one path but not another. New fields are added to the scheduler path but missed in the webhook path. Error handling differs across paths. The result is inconsistent data, hard-to-diagnose bugs, and unreliable sync state.

### Symptoms

- Data discrepancies that appear only when sync is triggered from a specific entry point.
- Bug fixes that resolve an issue for scheduled sync but not for webhook-triggered sync.
- Different error handling or retry behavior depending on which path triggered the sync.
- "It works when I trigger it manually but not from the scheduler."

---

## When to Use

Apply this pattern when:

1. Data synchronization logic is called from two or more distinct entry points.
2. The sync involves transformation, validation, or reconciliation logic (not just a simple passthrough).
3. The sync needs to support multiple modes (full baseline, incremental delta, dry run).

---

## Solution: Single Authoritative Module

Create a single `SyncService` (or `SyncEngine`) module that owns all synchronization logic. Every entry point delegates to this module. No entry point contains sync logic directly.

### Module Responsibilities

The sync module is responsible for:

1. **Fetching data from the external source** -- Using the appropriate API client or data accessor.
2. **Transforming data** -- Mapping external schema to internal schema, applying business rules.
3. **Reconciling differences** -- Comparing external state to internal state, identifying creates, updates, and deletes.
4. **Applying changes** -- Writing the reconciled changes to the internal data store within a transaction.
5. **Recording sync state** -- Updating the sync cursor (timestamp, offset, page token) so the next delta sync resumes from the correct position.
6. **Emitting telemetry** -- Logging structured sync events (items fetched, items created, items updated, items deleted, errors encountered, duration).
7. **Error handling** -- Classifying errors as retryable or terminal, applying retry policy, recording failures for investigation.

### Caller Responsibilities

Each entry point (scheduler, webhook handler, admin API, retry queue) is responsible for:

1. **Authentication and authorization** -- Verifying the caller has permission to trigger sync.
2. **Determining sync mode** -- Selecting baseline, delta, or dry-run based on context.
3. **Passing context** -- Providing the correlation ID, trigger source, and any caller-specific parameters.
4. **Calling the sync module** -- `sync_service.execute(mode=..., context=...)`.
5. **Handling the result** -- Returning an appropriate HTTP response, acknowledging the queue message, or logging the outcome.

No caller performs data fetching, transformation, reconciliation, or persistence directly.

### Module Interface

```python
class SyncMode(Enum):
    BASELINE = "baseline"   # Full sync: fetch all records, reconcile entire dataset
    DELTA = "delta"         # Incremental: fetch records changed since last sync cursor
    DRY_RUN = "dry_run"     # Preview: compute changes but do not apply them

@dataclass
class SyncContext:
    correlation_id: str
    trigger_source: str        # "scheduler", "webhook", "admin_api", "retry_queue"
    actor_id: str              # Authenticated user or service identity
    tenant_id: str             # Multi-tenant scope

@dataclass
class SyncResult:
    mode: SyncMode
    items_fetched: int
    items_created: int
    items_updated: int
    items_deleted: int
    items_errored: int
    errors: list[SyncError]
    duration_ms: int
    new_cursor: str | None     # Updated sync cursor (None for dry-run)

class SyncService:
    def execute(self, mode: SyncMode, context: SyncContext) -> SyncResult:
        """Single entry point for all sync operations."""
        ...
```

---

## Required Modes

### Baseline (Full Sync)

- Fetches the complete dataset from the external source.
- Reconciles every record: creates missing items, updates changed items, soft-deletes items no longer present in the external source.
- Resets the sync cursor to the current position.
- Use cases: initial setup, data repair, periodic full reconciliation.

### Delta (Incremental Sync)

- Fetches only records changed since the last sync cursor (timestamp, offset, or change token).
- Reconciles only the changed records.
- Advances the sync cursor.
- Use cases: routine scheduled sync, webhook-triggered sync.

### Dry Run

- Fetches and reconciles data identically to the selected mode (baseline or delta) but does **not** apply changes to the internal data store and does **not** advance the sync cursor.
- Returns the `SyncResult` showing what would have changed.
- Use cases: pre-release validation, debugging, admin preview.

---

## State Management

The sync module maintains state in a `sync_state` table:

```sql
CREATE TABLE sync_state (
    tenant_id    UUID         NOT NULL,
    provider     VARCHAR(100) NOT NULL,
    last_cursor  TEXT,
    last_sync_at TIMESTAMPTZ,
    last_mode    VARCHAR(20),
    last_status  VARCHAR(20),  -- 'completed', 'failed', 'in_progress'
    PRIMARY KEY (tenant_id, provider)
);
```

The `last_status = 'in_progress'` acts as a distributed lock. If a sync request arrives while another is in progress for the same tenant and provider, the module returns a "sync already in progress" result rather than executing concurrently (which would cause data races).

---

## Error Handling

| Error Category | Behavior |
|----------------|----------|
| Retryable (network timeout, rate limit, 5xx from external API) | Log the error, increment retry counter, schedule retry with exponential backoff. Do not advance the sync cursor. |
| Terminal (authentication failure, schema mismatch, 4xx from external API) | Log the error, mark sync as failed, emit an alert, do not retry. Require manual intervention. |
| Partial failure (some items succeed, some fail) | Apply successful items, record failed items in an error table with the item ID and error detail, advance the cursor, emit a warning with the count of failures. |

---

## Test Requirements

1. **Single module invocation** -- Trigger sync from each entry point (scheduler, webhook, admin API, retry queue); verify that all entry points call the same `SyncService.execute()` method (via mock/spy) and no entry point contains inline sync logic.
2. **Baseline mode** -- Run a baseline sync; verify all external records are reconciled (creates, updates, deletes applied) and the cursor is reset.
3. **Delta mode** -- Run a delta sync after a baseline; verify only records changed since the cursor are fetched and reconciled; verify the cursor advances.
4. **Dry-run mode** -- Run a dry-run sync; verify no changes are applied to the database and the cursor is not advanced; verify the `SyncResult` accurately reports what would have changed.
5. **Concurrent sync prevention** -- Start a sync; while it is in progress, trigger a second sync for the same tenant/provider; verify the second request is rejected with a "sync in progress" response.
6. **Retryable error handling** -- Simulate a retryable error from the external API; verify the sync module retries with backoff and does not advance the cursor until success.
7. **Terminal error handling** -- Simulate a terminal error; verify the sync module does not retry and marks the sync as failed.
8. **Partial failure** -- Simulate a batch where some items succeed and some fail; verify successful items are persisted, failed items are recorded, and the cursor advances.
9. **Telemetry emission** -- Run a sync; capture log output; verify structured log entries contain: `correlation_id`, `trigger_source`, `mode`, `items_fetched`, `items_created`, `items_updated`, `items_deleted`, `items_errored`, `duration_ms`.

---

## Related Documents

- [Worker Subsystem Gating Pattern](worker-subsystem-gating-pattern.md)
- [Idempotency Pattern](idempotency-pattern.md)
- [Audit Append-Only Pattern](audit-append-only-pattern.md)
