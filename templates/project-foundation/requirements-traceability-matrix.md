---
title: "Requirements Traceability Matrix (RTM)"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Draft
version: "0.1.0"
last_updated: "YYYY-MM-DD"
purpose: >
  Maintain a living mapping between PRD goals, SRS requirements, design
  artifacts, and verification strategies to ensure complete coverage and
  prevent orphaned requirements.
---

# Requirements Traceability Matrix

---

## 1. How to Use This Document

This matrix is the **connective tissue** between the PRD, SRS, SDD, and test
plans. It answers three critical questions:

1. **Forward traceability:** Does every PRD goal have implementing requirements?
2. **Backward traceability:** Does every SRS requirement trace to a business goal?
3. **Verification coverage:** Does every requirement have at least one way to prove it works?

### Maintenance Rules

- **Update in the same commit.** When you add, modify, or deprecate an SRS
  requirement, update this matrix in the same commit. Do not defer.
- **Never delete rows.** If a requirement is removed, mark its status as
  `DEPRECATED` and add a note explaining why. This preserves audit history.
- **Review during planning.** At the start of every implementation phase, review
  the matrix to confirm that the phase's tasks map to specific requirements.
- **Review during verification.** Before a release, filter the matrix by the
  release version and confirm every row has a passing verification result.

---

## 2. Traceability Matrix

### Legend

| Column                  | Description                                                    |
|-------------------------|----------------------------------------------------------------|
| **PRD Goal**            | Goal ID from the PRD (e.g., G-1)                              |
| **SRS Requirement IDs** | Requirement IDs from the SRS that implement this goal          |
| **Contract / Design Artifacts** | SDD sections, API contracts, DB schemas, UI wireframes that realize the requirement |
| **Verification Strategy** | How correctness is proven: unit test, integration test, E2E test, manual test, code review, load test, security scan |
| **Status**              | `DRAFT` / `APPROVED` / `IMPLEMENTED` / `VERIFIED` / `DEPRECATED` |
| **Release**             | Target release version                                         |
| **Notes**               | Clarifications, links to PRs, reason for deprecation           |

---

### Goal G-1: [CUSTOMIZE] e.g., Reduce invoice creation time to < 3 min

| SRS Requirement IDs | Contract / Design Artifacts         | Verification Strategy              | Status       | Release | Notes |
|----------------------|-------------------------------------|------------------------------------|--------------|---------|-------|
| FR-101               | [CUSTOMIZE] SDD 3.1, API: POST /auth/register | Integration test: `auth.register.test.ts` | DRAFT | 1.0.0 | |
| FR-102               | [CUSTOMIZE] SDD 3.1, Email template | Integration test + manual          | DRAFT        | 1.0.0   | |
| FR-103               | [CUSTOMIZE] SDD 3.1, OAuth flow diagram | E2E test: `auth.oauth.e2e.ts`  | DRAFT        | 1.0.0   | |
| FR-104               | [CUSTOMIZE] SDD 3.1, Token schema  | Unit test + integration test       | DRAFT        | 1.0.0   | |
| FR-201               | [CUSTOMIZE] SDD 3.2, API: POST /invoices | Integration test: `invoice.create.test.ts` | DRAFT | 1.0.0 | |
| FR-202               | [CUSTOMIZE] SDD 3.2, API: PUT /invoices/:id | Integration test: `invoice.edit.test.ts` | DRAFT | 1.0.0 | |

### Goal G-2: [CUSTOMIZE] e.g., Eliminate invoice errors (error rate < 2%)

| SRS Requirement IDs | Contract / Design Artifacts         | Verification Strategy              | Status       | Release | Notes |
|----------------------|-------------------------------------|------------------------------------|--------------|---------|-------|
| FR-201               | [CUSTOMIZE] SDD 3.2, Validation schema | Unit test: `invoice.validation.test.ts` | DRAFT | 1.0.0 | Server-side line-item validation |
| FR-202               | [CUSTOMIZE] SDD 3.2, State machine  | Integration test                   | DRAFT        | 1.0.0   | Prevents editing non-draft invoices |
| NFR-304              | [CUSTOMIZE] SDD 4.3, Input validation middleware | Static analysis + code review | DRAFT | 1.0.0 | |

### Goal G-3: [CUSTOMIZE] e.g., Improve receivables visibility

| SRS Requirement IDs | Contract / Design Artifacts         | Verification Strategy              | Status       | Release | Notes |
|----------------------|-------------------------------------|------------------------------------|--------------|---------|-------|
| FR-204               | [CUSTOMIZE] SDD 3.2, API: GET /invoices | Integration test: `invoice.list.test.ts` | DRAFT | 1.0.0 | Pagination + filtering |
| FR-501               | [CUSTOMIZE] SDD 3.5, Dashboard wireframe | E2E test: `dashboard.e2e.ts`  | DRAFT        | 1.0.0   | |
| NFR-102              | [CUSTOMIZE] SDD 4.1, Performance budget | Lighthouse CI                  | DRAFT        | 1.0.0   | LCP < 2.5s |

### Goal G-4: [CUSTOMIZE] e.g., Accelerate payment collection

| SRS Requirement IDs | Contract / Design Artifacts         | Verification Strategy              | Status       | Release | Notes |
|----------------------|-------------------------------------|------------------------------------|--------------|---------|-------|
| FR-301               | [CUSTOMIZE] SDD 3.3, Stripe integration diagram | Integration test + sandbox test | DRAFT | 1.0.0 | |
| FR-302               | [CUSTOMIZE] SDD 3.3, Webhook handler | Integration test: `payment.webhook.test.ts` | DRAFT | 1.0.0 | |
| FR-401               | [CUSTOMIZE] SDD 3.4, Email delivery flow | Integration test + manual     | DRAFT        | 1.0.0   | |

---

## 3. Non-Functional Requirements Coverage

Non-functional requirements apply system-wide. Track their verification here.

| SRS Requirement | Category        | Verification Strategy                       | Status | Release | Notes |
|-----------------|-----------------|---------------------------------------------|--------|---------|-------|
| NFR-101         | Performance     | Load test: k6 script `load/api-latency.js`  | DRAFT  | 1.0.0   | |
| NFR-102         | Performance     | Lighthouse CI in pipeline                    | DRAFT  | 1.0.0   | |
| NFR-103         | Performance     | Slow-query log monitoring                    | DRAFT  | 1.0.0   | |
| NFR-201         | Reliability     | External synthetic monitoring                | DRAFT  | 1.0.0   | |
| NFR-202         | Reliability     | Quarterly DR drill                           | DRAFT  | 1.0.0   | |
| NFR-203         | Reliability     | Chaos test in staging                        | DRAFT  | 1.0.0   | |
| NFR-301         | Security        | Code review + Snyk scan                      | DRAFT  | 1.0.0   | |
| NFR-302         | Security        | Cross-user integration tests                 | DRAFT  | 1.0.0   | |
| NFR-303         | Security        | SSL Labs scan + infra audit                  | DRAFT  | 1.0.0   | |
| NFR-304         | Security        | Static analysis (ESLint security)            | DRAFT  | 1.0.0   | |
| NFR-305         | Security        | `npm audit` in CI                            | DRAFT  | 1.0.0   | |
| NFR-401         | Maintainability | Coverage threshold in CI                     | DRAFT  | 1.0.0   | |
| NFR-402         | Maintainability | Pre-commit hook + CI lint                    | DRAFT  | 1.0.0   | |
| NFR-403         | Maintainability | OpenAPI spec validation in CI                | DRAFT  | 1.0.0   | |
| NFR-501         | Operability     | Log output inspection in staging             | DRAFT  | 1.0.0   | |
| NFR-502         | Operability     | Integration test + LB config                 | DRAFT  | 1.0.0   | |
| NFR-503         | Operability     | Dashboard review in staging                  | DRAFT  | 1.0.0   | |

---

## 4. Coverage Summary

Use this section to quickly assess completeness before a release.

| PRD Goal | Total Requirements | Implemented | Verified | Gaps |
|----------|--------------------|-------------|----------|------|
| G-1      | [CUSTOMIZE]        | [CUSTOMIZE] | [CUSTOMIZE] | [CUSTOMIZE] |
| G-2      | [CUSTOMIZE]        | [CUSTOMIZE] | [CUSTOMIZE] | [CUSTOMIZE] |
| G-3      | [CUSTOMIZE]        | [CUSTOMIZE] | [CUSTOMIZE] | [CUSTOMIZE] |
| G-4      | [CUSTOMIZE]        | [CUSTOMIZE] | [CUSTOMIZE] | [CUSTOMIZE] |

**Policy:** A release candidate is blocked if any requirement in the release
scope has a status other than `VERIFIED`.

---

## 5. Orphan Detection

Run this audit before every release:

1. **Orphaned requirements:** Any SRS requirement that does NOT appear in this
   matrix has no business justification. Either add the traceability link or
   deprecate the requirement.
2. **Unverified requirements:** Any row without a verification strategy is
   untestable. Refine the requirement until it is verifiable.
3. **Goals without requirements:** Any PRD goal with no SRS requirements in
   this matrix means the goal cannot be delivered. Add requirements or revisit
   the goal.

---

## Revision History

| Version | Date       | Author       | Changes                            |
|---------|------------|--------------|------------------------------------|
| 0.1.0   | YYYY-MM-DD | [CUSTOMIZE]  | Initial matrix with all FR and NFR |
