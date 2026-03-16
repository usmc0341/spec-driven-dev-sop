# Threat Modeler

## When to Use

- During system design, when the architecture is being defined or significantly changed.
- When adding new trust boundaries or external integrations to an existing system.
- At security gate checklists as part of the development lifecycle.
- When `threat-model-requirements.md` update triggers are reached.
- When a user requests "generate a threat model" or "run STRIDE analysis."

## What to Provide as Input

- **System name and description** — A one-paragraph summary of what the system does.
- **Component list** — Each component and its role in the system.
- **Trust boundaries** — Where data crosses between security domains and what authentication mechanism protects each crossing.
- **External integrations** — Third-party services, APIs, or systems the application communicates with, along with their auth mechanism (OAuth2, API key, mTLS, etc.).
- **Data classification** — The classification level of the most sensitive data the system handles.
- **Existing security controls** — Controls already in place, or "none" if this is a greenfield system.

## How to Interpret Output

- **Start with the executive summary** (`executive-summary.md`) for a high-level picture of the system's risk posture, total threat count by severity, top 3 critical risks, and prioritized remediation action items.
- **Drill into the threat register** (`threat-register.csv`) for specifics on each identified threat, including severity, likelihood, risk score, mitigation status, and ownership.
- **Use the diagrams for stakeholder communication:**
  - `ABD.mmd` — Shows the system architecture with security zones and trust boundaries.
  - `ADD.mmd` — Shows which threats have controls in place (solid lines) and which are missing controls (dashed lines).
  - `APD.mmd` — Shows the highest-risk attack paths from entry point to impact.
- **The combined document** (`threat-model.md`) embeds all artifacts into a single reviewable document.

## What to Do With Failures

- Address missing controls starting with the highest risk scores (severity x likelihood).
- For each missing control, the threat register names the specific control needed — implement that control, do not substitute generic security advice.
- After implementing mitigations, re-run the threat modeler to update the threat register and verify that control statuses have moved from "Missing" to "In Place" or "Partial."
- Threats with risk score >= 10 should be prioritized for immediate remediation.

## Common Edge Cases

- **Greenfield systems with no existing controls** — Will have many "Missing" entries in the Control Status column. This is expected and reflects the current state accurately. Use the prioritized remediation list in the executive summary to plan which controls to implement first.
- **Complex systems with many subsystems** — May need multiple threat model passes, one per subsystem or bounded context, rather than a single monolithic model. Split by trust boundary or deployment unit if the single model becomes unwieldy.
- **Systems with unusual auth mechanisms** — If the system uses a non-standard authentication or authorization mechanism, describe it explicitly in the input so it can be properly assessed.
- **Rapidly evolving architectures** — Threat models are point-in-time snapshots. Re-run the modeler when significant architectural changes occur, not just at scheduled security gates.
