---
name: api-contract-diff
description: Compares two OpenAPI spec versions and classifies changes as breaking, non-breaking, or documentation-only with version bump recommendations
tier: 1
version: 0.1.0
triggers:
  - PR modifies an OpenAPI spec file
  - User asks "is this a breaking change?"
  - API release planning — determining whether a major version bump is required
  - API contract compatibility review gate
---

# API Contract Diff

## Description

Compares two OpenAPI spec versions and classifies changes as breaking, non-breaking, or documentation-only with version bump recommendations.

## Input Requirements

- Previous version of the OpenAPI spec (baseline) — full text
- New version of the OpenAPI spec (proposed) — full text

## Processing Instructions

1. Diff every path, method, request body, response, schema, header, and security requirement.
2. Classify each change using these rules:
   - **Breaking:** required field added to request, field removed from request or response, field type changed, endpoint path changed, endpoint removed, HTTP method changed, response status code changed for existing condition, enum value removed, optional field made required, auth added to previously open endpoint
   - **Non-breaking:** new optional field added to request, new field added to response, new endpoint added, enum value added, new optional query parameter added
   - **Documentation only:** description, example, summary, or title changed with no functional impact
   - **Review required:** default value changed (flag explicitly — may or may not be breaking depending on consumer behavior; never auto-classify)

## Output Format

Four sections in order — BREAKING CHANGES (blocks merge without major version bump), REVIEW REQUIRED (default value changes that may or may not be breaking depending on consumer behavior — must never be auto-classified into another section), NON-BREAKING CHANGES (safe to merge), DOCUMENTATION ONLY (no consumer impact). Each entry includes path, field, what changed, and classification. Consumer impact statements are required for BREAKING CHANGES and REVIEW REQUIRED items only. Summary line states version bump recommendation (major / minor / patch / none) and includes counts for each section (e.g., "2 breaking, 1 review-required, 3 non-breaking, 1 documentation-only").

## Quality Checklist

- [ ] Every changed path/field appears in exactly one section
- [ ] Every breaking change includes a consumer impact statement
- [ ] Default value changes are always flagged as review-required — never auto-classified
- [ ] Summary line includes a specific version bump recommendation
- [ ] Version bump recommendation uses exactly one of: major, minor, patch, none
- [ ] Every difference between baseline and proposed specs appears in the output — no changes are omitted
