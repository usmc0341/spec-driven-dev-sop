# SLO and Error Budget Reviewer

## When to Use

Use this skill after completing SLO definitions, before an SLO goes live in production, or during quarterly SLO reviews. It validates completeness, arithmetic consistency, burn rate calibration, and policy requirements.

## What to Provide as Input

Provide the completed SLO definition template. The skill checks all fields, calculations, and policy sections within the template.

## How to Interpret Output

- **Ready** means the SLO definition can be deployed as-is.
- **Revisions Required** means the listed issues must be fixed first.
- Arithmetic corrections show the expected values alongside the incorrect ones, so you can see exactly what needs to change.

## What to Do With Failures

Apply the corrected values and fix any missing fields identified in the report. Re-run the reviewer to confirm all checks pass before deploying the SLO.

## Common Edge Cases

- SLOs with very high targets (99.99%+) may have extremely small error budgets that make burn rate alerts impractical. The reviewer will flag this situation so the team can decide whether the target is realistic given their alerting infrastructure.
