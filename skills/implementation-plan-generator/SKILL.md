---
name: implementation-plan-generator
description: Converts completed feature specs into checkbox-driven implementation plans executable by Claude Code
tier: 1
version: 0.1.0
triggers:
  - SDD and SRS are complete for a feature or project
  - Implementation planning step of new-project-protocol.md is reached
  - User says "generate an implementation plan for [feature]"
  - A large feature needs breaking down into executable work
---

# Implementation Plan Generator

## Description

Converts completed feature specs into checkbox-driven implementation plans executable by Claude Code. Takes SDD component descriptions, SRS requirements, and ADRs as input and produces a structured, top-to-bottom executable plan organized by layer and chunk, with verification steps and commit instructions for every task.

## Input Requirements

- SDD component descriptions for the feature or system.
- Relevant SRS requirement IDs and their full text.
- Any ADRs governing this feature's architecture.
- Tech stack (language, framework, database, test framework).
- Whether this is a new project or adding to an existing codebase.

## Processing Instructions

1. Analyze the spec and identify discrete deliverable units organized by layer: data layer (migrations, models), repository layer, service layer, API layer, tests, documentation, infrastructure.
2. Group units into named chunks (e.g., Chunk 1: Database Migration, Chunk 2: Domain Models).
3. For each task within a chunk, generate all of:
   - **Action statement** specific enough to be unambiguous ("Create `src/services/order_service.py` with `create_order()`, `cancel_order()`, and `get_order_by_id()` methods").
   - **Files to create or modify** (exact paths).
   - **Verification step**: a runnable command and its expected output.
   - **Commit instruction**: conventional commit message.
4. Size tasks so each completes and verifies within a single focused work block — roughly 15-20 minutes of implementation time; split any task that touches more than 3 files or requires more than 100 lines (boilerplate __init__.py or index files generated as part of a package do not count toward the 3-file threshold).
5. Place a test-writing task before every implementation task for any testable unit.
6. End every chunk with a quality gate task (run linter, type checker, test suite).
7. Add `REQUIRED: use superpowers:executing-plans` directive at the top of the output.

## Output Format

Complete markdown file with metadata header, phase and chunk structure, and full checkbox task list — ready to save as `docs/plans/{feature-name}-plan.md`.

The file must include:
- Metadata header with feature name, date, source spec references.
- `REQUIRED: use superpowers:executing-plans` directive at the top.
- Phases containing named chunks.
- Chunks containing checkbox tasks with action, files, verification, and commit fields.
- Quality gate at the end of every chunk.

## Quality Checklist

- [ ] Every task has a verification step with a specific command and expected output
- [ ] Every chunk ends with a quality gate and a commit instruction
- [ ] Test tasks precede implementation tasks for every testable unit
- [ ] No task is vague or references files without exact paths
- [ ] No single task creates or modifies more than 3 substantive files or requires more than 100 lines of new code
- [ ] The plan is executable top-to-bottom with no assumed context between tasks
- [ ] "REQUIRED: use superpowers:executing-plans" appears at the top
