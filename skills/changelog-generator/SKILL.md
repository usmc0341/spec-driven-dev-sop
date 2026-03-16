---
name: changelog-generator
description: Generates structured changelogs from git history or PR descriptions organized by change type with user-facing summaries
tier: 3
version: 0.1.0
triggers:
  - Release planning for a new version
  - User says "generate release notes for v{N}"
  - Before publishing a new API version
---

# Changelog Generator

## Description

Generates structured changelogs from git history or PR descriptions organized by change type with user-facing summaries.

## Input Requirements

- List of PR titles and descriptions, or commit messages
- Previous version number
- New version number
- Whether this is major/minor/patch

## Processing Instructions

1. Categorize entries using conventional commit prefixes and breaking change indicators.
2. Group by category.
3. Within each category, sort by user impact.
4. Generate both a technical changelog and a user-facing release summary.

## Output Format

Formatted changelog section ready to append to CHANGELOG.md. Separate user-facing release summary paragraph.

## Quality Checklist

- [ ] All entries categorized
- [ ] Breaking changes section comes first
- [ ] Version number and date present
- [ ] No internal/chore items in user-facing summary
