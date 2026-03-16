# Pull Request Checklist

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | Pull Request Checklist                                       |
| **Owner**     | Engineering Lead                                             |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Active                                                       |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Standardized checklist for every pull request. Ensures that code changes are traceable to requirements, tested, secure, observable, documented, and reversible before merging. Copy this checklist into your PR description or configure your repository template to include it automatically. |

---

## Usage Instructions

1. **Copy the Author Checklist** into every pull request description. Most repository platforms support PR templates; configure this as your default.
2. **Check each box** as you complete it. If a box does not apply to your change, check it and write "N/A - [brief reason]" next to it.
3. **Do not merge** until all required boxes are checked. Optional items are labeled accordingly.
4. **Reviewers** use the Reviewer Confirmation section at the bottom to record their assessment.
5. **Automation hint:** Items marked with `[Automatable]` can be enforced via CI checks. Invest in automating these first.

---

## Author Checklist

### Traceability

- [ ] **Story/Requirement ID linked.** The PR title or description contains the ticket/story ID (e.g., `PROJ-1234`). The linked ticket contains the acceptance criteria this PR implements. [Automatable]
- [ ] **Acceptance criteria validated.** Every acceptance criterion in the linked ticket is addressed by this PR. For each AC, I can point to specific code or test that satisfies it.
- [ ] **Scope is limited to one logical change.** This PR does not bundle unrelated changes. If it does, I have split it or documented why bundling was necessary.

### Testing

- [ ] **Tests added or updated.** New behavior has new tests. Modified behavior has updated tests. Deleted behavior has deleted tests. Test coverage does not decrease. [Automatable]
- [ ] **Tests pass locally.** I have run the test suite locally and confirmed all tests pass before pushing. [Automatable]
- [ ] **Edge cases considered.** I have tested or documented behavior for boundary conditions, empty inputs, error states, and concurrent access where applicable.
- [ ] **Integration/contract tests updated.** If this PR changes an API, event schema, or service-to-service contract, the corresponding integration or contract tests are updated.

### Logging, Telemetry, and Observability

- [ ] **Logging reviewed.** New code paths include appropriate log statements at correct levels (DEBUG for tracing, INFO for business events, WARN for recoverable issues, ERROR for failures requiring attention). No sensitive data is logged (PII, credentials, tokens).
- [ ] **Telemetry reviewed.** Metrics, traces, or spans are added or updated for new features or changed behavior. Dashboards and alerts will reflect this change accurately.
- [ ] **Error handling is observable.** Errors are caught, logged with context (request ID, user context, operation name), and surfaced to monitoring. Silent failures are not introduced.

### Security

- [ ] **Security impact reviewed.** I have considered authentication, authorization, input validation, output encoding, and data exposure. If this PR changes any of these, I have flagged it for security review.
- [ ] **No secrets in code.** No API keys, passwords, tokens, or connection strings are hardcoded. All secrets are sourced from the secrets manager or environment configuration. [Automatable]
- [ ] **Dependencies checked.** New dependencies have been evaluated for known vulnerabilities (e.g., via `npm audit`, `safety check`, Snyk, Dependabot). No critical or high-severity CVEs are introduced. [Automatable]
- [ ] **Input validation.** User-supplied input is validated and sanitized. SQL queries use parameterized statements. HTML output is escaped.

### API and Schema Contracts

- [ ] **API contract updated.** If this PR adds, modifies, or removes an API endpoint, the OpenAPI/Swagger spec, GraphQL schema, or protobuf definition is updated in the same PR.
- [ ] **Schema migration included.** If this PR changes a database schema, the migration file is included, tested against a copy of production data, and the migration is reversible (or the irreversibility is documented and approved via Change Request).
- [ ] **Backward compatibility verified.** If this PR changes a public API or event schema, existing consumers are not broken. If a breaking change is intentional, it is documented and a migration path is provided.

### Architecture

- [ ] **ADR referenced for architecture changes.** If this PR introduces a new pattern, technology, service boundary, or data flow that affects system architecture, an ADR is linked. If no ADR exists, one is created as part of this PR or a companion PR. See `templates/adr/ADR-000-template.md`.
- [ ] **No unauthorized architectural drift.** This PR does not introduce patterns that contradict existing ADRs without a new superseding ADR.

### Documentation

- [ ] **Code comments for non-obvious logic.** Complex algorithms, business rules, workarounds, and "why" explanations are documented in code comments. Self-documenting code is preferred, but non-obvious intent is annotated.
- [ ] **User-facing docs updated.** If this PR changes behavior visible to end users, the relevant user documentation, help text, or changelog entry is updated.
- [ ] **Internal docs updated.** If this PR changes internal APIs, configuration, deployment procedures, or runbooks, the corresponding internal documentation is updated.

### Rollback and Operability

- [ ] **Rollback documented.** I have described how to revert this change if it causes issues in production. For simple code changes, "Revert this commit" is sufficient. For migrations, infrastructure, or multi-step changes, a detailed rollback plan is required (use the Change Request template for high-risk changes).
- [ ] **Feature flag considered.** If this is a significant new feature, I have considered whether it should be behind a feature flag for incremental rollout and quick disable.
- [ ] **Deployment order documented.** *(Optional, if applicable)* If this PR requires a specific deployment sequence (e.g., "deploy service A before service B"), it is documented.

---

## Reviewer Confirmation

*Each reviewer completes this section before approving.*

### Reviewer: [CUSTOMIZE] [Name]

**Date:** YYYY-MM-DD

| Dimension                       | Satisfied | Notes                                     |
|---------------------------------|-----------|-------------------------------------------|
| Code is correct and complete    | [ ]       |                                           |
| Tests are sufficient            | [ ]       |                                           |
| Security concerns addressed     | [ ]       |                                           |
| Observability is adequate       | [ ]       |                                           |
| Documentation is current        | [ ]       |                                           |
| Rollback path is clear          | [ ]       |                                           |
| I would be comfortable on-call with this change | [ ] |                                  |

**Reviewer decision:** [ ] Approved / [ ] Request changes / [ ] Needs discussion

**Comments:**
[CUSTOMIZE] [Free-text area for reviewer feedback]

---

### Reviewer: [CUSTOMIZE] [Name]

**Date:** YYYY-MM-DD

| Dimension                       | Satisfied | Notes                                     |
|---------------------------------|-----------|-------------------------------------------|
| Code is correct and complete    | [ ]       |                                           |
| Tests are sufficient            | [ ]       |                                           |
| Security concerns addressed     | [ ]       |                                           |
| Observability is adequate       | [ ]       |                                           |
| Documentation is current        | [ ]       |                                           |
| Rollback path is clear          | [ ]       |                                           |
| I would be comfortable on-call with this change | [ ] |                                  |

**Reviewer decision:** [ ] Approved / [ ] Request changes / [ ] Needs discussion

**Comments:**
[CUSTOMIZE] [Free-text area for reviewer feedback]

---

## Merge Criteria

All of the following must be true before merging:

- [ ] All required Author Checklist items are checked (or marked N/A with justification).
- [ ] At least one reviewer has approved with all Reviewer Confirmation dimensions satisfied.
- [ ] CI pipeline passes (all automated checks green). [Automatable]
- [ ] No unresolved review comments marked as "must fix."
- [ ] If the change is high-risk (infrastructure, security, data migration), a formal Change Request (CR) has been approved.

---

## Revision History

| Version | Date       | Author      | Changes                          |
|---------|------------|-------------|----------------------------------|
| 1.0     | 2026-03-16 | [CUSTOMIZE] | Initial checklist created        |
