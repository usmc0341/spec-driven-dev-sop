---
name: Required field change classified as breaking
description: The email field change from optional to required in Example A is classified as a breaking change
---

## Test

Parse `examples/output-a.md` and check the classification of the email field change.

## Pass Criteria

- [ ] The `email` field change appears in the BREAKING CHANGES section
- [ ] It does NOT appear in NON-BREAKING or DOCUMENTATION ONLY sections
- [ ] The entry includes a consumer impact statement
- [ ] The consumer impact statement specifically mentions that existing consumers will fail
- [ ] The path is correctly identified as POST /v1/users
