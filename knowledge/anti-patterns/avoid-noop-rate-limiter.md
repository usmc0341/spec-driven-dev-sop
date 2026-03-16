# Anti-Pattern: No-Op Rate Limiter

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Avoid No-Op Rate Limiter                           |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documents the anti-pattern of implementing a rate limiter stub that always allows requests, explains the risks, and provides the correct implementation using a sliding window counter. |

---

## What It Looks Like

A rate limiter interface exists in the codebase, but the implementation always returns "allowed" regardless of the request rate:

```python
class RateLimiter(ABC):
    @abstractmethod
    def is_allowed(self, key: str) -> bool:
        ...

class NoOpRateLimiter(RateLimiter):
    """Stub rate limiter for development."""
    def is_allowed(self, key: str) -> bool:
        return True  # Always allows -- no actual limiting
```

The stub is injected in the dependency injection configuration and is often the default binding, meaning it runs in all environments unless explicitly overridden:

```python
# config.py
def get_rate_limiter() -> RateLimiter:
    if settings.RATE_LIMITER_ENABLED:
        return RedisRateLimiter(settings.REDIS_URL)
    return NoOpRateLimiter()  # Default: no protection
```

---

## Why It Happens

1. **Development convenience** -- The team implements the rate limiter interface early but defers the real implementation. The stub lets development proceed without a Redis dependency.
2. **"We'll enable it later"** -- The real implementation is planned for a future sprint, but the flag stays off after launch because no one remembers to enable it.
3. **Testing difficulty** -- Rate limiting is hard to test in CI without a Redis instance. The team disables it in test configuration and the disabled state leaks to staging and production.
4. **Gradual rollout intent** -- The team wants to monitor traffic patterns before enforcing limits, so the limiter starts disabled. The enablement step is never scheduled.

---

## Why It Matters

A no-op rate limiter provides **zero protection** against:

- **Brute-force attacks** -- Login endpoints can be hammered with credential-stuffing payloads at full speed. No rate limiting means the attacker is constrained only by network bandwidth.
- **Denial of service** -- A single client can monopolize server resources by sending requests faster than the application can process them, degrading service for all users.
- **Abuse and scraping** -- Data endpoints can be scraped without throttling, extracting the entire dataset.
- **Cost amplification** -- APIs that call paid downstream services (AI models, SMS providers, payment gateways) can be abused to generate unbounded costs.

The presence of the rate limiter interface creates a false sense of security. Code reviews see `is_allowed()` calls and assume protection exists.

---

## Detection

### Code Review

Search for rate limiter implementations that always return `True` or never raise a rate-limit exception:

```
# Search for always-true rate limiter stubs
grep -rn "return True" --include="*rate*limit*"
grep -rn "class.*RateLimiter" --include="*.py" -A 5
```

### Runtime

Check whether the rate limiter is actually rejecting requests in production:

1. Query metrics for the rate limiter's rejection counter. If the counter is zero over a multi-day period with significant traffic, the limiter is likely a no-op.
2. Send a burst of requests (e.g., 1,000 in 1 second) to a rate-limited endpoint in staging. If all succeed, the limiter is not enforcing.

### CI / Static Analysis

Add a CI check that verifies the rate limiter implementation injected in the staging and production configurations is not the `NoOpRateLimiter`:

```python
def test_production_rate_limiter_is_not_noop():
    with override_settings(ENVIRONMENT="production"):
        limiter = get_rate_limiter()
        assert not isinstance(limiter, NoOpRateLimiter), (
            "Production must use a real rate limiter, not NoOpRateLimiter"
        )
```

---

## Fix: Real Sliding Window Counter

Replace the no-op implementation with a sliding window counter backed by Redis (or an equivalent in-memory store with TTL support).

### Implementation

```python
import time
import redis

class SlidingWindowRateLimiter(RateLimiter):
    """
    Sliding window rate limiter using Redis sorted sets.

    Each request is recorded as a member in a sorted set, scored by timestamp.
    On each check, expired members (outside the window) are removed, and the
    remaining count is compared to the limit.
    """

    def __init__(self, redis_client: redis.Redis, limit: int, window_seconds: int):
        self._redis = redis_client
        self._limit = limit
        self._window_seconds = window_seconds

    def is_allowed(self, key: str) -> bool:
        now = time.time()
        window_start = now - self._window_seconds
        redis_key = f"rate_limit:{key}"

        pipe = self._redis.pipeline()
        # Remove entries outside the window
        pipe.zremrangebyscore(redis_key, 0, window_start)
        # Count remaining entries in the window
        pipe.zcard(redis_key)
        # Add the current request
        pipe.zadd(redis_key, {f"{now}:{id(now)}": now})
        # Set TTL on the key to auto-cleanup
        pipe.expire(redis_key, self._window_seconds + 1)
        results = pipe.execute()

        current_count = results[1]
        return current_count < self._limit
```

### Configuration

```python
# config.py
def get_rate_limiter() -> RateLimiter:
    if settings.ENVIRONMENT == "local":
        # Local development: use in-memory rate limiter (not no-op)
        return InMemoryRateLimiter(limit=100, window_seconds=60)
    return SlidingWindowRateLimiter(
        redis_client=get_redis_client(),
        limit=settings.RATE_LIMIT_REQUESTS,
        window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
    )
```

Key points:
- Even local development uses a real rate limiter (in-memory), not a no-op. The in-memory version enforces limits without requiring Redis.
- The no-op class is deleted from the codebase or moved to a test-only directory.
- Default configuration values enforce reasonable limits (e.g., 100 requests per minute per API key).

### HTTP Response

When the rate limit is exceeded, return a 429 Too Many Requests response with standard headers:

```
HTTP/1.1 429 Too Many Requests
Retry-After: 30
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1711065600

{
    "error": "rate_limit_exceeded",
    "message": "Too many requests. Please retry after 30 seconds.",
    "retry_after_seconds": 30
}
```

---

## Test Requirements

1. **Verify 429 on exceed** -- Send `limit + 1` requests within the window. Verify the first `limit` requests return 200 (or the expected success code) and request `limit + 1` returns 429 with `Retry-After` and `X-RateLimit-*` headers.
2. **Window expiration** -- Send `limit` requests. Wait for the window to expire. Send one more request. Verify it returns 200 (the window has reset).
3. **Key isolation** -- Send `limit` requests with key A. Send one request with key B. Verify key B's request returns 200 (different keys have independent limits).
4. **Production configuration validation** -- A CI test verifies that the rate limiter injected in the production configuration is an instance of `SlidingWindowRateLimiter` (or equivalent), never `NoOpRateLimiter`.
5. **Concurrent requests** -- Send `limit` concurrent requests simultaneously. Verify that exactly `limit` are allowed and any excess are rejected. No race condition allows more than `limit` requests through.
6. **Metrics emission** -- Verify that the rate limiter emits a counter metric for both allowed and rejected requests, tagged by the rate limit key prefix.

---

## Related Documents

- [Security Gate Checklist](../../checklists/security-gate-checklist.md)
- [Avoid Auth Disabled by Default](avoid-auth-disabled-default.md)
