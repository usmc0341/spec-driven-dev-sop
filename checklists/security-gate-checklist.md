# Security Gate Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Security Gate Checklist                            |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist ensuring every code change that touches authentication, authorization, data handling, or external interfaces meets the project's security standards before merge and deployment. |

---

## When to Use

Run this checklist as part of the pull request review process for any change that meets one or more of the following criteria:

- Adds or modifies an API endpoint
- Changes authentication or authorization logic
- Introduces a new data input surface (form, file upload, webhook, queue consumer)
- Handles credentials, tokens, or secrets
- Modifies database queries or ORM mappings
- Changes infrastructure configuration (network rules, IAM, TLS)

If none of the above apply, the PR author documents why the security gate is not applicable and the security reviewer confirms.

---

## Threat Model Impact

- [ ] **Threat model impact reviewed** -- The change has been evaluated against the current threat model. New attack surfaces, data flows, or trust boundaries introduced by the change are identified and documented. Verification: the PR description contains a "Security Impact" section stating either "No new threat surface" with rationale or listing each new surface with its corresponding threat-model update.
- [ ] **Threat model updated if required** -- If the change introduces a new attack surface, the threat model document has been updated with the new data flow, threat, and mitigation before the PR is approved. Verification: the threat model document version has been incremented and the diff shows the new entries.

## Secure Coding Standards

- [ ] **Secure coding standards applied** -- The code follows the project's secure coding standards document. Specifically: no raw SQL concatenation (parameterized queries only), no dynamic code execution on user input, no hardcoded secrets, no disabled TLS verification, no overly permissive CORS configuration. Verification: static analysis (SAST) scan passes with zero high/critical findings, or each finding has a documented exception.
- [ ] **Dependency vulnerability scan clean** -- All new or updated dependencies have been scanned for known vulnerabilities. No dependency with a CVSS >= 7.0 vulnerability is introduced without a documented exception and mitigation timeline. Verification: SCA tool output shows zero unacknowledged high/critical findings.

## Authentication

- [ ] **Auth check on new/modified protected endpoints** -- Every new or modified endpoint that serves protected resources enforces authentication. The authentication check occurs before any business logic executes. Verification: code review confirms the auth middleware/decorator is present; an integration test sends an unauthenticated request and receives a 401 response.
- [ ] **Token validation complete** -- If the endpoint accepts tokens (JWT, API key, session), the validation includes: signature verification, expiration check, issuer validation, and audience validation where applicable. Verification: unit tests cover each validation failure mode (expired, bad signature, wrong issuer, wrong audience) and confirm rejection.

## Authorization

- [ ] **Authorization appropriate for data accessed** -- Every new or modified endpoint enforces authorization rules that match the data sensitivity. Users can only access resources they own or are explicitly permitted to access. Verification: integration tests confirm that User A cannot access User B's resources, and that role-based restrictions are enforced (e.g., a read-only role cannot perform write operations).
- [ ] **Principle of least privilege applied** -- Service accounts, API keys, and IAM roles used by the change request only the minimum permissions required. Verification: the IAM policy or service account configuration grants no wildcard permissions and each permission is justified in the PR description.

## Input Validation

- [ ] **Input validation at new entry points** -- Every new input surface (API parameter, form field, file upload, queue message, webhook payload) validates input against a defined schema before processing. Validation includes: type checking, length/size limits, format validation (regex or schema), and rejection of unexpected fields. Verification: the input validation schema exists in the codebase and unit tests confirm that malformed input is rejected with an appropriate error response (400-series status code).
- [ ] **Injection prevention verified** -- For inputs that reach SQL queries, shell commands, LDAP queries, or template engines, the code uses parameterized queries or safe APIs exclusively. No string interpolation or concatenation is used to construct executable statements from user input. Verification: code review confirms parameterized usage; a test with common injection payloads (SQLi, XSS, command injection) confirms the application rejects or safely handles them.

## Secrets Handling

- [ ] **Secrets handling validated** -- No secret (API key, database password, encryption key, token) is logged, returned in API responses, stored in plaintext in the database, or committed to version control. Secrets are retrieved from the approved secret management provider (Key Vault, Secrets Manager, or equivalent). Verification: a search of the diff for common secret patterns returns zero plaintext values; the code retrieves secrets from the approved provider.
- [ ] **Secret rotation supported** -- If the change introduces a new secret, the implementation supports rotation without downtime. Verification: documentation or code comments describe the rotation procedure, or the secret is retrieved dynamically (not cached indefinitely).

## Security Testing

- [ ] **Security tests passing for auth paths** -- Automated tests exist and pass for: (1) unauthenticated access is rejected on protected endpoints, (2) unauthorized access is rejected for cross-tenant or cross-user resources, (3) invalid tokens are rejected, (4) input validation rejects malformed payloads. Verification: the CI pipeline shows these tests executing and passing in the current build.
- [ ] **No security tests skipped** -- No security-related test is marked as skipped, ignored, or xfail without a documented exception in the exceptions register. Verification: a search of the test suite for skip/ignore/xfail decorators on security test files returns zero results, or each result has an exception-register entry.

## Exception Management

- [ ] **Exceptions register updated if standard bypassed** -- If any security standard is intentionally bypassed (e.g., a public endpoint that does not require auth, a dependency with a known vulnerability accepted with mitigation), the exceptions register has been updated with: exception ID, standard bypassed, justification, risk owner, mitigation, and review date. Verification: the exceptions register contains a new entry for each bypassed standard, and each entry has all required fields populated.

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| PR Author         |      |      |           |
| Security Reviewer |      |      |           |
| Tech Lead         |      |      |           |

All items must pass or have a documented exception before the PR is approved for merge.
