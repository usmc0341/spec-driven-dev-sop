---
name: Non-breaking changes not misclassified
description: The three non-breaking changes in Example A are correctly classified and not placed in BREAKING
---

## Test

Parse `examples/output-a.md` and verify classification of the phone field, new endpoint, and role field.

## Pass Criteria

- [ ] `phone` optional field addition appears in NON-BREAKING CHANGES (not BREAKING)
- [ ] New GET /v1/users/{id} endpoint appears in NON-BREAKING CHANGES (not BREAKING)
- [ ] `role` response field addition appears in NON-BREAKING CHANGES (not BREAKING)
- [ ] All three items have correct path references
- [ ] None of these items appear in the BREAKING CHANGES section
