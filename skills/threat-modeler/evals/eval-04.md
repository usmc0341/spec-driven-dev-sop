---
name: Artifact completeness and cross-referencing
description: All output artifacts are present (report structure, workbook structure, 4 diagrams), threat IDs are consistent across all artifacts, and components match between input and output
---

## Test

Verify structural completeness of all artifacts and cross-reference consistency across `examples/output-a.md` / `examples/input-a.md` and `examples/output-b.md` / `examples/input-b.md`.

## Pass Criteria

### Output Artifact Mapping

- [ ] output-a.md contains an artifact mapping header listing all 6 expected output files: .docx report, .xlsx workbook, and 4 .mermaid diagrams (APD, ADD, ABD, UTM)
- [ ] output-b.md contains the same artifact mapping header
- [ ] Filenames in the artifact mapping follow the `[system-name]-[artifact].ext` convention

### Report Structure (representing .docx)

- [ ] output-a.md contains an Executive Summary with: risk posture assessment, threat summary table (counts by severity), top risks list, prioritized remediation table
- [ ] output-a.md contains a Methodology section explaining STRIDE-PCLV and the scoring methodology
- [ ] output-b.md contains an Executive Summary and Methodology section
- [ ] Both outputs have a section referencing the UTM diagram with a narrative walkthrough (Section 8 or equivalent)

### Workbook Structure (representing .xlsx)

- [ ] output-a.md contains content representing Sheet 1 (Threat Register) with required columns: Threat ID, Component, STRIDE-PCLV Category, Description, Attack Vector, Severity, Likelihood, Risk Score, Mitigation, Control Type, Effort, Status
- [ ] output-a.md contains content representing Sheet 2 (Risk Matrix) as a 5x5 grid
- [ ] output-a.md contains content representing Sheet 3 (Mitigation Tracker)
- [ ] output-a.md contains content representing Sheet 4 (STRIDE-PCLV Summary)
- [ ] output-b.md contains all four sheet representations

### Diagram Completeness

- [ ] output-a.md contains all 4 diagram types: ABD, ADD, APD, UTM
- [ ] output-b.md contains all 4 diagram types: ABD, ADD, APD, UTM
- [ ] All diagrams use valid Mermaid syntax (flowchart/graph declarations, proper subgraph syntax)

### Cross-Reference: Threat ID Consistency

- [ ] Every threat ID that appears in the threat register also appears in at least one diagram (ADD, APD, or UTM) or cross-reference table
- [ ] Every threat ID referenced in the APD cross-reference table exists in the threat register
- [ ] Threat IDs are spelled consistently (no typos or case mismatches) across all sections
- [ ] Risk scores cited in APD attack path descriptions match the threat register values

### Cross-Reference: Component Consistency

- [ ] Every component listed in input-a.md appears in output-a.md ABD
- [ ] Every component listed in input-b.md appears in output-b.md ABD
- [ ] Component names are consistent between the threat register and ABD (same naming)
- [ ] External integrations from inputs (Google OAuth, Stripe, SendGrid) appear in the ABD

### Cross-Reference: Threat-Mitigation Coverage

- [ ] Every threat in output-a.md has at least one mitigation assigned (in the threat register or mitigation tracker)
- [ ] Every threat in output-b.md has at least one mitigation assigned
- [ ] No threats exist with both Status = "Missing" and an empty mitigation field
