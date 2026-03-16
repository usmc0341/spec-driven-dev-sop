---
title: "Threat Model Requirements"
owner: "[CUSTOMIZE] Engineering Lead / Security Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the threat modeling framework, required outputs, severity scoring
  methodology, and review triggers that every project must follow. A threat
  model identifies what can go wrong before it goes wrong, enabling the team
  to build defenses into the design rather than bolting them on after a breach.
---

# Threat Model Requirements

> **Scope:** Every system that processes, stores, or transmits data in a
> non-local environment. The threat model must be completed before the first
> production deployment and updated throughout the project's lifecycle.

---

## 1. Framework: STRIDE-PCLV

This organization uses the **STRIDE-PCLV** framework, an extension of
Microsoft's STRIDE model that adds supply chain, lifecycle persistence,
and reverse engineering categories relevant to modern software systems.

### 1.1 Full Category Definitions

| ID | Category               | Question it answers                                    |
|----|------------------------|--------------------------------------------------------|
| S  | **Spoofing**           | Can an attacker impersonate a legitimate user, service, or component? |
| T  | **Tampering**          | Can an attacker modify data in transit, at rest, or in processing? |
| R  | **Repudiation**        | Can an actor deny performing an action because the system lacks audit evidence? |
| I  | **Information Disclosure** | Can an attacker access data they are not authorized to see? |
| D  | **Denial of Service**  | Can an attacker degrade or prevent legitimate access to the system? |
| E  | **Elevation of Privilege** | Can an attacker gain higher permissions than intended? |
| P  | **Physical Compromise** | Can physical access to hardware or facilities compromise the system? |
| C  | **Supply Chain**       | Can a compromised dependency, build tool, or CI/CD pipeline inject malicious code? |
| L  | **Lifecycle Persistence** | Can an attacker establish persistence that survives deployment, restart, or key rotation? |
| V  | **Reverse Engineering** | Can an attacker extract secrets, algorithms, or business logic from client-side artifacts? |

### 1.2 Active Categories

For most software projects (web services, APIs, background workers), the
following categories are **active** and must be modeled:

| Category               | Active? | Rationale                                       |
|------------------------|:-------:|-------------------------------------------------|
| Spoofing (S)           | Yes     | All systems have authentication surfaces         |
| Tampering (T)          | Yes     | All systems transmit and store data              |
| Repudiation (R)        | Yes     | All systems need audit trails                    |
| Information Disclosure (I) | Yes | All systems handle some level of sensitive data  |
| Denial of Service (D)  | Yes     | All public-facing systems are DoS targets        |
| Elevation of Privilege (E) | Yes | All systems with role-based access need privilege boundaries |
| Physical Compromise (P)| Conditional | Active only for on-premises deployments or hardware-managed keys |
| Supply Chain (C)       | Yes     | All systems have third-party dependencies        |
| Lifecycle Persistence (L) | Conditional | Active for systems with long-lived sessions, stored credentials, or background workers |
| Reverse Engineering (V)| Conditional | Active for systems with client-side code (SPAs, mobile apps, desktop apps) |

> **[CUSTOMIZE]** During project bootstrap, review this table and mark which
> conditional categories are active for your specific system.

---

## 2. What Must Be Modeled

Every element in the following categories **must** appear in the threat model
with at least one identified threat and mitigation.

### 2.1 Trust Boundaries

A trust boundary exists wherever the trust level of data or the identity of the
caller changes. Every trust boundary must be explicitly drawn on the
Authorization Boundary Diagram (Section 3.1).

**Common trust boundaries:**

| Boundary                                      | Example                                     |
|-----------------------------------------------|---------------------------------------------|
| Internet → API Gateway                        | Public traffic entering the system           |
| API Gateway → Backend Service                 | After TLS termination and initial auth       |
| Backend Service → Database                    | Application code accessing persistent storage |
| Backend Service → External API                | Outbound calls to third-party services       |
| Backend Service → Message Broker              | Publishing events to async processing        |
| Message Consumer → Database                   | Background worker writing processing results |
| Admin Interface → Backend Service             | Elevated privilege path                      |
| CI/CD Pipeline → Deployment Target            | Code and configuration delivery              |
| Developer Workstation → Source Repository     | Code contribution path                       |

### 2.2 External Integrations

Every external service or API that the system communicates with must be modeled:

- What data is sent to the external service?
- What data is received from the external service?
- How is the external service authenticated?
- What happens when the external service is compromised?
- What happens when the external service is unavailable?
- Can the external service's responses be tampered with in transit?

### 2.3 Authentication Surfaces

Every path through which a user or system authenticates must be modeled:

- User login (username/password, SSO, social login).
- API key authentication.
- Token refresh flows.
- Service-to-service authentication (mTLS, service account tokens).
- Webhook signature verification.
- Password reset and account recovery flows.
- MFA enrollment and verification.

### 2.4 Data Stores

Every persistent data store must be modeled:

- What sensitive data does it contain?
- Who can read from it? Who can write to it?
- Is the data encrypted at rest?
- How are backups protected?
- What happens if the data is leaked?
- What is the data retention policy?

### 2.5 Background Processes

Every background process (scheduled jobs, queue consumers, cron tasks) must be
modeled:

- What permissions does the background process run with?
- Can a malicious message in the queue cause the worker to perform unauthorized
  actions?
- How does the background process authenticate to downstream services?
- What happens if the background process crashes and restarts?
- Can the background process be triggered by an external actor?

---

## 3. Required Outputs

The threat model must produce the following four artifacts. All artifacts are
stored in the project's `docs/security/` directory and committed to version
control.

### 3.1 Authorization Boundary Diagram (ABD)

**Purpose:** Visually document the system's trust zones, trust boundaries, and
data flows.

**Requirements:**
- Every component (service, database, external API, message broker, client
  application) appears as a labeled box.
- Components are grouped into trust zones (e.g., "Public Internet," "DMZ,"
  "Internal Network," "Data Layer").
- Trust boundaries are drawn as dashed lines between zones.
- Data flows are drawn as labeled arrows showing the direction and type of data
  (e.g., "Auth token," "Invoice data," "Webhook payload").
- Each data flow arrow is annotated with the transport security mechanism (TLS,
  mTLS, HMAC signature).

**Format:** Mermaid diagram, draw.io export, or ASCII diagram committed to the
repository. The diagram must be renderable in a Markdown viewer.

**Example structure (Mermaid):**

```mermaid
graph TB
    subgraph "Public Internet"
        Client[Web Client / Mobile App]
        ExtAPI[Third-Party API]
    end

    subgraph "DMZ"
        GW[API Gateway<br/>TLS Termination<br/>Rate Limiting]
    end

    subgraph "Internal Network"
        SvcA[Service A<br/>Business Logic]
        SvcB[Service B<br/>Background Workers]
        MQ[Message Broker]
    end

    subgraph "Data Layer"
        DB[(Primary Database<br/>Encrypted at Rest)]
        Cache[(Redis Cache)]
    end

    Client -->|"HTTPS / JWT"| GW
    GW -->|"mTLS"| SvcA
    SvcA -->|"TLS"| DB
    SvcA -->|"TLS"| MQ
    MQ -->|"TLS"| SvcB
    SvcB -->|"TLS"| DB
    SvcA -->|"HTTPS / API Key"| ExtAPI
    ExtAPI -->|"HTTPS / Webhook Signature"| GW
```

### 3.2 Attack-Defense Diagram (ADD)

**Purpose:** Map each identified threat to its corresponding defensive control
and highlight gaps where no control exists.

**Format:** Table with the following columns:

| Threat ID | STRIDE Category | Threat Description | Target Component | Defensive Control | Control Status | Gap? |
|-----------|:---------------:|--------------------|--------------------|-------------------|:--------------:|:----:|
| T-001     | S               | Attacker forges JWT to impersonate user | API Gateway | JWT signature validation with RS256, issuer/audience checks | Implemented | No |
| T-002     | S               | Attacker uses leaked API key | API Gateway | API key rotation policy, key scoping, anomaly detection | Partial — anomaly detection not yet implemented | Yes |
| T-003     | T               | Attacker modifies invoice amount in transit | API Gateway → Service A | TLS 1.3 on all internal traffic | Implemented | No |
| T-004     | I               | Cross-tenant data leakage via unscoped query | Service A → Database | Row-level access scoping on all queries | Implemented | No |
| T-005     | D               | Volumetric DDoS on public endpoints | API Gateway | Rate limiting, CDN-level DDoS protection | Implemented | No |
| T-006     | E               | Regular user accesses admin endpoint | Service A | Role-based access control, admin scope verification | Implemented | No |
| T-007     | C               | Compromised npm package in dependency tree | CI/CD Pipeline | Dependency scanning, lockfile pinning, integrity checks | Implemented | No |
| T-008     | R               | Admin deletes audit log entries | Audit Service | Append-only audit log, separate write permissions | Implemented | No |

> **[CUSTOMIZE]** This table is an example. Populate with your project's actual
> threats during the threat modeling session.

### 3.3 Attack Path Diagram (APD)

**Purpose:** Document the critical and high-severity attack paths — sequences
of exploits that chain together to achieve a significant impact.

**Requirements:**
- Each attack path shows the steps an attacker would take, from initial access
  to impact.
- Each step references a threat from the threat register.
- Each path has a combined risk score.
- Paths with a risk score >= 15 (Critical) or >= 10 (High) must have documented
  mitigations that break the chain at one or more steps.

**Example:**

```
Attack Path: Cross-Tenant Data Exfiltration
Risk Score: 20 (Severity 5 × Likelihood 4)

Step 1: Attacker creates legitimate account (T-010)
    │   Control: Account creation requires email verification ✓
    ▼
Step 2: Attacker discovers IDOR vulnerability in /api/v1/invoices/{id} (T-004)
    │   Control: Row-level access scoping enforces tenant isolation ✓
    │   Control: ID format uses UUIDs, not sequential integers ✓
    ▼
Step 3: Attacker enumerates resource IDs (T-011)
    │   Control: Rate limiting on API endpoints ✓
    │   Control: Anomaly detection on unusual access patterns ⚠ (planned)
    ▼
Step 4: Attacker accesses other tenant's data (T-004)
    │   Control: Authorization check verifies actor belongs to resource's org ✓
    ▼
Impact: Unauthorized access to confidential business data

Chain broken at: Step 2 (row-level scoping) and Step 4 (authorization check)
Residual risk: Low — requires bypassing both controls simultaneously
```

### 3.4 Threat Register

**Purpose:** The authoritative list of all identified threats with their
severity, likelihood, risk score, mitigation status, and owner.

**Required fields:**

| Field              | Description                                              |
|--------------------|----------------------------------------------------------|
| Threat ID          | Unique identifier (T-001, T-002, etc.)                   |
| STRIDE Category    | S, T, R, I, D, E, P, C, L, or V                         |
| Title              | One-line description of the threat                       |
| Description        | Detailed explanation of the threat scenario              |
| Target             | The component or boundary being threatened               |
| Severity           | 1-5 scale (see Section 4)                                |
| Likelihood         | 1-5 scale (see Section 4)                                |
| Risk Score         | Severity × Likelihood                                    |
| Risk Level         | Critical (>=15), High (10-14), Medium (5-9), Low (1-4)   |
| Mitigation         | Description of the defensive control                     |
| Mitigation Status  | Not Started / In Progress / Implemented / Verified       |
| Owner              | Person or team responsible for the mitigation            |
| Verification       | How the mitigation is tested (test name, CI check, etc.) |
| Last reviewed      | Date of the most recent review                           |

---

## 4. Severity Scoring

### 4.1 Risk Calculation

```
Risk Score = Severity (1–5) × Likelihood (1–5)
```

### 4.2 Severity Scale

| Score | Label      | Definition                                                   |
|:-----:|------------|--------------------------------------------------------------|
| 5     | Critical   | Complete system compromise, mass data breach, financial loss exceeding $100K, regulatory violation with fines |
| 4     | High       | Significant data exposure (PII of >100 users), major service outage (>4 hours), financial loss $10K–$100K |
| 3     | Medium     | Limited data exposure (PII of <100 users), partial service degradation, financial loss $1K–$10K |
| 2     | Low        | Internal information disclosure (non-PII), minor service inconvenience, financial loss <$1K |
| 1     | Minimal    | Theoretical vulnerability with no practical exploit path, cosmetic impact only |

### 4.3 Likelihood Scale

| Score | Label       | Definition                                                  |
|:-----:|-------------|-------------------------------------------------------------|
| 5     | Almost certain | Exploit is publicly known and trivially executable. No skill required. Automated tools exist. |
| 4     | Likely      | Exploit requires moderate skill but is well-documented. Attack surface is exposed to the internet. |
| 3     | Possible    | Exploit requires specific conditions or insider knowledge. Attack surface is partially exposed. |
| 2     | Unlikely    | Exploit requires chaining multiple vulnerabilities or significant insider access. |
| 1     | Rare        | Exploit is theoretical, requires physical access or nation-state resources. |

### 4.4 Risk Levels

| Risk Score | Risk Level | Response requirement                                    |
|:----------:|:----------:|---------------------------------------------------------|
| 15–25      | Critical   | Must be mitigated before production deployment. Blocks release. |
| 10–14      | High       | Must be mitigated before production deployment or documented in exceptions register with compensating controls. |
| 5–9        | Medium     | Must be mitigated within the current development cycle. May ship with documented acceptance of risk. |
| 1–4        | Low        | Track in threat register. Mitigate as resources allow. No deployment block. |

---

## 5. Update Triggers

The threat model **must** be reviewed and updated when any of the following
occur. The update must be committed to the repository and reviewed by at least
one other engineer before the triggering change is deployed.

| Trigger                                        | Required action                              |
|------------------------------------------------|----------------------------------------------|
| New external integration added                 | Model the integration's trust boundary, data flows, and failure modes. Add threats to register. |
| New authentication surface added               | Model all authentication flows. Add spoofing and elevation-of-privilege threats. |
| New trust boundary introduced                  | Update ABD. Model data crossing the boundary. Add relevant threats. |
| Significant architecture change                | Review all four artifacts. Update or re-draw as needed. |
| Critical threat added to register (score >=15) | Immediate review. Mitigation plan required before next deployment. |
| Security incident occurs                       | Post-incident review updates the threat model with the actual attack path. New mitigations documented. |
| New data classification tier introduced        | Review data store models. Update encryption and access requirements. |
| Major dependency added or replaced             | Review supply chain (C) threats. Update if the new dependency changes the attack surface. |
| Quarterly review cycle                         | Review all Critical and High threats. Verify mitigation status is accurate. Verify no new gaps. |

---

## 6. Threat Model Review Process

### 6.1 Before Production Deployment

The following must be true before any production deployment:

- [ ] All four artifacts (ABD, ADD, APD, Threat Register) exist and are current.
- [ ] All Critical-risk threats (score >= 15) have Implemented or Verified mitigations.
- [ ] All High-risk threats (score >= 10) have Implemented mitigations or are documented
      in the exceptions register with approved compensating controls.
- [ ] At least one engineer other than the author has reviewed the threat model.
- [ ] The threat model reflects all trust boundaries, external integrations,
      authentication surfaces, data stores, and background processes in the
      current architecture.

### 6.2 Review Cadence

| Review type         | Frequency                  | Participants                          |
|---------------------|----------------------------|---------------------------------------|
| Full review         | Quarterly                  | Engineering lead + security lead + 1 domain engineer |
| Trigger-based update | As needed (see Section 5) | Author + 1 reviewer                  |
| Post-incident update | Within 5 business days of SEV-1/2 | Incident team + security lead   |

### 6.3 Approval

Threat model changes are approved through the standard pull request process.
The reviewer must verify:

- All new trust boundaries are diagrammed.
- All new threats have severity and likelihood scores.
- All Critical and High threats have mitigations.
- Mitigations reference specific controls (not vague statements like "we will
  add security").
- Verification methods are defined for each mitigation.

---

## 7. References

- [Security Requirements](./security-requirements.md)
- [Secure Coding Standards](./secure-coding-standards.md)
- [Exceptions Register Template](./exceptions-register-template.md)
- [Incident Response Template](./incident-response-template.md)
- [Coding Standards](../coding/coding-standards.md)
