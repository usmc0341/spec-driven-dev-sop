---
name: srs-generator
description: Use when generating a Software Requirements Specification (SRS) from an approved PRD
---

# SRS Generator

## Trigger Conditions

Activate this skill when any of the following are true:

- The user says "generate SRS", "write requirements", or "create the SRS".
- A PRD has been approved and the project is advancing to the requirements specification phase (Step 4 in `new-project-protocol.md`).
- The user has a completed PRD and needs to translate product requirements into engineering requirements.
- An existing SRS needs new requirements added for a feature described in an updated PRD.

**Prerequisite:** A completed PRD must exist. Do not generate an SRS without a PRD -- the SRS is derived from the PRD. If no PRD exists, redirect the user to complete the PRD first using the `doc-coauthoring` skill.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Completed PRD | Yes | The approved PRD document. Must have all `[CUSTOMIZE]` sections filled in, with defined goals (Section 3), personas (Section 5), features (Section 7), and constraints (Section 9). |
| SRS template | Yes | The SRS template from `templates/project-foundation/SRS.md`. Read this to understand the required structure. |
| SRS checklist | Yes | The `checklists/SRS-document-checklist.md`. This defines the quality gate the output must pass. |
| Existing SRS | No | If updating an existing SRS, provide the current version. New requirements will be added following the existing numbering scheme. |
| Technical constraints | No | Any technical decisions already made (technology stack, infrastructure, third-party services) that constrain how requirements can be fulfilled. |
| Telemetry requirements | No | If `standards/observability/telemetry-requirements.md` has been customized for this project, read it to inform operational NFRs. |

---

## Output Format and Quality Expectations

### SRS Document Structure

The output follows the `templates/project-foundation/SRS.md` structure exactly:

1. **Metadata header** -- Title, owner, author, status, version, last_updated, purpose.
2. **Scope** -- What this SRS covers and does not cover.
3. **Functional Requirements** -- Organized by domain group.
4. **Non-Functional Requirements** -- Organized by category.
5. **Assumptions** -- Explicitly stated with ASM-XXX IDs.
6. **Constraints** -- With source citations.
7. **Traceability** -- Reference to the traceability matrix.
8. **Revision History**.

### Requirement ID Convention

| Prefix | Type | Starting Range |
|--------|------|---------------|
| FR | Functional Requirement | FR-100 and up, in blocks of 100 per domain |
| NFR | Non-Functional Requirement | NFR-100 and up, in blocks of 100 per category |
| ASM | Assumption | ASM-001 and up |

**Domain blocks:** Each functional domain gets a 100-number block. The first domain starts at FR-100, the second at FR-200, and so on. Sub-requirements use sequential digits: FR-101, FR-102, FR-103.

**NFR categories:**
| Block | Category |
|-------|----------|
| NFR-100 | Performance |
| NFR-200 | Reliability |
| NFR-300 | Security |
| NFR-400 | Maintainability |
| NFR-500 | Operability |

**Rule:** Never reuse a deleted ID. Mark deprecated requirements as `[DEPRECATED]` with a note pointing to the replacement.

### Functional Requirement Format

Every functional requirement uses this table format:

```markdown
#### FR-XXX: Requirement Title

| Field              | Detail                                                       |
|--------------------|--------------------------------------------------------------|
| **Description**    | What the system shall do. One clear, testable statement.     |
| **Acceptance**     | The specific conditions that prove this requirement is met.  |
| **PRD Trace**      | Which PRD goals and features this requirement supports.      |
| **Priority**       | Must-have / Should-have / Nice-to-have                       |
| **Verification**   | How this requirement will be verified (test type).           |
```

### Non-Functional Requirement Format

Every NFR uses this table format:

```markdown
#### NFR-XXX: Requirement Title

| Field              | Detail                                                       |
|--------------------|--------------------------------------------------------------|
| **Description**    | What quality attribute the system shall maintain.            |
| **Measure**        | How this attribute is measured (the metric).                 |
| **Target**         | The numeric threshold that defines compliance.               |
| **Verification**   | How this will be tested or monitored.                        |
```

### Quality Bar

- Every FR must be independently testable. A tester should be able to write a test case from the acceptance criteria without asking any clarifying questions.
- Every NFR must have a numeric target. "Fast" is not a requirement. "<= 200ms p95" is.
- Every requirement must trace to at least one PRD goal or feature.
- No requirement may use subjective language without an accompanying metric: "user-friendly", "intuitive", "responsive", "secure", "reliable", "fast" are banned unless followed by a measurement.

---

## Step-by-Step Usage Instructions

### Generating an SRS from a PRD

1. **Read the PRD thoroughly.** Extract and list:
   - All goals (Section 3) with their IDs (G-1, G-2, ...).
   - All personas (Section 5) with their IDs (P-1, P-2, ...).
   - All features (Section 7) with their IDs (F-1, F-2, ...).
   - All constraints (Section 9).
   - All dependencies (Section 10).
   - All non-goals (Section 4) -- these define what NOT to include in the SRS.

2. **Define functional domain blocks.** Group the PRD features into logical domains. Assign each domain a 100-number FR block. For example:
   - Authentication & Authorization: FR-100
   - Invoice Management: FR-200
   - Payment Processing: FR-300
   - Notifications: FR-400
   - Reporting & Dashboard: FR-500

3. **Generate functional requirements.** For each PRD feature:
   - Write one parent FR that describes the capability at a high level.
   - Write child FRs for each specific behavior within that capability.
   - For each child FR, write:
     - **Description:** Use "The system shall..." phrasing. One behavior per requirement.
     - **Acceptance criteria:** Use "Given... When... Then..." or explicit pass/fail conditions. Include boundary conditions and error cases.
     - **PRD Trace:** Reference the goal ID(s) and feature ID(s) from the PRD.
     - **Priority:** Inherit from the PRD feature priority unless technical analysis changes it.
     - **Verification:** Specify the test type (unit test, integration test, E2E test, manual test, load test).

4. **Generate non-functional requirements.** For each NFR category:

   **Performance (NFR-100):**
   - Derive from PRD success metrics and goals.
   - API response time targets at specific percentiles.
   - Page load time targets (LCP, CLS, FID).
   - Database query time limits.
   - Throughput requirements at expected load.

   **Reliability (NFR-200):**
   - Uptime target derived from PRD constraints.
   - Data durability requirements.
   - Graceful degradation behavior for non-critical dependencies.
   - Backup and recovery requirements.

   **Security (NFR-300):**
   - Authentication requirements.
   - Authorization model.
   - Data encryption requirements (in transit, at rest).
   - Input validation requirements.
   - Dependency security requirements.

   **Maintainability (NFR-400):**
   - Code coverage thresholds.
   - Linting and formatting enforcement.
   - Documentation requirements (OpenAPI, code comments).

   **Operability (NFR-500):**
   - Structured logging requirements.
   - Health check endpoint requirements.
   - Observability requirements (metrics, traces, dashboards).

5. **Document assumptions.** List every assumption the SRS depends on. Assign ASM-XXX IDs. Common assumptions:
   - Browser compatibility requirements.
   - Third-party API stability expectations.
   - Load projections for the initial period.
   - User timezone and internationalization scope.

6. **Document constraints.** List every constraint with its source. Import constraints from the PRD and add any technical constraints discovered during requirements analysis.

7. **Build the traceability matrix.** Create or update the requirements traceability matrix showing:
   - PRD Goal -> SRS Requirement IDs
   - PRD Feature -> SRS Requirement IDs
   - Verification method for each requirement

8. **Run the SRS checklist.** Verify the output against every item in `checklists/SRS-document-checklist.md`.

---

## Quality Checklist

Before delivering the SRS, verify every item:

### Functional Requirements

- [ ] **Every FR has a unique ID** -- IDs follow FR-XXX pattern. No duplicates. No gaps within a domain block (gaps between blocks are expected).
- [ ] **Every FR is testable** -- A tester can write a test case from the acceptance criteria without asking clarifying questions.
- [ ] **Every FR uses "shall" language** -- "The system shall..." not "The system should..." or "The system will...".
- [ ] **Every FR has acceptance criteria** -- Specific, measurable conditions. Not "works correctly" but "returns 201 with the created resource body and a unique ID".
- [ ] **Every FR traces to a PRD goal or feature** -- The "PRD Trace" field is populated for every FR.
- [ ] **All PRD features are covered** -- Every feature in the PRD Section 7 has at least one corresponding FR.
- [ ] **Error cases addressed** -- For every FR that describes a success case, there is at least one FR or acceptance criterion describing the error case.

### Non-Functional Requirements

- [ ] **Every NFR has a numeric target** -- No NFR uses subjective language without a measurement.
- [ ] **Every NFR has a verification method** -- How the NFR will be tested or monitored is defined.
- [ ] **NFR categories complete** -- At minimum, Performance, Reliability, Security, Maintainability, and Operability categories are present.
- [ ] **NFRs are realistic** -- Targets are achievable given the stated constraints (budget, team size, timeline).

### Traceability

- [ ] **Every FR maps to a PRD goal** -- No orphan requirements.
- [ ] **Every PRD goal has at least one FR** -- No unaddressed goals.
- [ ] **Traceability matrix exists** -- A separate traceability matrix document or section maps all relationships.
- [ ] **Bidirectional coverage** -- The matrix can be read from PRD-to-SRS and SRS-to-PRD without gaps.

### Assumptions and Constraints

- [ ] **Every assumption has an ASM-ID** -- Unique identifiers for cross-referencing.
- [ ] **No implicit assumptions** -- Assumptions are not buried in FR/NFR text. They are in the Assumptions section.
- [ ] **Every constraint has a source** -- Regulatory reference, ADR ID, vendor documentation, or stakeholder name.

### Document Quality

- [ ] **Metadata header complete** -- All fields populated.
- [ ] **No placeholder text** -- No `[CUSTOMIZE]` or `[TODO]` markers remain.
- [ ] **Consistent terminology** -- Key terms used the same way throughout.
- [ ] **SRS checklist passes** -- Every item in `checklists/SRS-document-checklist.md` is satisfied.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Writing implementation details instead of requirements | Requirements describe what the system does, not how it does it. "The system shall authenticate users" not "The system shall use bcrypt with cost factor 12" (that belongs in the SDD). |
| Missing error and edge case requirements | For every happy-path FR, explicitly consider: what if the input is invalid? What if a dependency is unavailable? What if the user is unauthorized? |
| NFRs that sound good but cannot be tested | "The system shall be secure" is not testable. "All API endpoints shall reject requests without a valid Bearer token, returning 401" is testable. |
| Traceability matrix is created but not maintained | Update the traceability matrix in the same commit as any requirement change. This is a policy in the SRS template. |
| Requirements too granular or too broad | A good FR describes one observable system behavior. If it takes more than one paragraph, split it. If it is just "The system shall have a login page", add the specific behaviors (authentication, error handling, session creation). |
