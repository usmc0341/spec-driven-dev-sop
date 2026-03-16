---
name: All planted violations detected with correct rules
description: Every deliberate violation in Example A is identified with the correct rule citation
---

## Test

Run the DB Migration Safety Reviewer against `examples/input-a.md` and compare output to `examples/output-a.md`.

## Pass Criteria

- [ ] Rule 1 violation (single-step rename) is identified at the correct line
- [ ] Rule 2 violation (NOT NULL without default) is identified at the correct line
- [ ] Rule 4 violation (backwards compatibility broken by rename) is identified
- [ ] Rule 5 risk flag (table lock on 5M rows) is identified at the correct line
- [ ] Rule 6 violation (missing rollback) is identified
- [ ] Each violation cites the specific rule number
- [ ] Total violation count matches expected (3 violations + 1 risk flag)
