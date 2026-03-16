---
name: Threat ID format and scoring completeness
description: All threat IDs follow [CATEGORY_LETTER]-[COMPONENT_SHORT]-[NUMBER] format; every threat has complete and correct severity scoring
---

## Test

Parse every threat register entry in both `examples/output-a.md` and `examples/output-b.md`. Validate ID format and scoring arithmetic.

## Pass Criteria

### Threat ID Format

- [ ] Every threat ID in output-a.md follows the format `[CATEGORY_LETTER]-[COMPONENT_SHORT]-[NUMBER]` (e.g., `S-API-001`, `T-REDIS-001`, `R-APP-001`)
- [ ] Every threat ID in output-b.md follows the same format
- [ ] The category letter prefix matches the STRIDE-PCLV category column (S for Spoofing, T for Tampering, R for Repudiation, I for Information Disclosure, D for Denial of Service, E for Elevation of Privilege)
- [ ] The component short name is recognizable and maps to a system component from the input
- [ ] The number suffix is zero-padded to 3 digits (e.g., `001`, `002`)
- [ ] No threat IDs use the old `T-XX` format (e.g., `T-01`, `T-02`)

### Severity Scoring

- [ ] Every threat in output-a.md has a **Severity** value that is an integer from 1 to 5
- [ ] Every threat in output-a.md has a **Likelihood** value that is an integer from 1 to 5
- [ ] Every threat in output-a.md has a **Risk Score** value populated
- [ ] Every threat in output-b.md has Severity (1-5), Likelihood (1-5), and Risk Score populated
- [ ] No scores are left blank, marked TBD, or contain non-numeric values

### Risk Score Arithmetic

- [ ] For every threat in output-a.md: Risk Score = Severity x Likelihood (exact product)
- [ ] For every threat in output-b.md: Risk Score = Severity x Likelihood (exact product)
- [ ] Risk Score range is 1-25 for all entries

### Severity Label Alignment

- [ ] Threats with Severity 5 are described with Critical-level impacts (full compromise, data breach at scale, safety)
- [ ] Threats with Severity 4 are described with High-level impacts (significant exposure, privilege escalation, service-wide DoS)
- [ ] Threats with Severity 1-3 have proportionally less severe descriptions
