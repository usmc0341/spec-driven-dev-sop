---
name: new-project-bootstrap
description: Use when starting a new software project. Walks through the 12-step New Project Protocol — forking templates, reading standards, generating requirements, architecture docs, threat models, and implementation plans.
---

# New Project Bootstrap

## Overview

This skill guides you through the complete Spec-Driven Development SOP bootstrap process for a new project. It follows the 12-step protocol defined in `new-project-protocol.md`.

**Announce at start:** "I'm using the new-project-bootstrap skill to set up this project."

## Before You Start

Read `new-project-protocol.md` from this plugin's root directory. It contains the full protocol with decision trees for which templates are required vs. optional based on project type.

## Process

### Step 1: Project CLAUDE.md

1. Read `templates/project-foundation/CLAUDE.md` from this plugin
2. Fork it into the new project's root directory
3. Work with the user to fill in all `[CUSTOMIZE]` sections:
   - Project overview and intent
   - Stack-specific commands (setup, quality gates, docker, database, tests)
   - Architecture description
   - Key patterns in use
   - Code style and tooling
   - Environment setup
4. Record the SOP version (`0.1.0`) in the SOP Version section

### Step 2: Standards Review

Read all standards from this plugin's `standards/` directory. For each:
- Note any that need project-level overrides
- Document overrides as decision log entries

Use the decision matrix in `new-project-protocol.md` to determine which standards apply based on the project type (API Service, CLI Tool, Frontend App, Data Pipeline, Library/SDK).

### Step 3: PRD

1. Read `templates/project-foundation/PRD.md` from this plugin
2. Fork it into the project
3. Guide the user through every `[CUSTOMIZE]` section
4. Verify it passes `checklists/documentation-quality-checklist.md`

**Gate: PRD has stakeholder sign-off before proceeding.**

### Step 4: SRS

1. Invoke the `srs-generator` skill with the completed PRD
2. Verify every PRD goal traces to at least one SRS requirement
3. Verify it passes `checklists/SRS-document-checklist.md`

### Step 5: SDD

1. Read `templates/project-foundation/SDD.md` from this plugin
2. Fork and guide through `[CUSTOMIZE]` sections
3. Verify it passes `checklists/documentation-quality-checklist.md`

### Step 6: ADRs

1. Read `templates/adr/ADR-000-template.md` from this plugin
2. For each significant architecture decision, create an ADR
3. Maintain the ADR index per `templates/adr/ADR-index-template.md`

### Step 7: UML Diagrams

1. Invoke the `uml-generator` skill with the completed SDD
2. Verify all Mermaid diagrams follow `templates/ux/mermaid-standards.md`

### Step 8: API Contracts (if applicable)

1. Read `templates/api/openapi-starter.yaml` from this plugin
2. Define contracts before implementation (contract-first)
3. Invoke the `openapi-linter` skill to validate

### Step 9: Threat Model

1. Invoke the `threat-modeler` skill with the SDD and architecture overview
2. Verify all Critical and High threats have mitigations

### Step 10: Telemetry Requirements

1. Read `standards/observability/telemetry-requirements.md`
2. Define metrics, traces, and alerts for every feature

### Step 11: Implementation Plans

1. Read `templates/project-foundation/implementation-plan.md`
2. Write plans using `- [ ]` checkbox syntax with verification steps
3. Verify against `checklists/implementation-readiness-checklist.md`

### Step 12: Checklist Verification

Run all applicable checklists. Use the `checklist-verifier` agent to automate this.

## Quality Checklist

- [ ] Project CLAUDE.md exists and is customized
- [ ] All applicable standards reviewed and overrides documented
- [ ] PRD approved with stakeholder sign-off
- [ ] SRS complete with FR-XXX IDs and traceability
- [ ] SDD complete with component model and failure modes
- [ ] ADRs exist for all significant architecture decisions
- [ ] UML diagrams generated and reviewed
- [ ] API contracts defined (if applicable)
- [ ] Threat model complete with mitigations
- [ ] Telemetry requirements defined per feature
- [ ] Implementation plans written and ready
- [ ] All gate checklists pass
