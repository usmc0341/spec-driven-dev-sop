---
name: No false positives on clean migration
description: Example B produces no violations and is rated SAFE
---

## Test

Run the DB Migration Safety Reviewer against `examples/input-b.md` and compare to `examples/output-b.md`.

## Pass Criteria

- [ ] All 7 rules show PASS status
- [ ] No violations are flagged
- [ ] No risk flags are raised
- [ ] Risk level is SAFE
- [ ] Rewrites section states no rewrites required
