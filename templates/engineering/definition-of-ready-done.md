# Definition of Ready and Definition of Done

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | Definition of Ready / Definition of Done                     |
| **Owner**     | Engineering Lead                                             |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Active                                                       |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Establishes the quality gates that every work item must pass before engineering begins (Ready) and before the team considers it complete (Done). These definitions eliminate ambiguity, reduce rework, and ensure that shipped work is production-grade by default. |

---

## How to Use This Document

- **Product and Engineering** collaborate to ensure items meet the Definition of Ready before they enter a sprint or development cycle. Items that fail Ready are returned for refinement.
- **Engineers** use the Definition of Done as a self-check before requesting review. If any criterion is unmet, the work is not done.
- **Reviewers** use the Definition of Done to validate completeness during code review.
- **Adapt per team.** The criteria below are the organizational baseline. Teams may add criteria but must not remove baseline items without written exception from the Engineering Lead.

---

## Definition of Ready (DoR)

A work item is Ready when ALL of the following criteria are satisfied. If any criterion is not met, the item is returned to the backlog for refinement.

### DoR-1: User Story with Acceptance Criteria

- [ ] The work item is expressed as a user story (or has an equivalent clear problem statement for technical tasks).
- [ ] Acceptance criteria are numbered, independently testable, and written in Given/When/Then or equivalent unambiguous format.
- [ ] The story has been reviewed by at least one engineer and one product/domain owner for completeness and feasibility.

**Why this matters:** Ambiguous requirements are the single largest source of rework. Numbered, testable ACs make it possible to verify that the implementation matches intent.

[CUSTOMIZE] Adapt the story format to your team's convention. The key requirement is that acceptance criteria are unambiguous and testable, not that a specific syntax is used.

### DoR-2: Dependencies Identified

- [ ] All upstream and downstream dependencies are listed (other teams, services, third-party APIs, data sources).
- [ ] Dependent teams have been notified and have confirmed availability or provided a timeline.
- [ ] No unresolved blocking dependencies exist. If a dependency is pending, the expected resolution date is documented and the risk of delay is accepted by the product owner.

**Why this matters:** Discovering a missing dependency mid-sprint is the most common cause of carryover. Identifying dependencies up front allows parallel coordination.

[CUSTOMIZE] List the specific cross-team or cross-service dependencies common in your organization so engineers know what to check.

### DoR-3: Contracts Identified

- [ ] All API contracts (REST, gRPC, GraphQL, event schemas) that this work item creates, modifies, or consumes are identified.
- [ ] Contract specifications exist (or a task to create them is included as a prerequisite).
- [ ] Breaking vs. non-breaking impact is assessed. If breaking, a migration plan is outlined.

**Why this matters:** Contract mismatches between services are expensive to debug in production. Defining contracts before coding prevents integration surprises.

[CUSTOMIZE] Reference your organization's contract registry or schema repository location here.

### DoR-4: Security Impact Documented

- [ ] A security impact assessment has been completed (even if the result is "no security impact").
- [ ] If the work item handles authentication, authorization, PII, payment data, or external input, the security requirements are explicitly stated in the acceptance criteria.
- [ ] If a threat model update is required, it is either completed or scheduled as a prerequisite task.

**Why this matters:** Security requirements discovered after implementation require costly rework and delay releases. Addressing security during refinement is 10x cheaper than addressing it post-merge.

[CUSTOMIZE] Link to your organization's security impact assessment template or questionnaire.

### DoR-5: Telemetry Defined

- [ ] The metrics, logs, and traces needed to monitor this feature in production are defined.
- [ ] Alert thresholds or SLO impacts are identified (e.g., "This feature adds a new API endpoint; it must meet the existing P99 < 200ms SLO").
- [ ] Dashboard updates or new dashboard requirements are noted.

**Why this matters:** Features without observability are features you cannot operate. Defining telemetry upfront ensures it is implemented alongside the feature, not bolted on after an incident.

[CUSTOMIZE] Reference your organization's observability standards and dashboard conventions.

### DoR-6: Test Approach Identified

- [ ] The testing strategy is defined: which test levels apply (unit, integration, contract, e2e, performance) and what the expected coverage is.
- [ ] Test data requirements are identified (synthetic data, anonymized production data, specific fixtures).
- [ ] If manual testing is needed (e.g., exploratory, accessibility, UX), it is scheduled and the tester is identified.

**Why this matters:** Deciding the test approach during refinement prevents the "I thought someone else was testing that" failure mode and ensures adequate time is allocated.

[CUSTOMIZE] Reference your organization's testing standards document and minimum coverage thresholds.

### DoR-7: UX Artifact Exists

- [ ] For user-facing work: wireframes, mockups, or a design specification exist and have been approved by the UX owner.
- [ ] For API-only or backend work: the consumer experience is documented (example requests/responses, SDK usage examples, or CLI workflows).
- [ ] Edge cases and error states are represented in the UX artifact (empty states, loading states, error messages, boundary conditions).
- [ ] Accessibility requirements are specified (WCAG level, keyboard navigation, screen reader behavior) for UI work.

**Why this matters:** Building without a UX artifact leads to interpretation drift, inconsistent UI, and post-launch redesign. The artifact is the contract between design and engineering.

[CUSTOMIZE] Link to your organization's design system, Figma workspace, or UX review process.

### DoR-8: Rollback Assessed

- [ ] The team has discussed what rollback looks like for this work item.
- [ ] If the work item includes a database migration, infrastructure change, or irreversible action, the rollback strategy is documented as part of the story.
- [ ] If rollback is not feasible (e.g., data migration that cannot be undone), this risk is explicitly accepted by the product owner and engineering lead.

**Why this matters:** Planning rollback before you build is trivial. Planning rollback during an incident at 2 AM is expensive and error-prone.

[CUSTOMIZE] For high-risk items, require a formal Change Request (see `templates/engineering/change-request.md`).

---

## Definition of Done (DoD)

A work item is Done when ALL of the following criteria are satisfied. Partial completion is not Done. "Almost done" is not Done.

### DoD-1: Acceptance Criteria Verified by Test

- [ ] Every numbered acceptance criterion from the story has at least one corresponding automated test (unit, integration, or e2e) that explicitly verifies it.
- [ ] The mapping between acceptance criteria and tests is documented (in the test file, the PR description, or the ticket).
- [ ] Manual verification has been performed for any acceptance criteria that cannot be fully automated (and the result is recorded).

**Why this matters:** If you cannot point to a test for each AC, you cannot prove the feature works. This is the minimum bar for "verified."

### DoD-2: All Tests Pass

- [ ] The full test suite passes in CI. No test failures, no skipped tests related to this change. [Automatable]
- [ ] No flaky tests were introduced. If a pre-existing flaky test was encountered, it is documented in a separate ticket.
- [ ] Test coverage meets or exceeds the team's minimum threshold for the modified files. [Automatable]

**Why this matters:** A green CI pipeline is the team's shared confidence signal. Broken or skipped tests erode that confidence.

### DoD-3: Logging and Telemetry Implemented

- [ ] The telemetry defined in DoR-5 is implemented: metrics emitted, log statements added, trace spans created.
- [ ] Log levels are appropriate (no ERROR for expected conditions, no DEBUG in hot paths in production).
- [ ] No sensitive data (PII, credentials, tokens) appears in logs or metrics. [Automatable]
- [ ] Dashboards or alerts are updated (or created) if required by the telemetry plan.

**Why this matters:** A feature that ships without telemetry is a feature you cannot support. Incidents involving unobservable features take 3-5x longer to resolve.

### DoD-4: Security Checks Pass

- [ ] Static analysis / SAST scan passes with no new critical or high findings. [Automatable]
- [ ] Dependency vulnerability scan passes with no new critical or high CVEs. [Automatable]
- [ ] If the work item was flagged for security review in DoR-4, the security reviewer has approved the implementation.
- [ ] Input validation, output encoding, and authorization checks are implemented per the security requirements.

**Why this matters:** Shipping a security vulnerability creates incident cost, customer trust damage, and potential compliance violations that far exceed the cost of checking before merge.

### DoD-5: Documentation and ADR Updated

- [ ] Code comments explain non-obvious logic, workarounds, and business rules.
- [ ] If this work item introduced an architecture decision, an ADR is created and linked (see `templates/adr/ADR-000-template.md`).
- [ ] User-facing documentation is updated if behavior visible to end users changed.
- [ ] Internal documentation (runbooks, API docs, configuration guides) is updated if operational procedures changed.
- [ ] Changelog entry is added (if the project maintains a changelog).

**Why this matters:** Code without documentation becomes tribal knowledge. When the author leaves, undocumented decisions become archaeology projects.

### DoD-6: Rollback Documented

- [ ] The PR description or a linked document describes how to revert this change in production.
- [ ] For simple code changes: "Revert this commit" is sufficient.
- [ ] For migrations, infrastructure, or multi-step changes: a step-by-step rollback plan exists (use `templates/engineering/change-request.md` for high-risk changes).
- [ ] The on-call engineer can execute the rollback without the author present.

**Why this matters:** The person who deploys the change may not be the person who rolls it back. Rollback instructions must be self-contained.

### DoD-7: PR Checklist Complete

- [ ] The Pull Request Checklist (`templates/engineering/pull-request-checklist.md`) is fully completed with all required items checked or marked N/A with justification.
- [ ] At least one reviewer has approved the PR with all Reviewer Confirmation dimensions satisfied.
- [ ] All CI checks pass. [Automatable]
- [ ] No unresolved "must fix" review comments remain.
- [ ] The work item's ticket is updated to reflect completion.

**Why this matters:** The PR checklist is the integration point for all quality gates. A complete checklist means every dimension has been consciously evaluated.

---

## Quick Reference Card

| Gate           | Criterion                     | Owner            | Enforced By          |
|----------------|-------------------------------|------------------|----------------------|
| **Ready**      | DoR-1: Story + ACs            | Product + Eng    | Refinement session   |
| **Ready**      | DoR-2: Dependencies           | Engineering      | Refinement session   |
| **Ready**      | DoR-3: Contracts              | Engineering      | Refinement session   |
| **Ready**      | DoR-4: Security impact        | Engineering + Sec| Refinement session   |
| **Ready**      | DoR-5: Telemetry              | Engineering      | Refinement session   |
| **Ready**      | DoR-6: Test approach          | Engineering + QA | Refinement session   |
| **Ready**      | DoR-7: UX artifact            | Design + Product | Refinement session   |
| **Ready**      | DoR-8: Rollback assessed      | Engineering      | Refinement session   |
| **Done**       | DoD-1: ACs verified by test   | Engineer (author)| Code review          |
| **Done**       | DoD-2: All tests pass         | Engineer (author)| CI pipeline          |
| **Done**       | DoD-3: Telemetry implemented  | Engineer (author)| Code review          |
| **Done**       | DoD-4: Security checks pass   | Engineer (author)| CI pipeline + review |
| **Done**       | DoD-5: Docs/ADR updated       | Engineer (author)| Code review          |
| **Done**       | DoD-6: Rollback documented    | Engineer (author)| Code review          |
| **Done**       | DoD-7: PR checklist complete  | Engineer + Reviewer | PR merge gate     |

---

## Exception Process

If a work item cannot meet a specific DoR or DoD criterion, the following process applies:

1. The engineer documents which criterion is unmet and why.
2. The Engineering Lead and Product Owner jointly decide whether to grant an exception.
3. Exceptions are time-bound: a follow-up ticket is created to address the gap within the next sprint.
4. Exceptions are tracked. If a criterion is routinely excepted, the team revisits whether it belongs in the baseline.

[CUSTOMIZE] Adapt the exception authority to your organization's structure. In some teams the Tech Lead has exception authority; in others it requires the Engineering Manager.

---

## Revision History

| Version | Date       | Author      | Changes                          |
|---------|------------|-------------|----------------------------------|
| 1.0     | 2026-03-16 | [CUSTOMIZE] | Initial definitions created      |
