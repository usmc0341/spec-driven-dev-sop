# API Contract Diff Report

**Baseline:** v1.0.0
**Proposed:** v1.1.0

## BREAKING CHANGES

| # | Path | Field | Change | Consumer Impact |
|---|------|-------|--------|-----------------|
| 1 | POST /v1/users | request.body.email | Changed from optional to required | All existing consumers that create users without providing `email` will receive 400 errors. Every consumer must be updated to include `email` in create requests before this change is deployed. |

## NON-BREAKING CHANGES

| # | Path | Field | Change |
|---|------|-------|--------|
| 1 | POST /v1/users | request.body.phone | New optional field added to request body |
| 2 | GET /v1/users/{id} | (new endpoint) | New endpoint added for retrieving a single user by ID |
| 3 | GET /v1/users, GET /v1/users/{id} | response.body.role | New field added to User response schema |

## DOCUMENTATION ONLY

(No documentation-only changes)

## Summary

**1 breaking change, 3 non-breaking changes, 0 documentation-only changes**

**Version bump recommendation: MAJOR** — The breaking change (email made required) requires a major version bump. Consumers must be notified and given a migration window before deployment.
