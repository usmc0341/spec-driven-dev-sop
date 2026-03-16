# OpenAPI Linter

**Tier:** 2
**Status:** Active
**Version:** 0.1.0

## Purpose

Validates OpenAPI specifications against organizational conventions using [Spectral](https://stoplight.io/open-source/spectral). This skill invokes Spectral as an external tool and interprets its output — it does not perform manual linting.

## How It Works

1. Spectral runs against the spec file using the project's `.spectral.yaml` ruleset
2. JSON output is parsed and grouped by severity
3. Error-level findings are explained with org convention context and specific fixes
4. A pass/fail verdict is rendered

## Prerequisites

- Spectral CLI installed (`npm install -g @stoplight/spectral-cli`, version >= 6.0.0)
- `.spectral.yaml` at the repo root with the org base ruleset extending `spectral:oas`

## When It Triggers

- OpenAPI spec file is created or modified
- API contract review gate is reached
- PR touches an OpenAPI file
- User says "lint this API spec"

## Related Skills

- **api-contract-diff** — compares two spec versions for breaking changes (complementary, not overlapping)

## Key Design Decision

This skill wraps an external tool rather than performing analysis manually. If Spectral is not installed, the skill stops and instructs the user to install it. This ensures consistent, repeatable results that don't depend on LLM interpretation of OpenAPI rules.
