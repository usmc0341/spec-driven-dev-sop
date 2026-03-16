# Migration Review Request

**Target Database:** PostgreSQL
**System:** Post-market (production with active users)
**Estimated Row Counts:**
- `orders` table: ~2 million rows

---

## Migration File: `20260315_add_notes_to_orders.sql`

```sql
-- Migration: 20260315_add_notes_to_orders.sql
-- Author: engineering-team
-- Date: 2026-03-15
-- Description: Add an optional notes column to the orders table and create
--              a supporting index for free-text search queries.

-- ============================================================
-- Upgrade
-- ============================================================

-- Add a nullable text column for order notes.
-- No NOT NULL constraint — existing rows are unaffected.
ALTER TABLE orders ADD COLUMN notes TEXT;

-- Create the index concurrently to avoid locking the table.
-- This must be run outside of a transaction block.
CREATE INDEX CONCURRENTLY idx_orders_notes ON orders (notes);

-- ============================================================
-- Downgrade
-- ============================================================

-- Remove the index first to avoid dependency errors.
DROP INDEX IF EXISTS idx_orders_notes;

-- Remove the notes column.
ALTER TABLE orders DROP COLUMN IF EXISTS notes;
```
