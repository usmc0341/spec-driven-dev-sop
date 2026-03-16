---
name: Mitigation mapping completeness
description: Every threat has Control Type, Implementation Effort, and Current Status; missing controls are named specifically; prioritized remediation list in executive summary
---

## Test

Parse the threat register and mitigation tracker in both `examples/output-a.md` and `examples/output-b.md`. Validate mitigation mapping completeness and specificity.

## Pass Criteria

### Mitigation Mapping Columns in Threat Register

- [ ] Every threat in output-a.md has a **Control Type** value from the allowed set: Preventive, Detective, Corrective, Deterrent, Compensating
- [ ] Every threat in output-a.md has an **Implementation Effort** value from: Low, Medium, High
- [ ] Every threat in output-a.md has a **Current Status** value from: In Place, Partial, Planned, Missing
- [ ] Every threat in output-b.md has Control Type, Implementation Effort, and Current Status populated
- [ ] No mitigation mapping fields are blank, "N/A", or "TBD"

### Mitigation Tracker Completeness (Sheet 3 representation)

- [ ] output-a.md contains a Mitigation Tracker section with columns: Threat ID, Mitigation, Control Type, Effort, Status, Priority, Owner
- [ ] output-b.md contains a Mitigation Tracker section with the same columns
- [ ] Every threat ID from the register appears at least once in the mitigation tracker
- [ ] Threats with Status = "Missing" in the register have specific, actionable mitigations listed in the tracker (not generic advice like "improve security")

### Specificity of Missing Controls

- [ ] In output-a.md, every mitigation for a "Missing" status threat names a **specific control** (e.g., "Enable Redis AUTH with strong password" not just "add authentication")
- [ ] In output-b.md, every mitigation for a "Missing" status threat names a specific control
- [ ] Missing controls in the ADD diagram match the missing controls named in the threat register
- [ ] Mitigations reference specific technologies, configurations, or tools where appropriate (e.g., "AWS Secrets Manager", "nginx rate limiting module", "Stripe webhook signature verification")

### Prioritized Remediation in Executive Summary

- [ ] output-a.md Executive Summary contains a prioritized remediation table
- [ ] output-b.md Executive Summary contains a prioritized remediation table
- [ ] Remediation items are ordered by priority (P0 before P1 before P2)
- [ ] Each remediation item includes: Action, Control Type, Effort, and Impact
- [ ] P0 items correspond to threats with the highest risk scores or Status = "Missing" on critical boundaries
- [ ] The remediation list covers all "Missing" controls identified in the threat register (no missing control is omitted from the remediation plan)

### Control Type Distribution

- [ ] Both outputs use at least 2 different Control Types across their mitigations (not all Preventive)
- [ ] Detective controls are used for logging/monitoring/audit-related mitigations
- [ ] Preventive controls are used for authentication, encryption, and access control mitigations
