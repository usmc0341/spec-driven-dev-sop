---
title: "Post-Incident Review Template"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Canonical template for post-incident reviews (also called post-mortems or
  retrospectives). Every SEV-1 and SEV-2 incident must produce a completed
  post-incident review within 5 business days. SEV-3 incidents require a review
  if the incident revealed a systemic issue, lasted more than 2 hours, or
  affected customer data. The goal is learning, not blame.
---

# Post-Incident Review: INC-[YYYY]-[NNN]

> **Deadline:** This document must be completed within **5 business days** of
> incident resolution. A draft must be shared within **2 business days**.
>
> **Distribution:** Share with all stakeholders listed below and store the
> final version in `docs/incidents/INC-YYYY-NNN.md` in the service repository.
>
> **Principle:** This is a blameless review. We focus on systems, processes,
> and information gaps — not individual fault. If you find yourself writing
> "Person X should have known..." reframe it as "The system did not make it
> easy to know..."

---

## Document Metadata

| Field | Value |
|-------|-------|
| **Incident ID** | INC-[YYYY]-[NNN] |
| **Severity** | [SEV-1 / SEV-2 / SEV-3] |
| **Incident Commander** | [CUSTOMIZE] Name |
| **Review Author** | [CUSTOMIZE] Name |
| **Review Date** | [CUSTOMIZE] YYYY-MM-DD |
| **Status** | [Draft / In Review / Final] |
| **Stakeholder Distribution** | [CUSTOMIZE] List of teams and individuals who must receive this review |

---

## 1. Incident Summary

Write a single paragraph that answers: What happened, who was affected, how long
did it last, and what was the severity? A reader should be able to understand the
incident from this paragraph alone without reading the rest of the document.

**[CUSTOMIZE] Example:**

> On 2026-03-10 from 14:32 UTC to 16:15 UTC (1 hour 43 minutes), the payment
> processing service experienced a complete outage due to an expired TLS
> certificate on the connection between the API gateway and the payment
> provider. All users attempting to complete purchases received a "Payment
> failed" error. Approximately 2,400 transactions were affected, resulting in
> an estimated $180,000 in delayed revenue. The incident was classified as
> SEV-1. Revenue was recovered after resolution as retried transactions
> succeeded.

---

## 2. Timeline

Record all significant events in UTC. Include timestamps for: detection,
acknowledgment, key triage findings, escalations, mitigation actions, resolution,
and verification. Be precise — "around 2 PM" is not acceptable; "14:03 UTC" is.

| Time (UTC) | Event | Actor |
|------------|-------|-------|
| [CUSTOMIZE] YYYY-MM-DD HH:MM | First symptom observed (describe what was observed and how) | System / Monitoring |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Alert fired: [exact alert name] | Monitoring system |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Alert acknowledged by on-call | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Triage began; initial hypothesis: [what was initially suspected] | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | [Key finding from triage — e.g., "Identified expired TLS certificate"] | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Escalated to [who] because [why] | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Incident channel created: [link] | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Mitigation action taken: [what was done] | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | [Additional mitigation or investigation steps as needed] | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Service restored; monitoring confirmed healthy | [Name] |
| [CUSTOMIZE] YYYY-MM-DD HH:MM | Incident declared resolved; stakeholders notified | Incident Commander |

**Key timing metrics:**

| Metric | Value | Target |
|--------|-------|--------|
| Time to detect (first symptom → alert fired) | [CUSTOMIZE] minutes | < 5 min |
| Time to acknowledge (alert fired → human engaged) | [CUSTOMIZE] minutes | < 5 min (SEV-1), < 15 min (SEV-2) |
| Time to mitigate (human engaged → impact reduced) | [CUSTOMIZE] minutes | < 30 min (SEV-1), < 1 hr (SEV-2) |
| Time to resolve (human engaged → fully resolved) | [CUSTOMIZE] minutes | < 2 hr (SEV-1), < 4 hr (SEV-2) |
| Total customer impact duration | [CUSTOMIZE] minutes | Minimize |

---

## 3. Impact Assessment

### User Impact

| Dimension | Value |
|-----------|-------|
| **Users affected** | [CUSTOMIZE] Number or percentage of total user base |
| **User-facing symptom** | [CUSTOMIZE] Exactly what the user experienced (error message, degraded performance, feature unavailable) |
| **Geographic scope** | [CUSTOMIZE] All regions / specific regions |
| **Duration of user impact** | [CUSTOMIZE] From first user impact to last user impact (may differ from incident duration) |

### Data Impact

| Question | Answer |
|----------|--------|
| Was any data lost? | [CUSTOMIZE] Yes / No. If yes, describe what data, how much, and whether it is recoverable. |
| Was any data corrupted? | [CUSTOMIZE] Yes / No. If yes, describe what data and whether integrity has been restored. |
| Was any data exposed to unauthorized parties? | [CUSTOMIZE] Yes / No. If yes, this is a security incident — ensure Security and Legal are involved. |
| Were any SLOs breached? | [CUSTOMIZE] Yes / No. If yes, list which SLOs and by how much. |

### Business Impact

| Dimension | Value |
|-----------|-------|
| **Revenue impact** | [CUSTOMIZE] Estimated dollar amount lost or delayed. If delayed, was it recovered? |
| **Contractual SLA impact** | [CUSTOMIZE] Were any customer SLAs breached? If yes, list affected customers and the SLA terms. |
| **Reputation impact** | [CUSTOMIZE] Was this visible to customers? Did it generate support tickets, social media mentions, or press coverage? |
| **Downstream service impact** | [CUSTOMIZE] Were other internal services or teams affected? List them. |

---

## 4. Root Cause

Describe the single proximate cause of the incident. Be specific and technical.
"Human error" is never a root cause — describe the system condition that allowed
the error to have impact.

**Root cause:**

> [CUSTOMIZE] Example: The TLS certificate for the payment-gateway mutual TLS
> connection expired at 2026-03-10 14:30 UTC. The certificate had a 1-year
> validity period and was provisioned manually during initial setup. No
> automated renewal was configured, and no monitoring alert existed for
> certificate expiry.

**How was this root cause confirmed?**

> [CUSTOMIZE] Describe the evidence that confirms this was the root cause,
> not merely a contributing factor. Example: "The OpenSSL error log showed
> 'certificate has expired' at exactly the time failures began. Renewing the
> certificate immediately resolved the issue."

---

## 5. Contributing Factors

List all factors that contributed to the incident occurring, being detected late,
or taking longer to resolve. These are not the root cause but made the incident
worse than it needed to be.

| # | Contributing Factor | How It Made Things Worse |
|---|---------------------|-------------------------|
| 1 | [CUSTOMIZE] Example: No automated certificate renewal | The certificate expired without warning because there was no automation to renew it before expiry. |
| 2 | [CUSTOMIZE] Example: No certificate expiry monitoring | The team had no advance warning that the certificate was approaching expiry. The first signal was the outage itself. |
| 3 | [CUSTOMIZE] Example: Runbook did not cover TLS certificate renewal | The on-call engineer spent 20 minutes searching documentation before finding the certificate renewal procedure. |
| 4 | [CUSTOMIZE] Example: Staging environment uses a different certificate setup | The issue was not caught in staging because staging uses auto-provisioned Let's Encrypt certificates, while production uses manually provisioned certificates from the corporate CA. |
| 5 | [CUSTOMIZE] Add more as needed | |

---

## 6. What Went Well

Acknowledge what worked correctly. This is important for understanding what
defenses to preserve and invest in.

| # | What Went Well |
|---|---------------|
| 1 | [CUSTOMIZE] Example: The on-call engineer acknowledged the alert within 3 minutes of it firing. |
| 2 | [CUSTOMIZE] Example: The incident channel was created immediately and communication was clear throughout. |
| 3 | [CUSTOMIZE] Example: The rollback procedure for the payment service worked as documented. |
| 4 | [CUSTOMIZE] Example: Customer support proactively published a status update within 15 minutes of the incident being declared. |
| 5 | [CUSTOMIZE] Add more as needed |

---

## 7. What Went Poorly

Be honest about what did not work. This is the most valuable section for
preventing recurrence.

| # | What Went Poorly |
|---|-----------------|
| 1 | [CUSTOMIZE] Example: Time to detect was 0 minutes (monitoring caught it), but time to diagnose was 35 minutes because the error message was generic ("connection failed") and did not indicate a TLS issue. |
| 2 | [CUSTOMIZE] Example: The escalation to the platform team took 15 minutes because the on-call engineer was unsure whether this was an application or infrastructure issue. |
| 3 | [CUSTOMIZE] Example: The certificate renewal procedure was documented in a wiki page that was last updated 18 months ago and contained outdated steps. |
| 4 | [CUSTOMIZE] Example: Three different engineers were troubleshooting in parallel without coordination for the first 10 minutes because the incident channel was not established immediately. |
| 5 | [CUSTOMIZE] Add more as needed |

---

## 8. Corrective Actions

Every corrective action must be assigned to a specific person, have a due date,
and be tracked in the team's issue tracker. Corrective actions without owners and
deadlines do not get completed.

| # | Action | Owner | Due Date | Tracking Ticket | Priority | Status |
|---|--------|-------|----------|-----------------|----------|--------|
| 1 | [CUSTOMIZE] Example: Implement automated certificate renewal via cert-manager for all mTLS connections | [Name] | YYYY-MM-DD | [JIRA/Linear ticket] | P1 | Open |
| 2 | [CUSTOMIZE] Example: Add certificate expiry monitoring with alerting at 30, 14, and 7 days before expiry | [Name] | YYYY-MM-DD | [JIRA/Linear ticket] | P1 | Open |
| 3 | [CUSTOMIZE] Example: Update the payment service runbook to include TLS certificate troubleshooting | [Name] | YYYY-MM-DD | [JIRA/Linear ticket] | P2 | Open |
| 4 | [CUSTOMIZE] Example: Align staging certificate provisioning with production to catch expiry-related issues in pre-production | [Name] | YYYY-MM-DD | [JIRA/Linear ticket] | P2 | Open |
| 5 | [CUSTOMIZE] Example: Improve the payment gateway error message to include the specific TLS error (e.g., "certificate expired") rather than generic "connection failed" | [Name] | YYYY-MM-DD | [JIRA/Linear ticket] | P3 | Open |

**Corrective action guidelines:**
- P1 actions must be completed within 1 sprint (2 weeks).
- P2 actions must be completed within 1 month.
- P3 actions must be completed within 1 quarter.
- Review progress on all open corrective actions at the weekly engineering sync until all are closed.

---

## 9. Lessons Learned

Distill the key takeaways that apply beyond this specific incident. What should
every engineer in the organization know as a result of this incident?

| # | Lesson |
|---|--------|
| 1 | [CUSTOMIZE] Example: Every credential and certificate in the system must have automated expiry monitoring. Manual tracking is not reliable — if it is not automated, it will eventually expire without warning. |
| 2 | [CUSTOMIZE] Example: Staging environments should mirror production's security configuration as closely as possible. Divergence in certificate management between staging and production created a blind spot. |
| 3 | [CUSTOMIZE] Example: Generic error messages in service-to-service communication waste diagnostic time. Connection errors should always propagate the specific failure reason (DNS, TLS, timeout, auth, etc.). |
| 4 | [CUSTOMIZE] Add more as needed |

---

## 10. Review Sign-Off

| Role | Name | Date | Approved |
|------|------|------|----------|
| Incident Commander | [CUSTOMIZE] | [CUSTOMIZE] YYYY-MM-DD | [ ] |
| Service Owner | [CUSTOMIZE] | [CUSTOMIZE] YYYY-MM-DD | [ ] |
| Engineering Manager | [CUSTOMIZE] | [CUSTOMIZE] YYYY-MM-DD | [ ] |
| [CUSTOMIZE] Additional stakeholder | [CUSTOMIZE] | [CUSTOMIZE] YYYY-MM-DD | [ ] |

---

## Distribution Checklist

After the review is finalized:

- [ ] Stored in `docs/incidents/INC-YYYY-NNN.md` in the service repository
- [ ] Shared with all stakeholders listed in Document Metadata
- [ ] Corrective action tickets created and assigned in the issue tracker
- [ ] Key lessons shared in the engineering newsletter / all-hands (for SEV-1 incidents)
- [ ] Runbooks updated based on findings
- [ ] Monitoring / alerting gaps addressed (corrective actions filed)
- [ ] Linked from the incident tracking system (PagerDuty, Statuspage, etc.)

---

## Appendix: Supporting Evidence

Attach or link to supporting evidence referenced in this review:

| Item | Link |
|------|------|
| Incident channel transcript | [CUSTOMIZE] URL |
| Monitoring dashboard snapshots | [CUSTOMIZE] URL |
| Relevant log queries | [CUSTOMIZE] URL |
| Deployment history | [CUSTOMIZE] URL |
| Customer communications sent | [CUSTOMIZE] URL |

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial draft |
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Finalized after review meeting |
