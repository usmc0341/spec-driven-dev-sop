# Anti-Pattern: Test Data in Production

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Avoid Test Data in Production                      |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documents the anti-pattern of enabling seed data, fixture data, or test account provisioning in production-like environments by default, explains the security and data integrity risks, and provides the correct approach with disabled-by-default seeding and startup validation. |

---

## What It Looks Like

A database seeding function is called unconditionally during application startup or migration:

```python
# migrations/seed.py
def seed_database():
    """Seed initial data for development and testing."""
    db.execute("""
        INSERT INTO users (id, email, role, api_key)
        VALUES
            ('00000000-0000-0000-0000-000000000001', 'admin@test.local', 'admin', 'test-api-key-admin-123'),
            ('00000000-0000-0000-0000-000000000002', 'user@test.local', 'user', 'test-api-key-user-456')
        ON CONFLICT DO NOTHING;
    """)
    db.execute("""
        INSERT INTO api_tokens (token, user_id, expires_at)
        VALUES
            ('tk_test_admin_token_abc123', '00000000-0000-0000-0000-000000000001', '2099-12-31'),
            ('tk_test_user_token_def456', '00000000-0000-0000-0000-000000000002', '2099-12-31')
        ON CONFLICT DO NOTHING;
    """)

# startup.py
async def startup():
    await run_migrations()
    seed_database()  # Runs in EVERY environment
```

Or seeding is gated by a flag that defaults to enabled:

```python
# settings.py
SEED_DATABASE: bool = env.bool("SEED_DATABASE", default=True)

# startup.py
if settings.SEED_DATABASE:
    seed_database()
```

---

## Why It Happens

1. **Development convenience** -- Developers need seed data to work locally. Creating seed data manually after every database reset is tedious, so seeding is automated at startup.
2. **Demo environment needs** -- Product demos and sales environments require pre-populated data. The same seeding function used for development is reused for demos.
3. **CI/CD testing** -- Integration tests rely on known seed data (predictable IDs, known API tokens). The seeding function runs as part of the test setup and is not separated from the migration pipeline.
4. **Default-enabled flag** -- The seeding flag defaults to `True` because most environments (local, CI, demo) need it. Production is the exception, but exceptions require explicit action that is easy to forget.

---

## Why It Matters

### Predictable IDs Enable Targeted Attacks

Seed data uses predictable, hardcoded identifiers:

- `00000000-0000-0000-0000-000000000001` -- An attacker who knows (or guesses) the seed ID format can target specific accounts.
- Sequential integer IDs (1, 2, 3) are trivially enumerable.
- If the seed user has elevated privileges (admin role), the attacker gains administrative access.

### Known Tokens Are Backdoors

Seed API tokens (`tk_test_admin_token_abc123`) and passwords are effectively published credentials. If these tokens exist in production:

- Anyone with access to the source code (current and former employees, contractors, open-source contributors if the repo is ever made public) has a valid admin API token.
- Automated scanners that try common test credentials will succeed.
- The tokens typically have far-future expiration dates (2099), so they remain valid indefinitely.

### Data Integrity Contamination

Seed data pollutes production analytics, billing, and reporting:

- Test user accounts appear in user counts and usage metrics.
- Test transactions appear in financial reports.
- Seed records with known IDs can collide with real data if the ID generation strategy overlaps.

### Compliance Violations

Test accounts with known credentials violate access control requirements:

- **SOC 2 CC6.1** -- Logical access controls must restrict access to authorized individuals. Known test credentials provide unauthorized access.
- **PCI DSS Requirement 2** -- Default accounts, passwords, and security settings must be changed or disabled before production deployment.

---

## Detection

### Database Query

Search for seed data patterns in production databases:

```sql
-- Check for predictable UUID seed patterns
SELECT id, email, role FROM users
WHERE id::text LIKE '00000000-0000-0000-0000-%'
   OR email LIKE '%@test.%'
   OR email LIKE '%@example.%';

-- Check for test API tokens
SELECT token, user_id, expires_at FROM api_tokens
WHERE token LIKE 'tk_test_%'
   OR token LIKE 'test-%'
   OR expires_at > '2090-01-01';
```

### Code Review

Search for unconditional seed data calls:

```
grep -rn "seed_database\|seed_data\|load_fixtures" --include="*.py"
grep -rn "SEED.*default.*True\|FIXTURE.*default.*True" --include="*.py"
```

### Startup Validation

Add a CI test that verifies seeding is not callable in production configuration:

```python
def test_seeding_disabled_in_production():
    with override_settings(ENVIRONMENT="production"):
        settings = load_settings()
        assert settings.SEED_DATABASE is False, (
            "SEED_DATABASE must be False in production"
        )
```

---

## Fix

### 1. Disabled by Default

Change the seeding flag to default to `False`:

```python
# settings.py
SEED_DATABASE: bool = env.bool("SEED_DATABASE", default=False)
```

Now seeding requires explicit opt-in (`SEED_DATABASE=true`), and the safe state (no seeding) is the default.

### 2. Startup Validation

Add a startup check that prevents seeding in non-local environments:

```python
# startup.py
async def startup():
    await run_migrations()

    if settings.SEED_DATABASE:
        if settings.ENVIRONMENT not in ("local", "test"):
            raise SecurityConfigurationError(
                f"SEED_DATABASE=true is not permitted in environment "
                f"'{settings.ENVIRONMENT}'. Seeding is allowed only in "
                f"'local' and 'test' environments."
            )
        seed_database()
```

### 3. Separate Migrations from Fixture Seeds

Structure the codebase so that schema migrations and seed data are completely separate:

```
migrations/
  versions/
    001_create_users_table.py       # Schema migration -- runs everywhere
    002_add_api_tokens_table.py     # Schema migration -- runs everywhere
seeds/
  local_dev_seed.py                 # Development fixtures -- local only
  ci_test_seed.py                   # CI test fixtures -- test only
  demo_seed.py                      # Demo data -- demo environment only
```

Migrations are applied by the standard migration tool (Alembic, Flyway, etc.) in all environments. Seeds are applied by a separate command that checks the environment before executing:

```python
# seeds/runner.py
ALLOWED_ENVIRONMENTS = {
    "local_dev_seed": ["local"],
    "ci_test_seed": ["test"],
    "demo_seed": ["demo"],
}

def run_seed(seed_name: str):
    allowed = ALLOWED_ENVIRONMENTS.get(seed_name, [])
    if settings.ENVIRONMENT not in allowed:
        raise SecurityConfigurationError(
            f"Seed '{seed_name}' is not permitted in environment "
            f"'{settings.ENVIRONMENT}'. Allowed environments: {allowed}"
        )
    seed_module = importlib.import_module(f"seeds.{seed_name}")
    seed_module.run()
```

### 4. Use Unpredictable IDs in Seeds

Even for local and test seeds, avoid hardcoded predictable IDs. Generate random UUIDs at seed time:

```python
# seeds/local_dev_seed.py
def run():
    admin_id = uuid4()
    admin_token = secrets.token_urlsafe(32)
    db.execute(
        "INSERT INTO users (id, email, role) VALUES (:id, :email, :role)",
        {"id": admin_id, "email": "admin@localhost", "role": "admin"},
    )
    db.execute(
        "INSERT INTO api_tokens (token, user_id, expires_at) VALUES (:token, :uid, :exp)",
        {"token": admin_token, "uid": admin_id, "exp": datetime.now() + timedelta(days=30)},
    )
    # Print the generated credentials for the developer
    print(f"Dev admin user: {admin_id}")
    print(f"Dev admin token: {admin_token}")
```

This ensures that even if the seed accidentally runs in a non-local environment, the credentials are not predictable from the source code.

### 5. Monitoring

Add a scheduled production audit that checks for seed data patterns:

```python
# monitoring/seed_data_detector.py
async def check_for_seed_data():
    """Runs daily in production. Alerts if seed data patterns are detected."""
    results = await db.fetch("""
        SELECT COUNT(*) as count FROM users
        WHERE id::text LIKE '00000000-0000-0000-0000-%'
           OR email LIKE '%@test.%'
    """)
    if results[0]["count"] > 0:
        emit_alert(
            "Seed data detected in production database",
            severity="critical",
            details={"count": results[0]["count"]},
        )
```

---

## Test Requirements

1. **Verify seeding not callable in production config** -- Set `ENVIRONMENT=production`. Attempt to call the seed runner. Verify it raises `SecurityConfigurationError` and no data is inserted.
2. **Verify seeding not callable in staging config** -- Set `ENVIRONMENT=staging`. Attempt to call the seed runner. Verify it raises `SecurityConfigurationError`.
3. **Default is disabled** -- Start the application without setting `SEED_DATABASE`. Verify the effective value is `False` and no seed data is present in the database.
4. **Local seeding works** -- Set `ENVIRONMENT=local` and `SEED_DATABASE=true`. Start the application. Verify seed data is present in the database.
5. **No predictable IDs** -- Run the local seed. Verify that generated user IDs and token values are different on each run (not hardcoded).
6. **Production seed data detector** -- Insert a row with a known test pattern into the test database. Run the seed data detector. Verify it fires an alert.
7. **Migration and seed separation** -- Run only migrations (no seeds) in a clean database. Verify the schema is correct and no seed data exists. Run seeds separately. Verify seed data is now present.

---

## Related Documents

- [Security Gate Checklist](../../checklists/security-gate-checklist.md)
- [Avoid Auth Disabled by Default](avoid-auth-disabled-default.md)
- [Avoid Environment-Variable Credentials](avoid-env-var-credentials.md)
