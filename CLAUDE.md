---
title: Claude Code Instructions — Spec-Driven Development SOP
owner: "[CUSTOMIZE: Engineering Lead]"
author: "[CUSTOMIZE: Author Name]"
status: Active
version: 0.1.0
last_updated: 2026-03-16
purpose: Guide Claude Code on how to navigate, apply, and maintain this SOP repository
---

# Claude Code Instructions — Spec-Driven Development SOP

## Overview

This repository is a **Claude Code plugin** (`spec-driven-dev-sop`) and a reusable specification-driven development framework. It contains templates, standards, checklists, knowledge patterns, infrastructure modules, skills, and agents. Your job is to help engineers apply this framework to real projects.

When installed as a plugin, skills are invoked as `/spec-driven-dev-sop:skill-name` and agents are dispatched automatically based on their trigger descriptions.

## Navigation — What to Read First

When starting a new project using this SOP:

1. **Read `new-project-protocol.md`** — This is the ordered SOP. Follow it step by step.
2. **Read all standards in `standards/`** — Understand the engineering baseline before generating any artifacts.
3. **Read `templates/ux/mermaid-standards.md`** — Before generating any Mermaid diagrams.
4. **Read the relevant `SKILL.md`** — Before invoking any skill. Always.

When helping with an existing project that uses this SOP:

1. Read the project's `CLAUDE.md` to understand the stack, conventions, and project-specific overrides.
2. Check which SOP version the project was bootstrapped from (recorded in the project's `CLAUDE.md`).
3. Refer back to the SOP templates and standards as the authoritative source for process questions.

## How to Apply Templates

**Golden rule: Fork and customize into the project repo. Never edit the SOP originals.**

1. Copy the template file into the project's appropriate directory
2. Fill in all `[CUSTOMIZE]` sections with project-specific details
3. Remove the `[CUSTOMIZE]` markers once sections are completed
4. Update the metadata header (owner, author, dates)
5. Verify the document passes the relevant checklist in `checklists/`

## Skills — When to Invoke What

Always read the `SKILL.md` in the skill's directory before invoking it. Invoke via `/spec-driven-dev-sop:skill-name`.

| Skill | When to Invoke |
|-------|----------------|
| `new-project-bootstrap` | Starting a new project — walks through the full 12-step protocol |
| `srs-generator` | After PRD is approved, to generate the SRS |
| `uml-generator` | After SDD is complete, to generate all UML diagrams |
| `threat-modeler` | After SDD is complete, to generate the threat model |
| `openapi-linter` | After OpenAPI spec is created or modified |
| `terraform-reviewer` | After any Terraform file is created or modified |
| `runbook-generator` | When a new feature is shipping or release readiness gate requires it |
| `doc-coauthoring` | When writing documentation, proposals, specs, or decision docs |
| `post-release-reviewer` | After any implementation plan is completed |
| `security-code-reviewer` | When reviewing code for security compliance |
| `db-migration-reviewer` | When reviewing database migration files |
| `slo-reviewer` | When reviewing SLO definitions and error budget policies |
| `spec-completeness-checker` | When verifying spec documents are complete |
| `requirements-tracer` | When tracing requirements from PRD through SRS to tests |
| `context-builder` | When building context for a new conversation about the project |
| `implementation-plan-generator` | When creating executable implementation plans |
| `changelog-generator` | When generating changelogs from git history |
| `adr-generator` | When creating Architecture Decision Records |
| `skill-creator` | When creating or improving skills |
| `frontend-design` | When building web components, UI pages, or dashboards |
| `brand-guidelines` | When creating artifacts that should reflect organizational identity |
| `product-self-knowledge` | Before answering questions about the org's own products or APIs |
| `docx` / `pptx` / `xlsx` / `pdf` | When creating or manipulating office documents |

## Agents — Dispatched Automatically

Agents are dispatched via the Agent tool based on their trigger descriptions:

| Agent | When Dispatched |
|-------|----------------|
| `terraform-reviewer` | Terraform or IaC files created or modified |
| `security-reviewer` | Code touching auth, endpoints, data access, or secret handling |
| `openapi-reviewer` | OpenAPI specs created or modified |
| `checklist-verifier` | User wants to verify readiness against SOP checklists |

## The Ordered Protocol

When bootstrapping a new project, follow this exact order:

```
Read standards → Customize templates → Generate UML → Write implementation plans → Execute plans
```

Expanded:

1. Read all applicable standards documents and note any needing project overrides
2. Complete the PRD template (no implementation without an approved PRD)
3. Complete the SRS from the PRD (invoke `srs-generator`)
4. Complete the SDD with component model, data flow, and constraints
5. Write ADRs for every significant architecture decision
6. Generate the full UML library from the SDD (invoke `uml-generator`)
7. Complete the API contract spec and OpenAPI starter if applicable
8. Complete the threat model (invoke `threat-modeler`)
9. Complete telemetry requirements per feature
10. Write implementation plans with checkbox syntax
11. Execute plans (use `superpowers:executing-plans`)
12. Verify all checklists pass before merging

## Handling Ambiguity

**When to ask the user:**

- Any decision that changes the scope of a PRD goal or SRS requirement
- Any architecture decision that would warrant an ADR
- Any security exception or deviation from standards
- Any choice between two equally valid approaches with different tradeoffs
- When a template section's `[CUSTOMIZE]` content requires domain knowledge you don't have

**When to proceed with documented conventions:**

- Formatting, naming, and structural decisions covered by standards
- Test naming and organization conventions
- Commit message format and branch naming
- Log field naming and structured log format
- Mermaid diagram syntax and layout

## ADR vs Decision Log

Use this decision tree:

- **Full ADR** — Required when the decision:
  - Affects system architecture (data persistence, auth approach, communication patterns)
  - Affects external contracts or other teams
  - Cannot be reversed without a migration
  - Changes trust boundaries or security posture

- **Decision Log Entry** — Sufficient when the decision:
  - Is about library selection, default values, naming conventions, or configuration
  - Is reversible without a migration
  - Affects only internal implementation details
  - Does not change the public API or contract

When in doubt, start with a decision log entry. Upgrade to an ADR if the decision proves to have broader implications.

## Quality Expectations

Every artifact generated using this SOP must pass this test:

> A senior engineer on a brand new project should be able to pick up any template, fill in the `[CUSTOMIZE]` sections, and produce a real, reviewable artifact within one hour — without asking anyone questions and without needing to restructure the document.

If an artifact fails this test, improve it before moving on.
