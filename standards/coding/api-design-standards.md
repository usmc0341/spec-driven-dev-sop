---
title: "API Design Standards"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the conventions for designing, documenting, and implementing HTTP APIs
  across all services. These standards ensure consistent behavior for API
  consumers, simplify debugging, and enforce security and reliability by default.
---

# API Design Standards

> **Scope:** Every HTTP API endpoint exposed by any service — internal or
> external, public or private. gRPC and event-driven interfaces follow the
> spirit of these rules; transport-specific addenda are noted where applicable.

---

## 1. Idempotency

### 1.1 Requirement

All write-side endpoints (POST, PUT, PATCH, DELETE) that may be retried by
clients or infrastructure (load balancers, queues, mobile clients with spotty
connectivity) **must** accept an idempotency key.

### 1.2 Mechanism

| Header                  | Format                                        |
|-------------------------|-----------------------------------------------|
| `Idempotency-Key`      | Client-generated UUID v4 or equivalent unique string (max 128 chars) |

**Server behavior:**

1. On first request: execute the operation, store the response keyed by
   `(Idempotency-Key, endpoint, actor_id)` with a TTL of 24 hours.
2. On duplicate request (same key): return the stored response with HTTP
   status `200` and the header `Idempotency-Replayed: true`. Do not
   re-execute the operation.
3. If the original request is still in progress: return `409 Conflict` with
   error code `IDEMPOTENCY_KEY_IN_PROGRESS`.

**Client responsibilities:**
- Generate a new idempotency key for each logically distinct operation.
- Reuse the same key when retrying a failed request.
- Never reuse a key for a different operation (this returns `422` with error
  code `IDEMPOTENCY_KEY_REUSE_MISMATCH`).

### 1.3 Endpoints Exempt from Idempotency Keys

- GET, HEAD, OPTIONS (inherently idempotent / safe).
- DELETE on a resource that is already idempotent by resource identity
  (deleting an already-deleted resource returns `204`).
- Endpoints explicitly documented as fire-and-forget with no side effects.

---

## 2. Standard Error Envelope

### 2.1 Error Response Shape

Every error response **must** use the following JSON envelope. No endpoint may
return a raw exception message, stack trace, or framework-generated error page.

```json
{
  "error": {
    "error_code": "VALIDATION_FAILED",
    "message": "The 'amount' field must be a positive number.",
    "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "details": [
      {
        "field": "amount",
        "constraint": "positive_number",
        "provided_value_type": "number",
        "message": "Expected a positive number, got -5.00"
      }
    ]
  }
}
```

### 2.2 Field Definitions

| Field            | Type     | Required | Description                                           |
|------------------|----------|:--------:|-------------------------------------------------------|
| `error_code`     | string   | Yes      | Machine-readable error code. UPPER_SNAKE_CASE. Stable across versions — clients may switch on this value. |
| `message`        | string   | Yes      | Human-readable explanation. May change between versions. Must not contain secrets, internal paths, or stack traces. |
| `correlation_id` | string   | Yes      | The correlation ID for this request (see Section 4). Enables support teams to find the full log trail. |
| `details`        | array    | No       | Optional array of field-level validation errors. Each entry identifies the field, the violated constraint, and a message. |

### 2.3 Standard Error Codes

Every service must support at minimum the following error codes. Services may
define additional domain-specific codes as needed.

| Error code                    | HTTP status | When to use                                            |
|-------------------------------|:-----------:|--------------------------------------------------------|
| `VALIDATION_FAILED`          | 422         | Request body or query parameters fail schema validation |
| `RESOURCE_NOT_FOUND`         | 404         | The requested resource does not exist                   |
| `RESOURCE_CONFLICT`          | 409         | Create or update conflicts with existing state          |
| `AUTHENTICATION_REQUIRED`    | 401         | No valid authentication token provided                  |
| `PERMISSION_DENIED`          | 403         | Authenticated but lacks required permission             |
| `RATE_LIMIT_EXCEEDED`        | 429         | Client has exceeded the allowed request rate            |
| `IDEMPOTENCY_KEY_IN_PROGRESS`| 409         | A request with this idempotency key is still processing |
| `IDEMPOTENCY_KEY_REUSE_MISMATCH` | 422     | Key was used for a different operation                  |
| `INTERNAL_ERROR`             | 500         | Unexpected server error. Log the details; do not expose them. |
| `SERVICE_UNAVAILABLE`        | 503         | Dependency is down or circuit breaker is open           |

---

## 3. Pagination

### 3.1 Requirement

All list endpoints that may return more than a single resource **must** support
pagination.

### 3.2 Request Parameters

| Parameter   | Type    | Default | Constraints                                        |
|-------------|---------|:-------:|----------------------------------------------------|
| `page`      | integer | 1       | Must be >= 1. Values < 1 return `422`.             |
| `page_size` | integer | 20      | Must be >= 1 and <= `max_page_size`. Values outside range return `422`. |

### 3.3 Response Envelope

```json
{
  "data": [ ... ],
  "pagination": {
    "page": 2,
    "page_size": 20,
    "total": 147,
    "total_pages": 8
  }
}
```

| Field         | Type    | Description                                              |
|---------------|---------|----------------------------------------------------------|
| `data`        | array   | The page of results.                                     |
| `page`        | integer | The current page number (1-indexed).                     |
| `page_size`   | integer | The number of items per page (as requested or defaulted).|
| `total`       | integer | The total number of items across all pages.              |
| `total_pages` | integer | Ceiling of `total / page_size`.                          |

### 3.4 Maximum Page Size Enforcement

Every service **must** enforce a maximum page size to prevent clients from
requesting unbounded result sets that degrade performance.

| Context                          | Maximum `page_size`                           |
|----------------------------------|:---------------------------------------------:|
| Default (most endpoints)         | 100                                           |
| Endpoints returning large payloads (>1KB per item) | 50                          |
| Admin / internal endpoints       | 500                                           |

> **[CUSTOMIZE]** Adjust these limits based on your service's performance profile.

Requests exceeding the maximum page size return `422` with error code
`VALIDATION_FAILED` and a message indicating the allowed maximum.

### 3.5 Cursor-Based Pagination Alternative

For endpoints where offset pagination is prohibitively expensive (e.g., large
tables without efficient `OFFSET` support), cursor-based pagination is permitted
as an alternative. When using cursor pagination:

- Use `cursor` (opaque string) instead of `page`.
- Return `next_cursor` in the response (null if no more pages).
- Still enforce `page_size` and `max_page_size`.
- Document in the OpenAPI spec that this endpoint uses cursor pagination.

---

## 4. Correlation ID

### 4.1 Request Handling

| Step    | Action                                                                     |
|---------|---------------------------------------------------------------------------|
| Accept  | Read the `X-Correlation-Id` request header. If absent, generate a new UUID v4. |
| Propagate | Attach the correlation ID to the request context so all downstream code can access it. |
| Log     | Include `correlation_id` in every log entry for this request (see [logging-requirements.md](./logging-requirements.md)). |
| Forward | Pass `X-Correlation-Id` to every outbound HTTP call and message publish.  |
| Echo    | Return the `X-Correlation-Id` header in the response.                     |

### 4.2 Format

- UUID v4 string: `a1b2c3d4-e5f6-7890-abcd-ef1234567890`.
- Clients may provide their own correlation ID (must be a valid UUID or
  alphanumeric string up to 128 characters).
- If the client-provided value exceeds 128 characters or contains invalid
  characters, generate a new one and log a WARNING with the rejected value's
  length (not the value itself, in case it contains PII).

---

## 5. CORS

### 5.1 Policy

| Rule                                          | Enforcement                                |
|-----------------------------------------------|--------------------------------------------|
| Explicit origin allowlist only                | No wildcard (`*`) in staging or production |
| Wildcard permitted in local development only  | Gated by environment detection             |
| Allowlist maintained in service configuration | Not hardcoded in application code          |
| Preflight caching                             | `Access-Control-Max-Age: 3600` (1 hour)    |
| Credentials support                           | `Access-Control-Allow-Credentials: true` only for origins that require cookie/token auth |

### 5.2 Allowed Headers

At minimum, the following headers must be included in
`Access-Control-Allow-Headers`:

- `Authorization`
- `Content-Type`
- `X-Correlation-Id`
- `Idempotency-Key`

### 5.3 CORS Is Not an Authentication Control

CORS headers control browser behavior, not server-side security. Every
protected endpoint must enforce authentication and authorization regardless of
CORS configuration. Do not rely on CORS to prevent unauthorized access from
non-browser clients.

---

## 6. Input Validation

### 6.1 Schema Validation on All Write Endpoints

Every endpoint that accepts a request body (POST, PUT, PATCH) **must** validate
the payload against a defined JSON Schema (or equivalent schema validation
library: Zod, Pydantic, Joi, etc.) before executing any business logic.

**Validation must check:**
- Required fields are present.
- Field types are correct.
- String fields meet length constraints.
- Numeric fields are within valid ranges.
- Enum fields contain allowed values.
- Nested objects and arrays are validated recursively.

### 6.2 Validation Failure Response

Return `422 Unprocessable Entity` with the standard error envelope (Section 2).
Include the `details` array with one entry per validation error.

```json
{
  "error": {
    "error_code": "VALIDATION_FAILED",
    "message": "Request body contains 2 validation errors.",
    "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "details": [
      {
        "field": "email",
        "constraint": "format_email",
        "message": "Must be a valid email address."
      },
      {
        "field": "amount",
        "constraint": "minimum",
        "message": "Must be greater than or equal to 0.01."
      }
    ]
  }
}
```

### 6.3 Reject and Log

Invalid payloads must be:
1. Rejected immediately — do not partially process a request that fails
   validation.
2. Logged at WARNING level with the validation errors, the endpoint, and the
   correlation ID. Do not log the full request body (it may contain PII or
   secrets). Log only the field names and constraint violations.

---

## 7. HTTP Status Codes

Use status codes consistently across all services. Do not invent meanings for
standard codes.

### 7.1 Success Codes

| Status | Method(s)        | When to use                                             |
|:------:|------------------|---------------------------------------------------------|
| `200`  | GET, PUT, PATCH  | Request succeeded, response body contains the result.   |
| `201`  | POST             | Resource created successfully. Response body contains the created resource. `Location` header points to the new resource. |
| `204`  | DELETE           | Resource deleted (or already absent). No response body.  |
| `202`  | POST (async)     | Request accepted for asynchronous processing. Response body contains a status URL or job ID. |

### 7.2 Client Error Codes

| Status | Error code                 | When to use                                             |
|:------:|----------------------------|---------------------------------------------------------|
| `400`  | `BAD_REQUEST`              | Malformed request syntax (invalid JSON, wrong content type). Not for business validation — use 422. |
| `401`  | `AUTHENTICATION_REQUIRED`  | No valid authentication credentials provided.           |
| `403`  | `PERMISSION_DENIED`        | Authenticated but lacks required permission for this resource or action. |
| `404`  | `RESOURCE_NOT_FOUND`       | The requested resource does not exist. Do not use for authorization — a 403 must not masquerade as 404 unless explicitly required for security (e.g., hiding resource existence). |
| `405`  | `METHOD_NOT_ALLOWED`       | The HTTP method is not supported for this endpoint.     |
| `409`  | `RESOURCE_CONFLICT`        | The request conflicts with the current state (duplicate create, concurrent update, idempotency key in progress). |
| `422`  | `VALIDATION_FAILED`        | Request is syntactically valid JSON but fails business validation. |
| `429`  | `RATE_LIMIT_EXCEEDED`      | Client has exceeded the rate limit. Include `Retry-After` header. |

### 7.3 Server Error Codes

| Status | Error code                 | When to use                                             |
|:------:|----------------------------|---------------------------------------------------------|
| `500`  | `INTERNAL_ERROR`           | Unexpected server error. Log the full details server-side. Return only the error code and correlation ID to the client. |
| `502`  | `BAD_GATEWAY`              | Upstream dependency returned an invalid response.       |
| `503`  | `SERVICE_UNAVAILABLE`      | Service is temporarily unable to handle requests (overloaded, dependency down, circuit breaker open). Include `Retry-After` header if possible. |
| `504`  | `GATEWAY_TIMEOUT`          | Upstream dependency timed out.                          |

---

## 8. Sensitive Fields in Responses

### 8.1 Never Return

The following must **never** appear in any API response body or header:

- Passwords (plaintext or hashed).
- Authentication tokens, API keys, or secrets (except at the moment of initial
  creation, where the token is shown once and never stored in a retrievable form).
- Encryption keys or signing secrets.
- Internal database IDs when a public-facing identifier exists (use UUIDs or
  slugs instead of auto-increment integers).
- Full stack traces or internal file paths.
- Internal service names or infrastructure details.

### 8.2 Mask or Omit

| Field type          | Response behavior                                        |
|---------------------|----------------------------------------------------------|
| Email               | Return in full (it is the user's own data). Mask in admin/audit endpoints: `ry***@example.com`. |
| Phone               | Return in full to the owner. Mask for other actors: `***-***-5678`. |
| Credit card number  | Last 4 digits only: `****-****-****-4242`.               |
| SSN / Tax ID        | Never return. Not even masked.                           |
| API key (on list)   | Show prefix only: `sk_live_...a1b2`.                     |

---

## 9. Versioning

### 9.1 URL Path Versioning

APIs are versioned using a URL path prefix:

```
/api/v1/invoices
/api/v2/invoices
```

### 9.2 Version Lifecycle

| Phase          | Duration                  | Behavior                                     |
|----------------|---------------------------|----------------------------------------------|
| Current        | Indefinite                | Fully supported; receives bug fixes and features. |
| Deprecated     | Minimum 6 months          | Functional but returns `Deprecation: true` header and `Sunset` header with the removal date. Logged as WARNING. |
| Retired        | After sunset date         | Returns `410 Gone` with a message directing clients to the current version. |

### 9.3 Breaking Change Definition

The following are breaking changes and require a version bump:

- Removing a field from a response body.
- Renaming a field in a request or response body.
- Changing the type of a field.
- Adding a new required field to a request body.
- Changing the semantic meaning of an error code.
- Changing a status code for a given scenario.
- Removing an endpoint.

The following are **not** breaking changes:

- Adding a new optional field to a request body.
- Adding a new field to a response body.
- Adding a new endpoint.
- Adding a new optional query parameter.
- Adding a new error code for a previously undocumented scenario.

---

## 10. Request Size Limits

Every API gateway and service **must** enforce request size limits to prevent
resource exhaustion.

| Endpoint type                | Maximum body size |
|------------------------------|:-----------------:|
| Standard JSON endpoints      | 1 MB              |
| File upload endpoints        | 50 MB             |
| Webhook receivers            | 256 KB            |

> **[CUSTOMIZE]** Adjust these limits based on your service's requirements.

Requests exceeding the limit receive `413 Payload Too Large` with the standard
error envelope.

---

## 11. Rate Limiting

### 11.1 Requirement

All public-facing endpoints **must** enforce rate limiting. Internal
service-to-service endpoints should use rate limiting or circuit breakers.

### 11.2 Response Headers

Every response must include rate limit headers:

| Header                    | Description                                    |
|---------------------------|------------------------------------------------|
| `X-RateLimit-Limit`      | Maximum requests allowed in the current window |
| `X-RateLimit-Remaining`  | Requests remaining in the current window       |
| `X-RateLimit-Reset`      | Unix timestamp when the window resets          |
| `Retry-After`            | Seconds to wait (included only on `429` responses) |

---

## 12. Documentation

Every API endpoint must be documented in an OpenAPI 3.x specification file
committed to the repository. The spec must include:

- Endpoint path, method, and summary.
- Request body schema (for write endpoints).
- Response schemas for all documented status codes.
- Authentication requirements.
- Rate limit information.
- Example request and response payloads.

The OpenAPI spec is validated in CI using a schema linter. Endpoints that exist
in code but not in the spec (or vice versa) are CI failures.

---

## 13. Compliance Verification

| Check                                           | Enforcement point | Blocking? |
|-------------------------------------------------|-------------------|:---------:|
| Idempotency key support on write endpoints      | Contract test     | Yes       |
| Error responses match standard envelope         | Contract test     | Yes       |
| Pagination fields present on list endpoints     | Contract test     | Yes       |
| Correlation ID echoed in response               | Contract test     | Yes       |
| CORS allowlist configured (no wildcard in prod) | CI config check   | Yes       |
| Schema validation on write endpoints            | Integration test  | Yes       |
| Status codes match specification                | Contract test     | Yes       |
| No secrets in response bodies                   | Security test     | Yes       |
| OpenAPI spec in sync with implementation        | CI lint           | Yes       |
| Rate limit headers present                      | Contract test     | Yes       |

---

## 14. References

- [Coding Standards](./coding-standards.md)
- [Logging Requirements](./logging-requirements.md)
- [Security Requirements](../security/security-requirements.md)
- [Secure Coding Standards](../security/secure-coding-standards.md)
