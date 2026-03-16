---
name: All 4 diagram types present and complete
description: ABD, ADD, APD, and UTM diagrams are all present with correct structure and content requirements
---

## Test

Verify the presence, structure, and content of all four Mermaid diagram types in both `examples/output-a.md` and `examples/output-b.md`.

## Pass Criteria

### Authorization Boundary Diagram (ABD)

- [ ] output-a.md contains an ABD with valid Mermaid syntax (flowchart or graph declaration)
- [ ] output-a.md ABD contains all input components: API Gateway, Application Server, PostgreSQL, Redis Cache, OAuth2 Provider, End Users
- [ ] output-a.md ABD uses subgraphs to represent trust zones (External, Edge, Application, Data)
- [ ] Each component is assigned to the correct zone (e.g., PostgreSQL in Data zone, nginx in Edge zone)
- [ ] output-b.md ABD contains all 9 system components plus external integrations (Stripe, SendGrid, Stripe Webhooks)
- [ ] output-b.md ABD has 5 trust zones: External, Edge, Application Services, Background/Async, Data
- [ ] Both ABDs have labeled arrows showing protocols and authentication mechanisms on data flows
- [ ] No input component is missing from the ABD

### Attack-Defense Diagram (ADD)

- [ ] output-a.md contains an ADD with valid Mermaid syntax
- [ ] ADD visually distinguishes between **in-place controls** (solid borders, green) and **missing controls** (dashed borders, red)
- [ ] ADD shows connections between threats/attacker and controls, and between controls and protected assets
- [ ] output-b.md ADD contains both in-place and missing control subgroups
- [ ] Missing controls in ADD correspond to threats with Status = "Missing" in the threat register

### Attack Path Diagram (APD)

- [ ] output-a.md contains at least one APD showing a hierarchical attack path
- [ ] APD paths cover threats with Risk Score >= 10
- [ ] Each APD path traces from attacker entry point through intermediate steps to ultimate impact
- [ ] Each APD path lists the threat IDs involved (using the new format)
- [ ] APD nodes are color-coded by severity (red for critical steps, yellow for initial access)
- [ ] Unmitigated steps are annotated or highlighted in each path
- [ ] output-b.md contains at least 3 APD paths (the system is complex enough to warrant multiple paths)
- [ ] A cross-reference table maps threat IDs to APD paths, confirming coverage of threats with Risk Score >= 10

### Unified Threat Model Diagram (UTM)

- [ ] output-a.md contains a UTM diagram with valid Mermaid syntax
- [ ] output-a.md UTM uses the ABD zone structure as the primary organizing principle (trust zones as subgraphs)
- [ ] output-a.md UTM overlays attack paths from the APD onto the zone map
- [ ] output-a.md UTM annotates boundary crossings with defense status (in-place vs missing)
- [ ] output-a.md UTM includes a legend explaining the visual encoding (normal flow, attack path, defense in place, defense missing)
- [ ] output-b.md contains a UTM diagram that is more complex, showing multi-zone attack traversal
- [ ] output-b.md UTM shows attack paths crossing at least 3 different zone boundaries
- [ ] output-b.md UTM highlights unmitigated boundary crossings
- [ ] output-b.md UTM includes a narrative walkthrough explaining the highest-severity attack paths
- [ ] Both UTMs use visual differentiation: thin/muted arrows for normal flows, thick/bold arrows for attack paths, annotation nodes for defenses
