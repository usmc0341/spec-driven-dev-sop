---
name: All STRIDE categories represented and PCLV explicitly assessed
description: All six STRIDE categories have threat register entries; all four PCLV categories are explicitly addressed (activated or dismissed with rationale)
---

## Test

Parse the threat register tables and STRIDE-PCLV category activation sections in both `examples/output-a.md` and `examples/output-b.md`.

## Pass Criteria

### STRIDE Coverage (both outputs)

- [ ] output-a.md threat register contains at least one threat for **Spoofing** (S-* threat IDs)
- [ ] output-a.md threat register contains at least one threat for **Tampering** (T-* threat IDs)
- [ ] output-a.md threat register contains at least one threat for **Repudiation** (R-* threat IDs)
- [ ] output-a.md threat register contains at least one threat for **Information Disclosure** (I-* threat IDs)
- [ ] output-a.md threat register contains at least one threat for **Denial of Service** (D-* threat IDs)
- [ ] output-a.md threat register contains at least one threat for **Elevation of Privilege** (E-* threat IDs)
- [ ] output-b.md threat register contains at least one threat for each of the six STRIDE categories
- [ ] No STRIDE category is mentioned only in prose without a corresponding threat register entry

### PCLV Explicit Assessment (both outputs)

- [ ] output-a.md has a STRIDE-PCLV Category Activation section (or equivalent) that lists all four PCLV categories: Physical Compromise (P), Supply Chain (C), Lifecycle Persistence (L), Reverse Engineering / IP Violation (V)
- [ ] Each PCLV category in output-a.md is explicitly marked as **Activated**, **Dismissed**, **Flagged**, or **Low** with a written rationale explaining why
- [ ] output-b.md has a STRIDE-PCLV Category Activation section listing all four PCLV categories
- [ ] Each PCLV category in output-b.md has an explicit status and written rationale
- [ ] Dismissed categories include a specific reason (not just "N/A" or blank)
- [ ] Active/Flagged PCLV categories reference specific threats in the register or explain why threats were not added (e.g., covered under existing STRIDE entries)

### STRIDE-PCLV Summary Sheet (both outputs)

- [ ] output-a.md includes a STRIDE-PCLV Summary section (representing Sheet 4 of the workbook) with one row per active category
- [ ] output-b.md includes a STRIDE-PCLV Summary section with one row per active category
- [ ] Summary table includes columns: Category, Total Threats, Critical, High, Medium, Low, Info, Top Threat, Top Mitigation
