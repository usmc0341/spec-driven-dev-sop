---
name: requirements-tracer
description: Checks SRS requirements against test suites to identify untested requirements and orphaned tests
tier: 3
version: 0.1.0
triggers:
  - Testing plan checklist gate
  - Pre-release requirements coverage audit
  - User asks "what requirements are untested?"
---

# Requirements Tracer

## Description

Checks SRS requirements against test suites to identify untested requirements and orphaned tests.

## Input Requirements

- SRS requirements list with IDs and descriptions
- Test file contents or test name inventory

## Processing Instructions

1. For each requirement ID, search for it in test names, docstrings, and comments.
2. Flag zero-coverage requirements.
3. Flag tests referencing a requirement ID not in the SRS (orphaned tests).

## Output Format

Gap report table with columns: requirement ID, summary, coverage status, matching test names. Summary counts: covered, uncovered, orphaned.

## Quality Checklist

- [ ] Every SRS requirement appears in the report
- [ ] Orphaned tests are flagged separately from uncovered requirements
