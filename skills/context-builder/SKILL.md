---
name: context-builder
description: Generates project-appropriate CLAUDE.md by inspecting actual codebase files rather than guessing
tier: 3
version: 0.1.0
triggers:
  - Inheriting a codebase that predates the SOP
  - Onboarding Claude Code to an existing project
  - Existing CLAUDE.md is stale and needs a full rewrite
---

# Context Builder

## Description

Generates project-appropriate CLAUDE.md by inspecting actual codebase files rather than guessing.

## Input Requirements

- Access to the repository file tree
- Key files including:
  - Package manager manifests
  - Makefile or task runner
  - CI config
  - docker-compose if present
  - Existing README
  - Sample test files
  - One or two service entry points

## Processing Instructions

1. Identify language and framework from dependency files.
2. Identify commands from Makefile or scripts.
3. Map directory structure from file tree.
4. Identify test conventions from test files.
5. Identify patterns from service files.
6. Populate all CLAUDE.md sections from actual codebase evidence, not assumptions.

## Output Format

Complete CLAUDE.md following templates/project-foundation/CLAUDE.md structure with all [CUSTOMIZE] sections filled from codebase evidence; a confidence note on any section where evidence was ambiguous.

## Quality Checklist

- [ ] Every command referenced in CLAUDE.md exists in the codebase
- [ ] No guessed values — ambiguous sections flagged with [VERIFY] not silently assumed
