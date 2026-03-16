# Worker Subsystem Gating Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Worker Subsystem Gating Pattern                    |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for isolating background worker responsibilities into independently gated subsystems to prevent a failure in one subsystem from cascading to others, and to allow per-subsystem scheduling, monitoring, and disable controls. |

---

## Problem

A monolithic background worker runs multiple responsibilities in a single tick loop:

```
while True:
    sync_customers()
    process_invoices()
    send_notifications()
    cleanup_expired_sessions()
    sleep(60)
```

When one responsibility fails (e.g., `process_invoices()` throws an unhandled exception), the failure cascades:

- If the exception is uncaught, the entire worker crashes. No further ticks execute until the worker restarts.
- If the exception is caught but the tick is sequential, subsequent responsibilities (`send_notifications`, `cleanup_expired_sessions`) are delayed by the failure handling or timeout of the failed responsibility.
- A slow responsibility (e.g., a full customer sync taking 10 minutes) blocks all other responsibilities from executing on schedule.
- There is no way to disable a broken responsibility without disabling the entire worker.
- Monitoring cannot distinguish which responsibility is failing or degraded because they all share a single "worker health" metric.

### Symptoms

- "The worker is down" incidents where only one responsibility is actually broken.
- Notifications are delayed because invoice processing is slow.
- No way to temporarily disable a broken sync without stopping all worker tasks.
- Alert fatigue from a single "worker unhealthy" alert that does not indicate which subsystem is affected.

---

## When to Use

Apply this pattern when a background worker (cron job, timer-triggered function, queue consumer) performs two or more logically independent responsibilities that:

1. Have different scheduling requirements (one runs every minute, another runs every hour).
2. Have different failure characteristics (one depends on an external API, another is purely local).
3. Should be independently monitorable and disableable.

---

## Solution: Per-Subsystem Intervals and Isolation

### State Table

Create a `worker_subsystems` table that tracks each subsystem's configuration and state:

```sql
CREATE TABLE worker_subsystems (
    subsystem_id    VARCHAR(100) PRIMARY KEY,
    display_name    VARCHAR(255) NOT NULL,
    enabled         BOOLEAN      NOT NULL DEFAULT TRUE,
    interval_seconds INTEGER     NOT NULL,
    last_run_at     TIMESTAMPTZ,
    last_status     VARCHAR(20),  -- 'success', 'failure', 'running', 'disabled'
    last_error      TEXT,
    last_duration_ms INTEGER,
    consecutive_failures INTEGER NOT NULL DEFAULT 0,
    max_consecutive_failures INTEGER NOT NULL DEFAULT 5,
    stale_threshold_seconds INTEGER NOT NULL DEFAULT 300
);
```

Seed the table with one row per subsystem:

```sql
INSERT INTO worker_subsystems VALUES
    ('customer_sync',    'Customer Sync',    TRUE, 300,  NULL, NULL, NULL, NULL, 0, 5, 600),
    ('invoice_process',  'Invoice Processing', TRUE, 60, NULL, NULL, NULL, NULL, 0, 3, 120),
    ('notifications',    'Notification Sender', TRUE, 30, NULL, NULL, NULL, NULL, 0, 5, 60),
    ('session_cleanup',  'Session Cleanup',  TRUE, 3600, NULL, NULL, NULL, NULL, 0, 5, 7200);
```

### Per-Subsystem Gating

The worker tick loop checks each subsystem independently:

```python
async def worker_tick():
    subsystems = await get_all_subsystems()
    for sub in subsystems:
        if not sub.enabled:
            continue
        if sub.last_status == "running":
            # Previous run still in progress; check for stale
            if is_stale(sub):
                await mark_stale(sub)
                emit_alert(f"Subsystem {sub.subsystem_id} is stale")
            continue
        if not is_due(sub):
            continue
        # This subsystem is due for execution
        await execute_subsystem(sub)
```

Each subsystem is evaluated against its own interval. A subsystem that runs every 5 minutes is not blocked by a subsystem that runs every 30 seconds.

### Error Isolation

Each subsystem executes in its own try/except boundary. A failure in one subsystem does not prevent other subsystems from running:

```python
async def execute_subsystem(sub: WorkerSubsystem):
    await mark_running(sub)
    start = time.monotonic()
    try:
        handler = get_handler(sub.subsystem_id)
        await handler.execute()
        duration_ms = int((time.monotonic() - start) * 1000)
        await mark_success(sub, duration_ms)
    except Exception as e:
        duration_ms = int((time.monotonic() - start) * 1000)
        await mark_failure(sub, duration_ms, str(e))
        if sub.consecutive_failures >= sub.max_consecutive_failures:
            await auto_disable(sub)
            emit_alert(
                f"Subsystem {sub.subsystem_id} auto-disabled after "
                f"{sub.consecutive_failures} consecutive failures"
            )
```

Key behaviors:

- A failure increments `consecutive_failures`. A success resets it to 0.
- After `max_consecutive_failures`, the subsystem is automatically disabled and an alert fires.
- The exception is logged with the subsystem ID, correlation ID, and error details but does not propagate to the outer loop.

### Enable/Disable Flags

Each subsystem has an `enabled` flag that can be toggled via:

1. **Admin API endpoint** -- `PATCH /admin/worker-subsystems/{id}` with `{"enabled": false}`.
2. **Database update** -- Direct update for emergency situations.
3. **Feature flag service** -- For environments using feature flag infrastructure.

Disabling a subsystem:
- Immediately prevents it from executing in the next tick.
- Sets `last_status` to `disabled`.
- Emits a structured log event: `{"event": "subsystem_disabled", "subsystem_id": "...", "actor_id": "...", "reason": "..."}`.

Re-enabling a subsystem:
- Resets `consecutive_failures` to 0.
- Sets `last_status` to `null` (ready for next scheduled run).
- Emits a structured log event.

### Stale Detection Alerting

A subsystem is considered stale when its `last_status` is `running` and the time since `last_run_at` exceeds `stale_threshold_seconds`. This indicates the subsystem is hung (deadlocked, waiting on an unresponsive external service, or crashed without updating its status).

Stale detection runs on every worker tick for every subsystem. When a stale subsystem is detected:

1. The subsystem's status is set to `failure` with `last_error = "Stale: exceeded threshold of N seconds"`.
2. `consecutive_failures` is incremented.
3. An alert is emitted with the subsystem ID, last run timestamp, and threshold.
4. The subsystem is eligible for execution on the next tick (the stale "running" status is cleared).

---

## Telemetry

Each subsystem emits the following metrics on every execution:

| Metric Name                          | Type      | Tags                    |
|--------------------------------------|-----------|-------------------------|
| `worker.subsystem.duration_ms`       | Histogram | `subsystem_id`, `status`|
| `worker.subsystem.execution_count`   | Counter   | `subsystem_id`, `status`|
| `worker.subsystem.consecutive_failures` | Gauge  | `subsystem_id`          |
| `worker.subsystem.last_success_age_s` | Gauge    | `subsystem_id`          |

The `last_success_age_s` metric is the time since the subsystem last completed successfully. This metric powers the stale detection alert.

---

## Test Requirements

1. **Independent scheduling** -- Configure two subsystems with different intervals (e.g., 30s and 300s). Advance time by 60s. Verify the 30s subsystem executes twice and the 300s subsystem executes zero times.
2. **Error isolation** -- Configure two subsystems. Make one throw an exception. Verify the other executes successfully in the same tick.
3. **Consecutive failure tracking** -- Make a subsystem fail 3 consecutive times. Verify `consecutive_failures` equals 3. Make it succeed. Verify `consecutive_failures` resets to 0.
4. **Auto-disable on max failures** -- Set `max_consecutive_failures` to 3. Make the subsystem fail 3 times. Verify the subsystem is automatically disabled and an alert is emitted.
5. **Manual disable/enable** -- Disable a subsystem via the admin API. Verify it does not execute on the next tick. Re-enable it. Verify it executes on the next eligible tick.
6. **Stale detection** -- Start a subsystem execution. Simulate the handler hanging (not completing). Advance time past the stale threshold. Verify the stale detection marks the subsystem as failed and emits an alert.
7. **Concurrent execution prevention** -- Trigger a tick while a subsystem is still running (status = "running"). Verify the subsystem is skipped (not started a second time).
8. **Telemetry emission** -- Execute a subsystem. Capture metrics output. Verify `duration_ms`, `execution_count`, and `consecutive_failures` metrics are emitted with the correct tags.

---

## Related Documents

- [Sync Cycle Pattern](sync-cycle-pattern.md)
- [Row-Level Locking Pattern](row-level-locking-pattern.md)
