# Migration Review Request

**Target Database:** PostgreSQL
**System:** Post-market (production with active users)
**Estimated Row Counts:**
- `users` table: ~5 million rows

---

## Migration File: `20260315_update_users_table.sql`

```sql
-- Migration: 20260315_update_users_table.sql
-- Author: engineering-team
-- Date: 2026-03-15
-- Description: Update users table — rename username column, add phone number,
--              enforce uniqueness on phone, and clean up stale email index.

-- ============================================================
-- Upgrade
-- ============================================================

-- Step 1: Rename the username column to user_handle for consistency
--         with the new API contract (v2 endpoints).
ALTER TABLE users RENAME COLUMN username TO user_handle;

-- Step 2: Add a phone_number column. All users must have one going forward.
ALTER TABLE users ADD COLUMN phone_number VARCHAR(20) NOT NULL;

-- Step 3: The old email index is no longer used by any query path.
DROP INDEX idx_users_email;

-- Step 4: Enforce uniqueness on phone numbers to prevent duplicates.
ALTER TABLE users ADD CONSTRAINT unique_phone UNIQUE (phone_number);

-- Step 5: Update the updated_at timestamp default while we're here.
ALTER TABLE users ALTER COLUMN updated_at SET DEFAULT now();

-- ============================================================
-- Downgrade
-- ============================================================
-- TODO: write downgrade before merging
-- No downgrade function
```
