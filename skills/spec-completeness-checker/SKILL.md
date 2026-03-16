---
name: spec-completeness-checker
description: Validates PRD or SRS documents against checklist gates before downstream work begins
tier: 1
version: 0.1.0
triggers:
  - User submits a PRD or SRS for review
  - User asks "is this spec ready?" or "can we start implementation?"
  - Implementation-readiness-checklist gate is reached
  - SRS work is about to begin from a PRD
---

# Spec Completeness Checker

## Description

Validates PRD or SRS documents against checklist gates before downstream work begins. Ensures every specification meets a defined quality bar so that implementation teams do not start work against incomplete, ambiguous, or unmeasurable requirements.

## Input Requirements

- The full PRD or SRS document text.
- Which document type it is (PRD or SRS) — if ambiguous, ask before proceeding.

## Processing Instructions

**For PRD documents:**

- Validate goals are numbered and measurable (not "improve performance" — "reduce P95 latency from 800ms to under 200ms").
- Non-goals are explicit.
- Personas have names and primary needs.
- Success metrics are quantified with a baseline and target.
- All dependencies are named.
- Scope has both in-scope and out-of-scope lists.
- Approval criteria states who must sign off.

**For SRS documents:**

- Validate every functional requirement has a unique ID in FR-XXX format.
- Every NFR has a measurable acceptance threshold (not "should be fast" — "P95 < 500ms").
- Every assumption is stated explicitly.
- Every requirement traces to at least one PRD goal.
- Security requirements present.
- Operational requirements present.
- Traceability matrix pointer exists.

**For both document types:**

- Metadata header complete (title, owner, author, status, version, last_updated, purpose).
- Scope stated.
- No aspirational language anywhere.

## Output Format

Three-section structured report:

1. **PASSED** — items meeting the gate with brief confirmation.
2. **FAILED** — items not meeting the gate; each failure includes:
   - The specific gate.
   - The exact location in the document (section name or requirement ID).
   - A concrete description of what is missing.
   - A specific suggestion for how to fix it.
3. **WARNINGS** — items that technically pass but are weak or ambiguous.

Summary line:

```
X passed / Y failed / Z warnings — [READY TO PROCEED | REVISIONS REQUIRED]
```

## Quality Checklist

- [ ] Every failure includes the specific location in the document
- [ ] Every failure includes a concrete, actionable fix suggestion
- [ ] No failure is vague ("requirements need improvement" is not acceptable)
- [ ] The summary verdict is unambiguous (READY or REVISIONS REQUIRED — not "mostly good")
- [ ] Warnings are distinguished from failures (warnings do not block progression)
