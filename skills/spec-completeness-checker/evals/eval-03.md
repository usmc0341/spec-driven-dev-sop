---
name: Output structure is correct regardless of document quality
description: All three sections present in output with summary line, even when sections are empty
---

## Test

Run the Spec Completeness Checker against both `examples/input-a.md` and `examples/input-b.md`.

## Pass Criteria

- [ ] Both outputs contain all three sections: PASSED, FAILED, WARNINGS
- [ ] Both outputs contain a summary line with format: `X passed / Y failed / Z warnings — [VERDICT]`
- [ ] No section is missing even if it would be empty
- [ ] Summary line verdict is exactly one of: READY TO PROCEED or REVISIONS REQUIRED (no other wording)
- [ ] Pass/fail/warning counts in the summary line match the actual number of items in each section
