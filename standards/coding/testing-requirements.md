---
title: "Testing Requirements"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the test layers, coverage thresholds, naming conventions, data management
  rules, and entry/exit criteria that every service must satisfy before code is
  merged or released. These requirements ensure that defects are caught early,
  regressions are prevented, and the test suite remains maintainable as the
  codebase grows.
---

# Testing Requirements

> **Scope:** All production services, shared libraries, and tools. Every component
> that ships to any non-local environment must meet these requirements.

---

## 1. Test Layers

### 1.1 Unit Tests

**Purpose:** Verify domain logic, policy evaluation, pure functions, and
individual module behavior in isolation from external dependencies.

**Characteristics:**
- No network calls, no database access, no file system operations.
- External dependencies are replaced with test doubles (stubs, fakes, or mocks)
  injected through the module's public API.
- Execute in under 5 seconds per module (total unit suite in under 60 seconds).
- Run on every commit via pre-commit hook or CI.

**What to test:**
- Business rule evaluation (e.g., "orders over $500 require manager approval").
- Edge cases and boundary conditions (empty inputs, maximum values, off-by-one).
- Error paths (invalid input, missing required fields, unauthorized states).
- State transitions in state machines or workflow engines.
- Serialization/deserialization of domain objects.

**What NOT to test at this layer:**
- HTTP routing, request parsing, or response formatting (integration layer).
- Database query correctness (integration layer).
- Third-party library internals.

### 1.2 Integration Tests

**Purpose:** Verify that components work correctly when connected to real or
containerized external dependencies (databases, message queues, external APIs).

**Characteristics:**
- Use real databases (via Docker/testcontainers), real message brokers, or
  sandbox environments for external APIs.
- Marked with an `integration` marker/tag so they can be run or excluded
  independently.
- Execute in under 5 minutes for the full integration suite.
- Run in CI on every pull request. May be skipped on draft PRs for speed.

**What to test:**
- API endpoint behavior: correct status codes, response shapes, error envelopes.
- Database operations: queries return expected results, migrations apply cleanly,
  constraints enforce integrity.
- External service interactions: request format, response handling, timeout
  behavior, retry logic.
- Message publishing and consumption: messages are produced with correct schema,
  consumers handle messages idempotently.

**What NOT to test at this layer:**
- Business rule edge cases already covered by unit tests.
- UI rendering or browser behavior (acceptance layer).

### 1.3 Contract Tests

**Purpose:** Verify that the shape of data exchanged between services or modules
conforms to the agreed-upon contract (JSON Schema, OpenAPI spec, Protobuf
definition, or event schema).

**Characteristics:**
- Validate request/response payloads against the published schema.
- Run against the OpenAPI spec or JSON Schema files checked into the repository.
- Breaking contract changes cause immediate CI failure.
- Fast (typically under 30 seconds).

**What to test:**
- API response bodies match the OpenAPI schema for every documented endpoint.
- Event payloads match the published event schema for every event type.
- Error responses conform to the standard error envelope.
- Pagination envelopes include all required fields.

### 1.4 Security Tests

**Purpose:** Verify that authentication, authorization, and input validation
behave correctly for both legitimate and adversarial inputs.

**Characteristics:**
- Test both the happy path (valid token, correct permissions) and adversarial
  paths (expired token, insufficient scope, malformed input, injection attempts).
- Run in CI on every pull request.

**What to test:**
- Authentication token validation: valid, expired, malformed, missing, wrong
  audience, wrong issuer.
- Authorization enforcement: user A cannot access user B's resources, read-only
  roles cannot mutate data, admin endpoints reject non-admin tokens.
- Input validation: SQL injection patterns, XSS payloads, oversized payloads,
  unexpected content types, null bytes, unicode edge cases.
- Rate limiting: verify rate limit headers and enforcement.
- CORS: verify that only allowlisted origins receive CORS headers.

### 1.5 Observability Tests

**Purpose:** Verify that the service emits the expected structured logs, metrics,
and traces for key operations.

**Characteristics:**
- Capture log output during test execution and assert on structure and content.
- Verify metric counters and histograms are incremented for expected operations.
- Run in CI alongside unit and integration tests.

**What to test:**
- Every required event category (see [logging-requirements.md](./logging-requirements.md))
  produces a log entry with all required fields.
- Correlation ID is propagated from inbound request to log entries to outbound
  calls.
- PII fields are masked in log output.
- No secrets appear in log output (pattern-match scan).
- Error log entries include `error_code` and safe `error_message`.

### 1.6 Acceptance Tests

**Purpose:** Verify end-to-end happy-path flows against a fully running stack
to confirm the system works as a user would experience it.

**Characteristics:**
- Run against a deployed environment (local Docker Compose or staging).
- Cover the critical user journeys (e.g., sign up, create resource, retrieve
  resource, delete resource).
- Slower and more brittle than other layers; keep the count focused on
  high-value paths.
- Run in CI before release promotion (not on every commit).

**What to test:**
- Complete user workflows from API entry to database persistence and back.
- Cross-service interactions (if applicable).
- Authentication flow end-to-end.
- Data appears correctly after create/update operations.

---

## 2. Coverage Thresholds

| Scope                          | Minimum coverage | Enforcement     |
|--------------------------------|:----------------:|-----------------|
| All service code               | 80% line         | CI gate         |
| Critical paths (auth, payments, data mutations) | 90% line | CI gate |
| Security-sensitive validation logic | 100% line   | CI gate         |
| Shared libraries / SDKs       | 90% line         | CI gate         |
| Test utilities / factories     | No minimum       | Not enforced    |

### 2.1 Critical Path Definition

The following code areas are classified as **critical paths** and must meet the
90% coverage threshold:

- Authentication and authorization middleware/decorators.
- Payment processing, billing, and financial calculation modules.
- Data mutation handlers (create, update, delete operations on primary entities).
- User account management (registration, password reset, account deletion).
- Encryption, hashing, and token generation utilities.
- Webhook signature verification.

> **[CUSTOMIZE]** Add project-specific critical paths to this list during project
> bootstrap.

### 2.2 Coverage Exclusions

The following may be excluded from coverage calculations with justification:

- Generated code (ORM models, protobuf stubs, GraphQL types).
- Configuration loading modules (tested implicitly by integration tests).
- Main entrypoint / application bootstrap (tested by acceptance tests).

Exclusions must be configured in the coverage tool's configuration file and
documented in the project's `CLAUDE.md`.

---

## 3. Test Commands Convention

Every project **must** provide the following Make targets (or equivalent task
runner commands). The exact underlying test runner is project-specific, but the
interface must be consistent.

| Command                  | What it runs                                     | Expected exit |
|--------------------------|--------------------------------------------------|:------------:|
| `make test`              | Unit tests only                                  | 0 on pass    |
| `make test-integration`  | Integration tests (requires running dependencies) | 0 on pass   |
| `make test-contracts`    | Contract tests against published schemas         | 0 on pass    |
| `make test-security`     | Security-focused test suite                      | 0 on pass    |
| `make test-observability`| Observability tests (log structure, metrics)     | 0 on pass    |
| `make acceptance`        | End-to-end acceptance tests against running stack | 0 on pass   |
| `make test-all`          | All of the above in sequence                     | 0 on pass    |
| `make coverage`          | Unit + integration with coverage report          | 0 if thresholds met |

### 3.1 CI Pipeline Integration

```
┌─────────────┐   ┌──────────────────┐   ┌──────────────────┐   ┌────────────┐
│  make test  │──▶│ make test-        │──▶│ make test-        │──▶│  make      │
│  (unit)     │   │ integration      │   │ contracts        │   │  coverage  │
└─────────────┘   └──────────────────┘   └──────────────────┘   └────────────┘
                                                                       │
                                                               ┌──────▼──────┐
                                                               │ Thresholds  │
                                                               │ met?        │
                                                               │ Yes → pass  │
                                                               │ No → fail   │
                                                               └─────────────┘
```

Security and observability tests run in parallel with the above pipeline.
Acceptance tests run as a separate stage after the main pipeline passes.

---

## 4. Test Naming Convention

Test names **must** describe the behavior being tested, not the function being
called. The format is:

```
test_<expected_behavior>_when_<condition>
```

or, in frameworks that use `describe`/`it` blocks:

```
describe('<Module or Feature>') {
  it('should <expected behavior> when <condition>')
}
```

### 4.1 Examples

**Good:**
```python
def test_rejects_request_when_token_is_expired():
def test_returns_total_including_tax_when_tax_rate_is_nonzero():
def test_creates_audit_log_entry_when_api_key_is_revoked():
def test_retries_three_times_when_external_service_returns_503():
```

**Bad:**
```python
def test_validate_token():           # What about it? Success? Failure?
def test_calculate_total():          # Which scenario?
def test_revoke_api_key_1():         # Numbered tests are meaningless
def test_edge_case():                # What edge case?
```

### 4.2 Test Organization

- **File co-location:** Test files live next to the module they test.
  `widget.py` → `widget_test.py` or `test_widget.py`.
- **One test file per module:** Do not combine tests for multiple modules in
  a single file.
- **Group by behavior:** Within a file, group related tests using
  `describe`/`class` blocks organized by the behavior or feature being tested,
  not by the method name.

---

## 5. Test Data Management

### 5.1 No Shared Mutable State

Every test **must** set up its own data and tear it down (or use transactions
that roll back). Tests must never:

- Depend on data created by a previous test.
- Read from a shared fixture that other tests also modify.
- Depend on execution order.
- Share mutable global variables.

### 5.2 Factory Functions Over Fixtures

Use factory functions that generate test data with sensible defaults. Override
only the fields relevant to the specific test.

```python
# Good — factory with defaults, override only what matters
def create_user(**overrides) -> User:
    defaults = {
        "id": f"usr_{uuid4().hex[:8]}",
        "email": f"test-{uuid4().hex[:6]}@example.com",
        "name": "Test User",
        "role": "member",
        "status": "active",
        "created_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
    }
    return User(**(defaults | overrides))

# In test — only the relevant field is specified
def test_rejects_request_when_user_is_suspended():
    user = create_user(status="suspended")
    result = authorize_action(user, "create_invoice")
    assert result.denied
    assert result.reason == "account_suspended"
```

### 5.3 External Service Test Doubles

- Use **fakes** (in-memory implementations of repository interfaces) for unit
  tests that need data access behavior without a database.
- Use **stubs** (canned responses) for external HTTP services in unit tests.
- Use **containerized real services** (via Docker/testcontainers) for integration
  tests that validate database queries or message broker behavior.
- Use **sandbox environments** for external APIs that provide them (Stripe test
  mode, SendGrid sandbox).
- Use **recorded responses** (VCR/cassettes) only as a last resort, and
  re-record them quarterly to catch API drift.

### 5.4 Deterministic Test Data

- Do not use `random()` or `datetime.now()` in test setup without seeding or
  injecting a fixed value.
- Use predictable IDs (e.g., `"usr_test_001"`) in unit tests; use generated
  unique IDs in integration tests to avoid collisions.
- Time-dependent tests must inject a clock or freeze time.

---

## 6. Entry and Exit Criteria

### 6.1 Entry Criteria (Before Writing Tests)

Before writing tests for a feature or change, the following must be true:

- [ ] Acceptance criteria are defined in the ticket or story.
- [ ] Test data strategy is documented (what data is needed, how it will be
      created and cleaned up).
- [ ] Failure paths are identified (at least one per endpoint or operation:
      what should happen when input is invalid, when auth fails, when an
      external service is unavailable).
- [ ] The public interface of the module under test is finalized (avoid testing
      against an interface that is still being designed).

### 6.2 Exit Criteria (Before Merging)

Before a pull request can be merged, the following must be true:

- [ ] All test suites pass (`make test-all` exits 0).
- [ ] Coverage thresholds are met for all applicable scopes.
- [ ] No tests are skipped without a linked ticket explaining why and a date
      by which the skip will be resolved.
- [ ] Test names follow the behavior-based naming convention.
- [ ] No shared mutable state between tests.
- [ ] Security-sensitive changes include adversarial input tests.
- [ ] Observable behavior changes include observability tests (log structure,
      metric emission).
- [ ] Contract changes include updated contract tests.
- [ ] All new flaky test occurrences are investigated and resolved before merge
      (flaky tests are not acceptable).

---

## 7. Flaky Test Policy

Flaky tests (tests that pass and fail without code changes) undermine confidence
in the test suite and slow down development.

- A test that fails intermittently **must** be investigated immediately.
- If a root cause cannot be found within one business day, the test must be
  quarantined (moved to a separate suite, clearly marked, and a ticket filed).
- Quarantined tests must be fixed or deleted within 5 business days.
- A quarantined test does not count toward coverage thresholds.
- Teams must track flaky test rate as a quality metric.

---

## 8. Compliance Verification

| Check                                          | Enforcement point | Blocking? |
|------------------------------------------------|-------------------|:---------:|
| Unit tests pass                                | CI                | Yes       |
| Integration tests pass                         | CI                | Yes       |
| Contract tests pass                            | CI                | Yes       |
| Coverage thresholds met                        | CI                | Yes       |
| No skipped tests without linked ticket         | Code review       | Yes       |
| Test names follow naming convention            | Code review       | Yes       |
| No shared mutable state between tests          | Code review       | Yes       |
| Security changes have adversarial tests        | Code review       | Yes       |
| Acceptance tests pass before release promotion | Release pipeline  | Yes       |

---

## 9. References

- [Coding Standards](./coding-standards.md)
- [Logging Requirements](./logging-requirements.md)
- [API Design Standards](./api-design-standards.md)
- [Security Requirements](../security/security-requirements.md)
- [Secure Coding Standards](../security/secure-coding-standards.md)
