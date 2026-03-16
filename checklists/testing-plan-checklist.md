# Testing Plan Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Testing Plan Checklist                             |
| **Owner**      | QA Lead                                            |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist verifying that the testing plan for a feature or release covers all required test categories, achieves sufficient coverage, and passes CI before the change is promoted to staging or production. |

---

## When to Use

Run this checklist at two points:

1. **Before PR merge** -- Verify that the test suite accompanying the code change meets all applicable items.
2. **Before release promotion** -- Verify that the full regression suite passes and coverage thresholds are met across the release branch.

Every item must pass. Items not applicable to a specific change must be marked "N/A" with a one-sentence justification.

---

## Unit Tests

- [ ] **Unit tests cover all domain logic branches** -- Every public method in the domain/business-logic layer has unit tests covering: the happy path, each identified error path, and each branching condition (if/else, match/case). Verification: branch coverage for domain modules is >= 90 % as reported by the coverage tool; the coverage report shows zero untested branches in domain files, or each untested branch has a documented justification.
- [ ] **Unit tests are deterministic** -- No unit test depends on wall-clock time, random values, network access, or file system state outside the test fixture. Verification: running the unit test suite 3 times consecutively produces identical results; no test uses `time.sleep()`, un-seeded random generators, or live network calls.
- [ ] **Unit test isolation** -- Each unit test is independent; no test relies on the execution order or side effects of another test. Verification: running tests in random order (e.g., `pytest -p randomly`) produces the same pass/fail results as sequential order.

## Integration Tests

- [ ] **Integration tests cover new API operations** -- Every new or modified API endpoint has at least one integration test that exercises the full request/response cycle through the HTTP layer, including middleware (auth, validation, error handling). Verification: each endpoint in the OpenAPI diff has a corresponding integration test file or test function.
- [ ] **Integration tests cover new database operations** -- Every new or modified database operation (query, migration, schema change) has an integration test that runs against a real (non-mocked) database instance. Verification: the integration test suite connects to a test database and exercises each new migration and query.
- [ ] **External service interactions tested** -- Interactions with external services are tested with either a contract test or a controlled test double (stub/fake) that validates request format and response handling. Live calls to third-party production APIs are never made in CI. Verification: no test in CI makes a network call to a non-localhost address.

## Contract Tests

- [ ] **Contract tests validate schemas** -- For every API that this service produces or consumes, a contract test validates that the request and response payloads conform to the published JSON Schema or OpenAPI specification. Verification: the contract test suite loads the schema file and validates at least one representative payload per endpoint; any schema-payload mismatch fails the test.
- [ ] **Contract tests run bidirectionally** -- If the service is both a producer and consumer of APIs, contract tests exist on both sides. The consumer contract tests verify expectations, and the producer contract tests verify that the implementation satisfies those expectations. Verification: the CI pipeline runs both producer and consumer contract test suites.

## Security Tests

- [ ] **Token and authentication tests** -- Tests exist that verify: (1) requests without a valid token receive 401, (2) requests with an expired token receive 401, (3) requests with a token for the wrong audience/issuer receive 401. Verification: the test suite contains at least one test per authentication failure mode, and all pass in CI.
- [ ] **Permission and authorization tests** -- Tests exist that verify: (1) a user cannot access resources belonging to another user/tenant, (2) a user with insufficient role cannot perform privileged operations, (3) privilege escalation attempts are blocked. Verification: the test suite contains at least one test per authorization rule, and all pass in CI.
- [ ] **Invalid input security tests** -- Tests exist that submit known-malicious payloads (SQL injection strings, XSS payloads, oversized inputs, null bytes) to every new input surface and verify the application rejects them safely. Verification: the test suite contains input-fuzzing or injection tests for each new input surface.

## Observability Tests

- [ ] **Observability tests verify log fields** -- Tests exist that verify new log entries contain the required structured fields: `correlation_id`, `timestamp`, `level`, `service_name`, `operation`, and any feature-specific fields defined in the telemetry requirements. Verification: at least one test per new log statement captures the log output and asserts the presence and format of each required field.
- [ ] **Metric emission verified** -- If the change introduces new metrics, a test verifies that the metric is emitted with the correct name, value type, and tags. Verification: the test captures the metrics output (via an in-process collector or test spy) and asserts the metric attributes.

## Acceptance Tests

- [ ] **Acceptance tests cover happy path end-to-end** -- For each user story in the release, at least one end-to-end acceptance test exercises the primary success scenario from the user's entry point (API call, UI action) through to the final observable outcome (response, database state, event emission). Verification: the acceptance test suite maps to user stories; each story has at least one passing e2e test.
- [ ] **Acceptance tests run against a representative environment** -- Acceptance tests run against an environment that mirrors production topology (load balancer, database, cache, message queue) rather than an in-process mock. Verification: the CI pipeline configuration shows acceptance tests targeting a deployed test environment, not localhost-only services.

## Regression Strategy

- [ ] **Regression strategy documented** -- The test plan documents which existing tests serve as regression coverage for the change, and whether any new regression tests were added. Verification: the test plan contains a "Regression Strategy" section listing the relevant test suites and any additions.
- [ ] **No regressions introduced** -- The full regression suite passes on the release branch. Verification: the CI pipeline shows all regression tests passing on the latest release-branch build.

## CI Integrity

- [ ] **All tests pass CI with no unexplained skips** -- The CI pipeline shows a green build with all test suites passing. No test is skipped, ignored, or marked as expected-failure without a documented justification in the test file or the exceptions register. Verification: the CI build log shows zero skipped tests, or each skipped test has an inline comment linking to an exception-register entry or tracking issue.
- [ ] **Test execution time within budget** -- The total CI test execution time is within the team's agreed budget (default: 15 minutes for unit+integration, 30 minutes for full suite including e2e). Verification: the CI build duration is within the time budget documented in the team working agreement.

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| QA Lead           |      |      |           |
| Lead Engineer     |      |      |           |
| Release Manager   |      |      |           |

All items must pass or be marked N/A with justification before the release is promoted.
