# DB Migration Safety Reviewer

## When to Use

- Before deploying any database migration
- During PR review of migration files

## What to Provide as Input

- The migration file (full text)
- The target database engine (PostgreSQL, MySQL, SQLite, MSSQL)
- Whether the system is pre-market or post-market
- Approximate row counts for the largest table being modified

## How to Interpret Output

- **Safe** — Deploy freely; no violations or risk flags detected.
- **Review Required** — Needs human sign-off; risk flags or ambiguous conditions were found.
- **Unsafe** — Must fix violations first; one or more blocking rules were violated.

## What to Do With Failures

Apply the provided rewrites from the output, then re-run the skill against the corrected migration file to confirm all violations are resolved.

## Common Edge Cases

- Pre-market systems have fewer blocking rules. Only Rules 5 (full table lock) and 6 (missing rollback) are enforced as blocking; all other rules are best practice but non-blocking.
- Engine-specific risks vary significantly. PostgreSQL VACUUM blocking, MySQL metadata locks, and SQLite ALTER TABLE limitations each introduce different failure modes for the same logical migration.
