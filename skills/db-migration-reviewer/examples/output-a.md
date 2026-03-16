**RISK LEVEL: UNSAFE**

## Findings

| Rule | Status | Line | Finding |
|------|--------|------|---------|
| Rule 1: No single-step renames | VIOLATION | 8 | `ALTER TABLE users RENAME COLUMN username TO user_handle` performs a column rename in a single step. Post-market systems require a three-phase approach: add new column, backfill, drop old column. |
| Rule 2: NOT NULL requires default | VIOLATION | 10 | `ALTER TABLE users ADD COLUMN phone_number VARCHAR(20) NOT NULL` adds a NOT NULL column without a DEFAULT value. This will fail on any table with existing rows. |
| Rule 3: No drops with code changes | PASS | — | No drop operations combined with code-dependent changes in the same migration. |
| Rule 4: Backwards compatibility | VIOLATION | 8 | Column rename breaks existing queries referencing `username`. Not backwards-compatible across one deployment cycle. |
| Rule 5: Table lock risk | RISK FLAG | 14 | `ADD CONSTRAINT unique_phone UNIQUE (phone_number)` acquires an ACCESS EXCLUSIVE lock on a table with ~5M rows. Use `CREATE UNIQUE INDEX CONCURRENTLY` followed by `ALTER TABLE ADD CONSTRAINT ... USING INDEX` to avoid blocking reads/writes. |
| Rule 6: Rollback function required | VIOLATION | — | No downgrade/rollback function present. Every migration must include a reversible downgrade path. |
| Rule 7: Soft-delete before hard delete | PASS | — | No data deletion operations in this migration. |

## Engine-Specific Risks (PostgreSQL)

- The UNIQUE constraint creation will block autovacuum on the `users` table for the duration of the lock, potentially causing table bloat.
- Consider using `CREATE INDEX CONCURRENTLY` which does not hold an exclusive lock.

## Rewrites

### Rule 1 Fix: Three-Phase Column Rename

Replace the single-step rename with a phased approach spread across multiple deployments.

**Phase 1 migration — add new column and backfill:**

```sql
-- Migration: 20260315_phase1_add_user_handle.sql

-- Upgrade
ALTER TABLE users ADD COLUMN user_handle VARCHAR(255);

-- Backfill from the existing column
UPDATE users SET user_handle = username WHERE user_handle IS NULL;

-- Once backfill is confirmed complete, add NOT NULL constraint
ALTER TABLE users ALTER COLUMN user_handle SET NOT NULL;

-- Downgrade
ALTER TABLE users DROP COLUMN IF EXISTS user_handle;
```

**Phase 2 migration (after all application code reads from `user_handle`):**

```sql
-- Migration: 20260322_phase2_drop_username.sql

-- Upgrade
ALTER TABLE users DROP COLUMN username;

-- Downgrade
ALTER TABLE users ADD COLUMN username VARCHAR(255);
UPDATE users SET username = user_handle WHERE username IS NULL;
ALTER TABLE users ALTER COLUMN username SET NOT NULL;
```

---

### Rule 2 Fix: Add Column with DEFAULT, Then Optionally Enforce NOT NULL

```sql
-- Migration: 20260315_add_phone_number.sql

-- Upgrade

-- Step 1: Add the column as nullable with a default value.
-- In PostgreSQL 11+, ADD COLUMN with a non-volatile DEFAULT is metadata-only
-- and does not rewrite the table.
ALTER TABLE users ADD COLUMN phone_number VARCHAR(20) DEFAULT '' NOT NULL;

-- Alternatively, if you cannot choose a sensible default, add as nullable first:
--   ALTER TABLE users ADD COLUMN phone_number VARCHAR(20);
-- Then backfill in batches:
--   UPDATE users SET phone_number = '' WHERE phone_number IS NULL;
-- Then add the constraint:
--   ALTER TABLE users ALTER COLUMN phone_number SET NOT NULL;

-- Downgrade
ALTER TABLE users DROP COLUMN IF EXISTS phone_number;
```

---

### Rule 5 Fix: Create Unique Index Concurrently

Replace the inline UNIQUE constraint with a concurrent index build followed by a constraint that references it.

```sql
-- Migration: 20260315_unique_phone_number.sql

-- Upgrade

-- Step 1: Build the unique index without holding an exclusive lock.
-- This allows reads and writes to continue during index creation.
CREATE UNIQUE INDEX CONCURRENTLY idx_users_phone_number
    ON users (phone_number);

-- Step 2: Attach the index as a table constraint.
-- This is a metadata-only operation and completes instantly.
ALTER TABLE users
    ADD CONSTRAINT unique_phone UNIQUE
    USING INDEX idx_users_phone_number;

-- Downgrade
ALTER TABLE users DROP CONSTRAINT IF EXISTS unique_phone;
-- The index idx_users_phone_number is dropped automatically with the constraint.
```

---

### Rule 6 Fix: Add Complete Downgrade Function

Every migration must include a working downgrade section. Here is the full corrected migration with both upgrade and downgrade paths.

```sql
-- Migration: 20260315_update_users_table.sql (corrected)
-- Author: engineering-team
-- Date: 2026-03-15
-- Description: Adds user_handle column, phone_number column, and unique
--              constraint on phone_number. Phases out username over two cycles.

-- ============================================================
-- Upgrade
-- ============================================================

-- Phase 1 of column rename: add new column and backfill
ALTER TABLE users ADD COLUMN user_handle VARCHAR(255);
UPDATE users SET user_handle = username WHERE user_handle IS NULL;
ALTER TABLE users ALTER COLUMN user_handle SET NOT NULL;

-- Add phone_number with a safe default
ALTER TABLE users ADD COLUMN phone_number VARCHAR(20) DEFAULT '' NOT NULL;

-- Drop the stale index
DROP INDEX idx_users_email;

-- Create unique index concurrently (run outside transaction block)
CREATE UNIQUE INDEX CONCURRENTLY idx_users_phone_number
    ON users (phone_number);

ALTER TABLE users
    ADD CONSTRAINT unique_phone UNIQUE
    USING INDEX idx_users_phone_number;

-- Update default for updated_at
ALTER TABLE users ALTER COLUMN updated_at SET DEFAULT now();

-- ============================================================
-- Downgrade
-- ============================================================

-- Reverse updated_at default
ALTER TABLE users ALTER COLUMN updated_at DROP DEFAULT;

-- Remove unique constraint and index
ALTER TABLE users DROP CONSTRAINT IF EXISTS unique_phone;

-- Recreate the email index
CREATE INDEX idx_users_email ON users (email);

-- Remove phone_number column
ALTER TABLE users DROP COLUMN IF EXISTS phone_number;

-- Remove user_handle column
ALTER TABLE users DROP COLUMN IF EXISTS user_handle;
```
