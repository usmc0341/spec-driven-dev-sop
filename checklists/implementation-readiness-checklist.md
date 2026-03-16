# Implementation Readiness Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Implementation Readiness Checklist                 |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist verifying that a user story or work item satisfies all Definition of Ready criteria before engineering begins implementation. Prevents rework caused by ambiguous requirements, missing designs, or unassessed risks. |

---

## When to Use

Run this checklist during sprint planning or backlog refinement when a story is proposed for implementation. Every item must pass before the story enters an active sprint. The product owner and lead engineer jointly verify each gate.

---

## Acceptance Criteria Quality

- [ ] **Testable acceptance criteria** -- The user story contains acceptance criteria written in Given/When/Then or equivalent structured format. Each criterion is deterministic: a tester can evaluate it to PASS or FAIL without subjective judgment. Verification: for every AC, a test case title and expected result can be written without requesting clarification from the product owner.
- [ ] **Acceptance criteria completeness** -- The acceptance criteria cover the happy path, at least one error/edge case, and any relevant authorization or permission scenario. Verification: the AC set addresses at minimum three categories: success, failure, and authorization.
- [ ] **No ambiguous language** -- Acceptance criteria contain no vague terms ("appropriate", "reasonable", "quickly") unless each is accompanied by a measurable threshold. Verification: a text search for the controlled list of vague terms (see documentation-quality-checklist.md) returns zero unqualified hits.

## API and Data Contracts

- [ ] **API contract reviewed and approved** -- If the story introduces or modifies an API endpoint, the OpenAPI specification or JSON Schema has been reviewed by at least one consuming team or integration partner and marked approved. Verification: the contract document carries an approval signature or PR approval from the consumer representative.
- [ ] **Data contract reviewed and approved** -- If the story introduces or modifies a database schema, the migration script or schema change has been reviewed by the data owner and the DBA (or equivalent role). Verification: the schema change PR carries an approval from the data owner.
- [ ] **Breaking change assessment** -- Any modification to an existing API or data contract has been evaluated against the breaking change definition (see contract-first-pattern.md). If breaking, a versioning plan is documented. Verification: the story or linked document contains a breaking-change determination (yes/no) with rationale.

## UX Artifacts

- [ ] **UX artifact exists for UI changes** -- If the story includes any user-facing interface change, a design artifact (wireframe, mockup, or prototype) exists and is linked from the story. The artifact has been approved by the UX lead or product designer. Verification: the linked artifact is accessible and carries a design-approval indicator.
- [ ] **UX edge states covered** -- The design artifact addresses empty states, error states, loading states, and permission-denied states where applicable. Verification: the artifact includes annotations or separate frames for each applicable state.

## Telemetry Requirements

- [ ] **Telemetry requirements defined** -- The story specifies which events, metrics, or log entries must be emitted. Each telemetry item includes: event name, payload fields, trigger condition, and destination (log, metric, trace). Verification: the telemetry section of the story is non-empty and each item has all four attributes.
- [ ] **Dashboard or alert impact assessed** -- If new telemetry is introduced, the story documents whether existing dashboards or alerts need updating. Verification: the story contains a dashboard/alert impact statement (even if "no impact").

## Security Assessment

- [ ] **Security impact assessed** -- The story has been evaluated for security implications using the threat model or a lightweight security questionnaire. The assessment is documented in the story or linked from it. Verification: a security-impact field is populated with one of: "None", "Low -- mitigated by [control]", "Medium -- requires [action]", "High -- blocked until [action]".
- [ ] **Auth requirements specified** -- If the story adds or modifies a protected resource, the required authentication mechanism and authorization rules are explicitly stated. Verification: the story contains auth/authz requirements or explicitly states "no auth change required".

## Test Strategy

- [ ] **Test approach identified** -- The story documents the planned test types (unit, integration, contract, e2e) and which acceptance criteria each test type covers. Verification: a test-approach section exists and maps at least one test type to each AC.
- [ ] **Test environment dependencies identified** -- Any external service, database, or fixture data required for testing is listed with availability status. Verification: the dependency list is present and each item has a status of "available" or an action item to provision it.

## Definition of Ready Meta-Criteria

- [ ] **All Definition of Ready criteria met** -- The team's formal Definition of Ready (as defined in the team working agreement) has been evaluated item-by-item. Verification: the DoR checklist attached to the story shows all items checked.
- [ ] **Story estimated** -- The story has a size estimate agreed upon by the implementing team. Verification: the estimate field is populated.
- [ ] **Dependencies identified and unblocked** -- All upstream dependencies (other stories, infrastructure, third-party integrations) are identified and either completed or have a confirmed delivery date before the story's target sprint ends. Verification: the dependency list shows all items resolved or scheduled.

## Addendum Gates

- [ ] **SLO targets defined and approved** -- For any service with a production commitment, SLO targets (availability, latency, error rate) are defined and approved before implementation begins. Verification: the SLO definition document exists and has stakeholder sign-off.
- [ ] **Compliance assessment completed** -- For any feature handling regulated data, the compliance assessment is completed and legal sign-off is obtained. Verification: `templates/compliance/compliance-assessment.md` is completed with all applicable regulation blocks filled in.
- [ ] **Accessibility requirements reviewed** -- For any UI-bearing feature, accessibility requirements from `standards/coding/accessibility-requirements.md` have been reviewed and the WCAG 2.1 AA implications for this feature are documented. Verification: accessibility notes exist in the story or design artifact.
- [ ] **Feature flag registered with retirement date** -- If this feature uses a feature flag, the flag is registered per `standards/coding/feature-flag-standards.md` with a mandatory retirement date. Verification: the flag appears in the flag registry with all required fields.

## Rollback Assessment

- [ ] **Rollback impact assessed** -- The story documents what happens if the change must be reverted after deployment. Categories: "Clean revert" (no data migration), "Requires migration rollback" (script identified), "Irreversible" (requires forward-fix plan). Verification: the rollback-impact field is populated with one of the three categories and the corresponding action plan.
- [ ] **Feature flag considered** -- For changes categorized as "Requires migration rollback" or "Irreversible", a feature flag or staged rollout strategy is documented. Verification: the story links to a feature flag configuration or documents the rationale for not using one.

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| Product Owner     |      |      |           |
| Lead Engineer     |      |      |           |
| QA Lead           |      |      |           |

All items must pass before the story enters the active sprint.
