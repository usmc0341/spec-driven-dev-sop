# API Contract Diff

## When to Use

- When modifying OpenAPI spec files
- During release planning
- At API compatibility review gates

## What to Provide as Input

- The previous (baseline) version of the OpenAPI spec file (full text)
- The new (proposed) version of the OpenAPI spec file (full text)

## How to Interpret Output

- **BREAKING CHANGES** — Requires a major version bump and a consumer migration plan before merging.
- **REVIEW REQUIRED** — Default value changes that may or may not be breaking depending on consumer behavior. These must be manually evaluated before merging.
- **NON-BREAKING CHANGES** — Safe to merge with a minor version bump.
- **DOCUMENTATION ONLY** — Patch bump or no bump needed; no consumer impact.

## What to Do With Failures

If unexpected breaking changes are found, either revert the change or plan a major version bump with a consumer migration strategy before proceeding.

## Common Edge Cases

- Default value changes are intentionally flagged as review-required since their impact depends on consumer behavior. They are never auto-classified as breaking or non-breaking.
- Pre-1.0 APIs may tolerate breaking changes in minor versions per semver conventions, so the version bump recommendation should be evaluated in context.
