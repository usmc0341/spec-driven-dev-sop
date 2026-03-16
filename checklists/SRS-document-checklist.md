# SRS Document Quality Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | SRS Document Quality Checklist                     |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist ensuring every SRS document meets structural, traceability, and completeness standards before it is approved for implementation. |

---

## When to Use

Run this checklist during the SRS review stage, **before** the SRS moves to "Approved" status. Every item must be verified by the reviewer and the author independently. A single unchecked item blocks approval.

---

## Functional Requirements Completeness

- [ ] **FR-ID uniqueness** -- Every functional requirement carries a unique identifier matching the pattern `FR-XXX` (where XXX is a zero-padded integer). No two FRs in the document share the same ID. Verification: automated regex scan of the document returns zero duplicates.
- [ ] **FR testability** -- Each FR contains at least one concrete, deterministic acceptance criterion that a test (manual or automated) can evaluate to PASS or FAIL. No FR uses subjective language ("should be fast", "user-friendly") without an accompanying measurable metric. Verification: for each FR, a tester can write a test case title and expected result without requesting clarification.
- [ ] **FR coverage of PRD features** -- Every feature listed in the linked PRD has at least one corresponding FR. A traceability matrix row exists for each PRD feature mapping to one or more FR-IDs. Verification: PRD feature count equals the number of distinct PRD features referenced in the traceability matrix.

## Non-Functional Requirements Measurability

- [ ] **NFR measurable criteria** -- Every non-functional requirement includes a quantitative threshold or pass/fail condition. Examples of compliant language: "P95 response latency <= 200 ms", "Availability >= 99.9 % measured monthly". Examples of non-compliant language: "system must be performant", "high availability". Verification: each NFR can be directly translated into a monitoring alert or load-test assertion.
- [ ] **NFR categorization** -- Each NFR is tagged with exactly one category from the controlled vocabulary: Performance, Scalability, Availability, Security, Maintainability, Observability, Compliance. Verification: no NFR is uncategorized or multi-categorized.

## Assumptions and Constraints

- [ ] **Assumptions explicitly stated** -- Every assumption the SRS depends on is listed in the Assumptions section with a unique identifier (ASM-XXX). No implicit assumption is embedded only in FR/NFR prose. Verification: searching FR and NFR text for hedge words ("assuming", "provided that", "if") returns zero results not cross-referenced to an ASM-ID.
- [ ] **Assumptions reviewed** -- Each assumption has a "Reviewed By" field populated with the name or role of the reviewer who validated its correctness. An assumption with an empty reviewer field blocks approval. Verification: every ASM-XXX row in the assumptions table has a non-empty reviewer column.
- [ ] **Constraints documented with source** -- Every constraint includes a citation to its source (regulatory reference, architectural decision record ID, vendor documentation URL, or stakeholder name and date). Verification: each constraint row has a non-empty "Source" column containing a verifiable reference.

## Traceability

- [ ] **SRS-to-PRD traceability links** -- A traceability matrix exists mapping every FR-ID and NFR-ID to at least one PRD section or feature ID. No orphan requirements exist (requirements not linked to any PRD item). Verification: the number of rows in the traceability matrix equals the total count of FRs plus NFRs.
- [ ] **Bidirectional traceability** -- Each PRD feature or section referenced in the traceability matrix maps back to at least one FR or NFR. No PRD feature is left unaddressed. Verification: the set of PRD features in the matrix equals the set of PRD features in the linked PRD.

## Security Requirements

- [ ] **Threat model reference** -- The Security Requirements section references the threat model document by title, version, and location (file path or URL). If no threat model exists, the SRS documents the rationale for its absence and records a follow-up action item with an owner and due date. Verification: the reference resolves to an accessible, version-matched document, or the exception is documented with owner and due date.
- [ ] **Security requirements linked to threats** -- Each security requirement maps to one or more threat IDs from the referenced threat model. Verification: every security FR/NFR contains a parenthetical or column reference to a threat ID.

## Operational Requirements

- [ ] **Telemetry doc reference** -- The Operational Requirements section references the telemetry/observability document by title, version, and location. Verification: the reference resolves to an accessible, version-matched document.
- [ ] **Operational requirements actionable** -- Each operational requirement specifies a concrete metric, log field, alert threshold, or dashboard panel rather than vague intent. Verification: each operational requirement can be implemented as a monitoring configuration without requesting clarification.

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| Author            |      |      |           |
| Technical Reviewer |      |      |           |
| Security Reviewer |      |      |           |
| Product Owner     |      |      |           |

All items must be checked and all sign-off rows populated before the SRS advances to "Approved" status.
