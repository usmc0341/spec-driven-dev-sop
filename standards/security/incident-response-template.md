---
title: "Incident Response Template"
owner: "[CUSTOMIZE] Security Lead / Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Provide a repeatable, structured process for responding to security incidents
  and major operational failures. This template defines the incident lifecycle,
  severity model, immediate action checklist, recovery procedures, and
  post-incident review requirements. When an incident occurs, copy this template,
  fill in the details, and follow the process.
---

# Incident Response Template

> **Scope:** All security incidents, data breaches, major service outages, and
> operational failures that affect production systems or customer data. This
> template applies to every team that operates a production service.

---

## 1. Incident Metadata

> Fill in this section immediately when the incident is declared.

| Field                  | Value                                              |
|------------------------|----------------------------------------------------|
| **Incident ID**        | INC-YYYY-NNN (e.g., INC-2026-001)                 |
| **Title**              | [Brief, descriptive title]                         |
| **Severity**           | SEV-1 / SEV-2 / SEV-3 (see Section 2)             |
| **Status**             | Investigating / Mitigated / Resolved / Closed      |
| **Incident Commander** | [Name, Role]                                       |
| **Detection Time**     | YYYY-MM-DD HH:MM UTC                               |
| **Declaration Time**   | YYYY-MM-DD HH:MM UTC                               |
| **Mitigation Time**    | YYYY-MM-DD HH:MM UTC                               |
| **Resolution Time**    | YYYY-MM-DD HH:MM UTC                               |
| **Duration**           | [Detection to Resolution]                          |
| **Affected Services**  | [List of affected services]                        |
| **Affected Users**     | [Estimated count and description]                  |
| **Data Impact**        | None / Read access / Modification / Exfiltration / Destruction |
| **Root Cause**         | [One sentence — filled after analysis]             |
| **Related Tickets**    | [Links to follow-up tickets]                       |

---

## 2. Severity Model

### 2.1 SEV-1: Critical

**Definition:** Active exploitation, widespread service outage, or confirmed
data integrity compromise affecting production systems or customer data.

**Characteristics (any one qualifies):**
- Active exploitation of a vulnerability by an external or internal attacker.
- Complete loss of a production service affecting all or most users.
- Confirmed unauthorized access to, modification of, or exfiltration of
  customer data or PII.
- Compromise of authentication infrastructure (token signing keys, identity
  provider, certificate authority).
- Loss of audit trail integrity (audit logs deleted, modified, or unavailable).
- Ransomware or destructive malware detected on production systems.

**Response requirements:**
- Incident commander assigned within 15 minutes of detection.
- All-hands response from the affected team.
- Stakeholder notification within 30 minutes.
- Executive notification within 1 hour.
- External notification (customers, regulators) per legal requirements.
- Updates every 30 minutes until mitigated.
- Post-incident review within 5 business days.

### 2.2 SEV-2: Major

**Definition:** Major service degradation or high-risk vulnerability without
confirmed active exploitation.

**Characteristics (any one qualifies):**
- Partial service outage affecting a significant subset of users (>10%).
- High-risk vulnerability discovered in production (CVSS >= 7.0) with a
  known exploit but no evidence of exploitation.
- Unauthorized access attempt detected (blocked by controls but indicating
  targeted activity).
- Significant performance degradation (>5x normal response times) lasting
  more than 15 minutes.
- Background job processing halted, causing data pipeline delays > 1 hour.
- Third-party dependency outage affecting critical functionality.

**Response requirements:**
- Incident commander assigned within 30 minutes.
- Affected team responds within 1 hour.
- Stakeholder notification within 2 hours.
- Updates every 1 hour until mitigated.
- Post-incident review within 5 business days.

### 2.3 SEV-3: Minor

**Definition:** Contained issue with limited impact and a known workaround.

**Characteristics (any one qualifies):**
- Single-user or single-endpoint degradation.
- Low-risk vulnerability discovered (CVSS < 7.0) with no known exploit.
- Non-critical background job failure with manual workaround available.
- Configuration error affecting a non-production environment.
- Rate limit or quota issue affecting a single client.

**Response requirements:**
- Owner assigned within 4 hours.
- Resolution within 1 business day.
- No executive notification required.
- Post-incident review optional (recommended for recurring SEV-3s).

---

## 3. Incident Lifecycle

### Phase 1: Preparation (Before Incidents Occur)

This phase is ongoing and ensures the team is ready to respond when an
incident occurs.

**Standing requirements:**

- [ ] Incident response runbooks exist for all Critical and High severity
      alert conditions.
- [ ] On-call rotation is current and covers all production services.
- [ ] Communication channels are established and tested (incident Slack
      channel, bridge call number, escalation contacts).
- [ ] All engineers have access to production logs, metrics, and dashboards
      needed for investigation.
- [ ] Secret rotation procedures are documented and tested.
- [ ] Backup restoration procedures are documented and tested quarterly.
- [ ] Contact list for external parties (cloud provider support, security
      vendors, legal counsel) is current.

### Phase 2: Detection and Analysis

**Objective:** Confirm the incident, assess severity, and establish the
investigation.

**Immediate actions (first 15 minutes):**

- [ ] **Confirm the incident.** Verify the alert is not a false positive.
      Check multiple data sources (logs, metrics, dashboards, customer reports).
- [ ] **Assess severity.** Use the severity model (Section 2) to classify the
      incident. When in doubt, classify higher and downgrade later.
- [ ] **Assign incident commander.** The incident commander owns the response
      process, makes decisions, and coordinates communication. They do not
      debug — they coordinate.
- [ ] **Open the incident record.** Copy this template and fill in the
      metadata section.
- [ ] **Establish communication.** Open a dedicated incident channel (e.g.,
      `#inc-2026-001`). All incident communication goes here.

**Analysis actions (first 30 minutes):**

- [ ] **Capture the timeline.** Document what happened and when, based on
      logs and alerts. Use UTC timestamps.
- [ ] **Identify the blast radius.** Which services, endpoints, data stores,
      and users are affected?
- [ ] **Preserve evidence.** Do NOT delete, modify, or restart services that
      may contain forensic data. Take snapshots of logs, metrics, and system
      state before any changes.
- [ ] **Identify the attack vector or failure mode.** What triggered the
      incident? External attack? Internal error? Configuration change?
      Dependency failure?
- [ ] **Check for ongoing activity.** Is the attack still active? Is the
      failure still occurring? Is the impact growing?

### Phase 3: Containment and Eradication

**Objective:** Stop the incident from causing further damage and eliminate the
root cause.

**Containment actions (choose as appropriate):**

- [ ] **Block the attacker.** If an external attack: block the source IP(s),
      revoke compromised credentials, disable compromised accounts.
- [ ] **Isolate affected systems.** If malware or compromise: isolate the
      affected service from the network. Do not shut it down (preserve forensic
      state).
- [ ] **Apply temporary mitigation.** Deploy a hotfix, feature flag toggle,
      WAF rule, or configuration change to stop the bleeding. Document what
      was changed and why.
- [ ] **Rotate affected secrets.** If credentials may be compromised: rotate
      immediately. This includes API keys, database passwords, signing keys,
      OAuth client secrets, and webhook secrets.
- [ ] **Notify affected third parties.** If an external integration is
      involved (either as the source or as affected), notify the third party's
      security team.

**Eradication actions:**

- [ ] **Remove the root cause.** Deploy the fix that addresses the underlying
      vulnerability or failure.
- [ ] **Verify the fix.** Confirm the vulnerability is no longer exploitable
      or the failure mode is no longer possible.
- [ ] **Scan for persistence.** If the incident involved an attacker: check
      for backdoors, unauthorized accounts, scheduled tasks, or modified
      configuration.

### Phase 4: Recovery

**Objective:** Restore normal operations and verify system integrity.

**Recovery actions:**

- [ ] **Validate service integrity.** Run health checks, integration tests,
      and data consistency checks against the production environment.
- [ ] **Verify data integrity.** If data may have been modified: compare
      against backups. Identify any records that were altered and restore
      from backup if necessary.
- [ ] **Rotate affected secrets.** If not done during containment, rotate all
      secrets that may have been exposed. Update all services that use the
      rotated secrets.
- [ ] **Confirm audit trail.** Verify that the audit log captured the full
      incident timeline. If audit log integrity is in question, this is a
      SEV-1 escalation point.
- [ ] **Restore service.** Bring affected services back to normal operation.
      Monitor closely for recurrence.
- [ ] **Re-enable disabled features.** If features were disabled as a
      mitigation, re-enable them only after the root cause is fixed.
- [ ] **Update monitoring.** Add or adjust alerts based on what was learned.
      Ensure the same incident would be detected faster next time.
- [ ] **Notify stakeholders.** Confirm that the incident is resolved.
      Provide a summary of impact and remediation.

**Service verification checklist:**

- [ ] All health check endpoints return healthy.
- [ ] Error rate is at or below pre-incident baseline.
- [ ] Response times are at or below pre-incident baseline.
- [ ] No unauthorized accounts or API keys exist.
- [ ] All secrets have been rotated (if applicable).
- [ ] Audit logging is functioning and capturing events.
- [ ] Monitoring and alerting are active and routing correctly.

### Phase 5: Post-Incident Review

**Objective:** Learn from the incident and prevent recurrence.

**Timeline:**
- SEV-1 and SEV-2: Post-incident review **must** be completed within
  5 business days of resolution.
- SEV-3: Post-incident review is optional but recommended for recurring
  incidents.

**Participants:**
- Incident commander.
- Engineers who participated in the response.
- Affected service owners.
- Security lead (for security incidents).
- Product/business stakeholders (for customer-impacting incidents).

---

## 4. Post-Incident Review Template

> Fill in this section during the post-incident review meeting.

### 4.1 Incident Summary

| Field               | Value                                               |
|---------------------|-----------------------------------------------------|
| Incident ID         | INC-YYYY-NNN                                        |
| Severity            | SEV-1 / SEV-2 / SEV-3                              |
| Duration            | [Detection to Resolution]                           |
| Impact              | [Concise description of user/business impact]       |
| Root cause          | [Concise description of the underlying cause]       |

### 4.2 Timeline

Document the incident timeline in UTC. Include every significant event from
detection to resolution.

| Time (UTC)           | Event                                               |
|----------------------|-----------------------------------------------------|
| YYYY-MM-DD HH:MM    | [Alert fired / Customer report received]            |
| YYYY-MM-DD HH:MM    | [Incident confirmed and commander assigned]         |
| YYYY-MM-DD HH:MM    | [Root cause identified]                             |
| YYYY-MM-DD HH:MM    | [Mitigation applied]                                |
| YYYY-MM-DD HH:MM    | [Fix deployed]                                      |
| YYYY-MM-DD HH:MM    | [Service restored and verified]                     |
| YYYY-MM-DD HH:MM    | [Incident closed]                                   |

### 4.3 Root Cause Analysis

Answer the following questions:

1. **What was the immediate cause?**
   [What directly caused the incident — the failing component, the exploit, the
   misconfiguration]

2. **What was the underlying cause?**
   [Why did the immediate cause exist — the gap in process, tooling, testing,
   or design that allowed the immediate cause to occur]

3. **Why was it not caught earlier?**
   [What monitoring, testing, or review process should have detected this before
   it reached production?]

4. **What was the detection method?**
   [How was the incident discovered — alert, customer report, log review,
   security scan?]

5. **How long was the vulnerability or failure present before detection?**
   [When was the vulnerable code deployed or the failure condition introduced?]

### 4.4 What Went Well

List things that worked as expected during the response:

- [ ] [e.g., "Alerts fired within 2 minutes of the anomaly."]
- [ ] [e.g., "Runbook was accurate and led to mitigation in 15 minutes."]
- [ ] [e.g., "Secret rotation completed without service disruption."]

### 4.5 What Went Poorly

List things that did not work well or caused delays:

- [ ] [e.g., "Took 45 minutes to identify the affected service because logs
      lacked correlation IDs."]
- [ ] [e.g., "No runbook existed for this failure mode."]
- [ ] [e.g., "Secret rotation required manual coordination across 3 services."]

### 4.6 Action Items

Every post-incident review must produce concrete, assigned, time-bound action
items. Action items must be tracked in the team's ticketing system.

| Action item                                     | Owner        | Priority | Due date    | Ticket   |
|-------------------------------------------------|--------------|:--------:|-------------|----------|
| [e.g., Add rate limiting to /api/v1/auth]       | [Name]       | P1       | YYYY-MM-DD  | [Link]   |
| [e.g., Add correlation ID to webhook logs]      | [Name]       | P2       | YYYY-MM-DD  | [Link]   |
| [e.g., Create runbook for DB connection pool exhaustion] | [Name] | P2  | YYYY-MM-DD  | [Link]   |
| [e.g., Update threat model with new attack path]| [Name]       | P1       | YYYY-MM-DD  | [Link]   |

### 4.7 Threat Model Update

If this incident revealed a previously unmodeled attack path or failure mode:

- [ ] Threat model updated with the new threat (reference threat ID: T-XXX).
- [ ] ABD updated if new trust boundaries were involved.
- [ ] ADD updated with new defense controls.
- [ ] APD updated if a new critical attack path was discovered.

---

## 5. Communication Templates

### 5.1 Internal Stakeholder Notification (Within 30 min for SEV-1)

```
Subject: [SEV-X] Incident — [Brief title]

Status: Investigating / Mitigated / Resolved
Severity: SEV-X
Incident Commander: [Name]
Affected Services: [List]
Impact: [Brief description of user/business impact]
Current actions: [What the team is doing right now]
Next update: [Time of next scheduled update]

Incident channel: #inc-YYYY-NNN
```

### 5.2 Customer Notification (When Required)

```
Subject: Service Disruption — [Brief title]

We are aware of an issue affecting [affected functionality].

Impact: [What users are experiencing]
Status: Our team is actively working to resolve this.
Workaround: [If available]

We will provide an update by [time].

For questions, contact [support channel].
```

### 5.3 Resolution Notification

```
Subject: [RESOLVED] [SEV-X] Incident — [Brief title]

The incident has been resolved.

Duration: [Start time] to [End time] ([total duration])
Impact: [Summary of what was affected]
Root cause: [One-sentence summary]
Remediation: [What was done to fix it]
Prevention: [What will be done to prevent recurrence]

A full post-incident review will be completed by [date].
```

---

## 6. Escalation Matrix

| Condition                                        | Escalate to                  | Timeline        |
|--------------------------------------------------|------------------------------|-----------------|
| SEV-1 declared                                   | Engineering Lead, Security Lead | Immediately   |
| SEV-1 not mitigated within 1 hour               | VP Engineering / CTO         | At 1-hour mark  |
| Confirmed data breach (PII, financial data)      | Legal counsel, DPO           | Within 1 hour   |
| Regulatory reporting required (GDPR, SOC 2, etc.)| Compliance officer, Legal    | Within 4 hours  |
| Third-party compromise involved                  | Third party's security team  | Within 2 hours  |
| SEV-2 not mitigated within 4 hours              | Engineering Lead             | At 4-hour mark  |

> **[CUSTOMIZE]** Replace role titles with actual names and contact methods
> for your organization.

---

## 7. Incident Severity Quick Reference

| Aspect              | SEV-1                       | SEV-2                      | SEV-3                   |
|---------------------|-----------------------------|----------------------------|-------------------------|
| Impact              | Widespread / all users      | Significant / >10% users   | Limited / single user   |
| Data risk           | Confirmed compromise        | High risk, not confirmed   | Low risk                |
| Commander assigned  | 15 min                      | 30 min                     | 4 hours                 |
| Stakeholder notify  | 30 min                      | 2 hours                    | Not required            |
| Update frequency    | Every 30 min                | Every 1 hour               | Daily                   |
| Post-incident review| Required (5 business days)  | Required (5 business days) | Optional                |
| Exec notification   | 1 hour                      | 4 hours                    | Not required            |

---

## 8. References

- [Security Requirements](./security-requirements.md)
- [Secure Coding Standards](./secure-coding-standards.md)
- [Threat Model Requirements](./threat-model-requirements.md)
- [Exceptions Register Template](./exceptions-register-template.md)
- [Logging Requirements](../coding/logging-requirements.md)
