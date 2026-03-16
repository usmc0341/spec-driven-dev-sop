---
title: "Security Exceptions Register"
owner: "[CUSTOMIZE] Security Lead / Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Provide a standardized template for documenting, tracking, and governing
  deviations from the organization's security standards. Every exception to a
  security requirement must be recorded here with a risk assessment,
  compensating controls, an owner, and an expiration date. This register is
  a release gate — expired or unapproved exceptions block deployment.
---

# Security Exceptions Register

> **Scope:** Any deviation from the requirements defined in
> [security-requirements.md](./security-requirements.md),
> [secure-coding-standards.md](./secure-coding-standards.md),
> [threat-model-requirements.md](./threat-model-requirements.md),
> [dependency-management-policy.md](../coding/dependency-management-policy.md),
> or any other standard in this repository.

---

## 1. Required Fields

Every exception entry **must** include all of the following fields. Entries
with missing fields are invalid and cannot be used to justify a deviation.

| Field                    | Type     | Description                                                |
|--------------------------|----------|------------------------------------------------------------|
| **Exception ID**         | string   | Unique identifier. Format: `EXC-YYYY-NNN` (e.g., `EXC-2026-001`). Sequential within the calendar year. |
| **Standard Bypassed**    | string   | The specific standard, section, and requirement being bypassed. Include a document reference (e.g., "security-requirements.md Section 3.3 — Rate Limiting"). |
| **Rationale**            | string   | A clear, honest explanation of why the standard cannot be met at this time. Must describe the business or technical constraint — not a preference. |
| **Risk Assessment**      | string   | What could go wrong if this standard is not met? Describe the threat scenario, potential impact, and estimated risk score (Severity × Likelihood per threat-model-requirements.md Section 4). |
| **Compensating Controls**| string   | What alternative protections are in place to reduce the risk? Must be concrete and verifiable — not aspirational. Examples: "WAF rule blocks requests from non-allowlisted IPs," "Feature flag disables the affected endpoint in production." |
| **Owner**                | string   | Name and role of the person accountable for tracking this exception to resolution. |
| **Approval Date**        | date     | Date the exception was approved by the security or engineering lead. |
| **Approved By**          | string   | Name and role of the person who approved the exception. Must be a security lead, engineering lead, or above. |
| **Expiration Date**      | date     | The date by which the exception must be resolved or re-approved. Maximum 90 days from approval date. |
| **Resolution Plan**      | string   | What will be done to eliminate the exception. Must include a target completion date and responsible party. |
| **Status**               | string   | `Active` / `Expired` / `Resolved` / `Renewed`              |
| **Resolution Date**      | date     | Date the exception was resolved (standard is now met). Null while active. |
| **Resolution Notes**     | string   | How the exception was resolved. Reference the PR or change that addressed it. |

---

## 2. Governance Rules

### 2.1 Maximum Duration

Every exception must have an expiration date no more than **90 days** from the
approval date. There is no concept of a permanent exception.

- If the standard cannot be met within 90 days, the exception must be
  **renewed** before it expires. Renewal requires a new risk assessment,
  updated compensating controls, and fresh approval.
- Renewed exceptions receive a new Exception ID to maintain a clear audit trail.
  The original Exception ID is marked `Resolved` with a note referencing the
  renewal.

### 2.2 Expired Exceptions Are Release Blockers

An expired exception (current date > Expiration Date and Status is not
`Resolved`) **blocks all releases** for the affected service until one of the
following occurs:

- The exception is resolved (the standard is now met).
- The exception is renewed with a new approval and expiration date.
- The service is removed from the release.

CI and release pipelines must check the exceptions register as part of the
release gate.

### 2.3 No Compensating Controls = Rejected

An exception request that does not include concrete, verifiable compensating
controls is **automatically rejected**. "We accept the risk" is not a
compensating control.

**Acceptable compensating controls (examples):**

| Scenario                              | Compensating control                              |
|---------------------------------------|---------------------------------------------------|
| Rate limiting not yet implemented     | WAF rule limits requests from any single IP to 100/min. Public endpoints require API key. Monitoring alert fires if >500 requests/min from any source. |
| CVE in dependency, no patch available | Feature using the vulnerable code path is disabled via feature flag in production. WAF rule blocks known exploit payloads. Monitoring alert for anomalous behavior patterns. |
| Encryption at rest not yet enabled    | Data store access restricted to service account via IAM policy. Network-level isolation (no public endpoint). Audit logging on all data access. |
| Audit logging not yet implemented     | Application logs capture actor_id and operation for all mutations. Log retention policy applied. Monitoring alert for auth failure spikes. |

**Unacceptable compensating controls (rejected):**

| Example                                | Why rejected                                     |
|----------------------------------------|--------------------------------------------------|
| "We'll fix it soon."                   | Not a control. No verification possible.          |
| "The feature isn't heavily used."      | Usage volume doesn't eliminate risk.              |
| "We trust our users."                  | Insider threat is a modeled category.             |
| "We accept the risk."                  | Not a compensating control.                       |
| "We'll monitor for issues."            | Too vague. What monitoring? What alerts? What response? |

### 2.4 Approval Authority

Exception approval requires sign-off from at least one of:

| Role                    | Authority                                          |
|-------------------------|----------------------------------------------------|
| Security Lead           | Can approve all exception types                    |
| Engineering Lead        | Can approve all exception types                    |
| VP Engineering / CTO    | Required for exceptions with Critical risk (>=15)  |

Self-approval is prohibited. The approver must be a different person than the
exception owner.

### 2.5 Review Process

1. **Request:** The owner creates a new entry in this register with all required
   fields populated. Status is set to `Active`.
2. **Review:** The approver reviews the risk assessment and compensating
   controls. They may request changes before approving.
3. **Approval:** The approver signs off and their name/date are recorded.
4. **Monitoring:** The owner monitors the compensating controls and resolution
   plan progress.
5. **Resolution or renewal:** Before the expiration date, the owner either
   resolves the exception or submits a renewal request.
6. **Verification:** When resolved, a reviewer confirms the standard is now
   met and updates the status.

---

## 3. Exception Entry Template

Use this template when adding a new exception to the register.

```markdown
### EXC-YYYY-NNN: [Brief title]

| Field                  | Value                                              |
|------------------------|----------------------------------------------------|
| Exception ID           | EXC-YYYY-NNN                                       |
| Standard Bypassed      | [document.md Section X.Y — Requirement name]       |
| Rationale              | [Why the standard cannot be met right now]          |
| Risk Assessment        | Severity: X/5, Likelihood: X/5, Risk Score: XX. [Threat scenario and impact description] |
| Compensating Controls  | [Concrete, verifiable controls currently in place]  |
| Owner                  | [Name, Role]                                        |
| Approved By            | [Name, Role]                                        |
| Approval Date          | YYYY-MM-DD                                          |
| Expiration Date        | YYYY-MM-DD (max 90 days from approval)              |
| Resolution Plan        | [What will be done, by whom, by when]               |
| Status                 | Active                                              |
| Resolution Date        | —                                                   |
| Resolution Notes       | —                                                   |
```

---

## 4. Active Exceptions

> **[CUSTOMIZE]** Replace the example entries below with your project's actual
> exceptions. Delete the examples once real entries exist.

### EXC-2026-001: Rate Limiting Not Yet Implemented on Public API

| Field                  | Value                                              |
|------------------------|----------------------------------------------------|
| Exception ID           | EXC-2026-001                                        |
| Standard Bypassed      | security-requirements.md Section 3.3 — Rate Limiting |
| Rationale              | Rate limiting infrastructure (API gateway rate limit plugin) is not yet configured. The public API launched with authentication required on all endpoints, but no per-client rate limits are enforced. |
| Risk Assessment        | Severity: 3/5 (service degradation, not data breach), Likelihood: 3/5 (automated scanners and bots are common). Risk Score: 9 (Medium). An attacker could degrade service availability by sending a high volume of authenticated requests. |
| Compensating Controls  | 1. All public endpoints require authentication (limits attackers to registered accounts). 2. Cloud provider DDoS protection active at the network layer. 3. Application-level monitoring alert fires when >500 requests/min from any single actor_id. 4. Ops team has a runbook to block individual actor_ids via config update (< 5 min response time). |
| Owner                  | [CUSTOMIZE] Name, Platform Engineer                |
| Approved By            | [CUSTOMIZE] Name, Engineering Lead                 |
| Approval Date          | [CUSTOMIZE] YYYY-MM-DD                              |
| Expiration Date        | [CUSTOMIZE] YYYY-MM-DD                              |
| Resolution Plan        | Implement API gateway rate limiting plugin and per-endpoint rate limit configuration. Target: [CUSTOMIZE] YYYY-MM-DD. Owner: Platform Engineering team. PR will include integration tests verifying rate limit headers and 429 responses. |
| Status                 | Active                                              |
| Resolution Date        | —                                                   |
| Resolution Notes       | —                                                   |

### EXC-2026-002: CVE-2026-XXXXX in [dependency-name] — No Patch Available

| Field                  | Value                                              |
|------------------------|----------------------------------------------------|
| Exception ID           | EXC-2026-002                                        |
| Standard Bypassed      | dependency-management-policy.md Section 4.2 — High/Critical CVEs block release |
| Rationale              | CVE-2026-XXXXX (CVSS 7.5 / High) affects [dependency-name] version X.Y.Z. The maintainer has acknowledged the issue but no patched version is available. The vulnerability is in [specific function/module] which our code does not use directly, but the dependency is loaded at runtime. |
| Risk Assessment        | Severity: 4/5 (if exploited, could lead to remote code execution in the worker process), Likelihood: 2/5 (our usage does not invoke the vulnerable code path; exploitation requires crafted input to a function we don't call). Risk Score: 8 (Medium). |
| Compensating Controls  | 1. The vulnerable function is not called by our code (verified by code search and confirmed with unit test). 2. Input to the affected module is schema-validated before reaching the dependency. 3. WAF rule deployed to block known exploit payloads matching the CVE's proof-of-concept. 4. Monitoring alert configured for anomalous process behavior (unexpected child processes, unusual network connections). |
| Owner                  | [CUSTOMIZE] Name, Backend Engineer                  |
| Approved By            | [CUSTOMIZE] Name, Security Lead                     |
| Approval Date          | [CUSTOMIZE] YYYY-MM-DD                              |
| Expiration Date        | [CUSTOMIZE] YYYY-MM-DD                              |
| Resolution Plan        | Monitor upstream for patch release. When available, update dependency, remove WAF rule and monitoring workarounds, close this exception. If no patch within 60 days, evaluate replacing the dependency with [alternative]. |
| Status                 | Active                                              |
| Resolution Date        | —                                                   |
| Resolution Notes       | —                                                   |

---

## 5. Resolved Exceptions (Archive)

> Move resolved exceptions here for audit trail purposes. Do not delete them.

_No resolved exceptions yet._

---

## 6. Compliance Verification

| Check                                              | Enforcement point | Blocking? |
|----------------------------------------------------|-------------------|:---------:|
| No expired exceptions with Status ≠ Resolved       | Release pipeline  | Yes       |
| All active exceptions have compensating controls    | Code review       | Yes       |
| All active exceptions have an owner and approver    | Code review       | Yes       |
| Exception expiration ≤ 90 days from approval        | Code review       | Yes       |
| Critical-risk exceptions approved by VP/CTO         | Code review       | Yes       |
| Renewed exceptions reference the original ID        | Code review       | Yes       |
| Resolved exceptions include resolution notes and PR | Code review       | Yes       |

---

## 7. References

- [Security Requirements](./security-requirements.md)
- [Secure Coding Standards](./secure-coding-standards.md)
- [Threat Model Requirements](./threat-model-requirements.md)
- [Dependency Management Policy](../coding/dependency-management-policy.md)
- [Incident Response Template](./incident-response-template.md)
