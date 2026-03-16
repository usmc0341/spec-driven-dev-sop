# Anti-Pattern: Auth Disabled by Default

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Avoid Auth Disabled by Default                     |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documents the anti-pattern of defaulting authentication to disabled via a configuration flag, explains the risk of open staging and production environments, and provides the correct default-enabled implementation with explicit local-only opt-out. |

---

## What It Looks Like

A configuration flag controls whether authentication middleware is active. The flag defaults to `False` (disabled):

```python
# settings.py
AUTH_ENABLED: bool = env.bool("AUTH_ENABLED", default=False)

# middleware.py
async def auth_middleware(request: Request, call_next):
    if not settings.AUTH_ENABLED:
        request.state.user = AnonymousUser()  # Bypass authentication
        return await call_next(request)
    # ... actual authentication logic ...
```

Or equivalently in environment configuration:

```yaml
# docker-compose.yml (development)
environment:
  AUTH_ENABLED: "false"

# docker-compose.staging.yml (staging -- forgot to set it)
environment:
  # AUTH_ENABLED not set -- defaults to false
```

---

## Why It Happens

1. **Development speed** -- Developers disable auth locally to avoid configuring OAuth providers, token issuers, or certificate authorities during development. The "off by default" setting makes onboarding frictionless.
2. **Copy-paste configuration** -- Staging or production environment files are copied from development configuration. The auth flag is missing or commented out, and the default (disabled) takes effect.
3. **"We'll enable it in production"** -- The team plans to set `AUTH_ENABLED=true` in the production deployment manifest but forgets, or the manifest references a secret that does not exist yet, causing auth initialization to fail silently and fall back to disabled.
4. **Conditional auth during development** -- The team adds an auth toggle for testing unauthenticated flows and never removes it.

---

## Why It Matters

When authentication defaults to disabled:

- **Staging environments are open** -- Staging often runs with production-like data (or production data copies). Anyone who discovers the staging URL can access all data and all operations without authentication.
- **Production misconfiguration is silent** -- If the `AUTH_ENABLED` variable is not set (typo, missing secret, failed deployment), the application starts successfully with no authentication. There is no error, no alert, no indication that the application is unprotected.
- **Internal services are exposed** -- Admin endpoints, health check details, debug endpoints, and internal APIs are accessible to anyone on the network.
- **Compliance violations** -- Audit controls require authentication on all non-public endpoints. A defaulted-off auth flag violates SOC 2 CC6.1 (logical access controls), HIPAA access controls, and similar requirements.

The core issue is that the **safe state** (auth enabled) requires explicit action, while the **unsafe state** (auth disabled) is the default. This inverts the security principle of "secure by default."

---

## Detection

### Configuration Audit

Search for authentication toggle flags that default to a disabled state:

```
grep -rn "AUTH_ENABLED.*default.*False" --include="*.py"
grep -rn "AUTH_ENABLED.*false" --include="*.yaml" --include="*.yml" --include="*.env"
grep -rn "SKIP_AUTH.*default.*True" --include="*.py"
```

### Runtime Check

In staging and production, verify that unauthenticated requests to protected endpoints are rejected:

```bash
# Should return 401, not 200
curl -s -o /dev/null -w "%{http_code}" https://staging.example.com/api/v1/users
```

If the response is 200 without credentials, authentication is disabled.

### CI Validation

Run a startup validation test that asserts auth is enabled in non-local environments:

```python
def test_auth_enabled_in_non_local_environments():
    for env_name in ["staging", "production"]:
        with override_settings(ENVIRONMENT=env_name):
            settings = load_settings()
            assert settings.AUTH_ENABLED is True, (
                f"AUTH_ENABLED must be True in {env_name}. "
                f"Auth is disabled by default only in local development."
            )
```

---

## Fix

### 1. Default to Enabled

Change the authentication flag default to `True`:

```python
# settings.py
AUTH_ENABLED: bool = env.bool("AUTH_ENABLED", default=True)
```

Now, if the variable is missing from any environment's configuration, authentication is active. The safe state is the default.

### 2. Explicit Opt-Out for Local Development Only

Allow disabling auth only in the local development environment, controlled by the `ENVIRONMENT` setting:

```python
# settings.py
ENVIRONMENT: str = env.str("ENVIRONMENT", default="production")  # Safe default
AUTH_ENABLED: bool = env.bool("AUTH_ENABLED", default=True)

# middleware.py
async def auth_middleware(request: Request, call_next):
    if not settings.AUTH_ENABLED:
        if settings.ENVIRONMENT != "local":
            raise RuntimeError(
                f"AUTH_ENABLED=false is only permitted when ENVIRONMENT=local. "
                f"Current environment: {settings.ENVIRONMENT}"
            )
        request.state.user = AnonymousUser()
        return await call_next(request)
    # ... actual authentication logic ...
```

### 3. Startup Validation

Add a startup check that fails fast if the configuration is unsafe:

```python
# startup.py
def validate_security_configuration():
    """Called during application startup. Raises if configuration is insecure."""
    if not settings.AUTH_ENABLED and settings.ENVIRONMENT != "local":
        raise SecurityConfigurationError(
            f"Cannot start with AUTH_ENABLED=false in environment "
            f"'{settings.ENVIRONMENT}'. This is permitted only in 'local' environment."
        )

    if settings.ENVIRONMENT in ("staging", "production"):
        if not settings.AUTH_ISSUER_URL:
            raise SecurityConfigurationError(
                "AUTH_ISSUER_URL must be set in staging and production environments."
            )
        if not settings.AUTH_AUDIENCE:
            raise SecurityConfigurationError(
                "AUTH_AUDIENCE must be set in staging and production environments."
            )
```

This validation runs before the application starts accepting requests. A misconfigured deployment fails immediately with a clear error message, rather than running silently without authentication.

### 4. Monitoring Alert

Configure a synthetic monitoring check (canary) that periodically sends an unauthenticated request to a protected endpoint in staging and production. If the request returns anything other than 401 or 403, the alert fires:

```yaml
# synthetic_monitors.yaml
- name: auth_enforcement_check
  url: https://staging.example.com/api/v1/users
  method: GET
  expected_status: 401
  interval: 5m
  alert_on_unexpected: true
  alert_channel: security-alerts
```

---

## Test Requirements

1. **Rejects unauthenticated in production config** -- Start the application with `ENVIRONMENT=production` and `AUTH_ENABLED=true`. Send a request to a protected endpoint without credentials. Verify the response is 401.
2. **Startup fails with auth disabled in production** -- Set `ENVIRONMENT=production` and `AUTH_ENABLED=false`. Attempt to start the application. Verify it raises `SecurityConfigurationError` and does not accept any requests.
3. **Startup fails with missing auth config in production** -- Set `ENVIRONMENT=production` and `AUTH_ENABLED=true` but omit `AUTH_ISSUER_URL`. Attempt to start the application. Verify it raises `SecurityConfigurationError`.
4. **Local development allows auth bypass** -- Set `ENVIRONMENT=local` and `AUTH_ENABLED=false`. Start the application. Send a request to a protected endpoint without credentials. Verify the request succeeds (auth is bypassed for local development).
5. **Default environment is production** -- Start the application without setting the `ENVIRONMENT` variable. Verify the effective environment is `production` (safe default).
6. **Default auth is enabled** -- Start the application without setting the `AUTH_ENABLED` variable. Verify authentication is enforced (unauthenticated requests return 401).

---

## Related Documents

- [Security Gate Checklist](../../checklists/security-gate-checklist.md)
- [Avoid No-Op Rate Limiter](avoid-noop-rate-limiter.md)
- [Avoid Environment-Variable Credentials](avoid-env-var-credentials.md)
