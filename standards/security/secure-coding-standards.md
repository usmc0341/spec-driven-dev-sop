---
title: "Secure Coding Standards"
owner: "[CUSTOMIZE] Engineering Lead / Security Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the mandatory secure coding practices that every engineer must follow
  when writing, reviewing, and deploying code. These standards translate the
  security requirements into actionable, testable coding rules that can be
  verified during development, code review, and CI.
---

# Secure Coding Standards

> **Scope:** All code committed to any production repository — services, shared
> libraries, infrastructure-as-code, CI/CD pipeline definitions, and scripts.
> These standards apply regardless of programming language.

---

## 1. Mandatory Secure Coding Practices

### 1.1 Schema Validation at All Input Boundaries

Every point where data enters the system **must** validate the input against a
defined schema before the data reaches any business logic or data access layer.

**Input boundaries include:**
- HTTP request bodies (JSON, form data, multipart uploads).
- HTTP query parameters and path parameters.
- Message queue payloads (Kafka, SQS, RabbitMQ).
- Webhook request bodies.
- File uploads (validate format, size, and content type).
- CLI arguments (when the tool is exposed to untrusted input).
- Environment variables used as runtime configuration (validate at startup).

**Validation must check:**
- Required fields are present and non-null.
- Field types match the schema (string, number, boolean, array, object).
- String lengths are within defined bounds.
- Numeric values are within valid ranges.
- Enum fields contain only allowed values.
- Nested structures are validated recursively.
- No additional/unexpected fields are accepted (strict mode).

**Implementation:**

```python
# Good — schema validation at the boundary using Pydantic
class CreateInvoiceRequest(BaseModel):
    customer_id: str = Field(..., min_length=1, max_length=64, pattern=r"^cus_[a-zA-Z0-9]+$")
    amount: Decimal = Field(..., gt=0, le=999999.99)
    currency: CurrencyCode  # Enum: USD, EUR, GBP, etc.
    line_items: list[LineItem] = Field(..., min_length=1, max_length=100)

    model_config = ConfigDict(extra="forbid")  # Reject unexpected fields

@router.post("/invoices")
async def create_invoice(request: CreateInvoiceRequest, auth: AuthContext = Depends()):
    # request is already validated — proceed to service layer
    return await invoice_service.create(request, auth.actor_id)
```

```typescript
// Good — schema validation at the boundary using Zod
const CreateInvoiceSchema = z.object({
  customerId: z.string().min(1).max(64).regex(/^cus_[a-zA-Z0-9]+$/),
  amount: z.number().positive().max(999999.99),
  currency: z.enum(["USD", "EUR", "GBP"]),
  lineItems: z.array(LineItemSchema).min(1).max(100),
}).strict(); // Reject unexpected fields

app.post("/invoices", async (req, res) => {
  const parsed = CreateInvoiceSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(422).json(formatValidationError(parsed.error, req.correlationId));
  }
  const result = await invoiceService.create(parsed.data, req.auth.actorId);
  // ...
});
```

### 1.2 Authentication on Every Protected Endpoint

Every endpoint that is not explicitly classified as public **must** verify
authentication before executing any logic.

**Requirements:**
- Authentication middleware runs before any business logic handler.
- If authentication fails, the request is rejected with `401` immediately.
  No partial processing occurs.
- The authenticated identity (actor ID, roles/scopes) is extracted into a
  typed context object and passed to the service layer. Handlers never parse
  tokens directly.
- Service-to-service calls use machine credentials (mTLS certificates or
  service account tokens), not user tokens.

**Anti-patterns (prohibited):**
```python
# BAD — authentication check buried inside business logic
async def create_invoice(request):
    token = request.headers.get("Authorization")
    if not token:
        # By this point, the request body has already been parsed
        raise AuthenticationError()
    # ...
```

```python
# GOOD — authentication enforced by middleware before handler runs
@require_auth(scopes=["invoices:write"])
async def create_invoice(request: CreateInvoiceRequest, auth: AuthContext):
    # auth is guaranteed valid by the decorator
    return await invoice_service.create(request, auth.actor_id)
```

### 1.3 Disable Debug Mode in Production

The following must be **disabled** in all non-local environments (staging and
production):

| Setting                        | Why                                                  |
|--------------------------------|------------------------------------------------------|
| Debug mode / verbose errors    | Exposes stack traces, file paths, and internal state |
| Auto-reload / hot-reload       | Creates race conditions and unpredictable behavior    |
| Development-only middleware     | Bypasses security controls                           |
| Detailed exception responses   | Leaks implementation details to attackers            |
| Debug logging level            | Risks logging sensitive data (see 1.4)               |
| Source maps in client bundles  | Exposes original source code                         |

**Enforcement:**
- Environment detection must use an explicit `ENVIRONMENT` variable, not
  the absence of other variables.
- CI must verify that production deployment configurations do not set debug
  flags.
- Application startup must log the current environment and whether debug
  mode is active. Production services with debug mode active must emit an
  ERROR-level log and refuse to start (or at minimum emit a CRITICAL alert).

### 1.4 Never Log Secrets

At no log level, under no circumstances, in no environment must the following
appear in log output:

- Authentication tokens (JWT, API keys, session tokens, OAuth access/refresh tokens).
- Passwords (plaintext, hashed, or encrypted).
- API secret keys, webhook signing secrets, encryption keys.
- Database connection strings containing credentials.
- Private keys or certificates.
- Multi-factor authentication codes or recovery codes.

**Enforcement:**
- Use a logging wrapper that automatically redacts fields matching known secret
  patterns (fields named `password`, `token`, `secret`, `api_key`,
  `authorization`, `credential`, `private_key`).
- CI must include a test that generates log output for key operations and
  pattern-matches for secret-like strings.
- Code review checklist includes a secrets-in-logs check (see Section 3).

See [logging-requirements.md](../coding/logging-requirements.md) Section 4
for the complete logging safety rules.

### 1.5 Parameterized Queries

All database queries that include user-supplied input **must** use
parameterized queries (prepared statements). String concatenation or
interpolation of user input into query strings is **absolutely prohibited**.

```python
# PROHIBITED — SQL injection vulnerability
cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
cursor.execute("SELECT * FROM users WHERE email = '%s'" % email)

# REQUIRED — parameterized query
cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
```

```typescript
// PROHIBITED
await db.query(`SELECT * FROM users WHERE email = '${email}'`);

// REQUIRED
await db.query("SELECT * FROM users WHERE email = $1", [email]);
```

**This also applies to:**
- ORM query builders with raw SQL fragments.
- NoSQL query construction (MongoDB, DynamoDB).
- Full-text search queries (Elasticsearch, OpenSearch).
- GraphQL query construction.
- LDAP queries.

### 1.6 Full Token Validation

Every protected request must validate the authentication token completely.
Partial validation (e.g., checking only the signature but not the expiry)
is a vulnerability.

**Required validation checks:**

| Check      | Description                                                     |
|------------|-----------------------------------------------------------------|
| Signature  | Verify the token signature using the correct signing key or public key. Reject tokens signed with unexpected algorithms (including `none`). |
| Expiry     | Reject tokens where `exp` is in the past. Allow a maximum clock skew of 30 seconds. |
| Not before | Reject tokens where `nbf` is in the future (if the claim is present). |
| Issuer     | Verify `iss` matches the expected token issuer.                 |
| Audience   | Verify `aud` includes this service's identifier.                |
| Subject    | Extract `sub` as the actor ID. Do not use other claims for identity. |
| Scope      | Verify the token's scopes/permissions include the required scope for the endpoint. |

**Anti-patterns (prohibited):**
- Accepting any signing algorithm the token claims to use (algorithm confusion attack).
- Skipping expiry check "because the token server handles it."
- Not validating audience (allows tokens issued for one service to be used on another).
- Parsing the token payload without verifying the signature first.

### 1.7 Idempotency Keys on Write Operations

All write-side endpoints that may be retried **must** implement idempotency key
support as specified in
[api-design-standards.md](../coding/api-design-standards.md) Section 1.

This is a security requirement because non-idempotent retries can cause:
- Duplicate financial transactions.
- Duplicate account creation.
- Double-counting in analytics.
- Race conditions in state machines.

### 1.8 CORS Allowlist

CORS configuration must use an explicit origin allowlist. See
[api-design-standards.md](../coding/api-design-standards.md) Section 5.

**Remember:** CORS is a browser-side control. It does not protect the API from
non-browser clients. Every endpoint must enforce authentication and
authorization independently of CORS.

### 1.9 Encrypt Stored Credentials

When the application stores third-party credentials (OAuth tokens, API keys for
external services, webhook secrets) in its own database:

- Encrypt the credential using AES-256-GCM or equivalent authenticated
  encryption before writing to the database.
- Use a KMS-managed encryption key, not a key stored in application code or
  configuration.
- Never return encrypted or decrypted credential values in API responses.
  The API may return a masked prefix (e.g., `sk_live_...a1b2`) for
  identification purposes only.
- Log the credential's identifier (e.g., record ID or key prefix) in audit
  events, never the credential value.

### 1.10 Row-Level Access Scoping

Every database query that retrieves or modifies data **must** include a scope
filter that restricts results to records the authenticated actor is authorized
to access.

```python
# PROHIBITED — returns all invoices regardless of ownership
async def get_invoices(page: int, page_size: int):
    return await db.query("SELECT * FROM invoices LIMIT $1 OFFSET $2", ...)

# REQUIRED — scoped to the authenticated actor's organization
async def get_invoices(auth: AuthContext, page: int, page_size: int):
    return await db.query(
        "SELECT * FROM invoices WHERE org_id = $1 LIMIT $2 OFFSET $3",
        auth.org_id, page_size, (page - 1) * page_size,
    )
```

**This applies to:**
- All SELECT queries that return user-visible data.
- All UPDATE and DELETE queries.
- All aggregate queries (COUNT, SUM, etc.).
- Background jobs that process records (process only records belonging to the
  expected tenant/scope).

**Anti-patterns (prohibited):**
- Relying solely on the URL path to scope data (e.g., `/orgs/{org_id}/invoices`
  without verifying the actor belongs to `org_id`).
- Global queries in admin endpoints without explicit admin-role verification.
- Querying without a scope filter and then filtering in application code
  (retrieves unauthorized data from the database, even if it is not returned
  to the client).

---

## 2. Dependency Hygiene

All dependency security requirements are defined in
[dependency-management-policy.md](../coding/dependency-management-policy.md).
The key points relevant to secure coding:

- Automated vulnerability scanning runs on every PR and daily on main.
- High and Critical CVEs block releases.
- New dependencies require review for license, maintenance status, and
  security posture.
- Critical security patches must be applied within 48 hours.

---

## 3. Code Review Security Checklist

Every pull request that modifies a protected endpoint, authentication logic,
authorization logic, data access layer, or security configuration **must** be
reviewed against this checklist. The reviewer must confirm each item or
document why it does not apply.

### 3.1 Authentication and Authorization

- [ ] **Auth check present:** Every protected endpoint in this PR has
      authentication middleware applied. No endpoint is accidentally public.
- [ ] **Correct scope/role required:** The required permission matches the
      operation (e.g., `invoices:write` for create/update, `invoices:read`
      for list/get).
- [ ] **No authorization bypass:** Admin endpoints require admin roles.
      No path allows escalating privileges.
- [ ] **Token validation complete:** If this PR modifies token handling, all
      six validation checks (signature, expiry, not-before, issuer, audience,
      scope) are present.

### 3.2 Input Validation

- [ ] **Schema validation present:** Every endpoint that accepts a request body
      validates against a defined schema before executing business logic.
- [ ] **Strict mode enabled:** Schemas reject unexpected fields.
- [ ] **Constraints are reasonable:** String lengths, numeric ranges, and array
      sizes have explicit bounds.
- [ ] **No raw input in queries:** All database queries use parameterized
      statements. No string concatenation with user input.

### 3.3 Error Handling

- [ ] **No stack traces in responses:** Error responses use the standard error
      envelope. No raw exception messages reach the client.
- [ ] **No internal paths disclosed:** Error messages do not reveal file paths,
      class names, or infrastructure details.
- [ ] **Graceful degradation:** External service failures are caught and
      translated to appropriate error codes (503, 502), not generic 500s.

### 3.4 Logging and Secrets

- [ ] **Correlation ID present:** All log entries include the correlation ID.
- [ ] **No secrets in logs:** No tokens, passwords, API keys, or credentials
      appear in log statements. Verify by reading every log call in the diff.
- [ ] **PII masked:** Any PII fields that appear in logs are masked per the
      PII registry.
- [ ] **Audit events emitted:** Security-relevant actions (auth decisions,
      data mutations, admin actions) emit audit events.

### 3.5 Data Access

- [ ] **Row-level scoping present:** All queries include a scope filter for
      the authenticated actor's tenant/organization.
- [ ] **No global queries without admin check:** Any query without a scope
      filter requires verified admin authorization.
- [ ] **Credentials encrypted:** Any third-party credentials stored in the
      database are encrypted with KMS-managed keys.

### 3.6 Adversarial Testing

- [ ] **At least one adversarial test per endpoint:** Tests exist for invalid
      input, expired tokens, wrong permissions, and injection patterns.
- [ ] **Boundary conditions tested:** Empty strings, maximum lengths, negative
      numbers, null values, unicode edge cases.
- [ ] **Cross-tenant access tested:** Tests verify that actor A cannot access
      actor B's resources.

---

## 4. Evidence Requirements

Security-sensitive changes must include verifiable evidence that the change is
correct and safe. "Trust me, it works" is not evidence.

### 4.1 Required Evidence by Change Type

| Change type                     | Required evidence                                   |
|---------------------------------|-----------------------------------------------------|
| New protected endpoint          | Integration test proving auth is enforced. Test for expired token, missing token, wrong scope. |
| Authorization logic change      | Tests for every role/scope permutation. Test for cross-tenant access denial. |
| Input validation change         | Tests for valid input, each invalid input type, boundary values, and injection patterns. |
| Token handling change           | Tests for all six validation checks. Test for algorithm confusion. |
| Data access change              | Tests proving row-level scoping. Test for cross-tenant query isolation. |
| Credential storage              | Test proving encryption at rest. Test proving API never returns credential value. |
| Error handling change           | Test proving no stack traces or internal paths in response. |
| Security configuration change   | Infrastructure test proving the configuration is applied. Diff of before/after. |

### 4.2 Threat Model Reference

When a change introduces or modifies a trust boundary, external integration,
authentication surface, or data store, the PR description must reference the
relevant threat model section and confirm that:

- The change is consistent with the modeled threats and mitigations.
- Or: the threat model needs updating (and a follow-up ticket is linked).

---

## 5. Compliance Verification

| Check                                              | Enforcement point | Blocking? |
|----------------------------------------------------|-------------------|:---------:|
| Schema validation at all input boundaries          | Integration test  | Yes       |
| Auth on every protected endpoint                   | Integration test  | Yes       |
| Debug mode disabled in staging/prod configs        | CI config scan    | Yes       |
| No secrets in log output                           | CI (pattern scan) | Yes       |
| Parameterized queries only                         | Code review + SAST | Yes      |
| Full token validation (6 checks)                   | Integration test  | Yes       |
| Idempotency keys on write endpoints                | Contract test     | Yes       |
| CORS allowlist (no wildcard in non-local)          | CI config check   | Yes       |
| Stored credentials encrypted                       | Integration test  | Yes       |
| Row-level access scoping                           | Integration test  | Yes       |
| Code review checklist completed                    | PR process        | Yes       |
| Adversarial tests present for security changes     | Code review       | Yes       |
| Threat model reference for trust boundary changes  | Code review       | Yes       |

---

## 6. References

- [Security Requirements](./security-requirements.md)
- [Threat Model Requirements](./threat-model-requirements.md)
- [Exceptions Register Template](./exceptions-register-template.md)
- [Coding Standards](../coding/coding-standards.md)
- [Logging Requirements](../coding/logging-requirements.md)
- [API Design Standards](../coding/api-design-standards.md)
- [Dependency Management Policy](../coding/dependency-management-policy.md)
- [Testing Requirements](../coding/testing-requirements.md)
