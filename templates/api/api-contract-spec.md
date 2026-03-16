---
title: API Contract Specification
owner: "[CUSTOMIZE] Engineering Team Lead"
author: "[CUSTOMIZE] API Design Owner"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Defines the complete API contract for the service including endpoint inventory,
  behavior constraints, authentication, pagination, error handling, and versioning
  policy. This document is the authoritative reference for both producers and
  consumers. All implementation must conform to these contracts. Changes to this
  document require architecture review.
---

# API Contract Specification

## 1. Contract Style

| Attribute       | Value                                                        |
| --------------- | ------------------------------------------------------------ |
| Protocol        | REST over HTTPS (TLS 1.2 minimum)                           |
| Specification   | OpenAPI 3.1                                                  |
| Payload Format  | JSON (`application/json`)                                    |
| Character Set   | UTF-8                                                        |
| Date Format     | ISO 8601 (`YYYY-MM-DDTHH:mm:ssZ`), always UTC               |
| ID Format       | Prefixed ULID or UUID (e.g., `res_01HQXYZ...`)              |
| OpenAPI File    | See [`openapi-starter.yaml`](./openapi-starter.yaml)        |

All endpoints, request/response schemas, and error shapes defined in this document
are the machine-readable source of truth expressed in the accompanying OpenAPI file.
This Markdown document provides the human-readable context, rationale, and policies
that surround the technical specification.

---

## 2. Endpoint Inventory

> **[CUSTOMIZE]** Replace the rows below with your actual endpoints. Keep the
> table format. Every endpoint in the system must appear here.

| Method | Path                          | Operation ID         | Auth Scope         | Idempotent | Description                          |
| ------ | ----------------------------- | -------------------- | ------------------ | ---------- | ------------------------------------ |
| GET    | `/v1/resources`               | `listResources`      | `resources:read`   | Yes (safe) | List resources with pagination       |
| GET    | `/v1/resources/{resource_id}` | `getResource`        | `resources:read`   | Yes (safe) | Get a single resource by ID          |
| POST   | `/v1/resources`               | `createResource`     | `resources:write`  | Yes (key)  | Create a new resource                |
| PUT    | `/v1/resources/{resource_id}` | `updateResource`     | `resources:write`  | Yes (key)  | Full update of an existing resource  |
| DELETE | `/v1/resources/{resource_id}` | `deleteResource`     | `resources:delete` | Yes (safe) | Soft-delete a resource               |
| GET    | `/v1/health/live`             | `getLiveness`        | None               | Yes (safe) | Liveness probe                       |
| GET    | `/v1/health/ready`            | `getReadiness`       | None               | Yes (safe) | Readiness probe                      |

### Inventory Rules

- Every endpoint must have a unique `operationId` matching `[a-z][a-zA-Z]+` (camelCase).
- Every mutating endpoint (POST, PUT, PATCH, DELETE) must document its idempotency strategy.
- Every endpoint must declare its required authorization scope.
- Health check endpoints must not require authentication.

---

## 3. API Behavior Constraints

### 3.1 Idempotency Keys

All write-side endpoints that may be retried by callers **must** accept an idempotency key.

| Header / Field       | Format | Required On             |
| -------------------- | ------ | ----------------------- |
| `Idempotency-Key`    | UUID v4 | POST, PUT, PATCH       |

**Server behavior:**

1. On first receipt of a key: process the request, store the result keyed by the idempotency key.
2. On duplicate receipt: return the stored result with the original status code. Do not reprocess.
3. Concurrent duplicates: use row-level locking to ensure exactly-once processing.
4. Replay window: retain idempotency records for a minimum of 24 hours (configurable).

See [`idempotency-requirements.md`](./idempotency-requirements.md) for full specification.

### 3.2 Standard Error Envelope

Every error response (4xx and 5xx) uses the following shape:

```json
{
  "error_code": "RESOURCE_NOT_FOUND",
  "message": "The requested resource does not exist.",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "details": []
}
```

| Field            | Type     | Required | Description                                       |
| ---------------- | -------- | -------- | ------------------------------------------------- |
| `error_code`     | string   | Yes      | Machine-readable, SCREAMING_SNAKE_CASE             |
| `message`        | string   | Yes      | Human-readable, safe to display in UIs             |
| `correlation_id` | string   | Yes      | UUID linking to distributed trace                  |
| `details`        | array    | No       | Field-level validation errors (400 only)           |

**Prohibited in error responses:** stack traces, internal file paths, raw database errors, SQL fragments, internal IP addresses.

### 3.3 Correlation ID

Every request carries an `x-correlation-id` header (UUID).

- If the caller provides it, the server propagates it unchanged.
- If the caller omits it, the API gateway or service generates one.
- The server echoes it in the response `x-correlation-id` header.
- The server includes it in every log entry, downstream service call, and emitted event.
- The error envelope always includes the `correlation_id` field.

### 3.4 Pagination

All list endpoints support server-side pagination.

| Parameter   | Type    | Default | Min | Max | Description              |
| ----------- | ------- | ------- | --- | --- | ------------------------ |
| `page`      | integer | 1       | 1   | -   | Page number (1-indexed)  |
| `page_size` | integer | 20      | 1   | 100 | Items per page           |

**Response envelope:**

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 0
}
```

| Field       | Type    | Description                                     |
| ----------- | ------- | ----------------------------------------------- |
| `items`     | array   | Array of resources for the current page          |
| `page`      | integer | Current page number                              |
| `page_size` | integer | Requested items per page                         |
| `total`     | integer | Total items across all pages                     |

**Constraints:**

- `page_size` exceeding 100 returns a 400 error (not silently clamped).
- An empty page (beyond total) returns 200 with `items: []`, not 404.
- `total` reflects the count after applying any filters, not the total in the table.

### 3.5 Authorization Scopes

Every protected endpoint declares the OAuth 2.0 / JWT scope required for access.

> **[CUSTOMIZE]** Define the scope taxonomy for your project.

| Scope              | Grants Access To                              |
| ------------------ | --------------------------------------------- |
| `resources:read`   | GET operations on resource endpoints           |
| `resources:write`  | POST, PUT, PATCH operations on resources       |
| `resources:delete` | DELETE operations on resources                 |
| `admin:read`       | Read-only access to admin endpoints            |
| `admin:write`      | Write access to admin endpoints                |

**Enforcement rules:**

- Scopes are validated on every request after token signature verification.
- Missing scope returns 403 Forbidden, not 401 Unauthorized.
- Scope checking occurs after authentication — a valid token with wrong scopes is forbidden, not unauthorized.

---

## 4. Standard HTTP Status Codes

| Status | Meaning                  | When Used                                                   |
| ------ | ------------------------ | ----------------------------------------------------------- |
| 200    | OK                       | Successful GET, PUT, PATCH, DELETE                          |
| 201    | Created                  | Successful POST that creates a new resource                 |
| 204    | No Content               | Successful DELETE with no response body                     |
| 400    | Bad Request              | Validation failure, malformed JSON, invalid parameters      |
| 401    | Unauthorized             | Missing or invalid authentication token                     |
| 403    | Forbidden                | Valid token but insufficient scopes/permissions             |
| 404    | Not Found                | Resource does not exist or caller lacks visibility          |
| 409    | Conflict                 | Resource state conflict (e.g., duplicate creation)          |
| 422    | Unprocessable Entity     | Syntactically valid but semantically invalid request        |
| 429    | Too Many Requests        | Rate limit exceeded; include `Retry-After` header          |
| 500    | Internal Server Error    | Unexpected server failure                                   |
| 503    | Service Unavailable      | Service is alive but not ready (readiness probe failing)    |

**Rules:**

- POST that creates a resource returns **201**, not 200.
- DELETE returns **204** with no body, or **200** with the deleted resource if soft-delete returns the record.
- 404 is used for both "does not exist" and "you cannot see it" to prevent enumeration attacks.
- 429 must include a `Retry-After` header with seconds until the client can retry.

---

## 5. Versioning Policy

### 5.1 Strategy: URL Path Versioning

All endpoints include the major version in the URL path: `/v1/`, `/v2/`, etc.

**Why URL path versioning:**

- Version is visible in logs, browser history, and caches without inspecting headers.
- Simplifies routing at the API gateway and load balancer level.
- Eliminates ambiguity about which version a client intended.

### 5.2 Version Increment Rules

| Change Type                                    | Version Impact | Migration Required |
| ---------------------------------------------- | -------------- | ------------------ |
| Add optional field to response                 | None (minor)   | No                 |
| Add optional query parameter                   | None (minor)   | No                 |
| Add new endpoint                               | None (minor)   | No                 |
| Add new enum value to response field           | None (minor)   | No                 |
| Remove or rename a field                       | **Major**      | Yes                |
| Change a field type                            | **Major**      | Yes                |
| Make an optional field required                 | **Major**      | Yes                |
| Remove an endpoint                             | **Major**      | Yes                |
| Change the meaning of an existing error code   | **Major**      | Yes                |
| Add a new required request field               | **Major**      | Yes                |
| Remove an enum value from a response field     | **Major**      | Yes                |

### 5.3 Breaking Change Definition

A change is **breaking** if any existing, correctly-implemented client would need to modify its code to continue functioning. When in doubt, treat the change as breaking.

### 5.4 Migration Requirements

When a major version increment occurs:

1. **Migration guide:** Publish a document listing every breaking change with before/after examples.
2. **Overlap period:** Run both old and new versions concurrently for a minimum of 90 days (configurable per project).
3. **Deprecation headers:** The old version returns `Deprecation: true` and `Sunset: <date>` headers.
4. **Consumer notification:** All registered consumers are notified at least 30 days before the sunset date.
5. **Monitoring:** Track old-version traffic volume; do not sunset until traffic drops below the defined threshold.

> **[CUSTOMIZE]** Adjust overlap period and sunset notification timeline to match your consumer agreements.

### 5.5 Minor Version Tracking

Minor versions (additive, non-breaking changes) are tracked in the `info.version` field of the OpenAPI spec (e.g., `1.3.0`) but are **not** reflected in the URL path. Consumers do not need to change their base URL for minor version updates.

---

## 6. Rate Limiting

> **[CUSTOMIZE]** Define rate limits appropriate for your service.

| Tier        | Requests per Minute | Burst     | Applies To               |
| ----------- | ------------------- | --------- | ------------------------ |
| Default     | 60                  | 10        | All authenticated users  |
| Elevated    | 300                 | 50        | Premium tier consumers   |
| Internal    | 1000                | 100       | Service-to-service calls |

**Response headers on every request:**

| Header                  | Description                         |
| ----------------------- | ----------------------------------- |
| `X-RateLimit-Limit`     | Maximum requests per window          |
| `X-RateLimit-Remaining` | Requests remaining in current window |
| `X-RateLimit-Reset`     | Unix timestamp when the window resets |
| `Retry-After`           | Seconds to wait (only on 429)        |

---

## 7. Request/Response Conventions

### 7.1 Request Headers (All Endpoints)

| Header            | Required | Description                                        |
| ----------------- | -------- | -------------------------------------------------- |
| `Authorization`   | Yes*     | `Bearer <JWT>` (* except health checks)            |
| `Content-Type`    | Yes**    | `application/json` (** on requests with a body)    |
| `Accept`          | No       | `application/json` (server assumes if omitted)     |
| `x-correlation-id`| No      | UUID for distributed tracing; generated if omitted |
| `Idempotency-Key` | Yes***  | UUID (*** on POST, PUT, PATCH)                     |

### 7.2 Response Headers (All Endpoints)

| Header              | Always Present | Description                            |
| ------------------- | -------------- | -------------------------------------- |
| `x-correlation-id`  | Yes            | Echoed or generated correlation ID     |
| `Content-Type`      | Yes            | `application/json`                     |
| `X-RateLimit-Limit` | Yes            | Rate limit ceiling                     |
| `X-RateLimit-Remaining` | Yes        | Remaining requests in window           |

---

## 8. Reference Artifacts

| Artifact                    | Path                                                  | Description                        |
| --------------------------- | ----------------------------------------------------- | ---------------------------------- |
| OpenAPI Specification       | [`openapi-starter.yaml`](./openapi-starter.yaml)      | Machine-readable API definition    |
| Idempotency Requirements    | [`idempotency-requirements.md`](./idempotency-requirements.md) | Full idempotency specification |
| Event Contracts             | [`event-contract-template.md`](./event-contract-template.md)   | Async event schema contracts  |
| Data Contracts              | [`data-contracts.md`](./data-contracts.md)             | Data schema contract registry     |

---

## Appendix A: Error Code Registry

> **[CUSTOMIZE]** Add all error codes used by your service.

| Error Code              | HTTP Status | Description                                    |
| ----------------------- | ----------- | ---------------------------------------------- |
| `VALIDATION_FAILED`     | 400         | Request body or parameters failed validation   |
| `UNAUTHORIZED`          | 401         | Missing or invalid authentication token        |
| `FORBIDDEN`             | 403         | Valid token but insufficient permissions       |
| `RESOURCE_NOT_FOUND`    | 404         | Requested resource does not exist              |
| `CONFLICT`              | 409         | Resource state conflict                        |
| `RATE_LIMITED`          | 429         | Rate limit exceeded                            |
| `INTERNAL_ERROR`        | 500         | Unexpected server error                        |
| `SERVICE_UNAVAILABLE`   | 503         | Service is not ready to accept traffic         |
