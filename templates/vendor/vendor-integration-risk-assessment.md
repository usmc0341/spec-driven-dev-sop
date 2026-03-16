---
title: Vendor Integration Risk Assessment
owner: "[CUSTOMIZE] Engineering Lead / Architecture Team"
author: "[CUSTOMIZE] Your Name"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Evaluate the technical, security, operational, financial, and contractual risks
  of integrating with a third-party vendor before committing to the integration.
  This assessment must be completed before any vendor SDK, API, or service is
  introduced into the codebase. It informs the build-vs-buy decision, identifies
  mitigations, and establishes exit strategy requirements.
---

# Vendor Integration Risk Assessment

> **When to complete:** Before writing any integration code. Before signing any
> contract. Before introducing any vendor SDK into the dependency tree. This
> assessment is a prerequisite for the architecture decision record (ADR) that
> approves the integration.

---

## 1. Vendor Identification

<!-- [CUSTOMIZE] Fill in the vendor details for the specific integration being assessed. -->

| Field | Value |
|---|---|
| **Vendor Name** | `[CUSTOMIZE]` |
| **Product/Service** | `[CUSTOMIZE]` |
| **Vendor Website** | `[CUSTOMIZE]` |
| **Integration Purpose** | `[CUSTOMIZE]` (What business capability does this vendor provide?) |
| **Alternatives Evaluated** | `[CUSTOMIZE]` (List at least 2 alternatives, including "build in-house") |
| **Why This Vendor** | `[CUSTOMIZE]` (Brief justification for selecting this vendor over alternatives) |
| **Vendor Contact** | `[CUSTOMIZE]` (Sales engineer, support contact) |
| **Assessment Date** | `[CUSTOMIZE]` YYYY-MM-DD |
| **Assessor** | `[CUSTOMIZE]` (Name and role of the person completing this assessment) |
| **Decision Deadline** | `[CUSTOMIZE]` YYYY-MM-DD |

---

## 2. Data Access Assessment

This section evaluates what data the vendor will access, process, or store.

### 2.1 Data Flow

| Question | Answer |
|---|---|
| **What data will be sent to the vendor?** | `[CUSTOMIZE]` (Be specific: user names, email addresses, payment tokens, usage analytics, etc.) |
| **What data will the vendor send back?** | `[CUSTOMIZE]` |
| **What data will the vendor store?** | `[CUSTOMIZE]` (Distinguish between transient processing and persistent storage.) |
| **Is data encrypted in transit?** | `[CUSTOMIZE]` (TLS 1.2+? Mutual TLS? Certificate pinning?) |
| **Is data encrypted at rest (vendor side)?** | `[CUSTOMIZE]` (AES-256? Customer-managed keys? Vendor-managed keys?) |

### 2.2 PII and Sensitive Data

| Data Element | Sent to Vendor | Stored by Vendor | Classification |
|---|---|---|---|
| `[CUSTOMIZE]` (e.g., Email addresses) | Yes / No | Yes / No | PII / Sensitive / Public |
| `[CUSTOMIZE]` (e.g., Payment card numbers) | Yes / No | Yes / No | PCI / PII / Sensitive |
| `[CUSTOMIZE]` (e.g., Health information) | Yes / No | Yes / No | PHI / PII / Sensitive |
| `[CUSTOMIZE]` (e.g., User behavior data) | Yes / No | Yes / No | PII / Internal |

### 2.3 Data Residency

| Question | Answer |
|---|---|
| **Where does the vendor process data?** | `[CUSTOMIZE]` (Country/region, specific data centers if known.) |
| **Where does the vendor store data?** | `[CUSTOMIZE]` |
| **Can data residency be restricted?** | `[CUSTOMIZE]` (Can you require EU-only, US-only, etc.?) |
| **Does data cross international borders?** | `[CUSTOMIZE]` (If yes, what transfer mechanisms are in place? SCCs, adequacy decisions, etc.) |
| **Regulatory implications of residency** | `[CUSTOMIZE]` (GDPR, data sovereignty laws, industry-specific requirements.) |

### 2.4 Sub-Processors

| Question | Answer |
|---|---|
| **Does the vendor use sub-processors?** | `[CUSTOMIZE]` (Other third parties that process your data on the vendor's behalf.) |
| **Who are the sub-processors?** | `[CUSTOMIZE]` (List names and purposes.) |
| **Are you notified of sub-processor changes?** | `[CUSTOMIZE]` (Contractual obligation? Email notification? None?) |
| **Can you object to sub-processor changes?** | `[CUSTOMIZE]` |

---

## 3. Security Posture

### 3.1 Certifications and Audits

| Certification / Audit | Status | Expiry Date | Notes |
|---|---|---|---|
| SOC 2 Type II | `[CUSTOMIZE]` Verified / Pending / Not available | `[CUSTOMIZE]` | `[CUSTOMIZE]` Request the report. |
| ISO 27001 | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| PCI DSS (if handling payment data) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| HIPAA BAA (if handling PHI) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| FedRAMP (if government data) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| Penetration test report | `[CUSTOMIZE]` Available / Not shared | `[CUSTOMIZE]` | Request most recent third-party pentest report. |

### 3.2 Security History

| Question | Answer |
|---|---|
| **Has the vendor had a publicly disclosed data breach in the past 3 years?** | `[CUSTOMIZE]` (If yes, describe the breach, timeline, and remediation.) |
| **Does the vendor have a responsible disclosure / bug bounty program?** | `[CUSTOMIZE]` |
| **Does the vendor publish a security changelog?** | `[CUSTOMIZE]` |

### 3.3 API Authentication and Authorization

| Question | Answer |
|---|---|
| **Authentication method** | `[CUSTOMIZE]` (API key, OAuth 2.0, mutual TLS, SAML, etc.) |
| **Can API keys be scoped (least privilege)?** | `[CUSTOMIZE]` (Read-only keys? Per-resource keys?) |
| **IP allowlisting supported?** | `[CUSTOMIZE]` (Can you restrict API access to your egress IPs?) |
| **Rate limiting** | `[CUSTOMIZE]` (What are the rate limits? Are they per-key, per-account, global?) |
| **Webhook signature verification** | `[CUSTOMIZE]` (If the vendor sends webhooks, how are they authenticated? HMAC? Asymmetric signature?) |
| **Credential rotation** | `[CUSTOMIZE]` (Can keys be rotated without downtime? Is there a rotation API?) |

---

## 4. Availability and Reliability

### 4.1 Vendor SLA

| Parameter | Value |
|---|---|
| **Uptime SLA** | `[CUSTOMIZE]` % (e.g., 99.9%) |
| **SLA measurement method** | `[CUSTOMIZE]` (How does the vendor measure uptime? What counts as downtime?) |
| **SLA remedy** | `[CUSTOMIZE]` (Service credits? SLA is contractual or "best effort"?) |
| **SLA exclusions** | `[CUSTOMIZE]` (Planned maintenance? Force majeure? What is excluded from the uptime calculation?) |

### 4.2 Operational Transparency

| Question | Answer |
|---|---|
| **Public status page** | `[CUSTOMIZE]` (URL. Does it exist? Is it historically accurate?) |
| **Incident notification** | `[CUSTOMIZE]` (Email? Webhook? RSS? How quickly are incidents communicated?) |
| **Historical uptime (past 12 months)** | `[CUSTOMIZE]` (Check the status page history. Note any major outages.) |
| **Maintenance windows** | `[CUSTOMIZE]` (Scheduled? Unscheduled? How much notice?) |

### 4.3 Our Resilience When the Vendor Is Unavailable

This is the most critical availability question: **What happens to our system when
this vendor is down?**

| Scenario | Our Behavior | Acceptable? |
|---|---|---|
| **Vendor API returns 5xx** | `[CUSTOMIZE]` (Circuit breaker trips, fallback behavior, retry with backoff, queue for later, degrade gracefully, fail hard) | `[CUSTOMIZE]` Yes / No |
| **Vendor API is unreachable (network)** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Vendor API is slow (>5x normal latency)** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Vendor API returns unexpected data** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Vendor is down for >1 hour** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Vendor is down for >24 hours** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |

### 4.4 Circuit Breaker Requirements

| Parameter | Value |
|---|---|
| **Circuit breaker implemented?** | Required before production. |
| **Failure threshold to open circuit** | `[CUSTOMIZE]` (e.g., 50% error rate over 60 seconds) |
| **Half-open probe interval** | `[CUSTOMIZE]` (e.g., every 30 seconds) |
| **Fallback behavior when circuit is open** | `[CUSTOMIZE]` (cached data, default response, feature disabled, queue for retry) |
| **Maximum vendor outage before our SLO is impacted** | `[CUSTOMIZE]` (e.g., 15 minutes with circuit breaker and cache, 0 minutes without) |

---

## 5. Cost and Commercial Risk

### 5.1 Current Pricing

| Parameter | Value |
|---|---|
| **Pricing model** | `[CUSTOMIZE]` (Per-request, per-seat, flat monthly, usage-based, hybrid) |
| **Current monthly cost** | `[CUSTOMIZE]` |
| **Rate limits** | `[CUSTOMIZE]` (requests/second, requests/month) |
| **Overage pricing** | `[CUSTOMIZE]` (What happens when you exceed the plan? Hard cutoff? Overage charges? Auto-upgrade?) |
| **Contract term** | `[CUSTOMIZE]` (Month-to-month, annual, multi-year) |
| **Price lock** | `[CUSTOMIZE]` (Is the price locked for the contract term? Can the vendor raise prices mid-contract?) |

### 5.2 Growth Projections

Model the cost at 10x, 100x, and 1000x current usage to identify pricing cliffs
and determine when building in-house becomes more cost-effective.

| Scale Factor | Monthly Request Volume | Monthly Cost | Cost per 1,000 Requests | Notes |
|---|---|---|---|---|
| **Current (1x)** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | Baseline |
| **10x** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` (New pricing tier? Volume discount? Overage charges?) |
| **100x** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` (Enterprise plan? Custom pricing? Cost becomes prohibitive?) |
| **1000x** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` (Build in-house break-even point?) |

### 5.3 Cost Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Vendor raises prices significantly | `[CUSTOMIZE]` | `[CUSTOMIZE]` | Price lock clause in contract. Maintain abstraction layer for portability. |
| Usage spike causes unexpected overage | `[CUSTOMIZE]` | `[CUSTOMIZE]` | Implement client-side rate limiting. Set up cost alerts. |
| Vendor changes pricing model | `[CUSTOMIZE]` | `[CUSTOMIZE]` | Contractual price protection. Exit strategy (Section 6). |
| Vendor is acquired and pricing changes | `[CUSTOMIZE]` | `[CUSTOMIZE]` | Maintain abstraction layer. Document alternatives. |

---

## 6. Exit Strategy

Every vendor integration must have a documented exit strategy before the
integration begins. If you cannot exit a vendor, you are not a customer -- you
are a captive.

### 6.1 Migration Effort

| Question | Answer |
|---|---|
| **Estimated migration effort** | `[CUSTOMIZE]` (person-weeks to migrate to an alternative) |
| **Critical path dependencies** | `[CUSTOMIZE]` (What parts of our system are most tightly coupled to this vendor?) |
| **Data portability** | `[CUSTOMIZE]` (Can we export our data? What format? Is there an export API? How long does export take?) |
| **Vendor-specific data formats** | `[CUSTOMIZE]` (Does the vendor use proprietary formats that require transformation?) |

### 6.2 Abstraction Layer Requirement

| Requirement | Status |
|---|---|
| **Abstraction layer** | Required before production. All vendor interactions must go through an internal interface/adapter, not direct SDK calls scattered throughout the codebase. |
| **Interface definition** | `[CUSTOMIZE]` (Link to the interface definition.) |
| **Implementation** | `[CUSTOMIZE]` (The current vendor is one implementation of the interface. A second implementation -- even a stub -- must exist to prove the abstraction works.) |

**Abstraction layer non-negotiables:**

1. No vendor SDK types in the domain layer. All vendor types are mapped to internal types at the adapter boundary.
2. No vendor-specific configuration in the application layer. Vendor configuration lives in the adapter.
3. The application can run against a mock/stub implementation for testing without any vendor dependency.
4. Switching vendors requires changing only the adapter implementation, not the domain or application layers.

### 6.3 Alternative Vendors

| Alternative | Capability Match | Migration Effort | Cost (Current Scale) | Notes |
|---|---|---|---|---|
| `[CUSTOMIZE]` (Alternative vendor 1) | `[CUSTOMIZE]` % | `[CUSTOMIZE]` weeks | `[CUSTOMIZE]` | |
| `[CUSTOMIZE]` (Alternative vendor 2) | `[CUSTOMIZE]` % | `[CUSTOMIZE]` weeks | `[CUSTOMIZE]` | |
| `[CUSTOMIZE]` (Build in-house) | `[CUSTOMIZE]` % | `[CUSTOMIZE]` weeks | `[CUSTOMIZE]` | |

---

## 7. Contractual Review

### 7.1 Terms of Service

| Question | Answer |
|---|---|
| **ToS reviewed by legal?** | `[CUSTOMIZE]` Yes / No / Pending |
| **Unacceptable clauses identified?** | `[CUSTOMIZE]` (List any problematic clauses.) |
| **Unilateral ToS change clause?** | `[CUSTOMIZE]` (Can the vendor change ToS without consent? What is the notice period?) |
| **Indemnification** | `[CUSTOMIZE]` (Does the vendor indemnify you for data breaches caused by their negligence?) |
| **Limitation of liability** | `[CUSTOMIZE]` (What is the vendor's liability cap? Is it adequate?) |

### 7.2 Data Processing Agreement (DPA)

| Question | Answer |
|---|---|
| **DPA required?** | `[CUSTOMIZE]` (Yes, if the vendor processes personal data on your behalf.) |
| **DPA executed?** | `[CUSTOMIZE]` Yes / No / Pending |
| **DPA covers GDPR requirements?** | `[CUSTOMIZE]` (Sub-processor notification, data breach notification timeline, audit rights, data deletion upon termination.) |
| **DPA covers CCPA/CPRA requirements?** | `[CUSTOMIZE]` (If applicable.) |

### 7.3 Data Deletion Guarantee

| Question | Answer |
|---|---|
| **What happens to our data if we terminate the contract?** | `[CUSTOMIZE]` |
| **Data deletion timeline** | `[CUSTOMIZE]` (How many days after termination is data deleted? 30 days? 90 days?) |
| **Data deletion certification** | `[CUSTOMIZE]` (Will the vendor provide written certification that data has been deleted?) |
| **Data export before deletion** | `[CUSTOMIZE]` (Is there a grace period to export data before deletion?) |
| **Sub-processor data deletion** | `[CUSTOMIZE]` (Is data also deleted from sub-processors?) |

---

## 8. Risk Rating and Decision

### 8.1 Risk Summary

Rate each dimension on a 1-5 scale (1 = low risk, 5 = critical risk).

| Dimension | Rating (1-5) | Key Concern | Mitigation |
|---|---|---|---|
| **Data access** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Security posture** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Availability** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Cost/commercial** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Exit difficulty** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Contractual** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Overall** | `[CUSTOMIZE]` | | |

### 8.2 Risk Thresholds

| Overall Rating | Classification | Required Approval |
|---|---|---|
| 1.0 -- 2.0 | Low risk | Engineering Lead approval. |
| 2.1 -- 3.0 | Moderate risk | Engineering Lead + Architecture review. |
| 3.1 -- 4.0 | High risk | Engineering Lead + Architecture review + VP Engineering approval. |
| 4.1 -- 5.0 | Critical risk | All of the above + Legal review + CTO approval. Integration may be rejected. |

### 8.3 Decision

| Field | Value |
|---|---|
| **Decision** | `[CUSTOMIZE]` Approve / Approve with conditions / Reject |
| **Conditions (if applicable)** | `[CUSTOMIZE]` (e.g., "Approved contingent on abstraction layer implementation and circuit breaker before production.") |
| **Approved By** | `[CUSTOMIZE]` (Name, role, date) |
| **Review Date** | `[CUSTOMIZE]` (When will this assessment be reviewed? Annually or upon material change.) |

<!-- [CUSTOMIZE] Add any organization-specific review requirements or additional risk dimensions. -->

---

## 9. Post-Integration Monitoring

After the integration is approved and deployed, ongoing monitoring is required.

| Monitor | Frequency | Owner |
|---|---|---|
| Vendor uptime vs. SLA | Monthly | `[CUSTOMIZE]` |
| Cost vs. projection | Monthly | `[CUSTOMIZE]` |
| Security certification renewal | Annually | `[CUSTOMIZE]` |
| Sub-processor changes | As notified | `[CUSTOMIZE]` |
| ToS/DPA changes | As notified | `[CUSTOMIZE]` |
| Alternative vendor landscape | Annually | `[CUSTOMIZE]` |
| Abstraction layer integrity (no vendor leak) | Quarterly code review | `[CUSTOMIZE]` |
