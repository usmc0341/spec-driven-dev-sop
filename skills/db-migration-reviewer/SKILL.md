---
name: db-migration-reviewer
description: Reviews database migration files against safety standards and outputs risk assessment with rewrites for violations
tier: 1
version: 0.1.0
triggers:
  - Database migration file is created or modified
  - User asks "is this migration safe?"
  - PR review includes a migration file
  - Pre-deployment checklist for any release containing a migration
---

# DB Migration Safety Reviewer

## Description

Reviews database migration files against safety standards and outputs risk assessment with rewrites for violations.

## Input Requirements

- The migration file contents (full text)
- Target database engine (PostgreSQL, MySQL, SQLite, MSSQL)
- Whether this is a pre-market or post-market system — different rules apply; if not stated, ask before proceeding
- Approximate row count for the largest table being modified (for lock risk assessment)

## Processing Instructions

1. Identify the migration type (schema change, data backfill, index creation, constraint change, drop operation).
2. For post-market systems, evaluate all seven rules from database-migration-standards.md:
   1. Column rename in a single step -> violation
   2. NOT NULL column added without a default -> violation
   3. Drop in same migration as code change -> violation
   4. Not backwards-compatible across one deployment cycle -> violation
   5. Full table lock on large table without maintenance window -> risk flag
   6. Missing downgrade/rollback function -> violation
   7. Data deletion without soft-delete phase -> violation
3. For pre-market systems, apply only Rules 5 and 6 (locks and missing rollback); all other rules are best practice but not blocking.
4. Assess engine-specific risks (PostgreSQL VACUUM blocking, MySQL metadata locks, SQLite ALTER TABLE limitations).
5. Assign overall risk level: Safe / Review Required / Unsafe.

## Output Format

Report with risk level prominently on the first line, then per-rule findings table (rule, status, line reference, finding), then a rewrites section with corrected code for every violation.

## Quality Checklist

- [ ] Risk level is the first line of the output — not buried
- [ ] Every violation includes the exact line number (line numbers are relative to the SQL code block or migration file content, not the containing document) and the specific rule violated
- [ ] Every violation includes a complete, correct rewrite — not just a description of the fix
- [ ] Engine-Specific Risks section is present with at least one assessment relevant to the target database engine
- [ ] Overall risk level uses exactly one of the three permitted values: Safe, Review Required, or Unsafe
- [ ] Pre-market vs post-market distinction is applied based on stated input, not assumed
