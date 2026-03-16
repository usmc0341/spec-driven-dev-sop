---
name: Planted failures detected
description: All deliberate failures in input-a.md appear in the FAILED section of the output
---

## Test

Run the Spec Completeness Checker against `examples/input-a.md` (document type: PRD).

## Pass Criteria

- [ ] Failure count in output matches planted failure count (6 failures)
- [ ] Each failure references the correct document location (section name)
- [ ] The unmeasurable goal ("improve system performance") is identified as a failure in the Goals section
- [ ] The unnamed persona is identified as a failure in the Personas section
- [ ] The unquantified success metric is identified as a failure in the Success Metrics section
- [ ] The vague dependency is identified as a failure in the Dependencies section
- [ ] The missing non-goals section is identified as a failure
- [ ] The incomplete metadata header is identified as a failure
- [ ] Verdict is REVISIONS REQUIRED
