---
name: threat-modeler
description: "Comprehensive threat modeling skill using the STRIDE-PCLV framework (STRIDE extended with Physical Compromise, Supply Chain, Lifecycle Persistence, and Reverse Engineering/IP Violation). Use this skill whenever the user mentions threat modeling, threat analysis, security assessment, attack surface analysis, STRIDE, threat report, authorization boundary, attack trees, attack-defense diagrams, or wants to identify security threats for any system that runs on chips — firmware, operating systems, thin client apps, thick client apps, SaaS platforms, APIs, IoT devices, embedded systems, or any software/hardware combination. Also trigger when the user wants to create DFDs (Data Flow Diagrams) for security purposes, map trust boundaries, or generate security architecture documentation. Even if the user just says 'what are the threats to my app' or 'help me think about security for this system', this skill applies."
---

# Threat Modeler — STRIDE-PCLV Framework

## Overview

This skill guides Claude through a structured, multi-agent threat modeling process that produces professional security artifacts. The framework extends the industry-standard STRIDE methodology with four additional categories (Physical Compromise, Supply Chain, Lifecycle Persistence, Reverse Engineering/IP Violation) to cover the full spectrum of threats across any system that runs on chips.

The process is designed to work whether the user provides a detailed system description, has existing project documentation (DFDs, architecture docs), or needs to be interviewed from scratch.

## Output Artifacts

Every threat modeling engagement produces these deliverables:

1. **Threat Model Report** (.docx) — Executive-ready document with findings, risk ratings, and mitigations
2. **Threat Register Workbook** (.xlsx) — Structured spreadsheet with all identified threats, scores, mitigations, and status tracking
3. **Mermaid Diagrams** (.mermaid files) — Four diagram types:
   - **APD** (Attack Path Diagram) — Hierarchical tree decomposing how attackers achieve objectives through sub-goals
   - **ADD** (Attack-Defense Diagram) — Visual mapping of threats to their corresponding mitigations/controls
   - **ABD** (Authorization Boundary Diagram) — Trust zones, data flows, and authorization boundaries
   - **UTM** (Unified Threat Model) — Single comprehensive diagram that overlays attack paths and defenses onto the authorization boundary map, providing the complete threat landscape in one view

## Process Overview

```
Phase 1: Discovery & Scoping
  → Gather system info (interview or parse docs)
  → Identify target type and select STRIDE-PCLV categories
  → Map system components, data flows, trust boundaries

Phase 2: Threat Identification
  → Walk each component through active STRIDE-PCLV categories
  → Build attack paths and threat scenarios
  → Score threats using CVSS-aligned severity ratings

Phase 3: Mitigation Mapping
  → Map each threat to recommended controls
  → Prioritize by risk score and implementation effort
  → Identify gaps in current security posture

Phase 4: Artifact Generation
  → Generate all four Mermaid diagrams (APD, ADD, ABD, UTM)
  → Build the threat register workbook
  → Compile the threat model report document

Phase 5: Verification
  → Cross-check diagrams against threat register
  → Validate all threats have mitigations assigned
  → Verify document completeness and consistency
```

---

## Phase 1: Discovery & Scoping

### Gathering System Information

Check what's already available before asking questions. The user may have existing project documentation.

**If the user points to existing docs (DFDs, architecture diagrams, README, design docs):**
1. Read all referenced documents thoroughly
2. Extract: components, data flows, trust boundaries, technologies, deployment model
3. Identify gaps and ask targeted follow-up questions

**If no docs exist, conduct a structured interview. Ask these in batches of 2-3, not all at once:**

**Batch 1 — System Identity:**
- What does this system do? (one-sentence purpose)
- What type of system is it? (firmware, OS, thick client, thin client, SaaS, API, IoT, hybrid)
- Who are the users/actors? (end users, admins, external systems, automated processes)

**Batch 2 — Architecture:**
- What are the major components? (frontend, backend, database, message queue, etc.)
- How do components communicate? (HTTP, gRPC, MQTT, serial, shared memory, etc.)
- Where does it run? (cloud provider, on-prem, edge device, embedded, hybrid)

**Batch 3 — Data & Trust:**
- What sensitive data does the system handle? (PII, credentials, financial, health, IP)
- Where are the trust boundaries? (user vs admin, internal vs external, tenant vs tenant)
- What authentication/authorization mechanisms exist?

**Batch 4 — Scope-specific (based on system type):**
- *Firmware/Embedded:* Boot chain? Debug interfaces? Update mechanism? Physical access model?
- *OS:* Kernel modules? Driver model? Privilege separation? Syscall surface?
- *Thick Client:* Local storage? Binary protection? IPC mechanisms? Auto-update?
- *Thin Client/SaaS:* Multi-tenancy? API surface? Session management? CDN/edge?

### Selecting STRIDE-PCLV Categories

Based on the target system, determine which categories to activate. Present the selection to the user for confirmation.

Read `references/stride-pclv-framework.md` for the full category definitions, threat examples, and applicability matrix.

**Default activation by system type:**

| Category | Firmware | OS | Thick Client | Thin Client | SaaS/API | IoT |
|----------|----------|----|-------------|-------------|----------|-----|
| **S** Spoofing | Yes | Yes | Yes | Yes | Yes | Yes |
| **T** Tampering | Yes | Yes | Yes | Yes | Yes | Yes |
| **R** Repudiation | Yes | Yes | Yes | Yes | Yes | Yes |
| **I** Info Disclosure | Yes | Yes | Yes | Yes | Yes | Yes |
| **D** Denial of Service | Yes | Yes | Yes | Yes | Yes | Yes |
| **E** Elevation of Privilege | Yes | Yes | Yes | Yes | Yes | Yes |
| **P** Physical Compromise | Yes | Yes | Maybe | No | No | Yes |
| **C** Supply Chain | Yes | Yes | Yes | Maybe | Yes | Yes |
| **L** Lifecycle Persistence | Yes | Yes | Yes | No | Maybe | Yes |
| **V** Rev Eng / IP Violation | Yes | Maybe | Yes | No | No | Yes |

"Maybe" means: ask the user if it's relevant to their specific context.

Always tell the user which categories you're activating and why, and let them override.

---

## Phase 2: Threat Identification

### Systematic Walkthrough

For each system component identified in Phase 1, walk through every active STRIDE-PCLV category and ask: "What could go wrong here?"

Structure your analysis as a table during this phase:

| Component | Category | Threat ID | Threat Description | Attack Vector | Severity | Likelihood |
|-----------|----------|-----------|-------------------|---------------|----------|------------|

**Threat ID format:** `[CATEGORY_LETTER]-[COMPONENT_SHORT]-[NUMBER]`
Example: `S-API-001` (Spoofing threat #1 against the API component)

**PCLV threats in the register:** When a PCLV category is active, its threats should be entered in the threat register using the closest STRIDE category for the attack mechanism (e.g., a supply chain attack that injects malicious code maps to `E-SUPPLY-001` under Elevation of Privilege). The PCLV assessment section documents which PCLV categories were evaluated and their status. Dismissed PCLV categories must include explicit rationale.

### Severity Scoring

Use a simplified CVSS-aligned 1-5 scale. The goal is actionable prioritization, not false precision.

| Score | Label | Meaning |
|-------|-------|---------|
| 5 | Critical | Full system compromise, data breach at scale, safety impact |
| 4 | High | Significant data exposure, privilege escalation, service-wide DoS |
| 3 | Medium | Limited data exposure, single-tenant impact, degraded service |
| 2 | Low | Minor information leak, limited availability impact |
| 1 | Informational | Theoretical risk, defense-in-depth concern |

**Likelihood** uses the same 1-5 scale (1=Theoretical, 5=Actively exploited in the wild).

**Risk Score** = Severity x Likelihood (range 1-25)

### Building Attack Paths

For every threat with Risk Score >= 10, trace the full attack path:
1. What does the attacker need to start? (initial access / prerequisites)
2. What intermediate steps are required?
3. What's the ultimate impact?

These attack paths feed directly into the APD (Attack Path Diagram) in Phase 4.

---

## Phase 3: Mitigation Mapping

For each identified threat, document:

| Threat ID | Mitigation | Control Type | Implementation Effort | Current Status |
|-----------|------------|-------------|----------------------|----------------|

**Control Types:** Preventive, Detective, Corrective, Deterrent, Compensating

**Implementation Effort:** Low (config change), Medium (development sprint), High (architecture change)

**Current Status:** In Place, Partial, Planned, Missing

Identify any threats with Status = "Missing" and no planned mitigation — these are the critical gaps that need immediate attention in the report.

---

## Phase 4: Artifact Generation

Generate all artifacts. Read the appropriate reference files before generating each one.

### 4A: Mermaid Diagrams

Read `references/diagram-specs.md` for the exact Mermaid syntax patterns, styling, and examples for each diagram type.

Generate four `.mermaid` files:

**1. APD (Attack Path Diagram)**
- Hierarchical tree using Mermaid flowchart syntax (top-down)
- Root node = attacker's ultimate objective
- Branch nodes = intermediate attack steps
- Leaf nodes = initial access vectors / prerequisites
- Color-code by severity (Critical=red, High=orange, Medium=yellow)

**2. ADD (Attack-Defense Diagram)**
- Two-column layout: threats on the left, defenses on the right
- Connections show which defenses mitigate which threats
- Color-code threats by risk score, defenses by implementation status
- Use subgraphs to group by implementation status (In Place vs Missing)

**3. ABD (Authorization Boundary Diagram)**
- Shows trust zones as subgraphs with distinct styling
- Data flows between zones shown as labeled arrows
- Authentication/authorization checkpoints marked at boundary crossings
- External actors and systems shown outside all trust zones

**4. UTM (Unified Threat Model Diagram)**
This is the capstone diagram — the single view that ties the entire threat model together. It overlays attack paths and defense posture onto the authorization boundary map.

- Start with the ABD as the structural foundation (trust zones as subgraphs)
- Overlay the highest-severity attack paths from the APD, showing how attackers traverse zone boundaries
- Annotate boundary crossings with the defenses from the ADD, color-coded by implementation status
- Highlight unmitigated boundary crossings (red dashed borders or warning markers)
- Include a legend explaining the visual encoding

The UTM answers the question: "If I could only look at one diagram, what's the security posture of this system?" It should be immediately readable by a CISO or security reviewer who hasn't seen the other artifacts.

Because this diagram combines three views, it will be larger and more complex. Use careful layout to keep it readable:
- Keep the ABD zone structure as the primary organizing principle
- Use thin, muted arrows for normal data flows
- Use thick, bold red/orange arrows for attack paths
- Use blue annotation nodes near boundary crossings for defenses
- Add a legend subgraph in a corner explaining the visual language

### 4B: Threat Register Workbook (.xlsx)

Read the xlsx skill's SKILL.md (at the path for the xlsx skill in available_skills) for openpyxl best practices before generating.

Create a multi-sheet workbook:

**Sheet 1: "Threat Register"**
Columns: Threat ID | Component | STRIDE-PCLV Category | Threat Description | Attack Vector | Severity (1-5) | Likelihood (1-5) | Risk Score (formula: Sev x Likelihood) | Mitigation | Control Type | Effort | Status | Owner | Notes

- Apply conditional formatting to Risk Score (red >= 15, orange >= 10, yellow >= 5, green < 5)
- Freeze top row, auto-filter on all columns
- Use data validation dropdowns for Category, Control Type, Effort, Status

**Sheet 2: "Risk Matrix"**
- 5x5 heatmap grid (Severity vs Likelihood)
- Each cell contains count of threats at that intersection
- Color gradient from green (low) to red (high)
- Include a formula-driven summary: total threats, critical count, high count, etc.

**Sheet 3: "Mitigation Tracker"**
Columns: Threat ID | Mitigation | Owner | Priority | Target Date | Status | Completion %
- Linked to Sheet 1 via Threat ID
- Status dropdown: Not Started, In Progress, Complete, Deferred, Accepted Risk

**Sheet 4: "STRIDE-PCLV Summary"**
- One row per active category
- Columns: Category | Total Threats | Critical | High | Medium | Low | Info | Top Threat | Top Mitigation
- All values as formulas referencing Sheet 1

### 4C: Threat Model Report (.docx)

Read the docx skill's SKILL.md (at the path for the docx skill in available_skills) for document generation best practices before generating.

Use `docx-js` (npm docx package) to generate a professional report. Structure:

```
1. Cover Page
   - Document title: "[System Name] Threat Model Report"
   - Date, version, author, classification level

2. Table of Contents

3. Executive Summary
   - Purpose and scope
   - System overview (1-2 paragraphs)
   - Key findings summary (total threats by severity)
   - Top 5 critical/high risks with recommended actions
   - Risk posture assessment (overall rating)

4. Methodology
   - STRIDE-PCLV framework description
   - Active categories for this assessment and rationale
   - Scoring methodology
   - Data sources and inputs used

5. System Description
   - Architecture overview
   - Component inventory
   - Data flow description
   - Trust boundaries
   - (Reference the ABD diagram here)

6. Threat Analysis
   - For each active STRIDE-PCLV category:
     - Category description
     - Identified threats (table format)
     - Attack path analysis for Critical/High threats
     - (Reference APD diagram for attack paths)

7. Mitigation Analysis
   - Current security controls
   - Recommended mitigations
   - Gap analysis (threats with no current mitigation)
   - (Reference ADD diagram here)

8. Unified Threat Landscape
   - Reference the UTM (Unified Threat Model) diagram
   - Narrative walkthrough of the highest-severity attack paths across boundaries
   - Defense coverage assessment at each boundary crossing
   - Unmitigated boundary crossings highlighted as priority gaps

9. Risk Summary
   - Risk matrix visualization description (reference workbook)
   - Threat distribution by category
   - Priority action items

10. Appendices
   - A: Full threat register (reference workbook)
   - B: Diagram legend and notation guide
   - C: STRIDE-PCLV category reference
   - D: Glossary
```

Use professional formatting: consistent heading styles, table borders, page numbers, headers/footers with document title and classification.

---

## Phase 5: Verification

Before delivering artifacts to the user, verify:

1. **Completeness Check:**
   - Every component from Phase 1 has been analyzed against all active categories
   - Every threat in the register has at least one mitigation (even if status is "Accepted Risk")
   - All four diagrams are syntactically valid Mermaid
   - The UTM diagram includes elements from the APD, ADD, and ABD
   - The report references all diagrams and the workbook

2. **Consistency Check:**
   - Threat IDs match across all artifacts (report, workbook, diagrams)
   - Severity scores are consistent between report narrative and workbook
   - Components named consistently across all documents
   - No orphaned threats (in diagram but not register, or vice versa)

3. **Quality Check:**
   - Render each Mermaid diagram to verify it parses correctly
   - Validate the .xlsx with recalc script
   - Validate the .docx with the validation script
   - Review executive summary for clarity and actionability

If any check fails, fix the issue before delivering.

---

## Delivery

Save all artifacts to the output directory and present them to the user:

1. `[system-name]-threat-model-report.docx`
2. `[system-name]-threat-register.xlsx`
3. `[system-name]-apd.mermaid` (Attack Path Diagram)
4. `[system-name]-add.mermaid` (Attack-Defense Diagram)
5. `[system-name]-abd.mermaid` (Authorization Boundary Diagram)
6. `[system-name]-unified-threat-model.mermaid` (Unified Threat Model — the "big picture" view)

Provide a brief summary of key findings:
- Total threats identified
- Critical/High count
- Top 3 risks requiring immediate attention
- Any notable gaps in current security posture

Ask the user if they want to:
- Dive deeper into any specific threat or category
- Adjust severity scores based on their risk tolerance
- Add threats they know about that weren't captured
- Generate additional diagrams or views
