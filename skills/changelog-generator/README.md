# Changelog Generator

## When to Use

Use this skill when planning releases, generating release notes, or publishing new API versions. It transforms raw git history or PR descriptions into structured, categorized changelogs.

## What to Provide as Input

Provide PR titles and descriptions (or commit messages), the previous version number, the new version number, and whether this is a major, minor, or patch release.

## How to Interpret Output

The skill produces two outputs: a technical changelog intended for developers (suitable for appending to CHANGELOG.md) and a user-facing release summary paragraph for release announcements. Breaking changes always appear first in the technical changelog.

## What to Do With Failures

If entries are miscategorized, check that commit messages follow conventional commit format (e.g., feat:, fix:, breaking:). Correct the source messages and re-run.

## Common Edge Cases

- Commits without conventional prefixes will be harder to categorize automatically and may need manual classification.
- Squash-merged PRs may lose individual commit context; in that case, PR descriptions are more reliable input than commit messages.
