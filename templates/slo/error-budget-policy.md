---
title: Error Budget Policy
owner: "[CUSTOMIZE] VP Engineering / Head of SRE"
author: "[CUSTOMIZE] Your Name"
status: Active
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define how error budgets are tracked, enforced, and reported across all services
  with SLOs. This policy establishes budget ownership, consumption tracking,
  enforcement escalation, incident attribution, exemptions, recovery criteria, and
  monthly reporting. It is the operational companion to the SLO Definition Template.
---

# Error Budget Policy

> **Scope:** This policy applies to every service that has a defined SLO in the
> service inventory. Services without SLOs are not governed by this policy but are
> also not permitted in production (see `slo-definition-template.md`).

---

## 1. Budget Ownership

Every error budget has a single, named owner. The budget owner is accountable for
consumption decisions, freeze enforcement, and monthly reporting. The budget owner
is not the same as the on-call engineer; the budget owner is a persistent role, not
a rotation.

| Field | Value |
|---|---|
| **Budget Owner** | `[CUSTOMIZE]` The engineering manager or tech lead for the service. |
| **Escalation Path** | Budget Owner --> `[CUSTOMIZE]` Director of Engineering --> `[CUSTOMIZE]` VP Engineering |
| **Budget Owner Responsibilities** | 1. Monitor consumption daily. 2. Enforce policy thresholds without exception. 3. Author monthly error budget reports. 4. Represent the service in quarterly SLO reviews. 5. Approve or deny exemption requests. |

### 1.1 Budget Owner Assignment Rules

- Every service in the service inventory **must** have a named budget owner in the SLO document.
- The budget owner must be an individual, not a team alias. Teams do not make decisions; individuals do.
- When the budget owner is on leave, a designated backup must be named. The backup has full authority.
- Budget ownership transfers when a service changes teams. The transfer must be documented in the SLO document within 5 business days.

<!-- [CUSTOMIZE] Adjust the escalation path titles to match your organization's hierarchy. -->

---

## 2. Consumption Tracking

Error budget consumption must be visible, automated, and auditable. Manual tracking
is not acceptable because it introduces lag, errors, and disputes.

### 2.1 Required Infrastructure

| Component | Requirement | Details |
|---|---|---|
| **Dashboard** | `[CUSTOMIZE]` (e.g., Grafana, Datadog, Chronosphere) | A per-service dashboard showing: remaining budget (%), budget consumption over time (line chart), burn rate (current and 7-day average), and incidents attributed to budget consumption. Dashboard must be accessible to all engineering staff. |
| **Primary Metric** | `[CUSTOMIZE]` (e.g., `slo:error_budget_remaining:ratio`) | A single metric that represents the fraction of error budget remaining. This metric is the source of truth for all policy decisions. It must be computed from the same SLI data that feeds the SLO. |
| **Alert Integration** | `[CUSTOMIZE]` (e.g., PagerDuty, Opsgenie, Slack) | Alerts fire at each policy threshold (50%, 75%, 100%) and route to the budget owner, the on-call engineer, and the engineering manager. |

### 2.2 Consumption Tracking Rules

1. **Real-time computation.** Budget remaining must be computed at least every 60 seconds. Batch-computed budgets (e.g., nightly ETL) are not acceptable.
2. **30-day rolling window.** Budget is always computed over a rolling 30-day window. There is no calendar-month reset.
3. **Immutable SLI data.** The underlying SLI data (request counts, error counts, latency histograms) must be stored immutably for at least 90 days. This enables retroactive audits and dispute resolution.
4. **Budget consumption attribution.** Every incident that consumes budget must be tagged with an incident ID in the monitoring system so that consumption can be traced back to specific events.

### 2.3 Dashboard Requirements

The error budget dashboard for each service must display:

| Panel | Description |
|---|---|
| **Budget Remaining (%)** | Gauge showing current budget remaining as a percentage. Color-coded: green (>50%), yellow (25-50%), red (<25%). |
| **Budget Consumption Timeline** | Time series showing budget consumed over the past 30 days. Each step down should be annotatable with an incident ID. |
| **Current Burn Rate** | Instantaneous burn rate (1-hour window) and sustained burn rate (24-hour window). |
| **Incidents This Window** | Table listing incidents in the current 30-day window with: incident ID, duration, budget consumed (minutes or request count), root cause category. |
| **Projected Exhaustion** | At the current burn rate, when will the budget be fully consumed? Display "N/A" if burn rate is below 1x. |
| **SLO Compliance** | Boolean: is the service currently meeting its SLO? Time series of compliance over the past 90 days. |

<!-- [CUSTOMIZE] Adapt the dashboard panels to your monitoring platform's capabilities. -->

---

## 3. Policy Enforcement

### 3.1 Threshold Actions

These actions are mandatory. The budget owner does not have discretion to defer or
waive them unless an exemption applies (see Section 5).

| Budget Consumed | Status | Mandatory Actions | Notification Targets |
|---|---|---|---|
| **50%** | Warning | 1. Budget owner conducts a written review within 24 hours identifying what consumed the budget and what mitigations are in progress. 2. All PRs for this service must include a "Reliability Impact" section in the description. 3. No new feature deployments until the review is published. | Budget owner, Engineering manager, On-call |
| **75%** | Critical | 1. Non-critical feature work for the service is frozen. Only reliability improvements, bug fixes, and exempted work (Section 5) may be deployed. 2. A reliability sprint is planned for the next sprint cycle. 3. Daily standup includes a 5-minute budget burn rate review. 4. Escalation notification to Director of Engineering. | Budget owner, Engineering manager, Director, On-call, Product manager |
| **100%** | Exhausted | 1. **All feature work halts.** No code changes to the service except reliability fixes and exempted work. 2. The team's sole focus is reliability until the budget recovers AND root causes are resolved. 3. Post-mortem required for every incident that consumed >5% of the budget. 4. Architecture review scheduled within 5 business days. 5. VP Engineering notified. 6. Product and business stakeholders notified of feature delivery pause. | Budget owner, Engineering manager, Director, VP Engineering, Product manager, Stakeholders |

### 3.2 Freeze Override Authority

When a deployment is urgent but the service is under a freeze, the following
approval process applies:

| Freeze Level | Who Can Override | Approval Mechanism | Documentation Required |
|---|---|---|---|
| **50% (Warning freeze)** | Budget owner | Written approval in the PR (comment with explicit "I approve this deployment despite the 50% budget warning"). | PR comment with justification. |
| **75% (Critical freeze)** | Engineering Manager or Director | Written approval in the PR AND a Slack/email notification to the escalation channel. | PR comment + escalation channel notification. |
| **100% (Full freeze)** | `[CUSTOMIZE]` VP Engineering or CTO | Written approval in the PR, escalation channel notification, AND a calendar entry for a 48-hour follow-up review. | PR comment + escalation channel + follow-up review scheduled. |

The override approval must include:

1. **What** is being deployed.
2. **Why** it cannot wait until the budget recovers.
3. **What is the reliability impact** (will this deployment consume more budget?).
4. **What is the rollback plan** if it causes further degradation.

---

## 4. Incident Attribution

Every incident that impacts a service's SLO must be attributed to that service's
error budget. Attribution determines how much budget was consumed and enables
accurate reporting.

### 4.1 Attribution Rules

| Rule | Description |
|---|---|
| **Single-service incident** | Full duration and impact attributed to the affected service. |
| **Multi-service incident** | Each affected service is attributed its own SLI impact independently. A shared database outage that impacts three services consumes budget from all three. |
| **Cascading failure** | The root-cause service AND all downstream services that breached their SLOs are attributed impact. The root cause is noted but does not reduce the downstream service's consumption. |
| **External dependency failure** | If the failure is caused by a third-party service (cloud provider, SaaS vendor), the budget is still consumed. External failures are not exempted because the SLO is a promise to users, not a measure of internal fault. The architecture should account for external failures via circuit breakers and fallbacks. |
| **Deployment-caused incident** | Budget consumed starting from when the SLI degraded, not from when the deployment started. Rollback time is included in the consumption. |

### 4.2 Attribution Process

1. During incident response, the Incident Commander notes the start time and affected services.
2. After resolution, the on-call engineer records the end time and calculates the SLI impact (error count or minutes of unavailability).
3. The budget owner validates the attribution within 48 hours.
4. The incident is tagged in the monitoring system with an incident ID, and the dashboard reflects the consumption.
5. Disputes are escalated to the Engineering Manager for resolution within 5 business days.

---

## 5. Exemptions

Certain deployments are exempt from the error budget freeze policy. Exemptions
exist because some changes are more dangerous to delay than to deploy.

### 5.1 Automatic Exemptions (No Approval Needed)

These deployments may proceed regardless of budget status:

| Exemption Category | Rationale | Conditions |
|---|---|---|
| **Security patches** | Unpatched vulnerabilities create risk that exceeds the reliability risk of a deployment. | The patch addresses a CVE with a CVSS score >= 7.0 (High or Critical), or the security team has declared it urgent. |
| **Data loss prevention** | Active or imminent data loss is more damaging than a potential availability incident. | The deployment directly prevents data loss or corruption that is in progress or imminent. |
| **Compliance requirements** | Regulatory deadlines are not negotiable. | The deployment is required to meet a regulatory deadline (GDPR erasure request, PCI remediation, etc.) with documented evidence of the deadline. |
| **Incident remediation** | Fixing the incident that consumed the budget in the first place must not be blocked by the freeze. | The deployment is a direct fix or mitigation for an active incident or a confirmed root cause of a recent incident. |

### 5.2 Requested Exemptions (Approval Required)

Any deployment not covered by the automatic exemptions above requires explicit
approval per the Freeze Override Authority table in Section 3.2.

### 5.3 Exemption Audit

All exemptions are logged and reviewed in the monthly error budget report. If a
service consistently requires exemptions, it indicates that the SLO is too
aggressive or the architecture is insufficient. This must be raised in the
quarterly SLO review.

---

## 6. Recovery Definition

The error budget freeze is not lifted automatically when the rolling window recovers.
Recovery requires both quantitative and qualitative criteria to be met.

### 6.1 Quantitative Recovery

The service's error budget remaining must be above 50% on the rolling 30-day window. This means old incidents have rolled off and no new significant incidents have occurred.

### 6.2 Qualitative Recovery

The budget owner must confirm in writing (posted to the service's engineering channel and documented in the SLO document) that:

1. **Root causes identified.** Every incident that consumed >5% of the budget has a completed post-mortem with identified root causes.
2. **Mitigations deployed.** The root causes have been addressed with code changes, configuration changes, or architectural improvements. "We'll fix it later" is not recovery.
3. **Monitoring improved.** Any detection gaps revealed by the incidents have been closed (new alerts, improved dashboards, updated runbooks).
4. **Recurrence prevention.** The budget owner has assessed the likelihood of recurrence and documented why the mitigations are sufficient.

### 6.3 Recovery Announcement

When both quantitative and qualitative recovery criteria are met, the budget owner:

1. Posts a recovery announcement to the escalation channel.
2. Updates the SLO document's status.
3. Notifies the engineering manager and product manager that feature work may resume.
4. Schedules a 2-week check-in to confirm the service remains healthy.

---

## 7. Monthly Error Budget Report

The budget owner produces a monthly report for each service. This report is
distributed to the engineering team, the engineering manager, and the director.

### 7.1 Report Format

```markdown
# Error Budget Report: [Service Name]
# Period: [Start Date] -- [End Date]

## Summary
| Metric                        | Value          |
|-------------------------------|----------------|
| SLO Target                    | [e.g., 99.9%] |
| Actual Availability           | [e.g., 99.87%] |
| Budget Remaining (%)          | [e.g., 37%]   |
| Budget Consumed (minutes)     | [e.g., 27.2]  |
| Number of Incidents           | [e.g., 3]     |
| Peak Burn Rate (1hr window)   | [e.g., 22x]   |
| Days in Freeze                | [e.g., 4]     |

## Incidents Consuming Budget
| Incident ID | Date | Duration | Budget Consumed | Root Cause | Status |
|---|---|---|---|---|---|
| INC-1234 | 2026-03-02 | 18 min | 18 min | Database failover delay | Resolved |
| INC-1251 | 2026-03-08 | 6 min | 6.2 min | Deployment regression | Resolved |
| INC-1277 | 2026-03-14 | 3 min | 3 min | Third-party API timeout | Mitigated |

## Burn Rate Trend
[Include or link to a chart showing burn rate over the past 30 days.]

## Actions Taken
- [List reliability improvements deployed during this period.]
- [List post-mortems completed.]
- [List architectural changes in progress.]

## Risks and Concerns
- [List any ongoing risks to the error budget.]
- [List any upcoming changes that may impact reliability.]

## Recommendation
- [ ] Maintain current SLO target.
- [ ] Tighten SLO target (service is consistently healthy).
- [ ] Relax SLO target (team is in constant firefighting mode).
- [ ] Escalate for architecture review.
```

### 7.2 Report Distribution

| Recipient | Frequency | Channel |
|---|---|---|
| Engineering team | Monthly | Team Slack channel / email |
| Engineering Manager | Monthly | Direct delivery + team channel |
| Director of Engineering | Monthly | Roll-up summary of all services |
| VP Engineering | Monthly | Executive summary (services in Critical or Exhausted status only) |
| Product Manager | Monthly | Services in Critical or Exhausted status only |

<!-- [CUSTOMIZE] Adjust distribution channels and recipients to match your organization. -->

### 7.3 Report Deadlines

- Reports are due by the **5th business day** of the following month.
- Late reports are flagged as a process compliance issue in the engineering manager's next 1:1.
- If no incidents occurred and the budget is >75%, the report may be abbreviated to the Summary table and a one-line "No incidents this period" note.

---

## 8. Policy Review and Amendments

This policy is reviewed alongside the quarterly SLO review cycle. Changes to the
policy require approval from the VP Engineering and must be communicated to all
engineering staff with a 30-day notice period before enforcement begins.

| Change Type | Approval Required | Notice Period |
|---|---|---|
| Threshold adjustment (e.g., 50% to 40%) | VP Engineering | 30 days |
| New exemption category | Director of Engineering | 14 days |
| Reporting format change | Engineering Manager | 7 days |
| Escalation path change | VP Engineering | 14 days |
