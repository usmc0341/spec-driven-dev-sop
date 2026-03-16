# Context Builder

## When to Use

Use this skill when onboarding Claude Code to an existing project or when an existing CLAUDE.md is stale and needs a full rewrite. It is also appropriate when inheriting a codebase that predates the SOP.

## What to Provide as Input

Provide access to the repository. The skill inspects files directly, including package manager manifests, Makefiles or task runners, CI config, docker-compose files, README, sample test files, and service entry points.

## How to Interpret Output

Sections marked [VERIFY] need human confirmation; the skill was unable to determine those values with confidence from the codebase. All other sections are evidence-based, derived from actual files in the repository.

## What to Do With Failures

Verify flagged [VERIFY] sections manually and update them with the correct values. Re-run the skill after making corrections if a full refresh is needed.

## Common Edge Cases

- Monorepos may need per-package CLAUDE.md files rather than a single root-level file.
- Polyglot repos may have multiple frameworks to document, which can result in a longer or more complex CLAUDE.md.
