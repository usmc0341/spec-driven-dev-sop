# Row-Level Locking Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Row-Level Locking Pattern                          |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for preventing data corruption caused by concurrent read-modify-write operations using pessimistic row-level locking (SELECT FOR UPDATE). |

---

## Problem

Two or more concurrent requests read the same database row, apply a modification to the in-memory value, and write it back. Because both reads happen before either write, one write overwrites the other. This is the classic "lost update" or "read-modify-write race condition."

### Example

```
Request A: SELECT balance FROM accounts WHERE id = 1;   -- reads 100
Request B: SELECT balance FROM accounts WHERE id = 1;   -- reads 100
Request A: UPDATE accounts SET balance = 100 - 30 WHERE id = 1;  -- sets 70
Request B: UPDATE accounts SET balance = 100 - 20 WHERE id = 1;  -- sets 80 (should be 50)
```

Request A's deduction is lost. The account balance should be 50 (100 - 30 - 20) but is 80 because Request B overwrote Request A's result.

### Symptoms

- Intermittent data inconsistencies that cannot be reproduced with sequential testing.
- Account balances, inventory counts, or quota values that drift from expected totals under load.
- Race condition bugs that appear only in production (high concurrency) but never in development (single-user testing).
- Audit trail showing two modifications at the same timestamp with contradictory outcomes.

---

## When to Use

Apply this pattern when all of the following are true:

1. **Read-modify-write cycle** -- The operation reads a value, computes a new value based on the read, and writes it back.
2. **Correctness is critical** -- An incorrect value (lost update) causes a business-impacting error (wrong balance, oversold inventory, exceeded quota).
3. **Contention is moderate** -- The same row is updated by multiple concurrent requests, but not at extreme frequency (< 100 concurrent writers per row).
4. **Transaction duration is short** -- The lock is held for a brief period (< 1 second). Long-held locks degrade throughput and risk deadlocks.

---

## Solution: SELECT FOR UPDATE

### Basic Implementation

Wrap the read-modify-write cycle in a database transaction with `SELECT ... FOR UPDATE`:

```sql
BEGIN;

-- Step 1: Lock the row. Other transactions attempting to lock the same row will WAIT.
SELECT balance FROM accounts WHERE id = 1 FOR UPDATE;

-- Step 2: Compute the new value (in application code).
-- new_balance = balance - deduction_amount

-- Step 3: Write the new value.
UPDATE accounts SET balance = :new_balance WHERE id = 1;

COMMIT;
```

The `FOR UPDATE` clause acquires an exclusive row-level lock. Any other transaction that issues `SELECT ... FOR UPDATE` on the same row will block until the first transaction commits or rolls back.

### ORM Implementation (SQLAlchemy Example)

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

def deduct_balance(session: Session, account_id: int, amount: Decimal) -> Account:
    stmt = (
        select(Account)
        .where(Account.id == account_id)
        .with_for_update()
    )
    account = session.execute(stmt).scalar_one()

    if account.balance < amount:
        raise InsufficientFundsError(account_id, account.balance, amount)

    account.balance -= amount
    session.flush()
    return account
```

### Transaction Boundary

The lock is held for the duration of the enclosing transaction. Therefore:

- Start the transaction as late as possible (immediately before the SELECT FOR UPDATE).
- Commit or rollback as early as possible (immediately after the UPDATE).
- Do not perform I/O (HTTP calls, file reads, queue publishes) while the lock is held. Perform external I/O before acquiring the lock or after releasing it.

```python
# CORRECT: Lock held only during DB read-modify-write
async def transfer(from_id: int, to_id: int, amount: Decimal):
    # Pre-lock: validate inputs, check permissions (no DB lock held)
    validate_transfer_request(from_id, to_id, amount)

    async with db.transaction():
        # Lock held: minimal duration
        from_account = await db.fetch_for_update(Account, from_id)
        to_account = await db.fetch_for_update(Account, to_id)
        from_account.balance -= amount
        to_account.balance += amount

    # Post-lock: side effects (no DB lock held)
    await publish_transfer_event(from_id, to_id, amount)
```

---

## Deadlock Prevention: Consistent Lock Order

When a transaction locks multiple rows, always acquire locks in a consistent, deterministic order (e.g., ascending primary key). This prevents deadlocks caused by two transactions locking the same rows in opposite order.

```python
# CORRECT: Always lock lower ID first
async def transfer(from_id: int, to_id: int, amount: Decimal):
    first_id, second_id = sorted([from_id, to_id])
    async with db.transaction():
        first = await db.fetch_for_update(Account, first_id)
        second = await db.fetch_for_update(Account, second_id)
        # Apply modifications based on which is from/to
        ...
```

```python
# WRONG: Lock order depends on caller argument order -- deadlock risk
async def transfer(from_id: int, to_id: int, amount: Decimal):
    async with db.transaction():
        from_account = await db.fetch_for_update(Account, from_id)    # Locks from first
        to_account = await db.fetch_for_update(Account, to_id)        # Then locks to
        # If another transaction calls transfer(to_id, from_id, ...) simultaneously,
        # it locks to_id first, then waits for from_id -- DEADLOCK
```

### Deadlock Timeout

Configure a statement timeout to prevent indefinite waits:

```sql
SET LOCAL lock_timeout = '5s';
```

If the lock cannot be acquired within 5 seconds, the statement raises an error. The application should catch this error and retry with exponential backoff (up to a maximum of 3 retries).

---

## Variants

### SKIP LOCKED

For queue-like workloads where multiple workers process rows from a table, use `SELECT ... FOR UPDATE SKIP LOCKED`. This skips rows already locked by other transactions, allowing workers to process different rows concurrently without waiting.

```sql
SELECT id, payload FROM job_queue
WHERE status = 'pending'
ORDER BY created_at
LIMIT 1
FOR UPDATE SKIP LOCKED;
```

### NOWAIT

For workloads where waiting is not acceptable, use `SELECT ... FOR UPDATE NOWAIT`. This raises an error immediately if the row is already locked, rather than waiting.

```sql
SELECT balance FROM accounts WHERE id = 1 FOR UPDATE NOWAIT;
-- Raises: could not obtain lock on row
```

---

## When NOT to Use: Read-Heavy Workloads

Pessimistic locking (SELECT FOR UPDATE) is not appropriate when:

1. **Reads vastly outnumber writes** (> 100:1 ratio) -- The lock contention from reads waiting on writes degrades read throughput unnecessarily.
2. **Conflict rate is very low** -- If < 1 % of transactions actually conflict, the pessimistic lock is acquired and released millions of times for no benefit.
3. **The transaction duration is long** -- Locks held for seconds (waiting on external APIs, user input) block all other transactions on the same row.

In these cases, use **optimistic locking** instead:

### Optimistic Locking

Add a `version` column to the row. Read the version with the data. At write time, include the version in the WHERE clause:

```sql
UPDATE accounts
SET balance = :new_balance, version = version + 1
WHERE id = 1 AND version = :read_version;
```

If the update affects 0 rows, another transaction modified the row between the read and write. The application retries from the read step.

### Decision Guide

| Factor                     | Pessimistic (FOR UPDATE) | Optimistic (version check) |
|----------------------------|--------------------------|----------------------------|
| Write contention           | Moderate to high         | Low                        |
| Read-to-write ratio        | Low (< 10:1)             | High (> 100:1)             |
| Conflict cost              | Low (wait, then proceed) | Higher (retry from start)  |
| Transaction duration       | Short (< 1 s)            | Any                        |
| Deadlock risk              | Yes (mitigated by order) | No                         |
| Implementation complexity  | Lower                    | Slightly higher            |

---

## Test Requirements

1. **Concurrent write correctness** -- Two concurrent transactions both read the same row, each compute a different modification, and both write. Verify the final value reflects both modifications (no lost update). Implementation: use two database connections, start both transactions, both SELECT FOR UPDATE the same row, verify the second blocks until the first commits, then verify the final value.
2. **Lock contention handling** -- Simulate lock contention by holding a lock for a configurable duration. Verify a second transaction with `lock_timeout` set receives a timeout error after the configured wait period.
3. **Deadlock prevention** -- Two transactions lock two rows in the same order (consistent ordering). Verify no deadlock occurs. Two transactions lock two rows in opposite order. Verify a deadlock is detected (one transaction is rolled back) and the application retries successfully.
4. **SKIP LOCKED behavior** -- Insert 5 pending queue items. Start two concurrent transactions, each selecting one item with `FOR UPDATE SKIP LOCKED`. Verify each transaction gets a different item.
5. **Optimistic locking fallback** -- For a read-heavy entity using optimistic locking: two concurrent transactions read the same version; the first writes successfully; the second receives a "version conflict" indication (0 rows affected) and retries successfully.
6. **Transaction boundary minimality** -- Verify (via test or code review) that the locked transaction contains no external I/O (HTTP calls, file operations, queue publishes). External I/O is performed outside the transaction boundary.

---

## Related Documents

- [Idempotency Pattern](idempotency-pattern.md)
- [Worker Subsystem Gating Pattern](worker-subsystem-gating-pattern.md)
