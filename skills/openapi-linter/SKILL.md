---
name: openapi-linter
description: Validates an OpenAPI spec against org conventions using Spectral, producing a pass/fail report per rule with specific line references for any failure
tier: 2
version: 0.1.0
triggers:
  - OpenAPI spec file is created or modified
  - API contract review gate is reached
  - PR touches an OpenAPI file
  - User says "lint this API spec"
---

# OpenAPI Linter

## Description

Validates an OpenAPI spec against org conventions in api-design-standards.md and the org `.spectral.yaml` ruleset. Produces a pass/fail report per rule with specific line references for any failure.

## Input Requirements

- The OpenAPI spec file path (e.g., `openapi.yaml`)

## Processing Instructions

1. Run Spectral: `spectral lint {spec-file} --format json > /tmp/spectral-output.json`
2. Parse the JSON output — each finding has: `code`, `message`, `severity`, `path`, `range`
3. Group findings by severity (error > warning > info)
4. For each error-severity finding:
   - State the rule code and message
   - State the exact path in the spec (e.g., `paths./users.get.responses.200`)
   - Explain the org convention being violated (reference api-design-standards.md)
   - Provide the specific fix
5. For each warning-severity finding:
   - State the rule code, message, and path
   - Provide the recommended fix
6. For info-severity findings:
   - Aggregate count only unless the user asks for detail
7. Summarize: total errors, warnings, info; overall verdict (errors = fail, warnings only = review)
8. If Spectral is not installed or the command fails, **stop and tell the user** —
   do NOT fall back to manual linting

## Output Format

Per-rule pass/fail table with severity, rule code, spec path, and message. Then detailed findings for each failure with the JSON path to the offending element and exact fix required. Summary line states overall verdict.

## Quality Checklist

- [ ] Spectral was invoked — not a manual review
- [ ] Every failure includes the JSON path to the offending element
- [ ] Every failure includes the exact fix, not a description of the fix
- [ ] No rule is skipped silently
- [ ] Summary includes total counts by severity and a clear pass/fail verdict
