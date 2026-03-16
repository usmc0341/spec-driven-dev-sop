---
name: slo-reviewer
description: Validates SLO definitions for completeness, arithmetic consistency, burn rate calibration, and policy requirements
tier: 3
version: 0.1.0
triggers:
  - SLO definition document completed
  - Before SLO goes live in production
  - Quarterly SLO review
---

# SLO and Error Budget Reviewer

## Description

Validates SLO definitions for completeness, arithmetic consistency, burn rate calibration, and policy requirements.

## Input Requirements

- Completed SLO definition template

## Processing Instructions

1. Verify all SLO targets are numeric with measurement windows.
2. Recalculate error budget from the stated target and window and verify it matches.
3. Verify burn rate alert thresholds are consistent with the budget (fast burn should alert when budget would exhaust in < 1 hour; slow burn at < 3 days).
4. Verify policy has all three stages.
5. Verify owner is a named person, not a generic role.

## Output Format

Validation report with pass/fail per check. Corrected calculations shown for any arithmetic error. Overall verdict: Ready or Revisions Required.

## Quality Checklist

- [ ] Every arithmetic check shows the calculation, not just the verdict
- [ ] Corrected values provided for any error
- [ ] All required fields verified, not just spot-checked
