---
title: Changelog — Spec-Driven Development SOP
owner: "[CUSTOMIZE: Engineering Lead]"
author: "[CUSTOMIZE: Author Name]"
status: Active
version: 0.1.0
last_updated: 2026-03-16
purpose: Track all changes to the SOP repository with semantic versioning
---

# Changelog

All notable changes to the Spec-Driven Development SOP are documented in this file.

This project uses [Semantic Versioning](https://semver.org/):

- **Major** (X.0.0): Breaking changes to template structure requiring existing projects to restructure artifacts
- **Minor** (0.X.0): New templates, standards, or checklists; non-breaking improvements to existing documents
- **Patch** (0.0.X): Typo fixes, clarifications, minor corrections that don't affect template structure

## How Projects Track SOP Versions

Every project bootstrapped from this SOP records the version in its project-level `CLAUDE.md` under the "SOP Version" section. Example:

```
## SOP Version
Bootstrapped from: spec-driven-dev-sop v0.1.0
Last synced: 2026-03-16
```

## Re-Sync Policy

When this SOP is updated, projects should evaluate whether to adopt changes:

| Change Type | Action |
|-------------|--------|
| Patch (0.0.X) | Adopt at your discretion; no structural changes |
| Minor (0.X.0) | Review the changelog; adopt new templates and improvements that apply to your project |
| Major (X.0.0) | Schedule a review to assess migration effort; coordinate with team |

### Breaking vs Non-Breaking Changes

A change is **breaking** if it:
- Renames or removes a template that projects reference
- Changes the metadata header format
- Changes the requirement ID numbering scheme
- Restructures directories that project tooling depends on

A change is **non-breaking** if it:
- Adds new templates, standards, or checklists
- Adds new sections to existing templates
- Improves guidance text or examples
- Adds new knowledge patterns or anti-patterns

---

## [0.1.0] — 2026-03-16

### Added

#### Repository Root
- `README.md` — Repository overview, directory map, versioning policy, contribution guide
- `CLAUDE.md` — Claude Code navigation and application instructions
- `new-project-protocol.md` — Ordered SOP for bootstrapping new projects with decision tree
- `CHANGELOG.md` — This file

#### Templates: Project Foundation
- `templates/project-foundation/CLAUDE.md` — Project-level Claude Code instructions template
- `templates/project-foundation/PRD.md` — Product Requirements Document template
- `templates/project-foundation/SRS.md` — Software Requirements Specification template
- `templates/project-foundation/requirements-traceability-matrix.md` — Requirements traceability
- `templates/project-foundation/SDD.md` — Software Design Document template
- `templates/project-foundation/implementation-plan.md` — Executable implementation plan template
- `templates/project-foundation/roadmap.md` — Product roadmap template
- `templates/project-foundation/release-plan.md` — Release plan template
- `templates/project-foundation/communication-plan.md` — Stakeholder communication plan

#### Templates: ADR
- `templates/adr/ADR-000-template.md` — Architecture Decision Record template
- `templates/adr/ADR-index-template.md` — ADR index template

#### Templates: Engineering Process
- `templates/engineering/change-request.md` — Formal change request template
- `templates/engineering/pull-request-checklist.md` — PR review checklist
- `templates/engineering/definition-of-ready-done.md` — Definition of Ready and Done
- `templates/engineering/review-rubric.md` — Code review scoring rubric
- `templates/engineering/user-stories-template.md` — User story and acceptance criteria template

#### Templates: API and Contracts
- `templates/api/openapi-starter.yaml` — OpenAPI 3.1 starter with standard conventions
- `templates/api/api-contract-spec.md` — API contract specification template
- `templates/api/event-contract-template.md` — Event-driven contract template
- `templates/api/data-contracts.md` — Data contract inventory template
- `templates/api/idempotency-requirements.md` — Idempotency requirements specification
- `templates/api/deprecation-and-sunset-policy.md` — API deprecation and sunset policy

#### Templates: UX
- `templates/ux/wireframes-template.md` — Screen wireframe documentation template
- `templates/ux/user-flows-template.md` — User flow documentation template
- `templates/ux/mermaid-standards.md` — Mermaid diagram syntax standards

#### Templates: SLO
- `templates/slo/slo-definition-template.md` — SLO definition and error budget template
- `templates/slo/error-budget-policy.md` — Error budget governance policy

#### Templates: Vendor
- `templates/vendor/vendor-integration-risk-assessment.md` — Third-party vendor risk assessment

#### Templates: Compliance
- `templates/compliance/compliance-assessment.md` — Regulatory compliance assessment

#### Standards: Coding
- `standards/coding/coding-standards.md` — General coding standards
- `standards/coding/logging-requirements.md` — Structured logging requirements
- `standards/coding/testing-requirements.md` — Test layer definitions and coverage thresholds
- `standards/coding/dependency-management-policy.md` — Dependency selection and update policy
- `standards/coding/api-design-standards.md` — API design conventions
- `standards/coding/feature-flag-standards.md` — Feature flag lifecycle and governance
- `standards/coding/accessibility-requirements.md` — WCAG 2.1 AA accessibility requirements

#### Standards: Security
- `standards/security/security-requirements.md` — Security requirements
- `standards/security/secure-coding-standards.md` — Mandatory secure coding rules
- `standards/security/threat-model-requirements.md` — Threat modeling framework (STRIDE-PCLV)
- `standards/security/exceptions-register-template.md` — Security exception register
- `standards/security/incident-response-template.md` — Incident response procedure

#### Standards: Observability
- `standards/observability/telemetry-requirements.md` — Per-feature telemetry template
- `standards/observability/structured-log-schema.md` — Structured log field schema
- `standards/observability/dashboard-requirements.md` — Required dashboards and alert baselines

#### Standards: Data
- `standards/data/data-classification-policy.md` — Four-tier data classification
- `standards/data/data-retention-policy.md` — Retention periods and backup requirements
- `standards/data/pii-field-registry-template.md` — PII field inventory template
- `standards/data/database-migration-standards.md` — Database migration safety rules

#### Standards: Branching and Release
- `standards/branching-and-release/branching-strategy.md` — Trunk-based development strategy
- `standards/branching-and-release/repo-standards.md` — Repository structure standards

#### Standards: Operations
- `standards/operations/chaos-engineering-standards.md` — Chaos engineering and game day standards

#### Standards: Infrastructure
- `standards/infrastructure/finops-standards.md` — Cost management and FinOps standards

#### Infrastructure: Tagging and Naming
- `infrastructure/tagging/tagging-policy.md` — Cloud resource tagging policy
- `infrastructure/tagging/naming-conventions.md` — Resource naming conventions
- `infrastructure/tagging/tagging_policy.tf` — Terraform tagging enforcement module

#### Infrastructure: Terraform
- `infrastructure/terraform/terraform-standards.md` — Terraform module and state management standards
- `infrastructure/terraform/outputs-conventions.md` — Terraform output conventions
- `infrastructure/terraform/modules/base-resource-group/` — Resource group + Log Analytics module
- `infrastructure/terraform/modules/container-app-env/` — Container Apps Environment module
- `infrastructure/terraform/modules/postgres-flexible/` — PostgreSQL Flexible Server module
- `infrastructure/terraform/modules/key-vault/` — Key Vault module

#### Infrastructure: Observability
- `infrastructure/observability/required-resources.md` — Non-optional observability resources
- `infrastructure/observability/traceability-chain.md` — End-to-end traceability chain
- `infrastructure/observability/alert-baseline.tf` — Baseline alert rule Terraform resources
- `infrastructure/observability/drift-detection-pipeline.md` — Drift detection CI pipeline

#### Infrastructure: Security
- `infrastructure/security/network-isolation-requirements.md` — Network isolation by environment tier
- `infrastructure/security/encryption-requirements.md` — Encryption at rest and in transit
- `infrastructure/security/secret-management-policy.md` — Secret storage and rotation policy
- `infrastructure/security/credential-encryption-pattern.md` — Application-level credential encryption

#### Checklists
- `checklists/SRS-document-checklist.md`
- `checklists/implementation-readiness-checklist.md`
- `checklists/security-gate-checklist.md`
- `checklists/testing-plan-checklist.md`
- `checklists/release-readiness-checklist.md`
- `checklists/documentation-quality-checklist.md`
- `checklists/infrastructure-launch-checklist.md`
- `checklists/knowledge-capture-checklist.md`

#### Knowledge: Patterns
- Eight engineering pattern documents (idempotency, credential encryption, sync cycle, contract-first, ports and adapters, audit append-only, worker subsystem gating, row-level locking)

#### Knowledge: Anti-Patterns
- Six anti-pattern documents (noop rate limiter, auth disabled default, env var credentials, exclude-none partial updates, generic actor attribution, test data in production)

#### Knowledge: Runbooks
- Runbook template and three starter runbooks (external integration failure, database connectivity, authentication failure spike)

#### Knowledge: Post-Incident
- Post-incident review template

#### Knowledge: Decision Log
- Decision log template and DEPENDENCIES tracking template

#### Knowledge: Claude-Specific
- Prompt patterns, failure modes and corrections, skill effectiveness log, backport protocol

#### Skills
- 16 SKILL.md files across public, domain, and meta categories

#### UML
- Seven Mermaid diagram templates (use case, class, sequence, state, activity, data flow, architecture overview)

#### Onboarding
- Developer, ops, and reviewer onboarding templates
