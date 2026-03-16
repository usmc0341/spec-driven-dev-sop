# Architecture Decision Record Index

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | ADR Index                                                    |
| **Owner**     | Engineering Lead                                             |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Active                                                       |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Single source of truth for all Architecture Decision Records. Every ADR is listed here with its current status so engineers can quickly discover past decisions, understand what is active, and trace the evolution of the system's architecture. |

---

## Policy

1. **Every architecture-impacting change MUST reference an ADR before merge.** If a pull request introduces, modifies, or removes a pattern that affects system boundaries, data flow, API contracts, infrastructure topology, security posture, or technology selection, it must link to an existing ADR or include a new one.

2. **The index is the canonical registry.** An ADR does not officially exist until it appears in this table. Add the entry in the same pull request that introduces the ADR file.

3. **Status updates happen in both places.** When an ADR's status changes (e.g., Accepted to Superseded), update the ADR file *and* this index in the same commit.

4. **Sequential numbering is mandatory.** Use the next available integer. Never reuse a number, even if the ADR was rejected or deprecated. Gaps in the sequence are acceptable and expected.

5. **Ownership.** The Engineering Lead (or designated Architecture Owner) is responsible for reviewing this index monthly to ensure it is accurate and that no orphaned ADRs exist.

---

## How to Keep This Index Current

- **Adding a new ADR:** Append a row to the table below. Fill in all columns. Set Status to `Proposed`. Merge the index update in the same PR as the ADR file.
- **Accepting an ADR:** Change Status from `Proposed` to `Accepted`. Update the Date column to the acceptance date.
- **Superseding an ADR:** Change the old ADR's Status to `Superseded by ADR-NNN`. Add the new ADR as a separate row.
- **Deprecating an ADR:** Change Status to `Deprecated`. Add a note in the Summary column indicating why (e.g., "Feature removed in v4.0").
- **Monthly audit:** The Architecture Owner reviews the index for accuracy. Confirm that every file in `templates/adr/` (or your live ADR directory) has a corresponding row and that statuses match the file headers.

---

## ADR Registry

| ADR ID   | Title                                      | Status                      | Date       | Summary                                                                 |
|----------|--------------------------------------------|-----------------------------|------------|-------------------------------------------------------------------------|
| ADR-000  | ADR Template                               | Template                    | 2026-03-16 | Canonical template for all future ADRs. Not a real decision.            |
| [CUSTOMIZE] ADR-001 | [CUSTOMIZE] [Short descriptive title] | [CUSTOMIZE] Proposed        | YYYY-MM-DD | [CUSTOMIZE] One-sentence summary of the decision and its primary driver.|
| [CUSTOMIZE] ADR-002 | [CUSTOMIZE] [Short descriptive title] | [CUSTOMIZE] Proposed        | YYYY-MM-DD | [CUSTOMIZE] One-sentence summary of the decision and its primary driver.|
| [CUSTOMIZE] ADR-003 | [CUSTOMIZE] [Short descriptive title] | [CUSTOMIZE] Proposed        | YYYY-MM-DD | [CUSTOMIZE] One-sentence summary of the decision and its primary driver.|

---

## Status Legend

| Status                    | Meaning                                                                                  |
|---------------------------|------------------------------------------------------------------------------------------|
| **Proposed**              | Under discussion. Not yet binding. Open for feedback.                                    |
| **Accepted**              | Approved by required reviewers. Binding on the codebase until superseded or deprecated.  |
| **Superseded by ADR-NNN** | Replaced by a newer decision. The superseding ADR contains the current guidance.         |
| **Deprecated**            | No longer relevant (e.g., feature removed, service decommissioned). Retained for history.|
| **Rejected**              | Evaluated and explicitly declined. Retained so the team does not re-litigate.            |

---

## Governance Thresholds

Not every change needs an ADR. Use the following guide to determine when one is required.

| Change Type                                  | ADR Required? | Rationale                                                    |
|----------------------------------------------|---------------|--------------------------------------------------------------|
| New service or major component               | Yes           | Affects system boundaries, deployment, and on-call.          |
| New external dependency or vendor integration | Yes           | Introduces coupling, cost, and security surface.             |
| Database technology or schema strategy change | Yes           | Data model changes are expensive to reverse.                 |
| API contract breaking change                 | Yes           | Impacts downstream consumers; needs migration plan.          |
| Authentication/authorization model change    | Yes           | Security-critical; requires security reviewer sign-off.      |
| Infrastructure topology change (e.g., multi-region) | Yes    | Affects latency, cost, disaster recovery, and compliance.    |
| Switching programming language or framework  | Yes           | Affects hiring, onboarding, tooling, and maintenance burden. |
| Feature flag or config change                | No            | Operational, not architectural. Standard PR process applies. |
| Bug fix within existing patterns             | No            | No architectural impact. Standard PR process applies.        |
| Dependency version bump (non-breaking)       | No            | Routine maintenance. Standard PR process applies.            |
| Internal refactor preserving contracts       | Maybe         | Only if the refactor changes module boundaries or data flow. |

---

## Quick Reference: Filing a New ADR

```bash
# 1. Determine the next ADR number
NEXT_ID=$(ls templates/adr/ADR-*.md | grep -oP 'ADR-\K\d+' | sort -n | tail -1)
NEXT_ID=$(printf "%03d" $((10#$NEXT_ID + 1)))

# 2. Copy the template
cp templates/adr/ADR-000-template.md templates/adr/ADR-${NEXT_ID}-short-slug.md

# 3. Edit the new file, fill in all sections, set Status to Proposed

# 4. Add an entry to this index

# 5. Open a PR that includes both the ADR file and the updated index
```

---

## Revision History

| Version | Date       | Author      | Changes                          |
|---------|------------|-------------|----------------------------------|
| 1.0     | 2026-03-16 | [CUSTOMIZE] | Initial index created            |
