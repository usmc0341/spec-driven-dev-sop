# Phase 2 Evaluation: Skill 03 -- Threat Modeler

**Evaluator:** Skill Quality Evaluator
**Date:** 2026-03-16
**Skill:** threat-modeler (STRIDE-PCLV Framework)
**Files evaluated:** SKILL.md, examples/input-a.md, examples/output-a.md, examples/input-b.md, examples/output-b.md, evals/eval-01.md through eval-05.md

---

## Dimension 1: Format Consistency

**Score: 5 / 5**

The example outputs match the format defined in SKILL.md with high fidelity across every structural element.

**Justification:**

- **Artifact mapping header**: Both outputs include the artifact mapping table listing all 6 deliverables (docx, xlsx, 4 mermaid files), with filenames following the `[system-name]-[artifact].ext` convention specified in the Delivery section.
- **Report structure alignment**: Both outputs follow the report outline from Section 4C almost exactly: Executive Summary (risk posture, threat summary table, top risks, prioritized remediation), Methodology, STRIDE-PCLV Category Activation, System Description (ABD), Threat Register, ADD, APD, UTM, Mitigation Tracker, STRIDE-PCLV Summary. The section numbering differs slightly from the SKILL.md outline (e.g., "Section 8: Unified Threat Landscape" in the report spec becomes "Section 8: UTM" in examples), but this is reasonable adaptation.
- **Workbook sheet representation**: All four sheets specified in Section 4B are represented: Sheet 1 (Threat Register with all required columns), Sheet 2 (Risk Matrix as 5x5 grid), Sheet 3 (Mitigation Tracker), Sheet 4 (STRIDE-PCLV Summary with all required columns).
- **Diagram types**: All four Mermaid diagram types (ABD, ADD, APD, UTM) are present in both outputs.
- **Threat ID format**: Consistently follows `[CATEGORY_LETTER]-[COMPONENT_SHORT]-[NUMBER]` (e.g., `T-REDIS-001`, `S-PAY-001`).
- **Scoring format**: Both outputs use the 1-5 severity scale, 1-5 likelihood scale, and Risk Score = Severity x Likelihood as specified.
- **Mitigation mapping columns**: Control Type, Implementation Effort, and Current Status all use the exact value sets from SKILL.md Phase 3.

**No format deviations found.** The examples are structurally faithful to the SKILL.md specification.

---

## Dimension 2: Instruction Completeness

**Score: 4 / 5**

The processing instructions are detailed and largely sufficient to produce consistent output, with a few areas where ambiguity could lead to variation.

**Justification:**

**Strengths:**
- The Phase 1-5 process flow is clearly defined with explicit sequencing.
- Threat ID format is precisely specified with pattern and example.
- Severity/Likelihood scoring scales are well-defined with concrete meaning for each level.
- Diagram specifications (ABD, ADD, APD, UTM) include specific structural requirements (color coding, arrow styles, subgraph organization, legend requirements).
- The STRIDE-PCLV activation matrix gives clear defaults per system type, with "Maybe" items explicitly defined as "ask the user."
- Workbook sheet specifications include exact column lists, conditional formatting rules, and formula references.
- Report outline is comprehensive with 10 sections and appendices.

**Gaps that could cause inconsistency:**
1. **APD coverage threshold**: SKILL.md says "For every Critical and High severity threat, trace the full attack path" (Phase 2). Output-a covers threats down to Risk Score 8 in the cross-reference table, and output-b covers all threats with Risk Score >= 10. The eval (eval-03) tests for "Risk Score >= 10." The SKILL.md instruction says "Critical and High severity" which means Severity 4-5 (not Risk Score >= 10). This creates ambiguity: does a Severity 3 / Likelihood 5 = Risk Score 15 threat need an attack path? The SKILL.md says no (it's Medium severity), but the eval says yes (Risk Score >= 10). **Recommendation: Align the SKILL.md language to say "for threats with Risk Score >= 10 OR Severity >= 4."**
2. **ADD diagram structure**: SKILL.md says "Two-column layout: threats on the left, defenses on the right" and "Use subgraphs to group by STRIDE-PCLV category." Neither example uses STRIDE-PCLV category subgrouping in the ADD. Instead they use In Place / Missing grouping. This is arguably a better design but deviates from the spec. **Recommendation: Update the SKILL.md ADD spec to describe the In Place / Missing subgraph pattern used in the examples, as it's more actionable.**
3. **UTM complexity guidance**: The UTM spec is detailed but leaves open how many attack paths to overlay. Output-a shows 2 paths; output-b shows 4 paths. There's no explicit rule for how many to include. The instruction "overlay the highest-severity attack paths" is somewhat vague. **Minor concern -- current guidance is adequate for most cases.**
4. **Supply Chain as STRIDE-PCLV hybrid**: In output-a, Supply Chain is "Active/Flagged" but has zero threats in the register (noted with an asterisk). In output-b, supply chain threats are captured under E-SUPPLY-001 and T-DOCKER-001 (under Elevation of Privilege and Tampering respectively). The SKILL.md does not clarify whether PCLV categories should produce separate threat register entries or be folded into STRIDE categories. **Recommendation: Add guidance on whether PCLV threats get their own register entries or are mapped to STRIDE categories.**

---

## Dimension 3: Quality Gate Coverage

**Score: 5 / 5**

The eval checklist items are specific, testable, and provide excellent coverage of the SKILL.md requirements.

**Justification:**

- **eval-01 (STRIDE-PCLV Coverage)**: 17 checklist items testing that all 6 STRIDE categories have register entries, all 4 PCLV categories are explicitly assessed, dismissed categories have written rationale, and summary table has required columns. Each item is mechanically verifiable.
- **eval-02 (Threat ID Format & Scoring)**: 14 checklist items testing ID format regex, severity range, likelihood range, risk score arithmetic (Sev x Likelihood), and severity-description alignment. The arithmetic checks are particularly valuable for catching calculation errors.
- **eval-03 (Diagram Completeness)**: 24 checklist items covering all four diagram types with structural requirements (subgraphs, color coding, zone assignments, component coverage, legend presence, visual differentiation). Includes cross-output comparison (output-b must be more complex than output-a).
- **eval-04 (Artifact Completeness & Cross-Referencing)**: 21 checklist items testing structural completeness and cross-reference consistency (threat IDs match across all artifacts, components from input appear in output, severity scores consistent between register and narrative). This is the critical "no orphaned threats" test.
- **eval-05 (Mitigation Mapping)**: 17 checklist items testing Control Type/Effort/Status completeness, mitigation specificity (not generic advice), prioritized remediation presence and ordering, and control type distribution.

**Coverage analysis:** The evals collectively test:
- Format compliance (structure, columns, sections) -- well covered
- Content correctness (scoring arithmetic, ID format) -- well covered
- Cross-artifact consistency (IDs, scores, components) -- well covered
- Completeness (every component analyzed, every threat mitigated) -- well covered
- Quality (specificity of mitigations, severity-description alignment) -- well covered

**No significant gaps in quality gate coverage.** The evals would catch most deviations from the SKILL.md spec.

---

## Dimension 4: Regression

**Score: 4 / 5**

The example outputs closely match what following the SKILL.md instructions would produce, with minor discrepancies.

**Justification:**

**High alignment areas:**
- The phased structure (Discovery -> Identification -> Mitigation -> Artifacts -> Verification) is clearly reflected in the output organization.
- Category activation tables match the SKILL.md matrix exactly: output-a (Thin Client/SaaS) activates all STRIDE + Supply Chain, dismisses Physical/Lifecycle/RevEng; output-b (SaaS/API) activates all STRIDE + Supply Chain + Lifecycle (Low), dismisses Physical/RevEng.
- Threat register column set matches the SKILL.md Sheet 1 specification.
- Diagram structure follows the specs: ABD uses subgraphs for zones; APD uses hierarchical top-down flowcharts with color coding; UTM overlays attack paths on ABD zones with legend.
- Mitigation tracker columns match Sheet 3 specification.
- Delivery section summary elements (total threats, critical/high count, top risks, gaps) are present in both outputs.

**Minor regression issues:**

1. **ADD diagram deviation (noted above)**: SKILL.md specifies "Use subgraphs to group by STRIDE-PCLV category" in the ADD. Both outputs use In Place / Missing grouping instead. If a new instance follows the SKILL.md literally, it would produce a different ADD layout than the examples. This is a SKILL.md/example mismatch, not a quality issue -- the example pattern is actually more useful.

2. **Risk Matrix placement in output-a**: The Risk Matrix (Sheet 2) in output-a has a minor error. T-REDIS-001 appears twice: once at Severity 5/Likelihood 3 (score 15) and once at Severity 5/Likelihood 4 (score 20). The threat register shows T-REDIS-001 as Severity 5, Likelihood 4, Risk Score 20 -- so it should only appear in the Sev5/Lik4 cell. The Sev5/Lik3 entry should show only S-REDIS-001 (15). **This is a data error in the example.**

3. **Supply Chain in output-a**: Supply Chain is marked "Active" in the category activation table but has zero threats in the register. The SKILL.md doesn't explicitly address this scenario. A new run following the SKILL.md might add supply chain threats to the register, producing a different result.

4. **Report section numbering**: The SKILL.md report outline (Section 4C) shows 10 sections. Output-a uses sections 1-10 but maps them differently (e.g., Section 3 is "STRIDE-PCLV Category Activation" rather than the spec's "Executive Summary" at 3). This is a non-issue for the final docx (section numbers are internal) but could confuse someone comparing the markdown output to the SKILL.md spec literally.

5. **Owner column values**: The SKILL.md does not specify how to determine the "Owner" column. Both examples populate it with reasonable team names, but a new run might use different owner names. This is acceptable variability.

---

## Per-Eval Pass/Fail Assessment

### eval-01: All STRIDE categories represented and PCLV explicitly assessed

**Result: PASS**

- output-a: All 6 STRIDE categories have threat register entries (S-OAUTH-001, S-REDIS-001; T-REDIS-001, T-API-001; R-APP-001, R-GW-001; I-REDIS-001, I-APP-001; D-GW-001, D-REDIS-001; E-OAUTH-001, E-APP-001). All 4 PCLV categories explicitly assessed (P: Dismissed, C: Active/Flagged, L: Dismissed, V: Dismissed) with written rationale. STRIDE-PCLV Summary table present with required columns.
- output-b: All 6 STRIDE categories have multiple register entries. All 4 PCLV categories assessed (P: Dismissed, C: Critical/Active, L: Low/Active, V: Dismissed) with rationale. Summary table present.
- Minor note: output-a Supply Chain is "Active" but has zero threats in the register. The eval allows this if "Active/Flagged PCLV categories reference specific threats in the register or explain why threats were not added." Output-a's asterisk note explains this, so it passes.

### eval-02: Threat ID format and scoring completeness

**Result: PASS (with one minor data error)**

- All threat IDs follow `[LETTER]-[COMPONENT]-[NNN]` format in both outputs.
- All severity values are integers 1-5, all likelihood values are integers 1-5.
- Risk Score arithmetic verified:
  - output-a: All 12 threats checked, all products correct (e.g., S-OAUTH-001: 4x3=12, T-REDIS-001: 5x4=20).
  - output-b: All 25 threats checked, all products correct (e.g., S-PAY-001: 5x4=20, T-MQ-001: 5x3=15).
- Severity label alignment: Severity 5 threats describe full compromise / data breach / financial loss. Severity 4 threats describe significant exposure / privilege escalation. Severity 3 threats describe limited impact.
- No blank, TBD, or non-numeric scores.

### eval-03: All 4 diagram types present and complete

**Result: PASS**

- **ABD**: Both outputs have ABDs with trust zones as subgraphs, all input components present, protocols and auth labeled on arrows.
  - output-a: 4 zones (External, Edge, App, Data), 6 components + OAuth provider.
  - output-b: 5 zones (External, Edge, AppSvc, Async, Data), all 9 components + Stripe/SendGrid/StripeWH.
- **ADD**: Both have valid Mermaid ADD diagrams with in-place (green/solid) and missing (red/dashed) visual distinction. Connections between attacker, controls, and assets.
- **APD**: output-a has 2 attack paths (Risk Score 20 and 15). output-b has 4 attack paths (Risk Score 20, 15, 15, 15). All cover threats >= Risk Score 10. Color coding present. Unmitigated steps annotated. Cross-reference tables map threat IDs to paths.
- **UTM**: Both have UTM diagrams with ABD zone structure, overlaid attack paths, defense annotations at boundary crossings, legends. output-b shows multi-zone traversal across 3+ zones. Both use thin/muted arrows for data flows and thick/bold arrows for attack paths.

### eval-04: Artifact completeness and cross-referencing

**Result: PASS (with one minor data error)**

- Artifact mapping headers present in both outputs with correct filenames.
- Report structure: Both have Executive Summary, Methodology, UTM narrative sections.
- Workbook structure: All 4 sheet representations present in both outputs.
- All 4 diagram types present in both outputs.
- Cross-reference consistency: Threat IDs are consistent across register, diagrams, and narrative. Risk scores cited in APD descriptions match register values.
- Component consistency: All input components appear in output ABDs. External integrations (Google OAuth, Stripe, SendGrid) appear as expected.
- Every threat has at least one mitigation assigned.
- Minor data error: In output-a's Risk Matrix, T-REDIS-001 appears in two cells (Sev5/Lik3 and Sev5/Lik4). It should only appear in Sev5/Lik4 based on its register scores. This is a cross-reference inconsistency but does not fail the eval's stated criteria (which focus on threat ID consistency, not risk matrix cell accuracy).

### eval-05: Mitigation mapping completeness

**Result: PASS**

- All threats in both outputs have Control Type (from allowed set), Implementation Effort (Low/Medium/High), and Current Status (In Place/Partial/Missing). No blanks or TBDs.
- Mitigation trackers present with required columns (Threat ID, Mitigation, Control Type, Effort, Status, Priority, Owner).
- Every threat ID from the register appears in the mitigation tracker.
- Missing-status threats have specific, actionable mitigations (e.g., "Enable Redis AUTH with strong password," "Implement `stripe.webhooks.constructEvent()` signature verification").
- Prioritized remediation tables present in both executive summaries, ordered P0 -> P1 -> P2.
- Both outputs use at least 2 control types: Preventive (dominant) and Detective (for audit/monitoring). Corrective appears in output-b (automated tenant data purge).
- Detective controls properly used for logging/audit mitigations; Preventive controls used for auth/encryption mitigations.

---

## Overall Reliability Rating

| Dimension | Score |
| --------- | ----- |
| Format Consistency | 5 |
| Instruction Completeness | 4 |
| Quality Gate Coverage | 5 |
| Regression | 4 |
| **Average** | **4.5** |

**Overall Rating: HIGH**

---

## Improvement Recommendations

### Priority 1: Fix Risk Matrix Data Error in output-a

In `examples/output-a.md`, Section 5, the Risk Matrix shows T-REDIS-001 in two cells: Severity 5/Likelihood 3 (showing score 15) and Severity 5/Likelihood 4 (showing score 20). The threat register defines T-REDIS-001 as Severity 5, Likelihood 4, Risk Score 20. It should only appear in the Sev5/Lik4 cell. The Sev5/Lik3 cell should only contain S-REDIS-001 (15).

### Priority 2: Align APD Coverage Threshold Between SKILL.md and Evals

SKILL.md Phase 2 says: "For every Critical and High severity threat, trace the full attack path." This means Severity >= 4. Eval-03 tests for "Risk Score >= 10." These criteria produce different results for Severity 3/Likelihood 4+ threats (e.g., R-APP-001 in output-a has Severity 3, Risk Score 12 -- covered in APD cross-reference but wouldn't qualify under "Critical and High severity"). Recommendation: Update SKILL.md to say "For every threat with Risk Score >= 10 or Severity >= 4" to match the eval criteria and example behavior.

### Priority 3: Update ADD Spec to Match Example Pattern

SKILL.md Section 4A describes the ADD as using "subgraphs to group by STRIDE-PCLV category." Both examples instead group by implementation status (In Place vs Missing). The status-based grouping is more useful for stakeholders. Recommendation: Update the SKILL.md ADD spec to describe the In Place / Missing grouping pattern, with an optional secondary grouping by category for larger threat models.

### Priority 4: Clarify PCLV Threat Register Behavior

SKILL.md does not specify whether active PCLV categories should produce dedicated threat register entries or be mapped to existing STRIDE categories. Output-a has Supply Chain "Active" with zero register entries (flagged with a note). Output-b maps Supply Chain threats under E-SUPPLY-001 (Elevation of Privilege). Recommendation: Add explicit guidance, e.g., "Active PCLV categories should produce at least one threat register entry. If the threat maps naturally to a STRIDE category (e.g., a supply chain attack leading to privilege escalation), use the STRIDE category letter but note the PCLV nexus in the description."

### Priority 5: Add Risk Matrix Accuracy to Evals

No eval explicitly tests that threats appear in the correct Risk Matrix cell based on their Severity and Likelihood values. This is how the data error in output-a went undetected. Recommendation: Add a checklist item to eval-02 or eval-04: "Every threat appears in the correct Risk Matrix cell (row = Severity, column = Likelihood) and the parenthetical score matches the register."

---

## Summary Assessment

The Threat Modeler SKILL.md is a high-quality, comprehensive skill definition. The examples are well-crafted and demonstrate the full output structure across two different system complexities (simple API vs. complex multi-tenant SaaS). The evals are thorough and testable. The few issues found are minor: one data error in a risk matrix, and a couple of SKILL.md/example alignment gaps in diagram grouping strategy and APD coverage thresholds. These are straightforward fixes that would bring this skill to near-perfect consistency.

The examples accurately represent what the SKILL.md would produce in the vast majority of structural and content decisions. A new run against either input, following the SKILL.md faithfully, would produce output structurally indistinguishable from the examples, with the possible exception of the ADD subgraph grouping (category-based per spec vs. status-based per examples).
