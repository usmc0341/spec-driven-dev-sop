# Contract-First Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Contract-First Pattern                             |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for defining API and data contracts before implementation, ensuring that consumers and producers agree on the interface before code is written, and that contract violations are caught by CI. |

---

## Problem

When APIs are built implementation-first (write the code, then generate the spec), the resulting contracts are shaped by implementation convenience rather than consumer needs. This leads to:

- **Hard-to-consume APIs** -- Field names, nesting structures, and error formats reflect internal models rather than the consumer's mental model.
- **Difficult versioning** -- Without an explicit contract, any internal refactor can accidentally break consumers. Teams discover breaking changes only when consumers report failures.
- **Fragile testing** -- Tests are written against the implementation, not the contract. Internal refactors break tests even when the external contract is unchanged.
- **Slow integration** -- Consumers cannot begin integration work until the implementation is complete and deployed to a test environment.

### Symptoms

- Consumer teams file bugs that are actually undocumented contract changes.
- Integration testing is blocked until the API is "done."
- OpenAPI specs are generated and never reviewed.
- No one knows whether a change is breaking until production traffic fails.

---

## When to Use

Apply this pattern to every API (REST, GraphQL, gRPC, event schema) that has at least one consumer other than the producing team. This includes:

- Public APIs
- Internal service-to-service APIs
- Event schemas published to message brokers
- Webhook payloads sent to external systems

---

## Solution: Contract Before Code

### Order of Operations

```
1. JSON Schema / Protobuf  -->  Define data shapes
2. OpenAPI / AsyncAPI       -->  Define operations, routes, error codes
3. CI gate                  -->  Validate implementation against contract
4. Implementation           -->  Write code that satisfies the contract
5. Contract tests           -->  Verify producer and consumer conformance
```

Each step must be completed and reviewed before the next begins.

### Step 1: Define Data Shapes (JSON Schema / Protobuf)

Write JSON Schema (for REST/event APIs) or Protobuf (for gRPC) definitions for every request body, response body, and event payload. The schema must include:

- All fields with types, formats, and constraints (minLength, maxLength, pattern, enum values).
- Required vs. optional field designation.
- Example values for each field.
- Description for each field (one sentence explaining the business meaning).

Store schemas in a `contracts/schemas/` directory, versioned alongside the codebase.

### Step 2: Define Operations (OpenAPI / AsyncAPI)

Write an OpenAPI 3.1 specification (for REST) or AsyncAPI specification (for event-driven APIs) that references the schemas from Step 1. The specification must include:

- Every endpoint/channel with its HTTP method or event operation.
- Path parameters, query parameters, and headers with types and constraints.
- All response codes (success and error) with their schemas.
- Authentication requirements per endpoint.
- Rate limit documentation.

Store the specification in `contracts/openapi/` or `contracts/asyncapi/`.

### Step 3: CI Gate

Add a CI pipeline step that validates the implementation against the contract:

- **Schema validation** -- Every API response in the integration test suite is validated against the OpenAPI response schema. A schema mismatch fails the build.
- **Specification lint** -- The OpenAPI/AsyncAPI file is validated for structural correctness (e.g., using `spectral` or `redocly lint`).
- **Breaking change detection** -- A diff tool (e.g., `oasdiff`, `openapi-diff`) compares the current contract against the last released version and fails the build if a breaking change is detected without a version increment.

### Step 4: Implementation

Write the API implementation to satisfy the contract. The implementation must:

- Return exactly the fields defined in the response schema (no extra fields, no missing required fields).
- Accept exactly the fields defined in the request schema (reject unexpected fields if strict mode is enabled).
- Return the correct HTTP status codes for each scenario.
- Enforce the authentication and authorization requirements specified in the contract.

### Step 5: Contract Tests

Write contract tests that verify both sides of the contract:

**Producer contract tests** (run by the API team):
- For each endpoint, send a valid request and validate the response against the schema.
- For each error scenario, trigger the error and validate the error response against the schema.

**Consumer contract tests** (run by each consumer team):
- For each endpoint the consumer uses, define the expected request/response pair.
- Verify that the consumer's HTTP client correctly constructs requests matching the schema.
- Verify that the consumer's response parser correctly handles all fields in the schema.

---

## Breaking Change Definition

A change is **breaking** if it causes a currently-working consumer to fail without modifying the consumer's code. Specifically:

| Change Type | Breaking? |
|-------------|-----------|
| Removing a field from a response | Yes |
| Renaming a field in a response | Yes |
| Changing a field's type in a response | Yes |
| Adding a new required field to a request | Yes |
| Removing an enum value from a response field | Yes |
| Removing an endpoint | Yes |
| Changing an endpoint's URL path | Yes |
| Changing authentication requirements (e.g., adding auth to a public endpoint) | Yes |
| Adding an optional field to a response | No |
| Adding an optional field to a request | No |
| Adding a new enum value to a response field | No (if consumer uses forward-compatible parsing) |
| Adding a new endpoint | No |
| Relaxing a request validation constraint (e.g., increasing maxLength) | No |
| Tightening a request validation constraint (e.g., decreasing maxLength) | Yes |

---

## Versioning Trigger

A new API version (URL path version or header version) must be created when:

1. A breaking change is required by business needs.
2. The breaking change cannot be made backward-compatible through an additive approach (e.g., adding a new field instead of renaming).
3. The deprecation period for the old version has been communicated to all consumers (minimum 90 days for external APIs, 30 days for internal APIs).

Versioning mechanics:

- **URL path versioning** (preferred): `/v1/resources` -> `/v2/resources`.
- **Header versioning** (alternative): `API-Version: 2024-01-15` (date-based).
- Both the old and new versions run concurrently until the deprecation period expires.
- Telemetry tracks usage of deprecated versions to inform sunset timing.

---

## Test Requirements

1. **Schema completeness** -- Validate that every field in the implementation's response model has a corresponding field in the JSON Schema. No undocumented fields are returned.
2. **Schema correctness** -- Send a valid request; validate the response against the JSON Schema using a schema validator library; verify the validation passes.
3. **Contract CI gate** -- Introduce a schema violation (e.g., return an extra field or wrong type); verify the CI pipeline fails.
4. **Breaking change detection** -- Remove a response field in the contract; run the breaking-change detector; verify it reports the removal as a breaking change.
5. **Consumer contract test** -- Write a consumer contract test for at least one endpoint; verify it passes against the current producer; introduce a breaking change in the producer; verify the consumer contract test fails.
6. **Request validation** -- Send a request missing a required field; verify the API returns 422 or 400 with an error response matching the error schema.
7. **Backward compatibility** -- Add an optional field to a response; verify existing consumer tests still pass without modification.

---

## Related Documents

- [Ports and Adapters Pattern](ports-and-adapters-pattern.md)
- [Avoid No-Op Rate Limiter](../anti-patterns/avoid-noop-rate-limiter.md)
