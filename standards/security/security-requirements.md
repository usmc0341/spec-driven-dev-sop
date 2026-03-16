---
title: "Security Requirements"
owner: "[CUSTOMIZE] Engineering Lead / Security Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the baseline security requirements that every service, library, and
  deployment must satisfy. These requirements establish the minimum acceptable
  security posture and serve as the reference standard against which exceptions
  are documented and risk-assessed.
---

# Security Requirements

> **Scope:** All production services, staging environments, shared libraries,
> infrastructure-as-code, CI/CD pipelines, and any system that processes,
> stores, or transmits data on behalf of the organization. Local development
> environments are in scope for secrets management and auth bypass rules.

---

## 1. Authentication and Authorization

### 1.1 All Non-Public Endpoints Require Authentication

Every endpoint that is not explicitly classified as public **must** require a
valid authentication credential before processing the request.

**Public endpoint classification:**
- Health check endpoints (`/health`, `/ready`, `/live`).
- OpenAPI / Swagger documentation endpoints (in non-production environments only).
- Public marketing or informational pages that do not access user data.
- Webhook receivers (authenticated via signature verification, not bearer tokens).

Every other endpoint — including internal service-to-service calls — requires
authentication.

**Authentication methods (in order of preference):**

| Method                    | Use case                                              |
|---------------------------|-------------------------------------------------------|
| JWT bearer token          | User-facing APIs, SPAs, mobile clients                |
| Mutual TLS (mTLS)        | Service-to-service communication within the mesh      |
| API key + HMAC signature  | External partner integrations                         |
| Signed webhook tokens     | Inbound webhooks from third parties                   |

> **[CUSTOMIZE]** Select the authentication methods applicable to your project
> and remove the rest.

### 1.2 Least-Privilege Authorization

Authorization must enforce the principle of least privilege. Every authenticated
request must be checked against the actor's permissions before the operation
executes.

**Requirements:**
- Use role-based access control (RBAC) or scope-based access control (OAuth
  scopes) — not both simultaneously unless the architecture explicitly
  documents how they compose.
- Default-deny: if no permission grant is found, deny the request.
- Permission checks must occur in the service layer, not only at the transport
  layer. A direct database query must not be possible without authorization.
- Admin endpoints require an elevated role or scope. Admin permissions are
  never granted by default.
- Log every authorization decision (success and failure) per
  [logging-requirements.md](../coding/logging-requirements.md).

### 1.3 Callback and Webhook Token Requirements

Endpoints that receive callbacks or webhooks from external services must verify
the authenticity and freshness of the request:

| Check               | Requirement                                                 |
|----------------------|-------------------------------------------------------------|
| Signature            | Verify HMAC or asymmetric signature using the provider's published signing secret or public key. |
| Expiry               | Reject requests with a timestamp older than 5 minutes (configurable per provider). |
| Audience             | Verify the `audience` or `destination` claim matches this service's expected identifier. |
| Replay prevention    | Use a nonce or event ID to reject duplicate deliveries.     |

Callback tokens must be rotated on a schedule defined by the provider's
recommendations or at least every 90 days if the provider does not specify.

### 1.4 Dev-Mode Auth Bypass

A development-mode authentication bypass is permitted **only** under the
following conditions:

- The environment is `local` or `development` (never `staging` or `production`).
- The bypass is gated behind an explicit environment variable
  (e.g., `AUTH_BYPASS_ENABLED=true`) that is **never** set in deployment
  configurations for non-local environments.
- The bypass logs a WARNING on every request it processes:
  `"Auth bypass active — this must not appear in non-local environments"`.
- CI includes a check that verifies the bypass variable is not set in any
  staging or production configuration file.

---

## 2. Data Protection

### 2.1 TLS for All Traffic

TLS 1.2 or higher is required for **all** network communication:

| Communication path                | TLS requirement                              |
|-----------------------------------|----------------------------------------------|
| Client → API gateway              | TLS 1.2+ terminated at the load balancer or gateway |
| API gateway → backend service     | TLS 1.2+ (or mTLS within the service mesh)   |
| Service → database                | TLS 1.2+ (verify server certificate)         |
| Service → external API            | TLS 1.2+ (verify server certificate)         |
| Service → message broker          | TLS 1.2+ (verify server certificate)         |
| CI/CD → deployment target         | TLS 1.2+ (SSH or HTTPS)                      |

Plaintext HTTP is prohibited except for local development servers bound to
`127.0.0.1` or `localhost`.

### 2.2 Secrets Management

Secrets (API keys, database credentials, signing keys, encryption keys, OAuth
client secrets) must **never** be stored in:

- Source code repositories (even in private repos).
- Environment variable files committed to version control (`.env`, `.envrc`).
- CI/CD configuration files (GitHub Actions YAML, Jenkinsfile).
- Application configuration files (JSON, YAML, TOML).
- Container images or build artifacts.
- Log files.

**Where secrets must be stored:**

| Secret type             | Approved storage                                      |
|-------------------------|-------------------------------------------------------|
| Application secrets     | Managed secret provider (AWS Secrets Manager, HashiCorp Vault, GCP Secret Manager, Azure Key Vault) |
| CI/CD secrets           | CI platform's encrypted secrets store (GitHub Actions secrets, GitLab CI variables) |
| Local development secrets | `.env.local` file (gitignored), or local secret manager |
| Encryption keys         | Hardware security module (HSM) or managed KMS          |

> **[CUSTOMIZE]** Select the secret provider(s) for your project and document
> the access pattern in the project's `CLAUDE.md`.

### 2.3 Encryption at Rest

All persistent data stores must encrypt data at rest:

| Data store              | Encryption requirement                                |
|-------------------------|-------------------------------------------------------|
| Primary database        | Transparent disk encryption (AES-256) managed by the cloud provider or self-managed with KMS-backed keys |
| Object storage (S3, GCS)| Server-side encryption enabled by default             |
| Message broker (Kafka, SQS) | Encryption at rest enabled                        |
| Backups                 | Encrypted with a separate key from the primary store  |
| Local development       | Not required but recommended                          |

Sensitive fields (PII, financial data, health records) may additionally require
**application-level encryption** (encrypting the field value before writing to
the database). This is determined by the data classification tier:

| Classification | Application-level encryption required? |
|:--------------:|:--------------------------------------:|
| Public         | No                                     |
| Internal       | No                                     |
| Confidential   | Recommended                            |
| Restricted     | Required                               |

> **[CUSTOMIZE]** Define your data classification tiers and which entities fall
> into each tier during the threat model exercise.

### 2.4 PII Minimization

Personally identifiable information (PII) must be minimized in:

- **Email content:** Do not include full account details, transaction amounts,
  or personal identifiers in email bodies. Use links to the application.
- **Log entries:** Mask PII per the registry in
  [logging-requirements.md](../coding/logging-requirements.md).
- **Error messages:** Never include PII in error messages returned to clients
  or written to logs.
- **Analytics and telemetry:** Aggregate or anonymize PII before sending to
  analytics platforms.
- **Third-party integrations:** Send only the minimum PII required by the
  integration's API contract.

---

## 3. Input and Protocol Security

### 3.1 JSON Schema Validation

Every endpoint that accepts a request body **must** validate the payload against
a defined schema before executing any business logic. See
[api-design-standards.md](../coding/api-design-standards.md) Section 6 for
the full specification.

### 3.2 Request Size Limits

Every API gateway and service **must** enforce request size limits:

| Endpoint type                | Maximum body size | Enforcement point         |
|------------------------------|:-----------------:|---------------------------|
| Standard JSON endpoints      | 1 MB              | API gateway + application |
| File upload endpoints        | 50 MB             | API gateway + application |
| Webhook receivers            | 256 KB            | API gateway + application |

> **[CUSTOMIZE]** Adjust limits based on your service's requirements.

Requests exceeding the limit receive `413 Payload Too Large` before the body is
fully read. The gateway must close the connection after sending the response to
prevent slowloris-style attacks.

### 3.3 Rate Limiting

All public-facing endpoints **must** enforce rate limiting:

| Rate limit tier    | Requests per window | Window duration | Applies to                    |
|--------------------|:-------------------:|:---------------:|-------------------------------|
| Standard           | 100                 | 1 minute        | Most authenticated endpoints  |
| Sensitive          | 10                  | 1 minute        | Auth endpoints (login, token refresh, password reset) |
| Public             | 30                  | 1 minute        | Unauthenticated endpoints     |
| Webhook            | 60                  | 1 minute        | Inbound webhook receivers     |

> **[CUSTOMIZE]** Adjust rate limits based on expected traffic patterns and
> load testing results.

Rate limit responses include the headers specified in
[api-design-standards.md](../coding/api-design-standards.md) Section 11.

### 3.4 Content Type Enforcement

- Accept only the documented `Content-Type` for each endpoint (typically
  `application/json`).
- Reject requests with unexpected `Content-Type` headers with `415 Unsupported Media Type`.
- Do not attempt to auto-detect or parse bodies with mismatched content types.

---

## 4. Detection and Response

### 4.1 Immutable Audit Events

Security-relevant actions **must** emit audit events that are written to an
append-only audit log. Audit events must never be modifiable or deletable by
application code.

**Events that must produce audit entries:**

| Category                     | Events                                              |
|------------------------------|-----------------------------------------------------|
| Authentication               | Login success, login failure, token refresh, logout, session invalidation |
| Authorization                | Permission grant, permission deny, role change       |
| Account lifecycle            | Account creation, account deletion, email change, password change, MFA enrollment/removal |
| Data access                  | Access to restricted-classification data, bulk data export |
| Configuration                | Security configuration change, feature flag toggle, rate limit override |
| API key management           | Key creation, key revocation, key rotation           |
| Admin actions                | Any action performed with admin privileges           |

**Audit event fields:**

| Field            | Type     | Description                                        |
|------------------|----------|----------------------------------------------------|
| `event_id`       | string   | Unique identifier for this audit event (UUID v4)   |
| `event_type`     | string   | Machine-readable event type (e.g., `auth.login_success`) |
| `timestamp`      | string   | ISO 8601 UTC                                       |
| `actor_id`       | string   | Who performed the action                           |
| `actor_type`     | string   | `user`, `service`, `system`, `admin`               |
| `resource_type`  | string   | What was acted upon (e.g., `api_key`, `user_account`) |
| `resource_id`    | string   | Identifier of the affected resource                |
| `action`         | string   | What was done (e.g., `create`, `revoke`, `login`)  |
| `outcome`        | string   | `SUCCESS` or `FAILURE`                             |
| `correlation_id` | string   | Request correlation ID                             |
| `ip_address`     | string   | Source IP (hashed in long-term storage)            |
| `user_agent`     | string   | Client user agent string                           |
| `metadata`       | object   | Additional context specific to the event type      |

### 4.2 Alerting on Security Anomalies

The following conditions **must** trigger alerts:

| Condition                                    | Alert severity | Response SLA        |
|----------------------------------------------|:--------------:|---------------------|
| Auth failure spike: >10 failures in 1 minute from a single IP | High | 15 minutes |
| Auth failure spike: >50 failures in 5 minutes across all IPs  | Critical | 5 minutes |
| Successful login from a new geographic region | Medium        | Next business day   |
| Admin action outside business hours          | High           | 30 minutes          |
| Rate limit exceeded by >10x in 1 minute     | High           | 15 minutes          |
| Audit log write failure                      | Critical       | 5 minutes           |
| Secret or credential detected in log output  | Critical       | Immediate           |

> **[CUSTOMIZE]** Adjust thresholds and severities based on your threat model
> and operational experience.

### 4.3 Incident Response

Incident response runbooks must be maintained and tested for all Critical and
High severity alert conditions. See
[incident-response-template.md](./incident-response-template.md) for the
standard incident lifecycle and severity model.

---

## 5. Governance

### 5.1 Exception Register

Any deviation from these security requirements **must** be documented in the
[Exceptions Register](./exceptions-register-template.md) with:

- The specific requirement being bypassed.
- The business rationale.
- A risk assessment.
- Compensating controls.
- An expiration date (maximum 90 days without re-review).
- Approval from a security or engineering lead.

Expired exceptions are release blockers.

### 5.2 Threat Model Updates

The project's threat model must be updated when any of the following occur:

- A new trust boundary is introduced (e.g., new external integration, new
  public endpoint, new data store).
- A new authentication surface is added.
- A significant architecture change occurs (new service, new message flow,
  new data pipeline).
- A Critical-severity threat is added to the threat register.
- A security incident reveals a previously unmodeled attack path.

Threat model reviews are required before any production deployment that
introduces a new trust boundary. See
[threat-model-requirements.md](./threat-model-requirements.md).

### 5.3 Security Training

All engineers who commit code to production repositories must:

- Complete a secure coding awareness review within 30 days of joining the team.
- Review updated security requirements within 5 business days of any material
  change to this document.
- Participate in at least one threat modeling session per quarter.

---

## 6. Compliance Verification

| Check                                             | Enforcement point | Blocking? |
|---------------------------------------------------|-------------------|:---------:|
| All non-public endpoints require auth              | Integration test  | Yes       |
| Authorization check on every protected endpoint    | Integration test  | Yes       |
| Webhook signature verification present             | Integration test  | Yes       |
| Dev-mode bypass not active in staging/prod config  | CI config scan    | Yes       |
| TLS enforced on all external connections           | Infrastructure test | Yes     |
| Secrets not in source control                      | Pre-commit hook   | Yes       |
| Encryption at rest enabled on all data stores      | Infrastructure test | Yes     |
| PII masked in log output                           | Observability test | Yes      |
| JSON schema validation on write endpoints          | Integration test  | Yes       |
| Request size limits enforced                       | Integration test  | Yes       |
| Rate limiting active on public endpoints           | Integration test  | Yes       |
| Audit events emitted for security actions          | Observability test | Yes      |
| Security alerts configured and routed              | Infrastructure test | Yes     |
| Exception register current (no expired entries)    | Release checklist | Yes       |
| Threat model current for all trust boundaries      | Release checklist | Yes       |

---

## 7. References

- [Secure Coding Standards](./secure-coding-standards.md)
- [Threat Model Requirements](./threat-model-requirements.md)
- [Exceptions Register Template](./exceptions-register-template.md)
- [Incident Response Template](./incident-response-template.md)
- [Coding Standards](../coding/coding-standards.md)
- [Logging Requirements](../coding/logging-requirements.md)
- [API Design Standards](../coding/api-design-standards.md)
- [Dependency Management Policy](../coding/dependency-management-policy.md)
