---
name: Documentation-only changes correctly isolated
description: All Example B changes appear in DOCUMENTATION ONLY section with nothing in BREAKING or NON-BREAKING
---

## Test

Parse `examples/output-b.md` and verify all changes are in the correct section.

## Pass Criteria

- [ ] BREAKING CHANGES section is empty (states "No breaking changes" or equivalent)
- [ ] NON-BREAKING CHANGES section is empty
- [ ] All changes appear in the DOCUMENTATION ONLY section
- [ ] Version bump recommendation is PATCH or NONE
- [ ] No functional impact is claimed for any change
