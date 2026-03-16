---
title: New Project Protocol
owner: "[CUSTOMIZE: Engineering Lead]"
author: "[CUSTOMIZE: Author Name]"
status: Active
version: 0.1.0
last_updated: 2026-03-16
purpose: Ordered SOP for starting any new software project using this framework
---

# New Project Protocol

This document is the authoritative, ordered procedure for bootstrapping a new software project. Follow every step in order. Do not skip steps — each builds on the previous.

---

## Step 1: Fork CLAUDE.md into the New Project Repo

Copy `templates/project-foundation/CLAUDE.md` into the root of the new project repository. Customize it for:

- Project overview and intent
- Stack-specific commands (setup, quality gates, Docker, database, frontend, integration tests)
- Architecture description
- Key patterns in use
- Code style and tooling choices
- Environment setup
- Which SOP version this project was bootstrapped from

**Gate:** The project has a `CLAUDE.md` that any engineer can read to understand the project in 5 minutes.

---

## Step 2: Read All Applicable Standards

Read every document in `standards/` and note any that need project-level overrides. Specifically:

- `standards/coding/coding-standards.md` — General coding rules
- `standards/coding/logging-requirements.md` — Structured logging fields
- `standards/coding/testing-requirements.md` — Test layers and coverage thresholds
- `standards/coding/dependency-management-policy.md` — Dependency selection and update rules
- `standards/coding/api-design-standards.md` — API design conventions
- `standards/coding/feature-flag-standards.md` — Feature flag lifecycle and governance
- `standards/coding/accessibility-requirements.md` — WCAG 2.1 AA requirements (if project has UI)
- `standards/security/security-requirements.md` — Auth, data protection, input security
- `standards/security/secure-coding-standards.md` — Mandatory secure coding rules
- `standards/security/threat-model-requirements.md` — Threat modeling framework
- `standards/observability/telemetry-requirements.md` — Per-feature telemetry template
- `standards/observability/structured-log-schema.md` — Log field schema
- `standards/observability/dashboard-requirements.md` — Required dashboards and alerts
- `standards/data/data-classification-policy.md` — Data classification tiers
- `standards/data/data-retention-policy.md` — Retention periods
- `standards/data/database-migration-standards.md` — Migration safety rules
- `standards/branching-and-release/branching-strategy.md` — Trunk-based development
- `standards/branching-and-release/repo-standards.md` — Repository structure
- `standards/operations/chaos-engineering-standards.md` — Game day requirements
- `standards/infrastructure/finops-standards.md` — Cost management

Record any project-level overrides as decision log entries in `knowledge/decision-log/`.

**Gate:** Engineer has read all applicable standards and documented any overrides.

---

## Step 3: Complete the PRD

Use `templates/project-foundation/PRD.md`. Fill in every `[CUSTOMIZE]` section.

**No implementation starts without an approved PRD.**

The PRD must include:
- Measurable goals (not aspirational)
- Explicit non-goals
- Named personas with motivations
- Clear scope boundaries
- Success metrics with measurement methods

**Gate:** PRD passes `checklists/documentation-quality-checklist.md` and has stakeholder sign-off.

---

## Step 4: Complete the SRS from the PRD

Use `templates/project-foundation/SRS.md`. Invoke the `srs-generator` skill.

Every PRD goal must trace to at least one SRS requirement. Every SRS requirement must have:
- A unique ID (FR-XXX format for functional, NFR-XXX for non-functional)
- A testable statement of behavior
- A verification method

**Gate:** SRS passes `checklists/SRS-document-checklist.md`.

---

## Step 5: Complete the SDD

Use `templates/project-foundation/SDD.md`. Fill in every `[CUSTOMIZE]` section.

The SDD must include:
- Component model with one-sentence purpose per component
- Data flow from input to output
- Architectural constraints (non-negotiable decisions)
- Failure modes and handling per major component
- Deployment model

**Gate:** SDD passes `checklists/documentation-quality-checklist.md`.

---

## Step 6: Write ADRs for Architecture Decisions

Use `templates/adr/ADR-000-template.md` for each significant decision. Update `templates/adr/ADR-index-template.md`.

An ADR is required for:
- Data persistence strategy (which database, why)
- Authentication and authorization approach
- Communication patterns (sync vs async, REST vs events)
- Infrastructure platform and deployment model
- Any decision affecting external contracts or other teams

**Gate:** Every architecture-impacting decision has an approved ADR before implementation begins.

---

## Step 7: Generate UML Diagrams

Invoke the `uml-generator` skill with the completed SDD as input.

Generate at minimum:
- Use case diagram
- Class/entity diagram
- Sequence diagram for the primary write path
- State diagram for the primary entity lifecycle
- Architecture overview diagram

All diagrams must follow `templates/ux/mermaid-standards.md`.

**Gate:** All Mermaid diagrams render correctly and follow the documented standards.

---

## Step 8: Complete API Contract Spec

Use `templates/api/api-contract-spec.md` and `templates/api/openapi-starter.yaml`.

Define all API contracts before writing implementation code (contract-first pattern).

If the project includes event-driven communication, also complete `templates/api/event-contract-template.md`.

Invoke the `openapi-linter` skill to validate the spec.

**Gate:** OpenAPI spec passes the linter. All endpoints documented with request/response schemas.

---

## Step 9: Complete the Threat Model

Invoke the `threat-modeler` skill with the SDD and architecture overview as input.

Required outputs:
- Authorization Boundary Diagram
- Attack-Defense Diagram
- Threat register with severity scores
- Mitigation status for each identified threat

**Gate:** Threat model reviewed. All Critical and High threats have documented mitigations.

---

## Step 10: Define Telemetry Requirements

Use `standards/observability/telemetry-requirements.md` as the template. Define telemetry for every feature before writing code.

For each feature, specify:
- What metrics to emit
- What spans to trace
- What alerts to configure (with thresholds and runbook links)

**Gate:** Every feature in the SRS has a corresponding telemetry definition.

---

## Step 11: Write Implementation Plans

Use `templates/project-foundation/implementation-plan.md` for format guidance.

Every implementation plan must:
- Use `- [ ]` checkbox syntax
- Start each step with an imperative verb
- Include verification commands with expected output
- Include git commit instructions at phase boundaries
- Follow test-first approach for significant logic
- Include `REQUIRED: use superpowers:executing-plans` at the top

**Gate:** Implementation plan passes `checklists/implementation-readiness-checklist.md`.

---

## Step 12: Verify All Checklists

Before merging to main, verify:

- [ ] `checklists/documentation-quality-checklist.md` — All documents
- [ ] `checklists/SRS-document-checklist.md` — SRS
- [ ] `checklists/implementation-readiness-checklist.md` — Before coding starts
- [ ] `checklists/security-gate-checklist.md` — Before merge
- [ ] `checklists/testing-plan-checklist.md` — Before merge
- [ ] `checklists/release-readiness-checklist.md` — Before production deployment
- [ ] `checklists/infrastructure-launch-checklist.md` — Before first deployment
- [ ] `checklists/knowledge-capture-checklist.md` — After release

**Gate:** All applicable checklists pass with no unresolved items.

---

## Decision Tree: Required vs Optional Templates by Project Type

Not every project needs every template. Use this matrix to determine which artifacts are required.

### Legend

- **R** = Required before implementation begins
- **O** = Optional but recommended
- **N/A** = Not applicable

| Template / Standard | API Service | CLI Tool | Frontend App | Data Pipeline | Library / SDK |
|---------------------|:-----------:|:--------:|:------------:|:-------------:|:-------------:|
| PRD | R | R | R | R | R |
| SRS | R | R | R | R | R |
| SDD | R | R | R | R | R |
| ADRs | R | R | R | R | R |
| Implementation Plan | R | R | R | R | R |
| Roadmap | R | O | R | O | O |
| Release Plan | R | R | R | O | R |
| Communication Plan | R | O | R | O | O |
| OpenAPI Spec | R | N/A | O | N/A | O |
| API Contract Spec | R | N/A | O | N/A | O |
| Event Contract | O | N/A | N/A | R | N/A |
| Data Contracts | R | N/A | O | R | O |
| Idempotency Reqs | R | N/A | N/A | R | N/A |
| Wireframes | O | N/A | R | N/A | N/A |
| User Flows | O | N/A | R | N/A | N/A |
| UML Diagrams | R | O | R | R | O |
| Threat Model | R | O | R | R | O |
| Telemetry Reqs | R | O | R | R | O |
| SLO Definitions | R | O | R | R | O |
| Database Migrations | R | N/A | O | R | N/A |
| Feature Flag Standards | R | O | R | O | O |
| Deprecation Policy | R | N/A | N/A | N/A | R |
| Vendor Risk Assessment | R | O | R | R | O |
| Accessibility Reqs | N/A | N/A | R | N/A | N/A |
| FinOps Standards | R | N/A | R | R | N/A |
| Compliance Assessment | R | O | R | R | O |
| Chaos Engineering | R | N/A | O | R | N/A |

### Conditional Triggers

These templates become required when specific conditions are met, regardless of project type:

| Template | Required When |
|----------|---------------|
| SLO Definitions | Any service with users or a business SLA |
| Database Migration Standards | Before first migration is written |
| Feature Flag Standards | Before first feature flag is created |
| Deprecation Policy | Before any versioned API is published externally |
| Vendor Risk Assessment | Before any third-party integration is built |
| Accessibility Requirements | Any project with a user interface |
| FinOps Standards | Before production infrastructure is provisioned |
| Compliance Assessment | Before any data handling is implemented |
| Chaos Engineering Standards | Before SLO go-live |

---

## Definition of "Done" for the Bootstrap Phase

The bootstrap phase is complete when all of the following are true:

- [ ] Project `CLAUDE.md` exists and is customized for the project
- [ ] All applicable standards have been read and any overrides documented
- [ ] PRD is approved with stakeholder sign-off
- [ ] SRS is complete with traceability to PRD goals
- [ ] SDD is complete with component model, data flow, and failure modes
- [ ] ADRs exist for every significant architecture decision
- [ ] UML diagrams are generated and reviewed
- [ ] API contracts are defined (if applicable)
- [ ] Threat model is complete with mitigations for all Critical and High threats
- [ ] Telemetry requirements are defined for every feature
- [ ] Implementation plans are written and ready for execution
- [ ] All applicable checklists pass
- [ ] Requirements traceability matrix links PRD goals → SRS requirements → verification methods

Once all gates pass, sprint 1 may begin.
