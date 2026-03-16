---
name: runbook-generator
description: Generates operational runbooks with executable triage commands from feature telemetry and failure mode descriptions
tier: 2
version: 0.1.0
triggers:
  - New feature approaching release with an observable failure mode
  - Release readiness checklist requires a runbook for a new feature
  - Knowledge capture checklist gate is reached
  - User says "write a runbook for [feature/alert]"
---

# Runbook Generator

## Description

Generates operational runbooks with executable triage commands from feature telemetry and failure mode descriptions.

## Input Requirements

- Feature name and description
- Alert names and metric thresholds
- Known failure modes
- Tech stack (what CLI tools and commands are available)
- Escalation contacts and on-call process

## Processing Instructions

- Generate trigger condition from alert name and threshold
- Generate triage steps that are executable commands not prose descriptions
- Order steps fastest/cheapest to slowest/most invasive
- Generate resolution verification with a specific metric or log message to confirm resolution

## Output Format

Complete runbook file ready to save at `docs/runbooks/{name}-runbook.md` following runbook-template.md structure.

## Quality Checklist

- [ ] Every triage step is a specific executable command with expected output
- [ ] Abort criteria defined
- [ ] Resolution verification references a specific observable
