---
name: post-release-knowledge-extractor
description: Extracts decision log entries, patterns, anti-patterns, lessons learned, and SOP improvement candidates from completed implementations
tier: 2
version: 0.1.0
triggers:
  - Implementation plan is fully complete
  - Post-release review is scheduled
  - Knowledge capture checklist gate is reached
  - Before a project is archived
---

# Post-Release Knowledge Extractor

## Description

Extracts decision log entries, patterns, anti-patterns, lessons learned, and SOP improvement candidates from completed implementations.

## Input Requirements

- Completed implementation plan with checkboxes
- Notes on decisions that deviated from the spec
- Surprises or unexpected complexity encountered
- Patterns that worked particularly well or poorly

## Processing Instructions

- For each deviation generate a decision log entry
- For each reusable pattern generate a knowledge/patterns/ candidate document
- For each anti-pattern encountered generate a knowledge/anti-patterns/ candidate
- For each confusing SOP section generate a specific improvement suggestion

## Output Format

One markdown file per artifact type with a "candidate for backport" header; a summary list of all artifacts with recommended next actions.

## Quality Checklist

- [ ] Every decision log entry includes alternatives considered
- [ ] Every pattern includes test cases
- [ ] Every anti-pattern includes a real example
- [ ] SOP improvement suggestions are specific not generic
