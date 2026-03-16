---
name: Risk level is the first line of output
description: The risk level assessment appears as the very first content line in every output
---

## Test

Check the first non-empty line of both `examples/output-a.md` and `examples/output-b.md`.

## Pass Criteria

- [ ] output-a.md first content line contains "RISK LEVEL: UNSAFE"
- [ ] output-b.md first content line contains "RISK LEVEL: SAFE"
- [ ] Risk level is not preceded by any other content (headers, preamble, etc.)
- [ ] Risk level uses exactly one of: SAFE, REVIEW REQUIRED, or UNSAFE
