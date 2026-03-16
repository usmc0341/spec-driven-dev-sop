---
title: SLO Definition Template
owner: "[CUSTOMIZE] Platform Engineering / SRE Lead"
author: "[CUSTOMIZE] Your Name"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define Service Level Objectives (SLOs) before system design begins. SLOs are
  the quantitative reliability targets that drive architecture decisions, alert
  thresholds, error budget policies, and on-call expectations. Every service
  entering production must have an SLO document completed and reviewed. This
  template is filled out once per service and reviewed quarterly.
---

# SLO Definition Template

> **When to complete:** Before design begins. SLOs inform architecture trade-offs
> (e.g., single-region vs. multi-region, synchronous vs. asynchronous). Defining
> them after the fact turns them into aspirational metrics rather than engineering
> constraints.

---

## 1. Service Inventory

Enumerate every service that requires SLOs. A "service" is any independently
deployable unit that serves traffic to users, downstream services, or scheduled
jobs.

<!-- [CUSTOMIZE] Replace the example rows below with your actual services. -->

| Service Name | Type | Owner Team | Tier | SLO Document Link |
|---|---|---|---|---|
| `api-gateway` | Synchronous HTTP | Platform [CUSTOMIZE] | Tier 1 (Critical) | This document |
| `billing-worker` | Async job processor | Billing [CUSTOMIZE] | Tier 2 (Important) | `slo-billing-worker.md` |
| `notification-service` | Event-driven | Growth [CUSTOMIZE] | Tier 3 (Standard) | `slo-notification.md` |
| `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |

### 1.1 Service Tier Definitions

| Tier | Label | Description | Default Availability Target |
|---|---|---|---|
| 1 | Critical | Revenue-impacting, user-facing, or blocks other Tier 1 services | 99.9% |
| 2 | Important | Supports critical paths but has degraded-mode fallback | 99.5% |
| 3 | Standard | Internal tools, batch jobs, non-blocking integrations | 99.0% |

<!-- [CUSTOMIZE] Adjust tier definitions and default targets to match your organization's risk tolerance. -->

---

## 2. Per-Service SLO Definition

Complete one copy of this section for each service listed in the inventory above.

### 2.1 Service Metadata

| Field | Value |
|---|---|
| **Service Name** | `[CUSTOMIZE]` |
| **Service Tier** | `[CUSTOMIZE]` Tier 1 / Tier 2 / Tier 3 |
| **Owner Team** | `[CUSTOMIZE]` |
| **SLO Effective Date** | `[CUSTOMIZE]` YYYY-MM-DD |
| **Next Quarterly Review** | `[CUSTOMIZE]` YYYY-MM-DD |
| **SLO Approver** | `[CUSTOMIZE]` (Engineering Manager or above) |

---

### 2.2 Availability SLO

Availability measures the proportion of valid requests that are served successfully.

| Parameter | Value |
|---|---|
| **Target** | `[CUSTOMIZE]` % (e.g., 99.9%) |
| **Measurement Window** | 30-day rolling |
| **What Counts as "Available"** | A request is considered successful if it returns a non-5xx HTTP status code (or the service-specific equivalent) within the latency SLO threshold, excluding health checks and synthetic probes. |
| **What Counts as "Unavailable"** | Any 5xx response, any timeout exceeding the P99 latency target, or any period where the service cannot accept connections. |
| **Exclusions** | Planned maintenance windows (announced 72 hours in advance and lasting no more than 60 minutes), client errors (4xx), and requests from blocked IPs. |
| **Data Source** | `[CUSTOMIZE]` (e.g., load balancer access logs, application metrics, synthetic monitors) |

**Availability Calculation:**

```
Availability % = (1 - (bad_requests / total_valid_requests)) * 100
```

Where:
- `total_valid_requests` = all requests minus excluded categories
- `bad_requests` = 5xx responses + timeouts exceeding P99 target

---

### 2.3 Latency SLO

Latency measures how long the service takes to respond to a request, measured at the server side from request receipt to response flush.

| Percentile | Target | Measurement |
|---|---|---|
| **P50** (median) | `[CUSTOMIZE]` ms (e.g., 100 ms) | 50% of requests complete within this threshold |
| **P95** | `[CUSTOMIZE]` ms (e.g., 250 ms) | 95% of requests complete within this threshold |
| **P99** | `[CUSTOMIZE]` ms (e.g., 500 ms) | 99% of requests complete within this threshold |

| Parameter | Value |
|---|---|
| **Measurement Window** | 30-day rolling |
| **Measurement Point** | Server-side; time from first byte received to last byte of response written to socket. Does not include network transit to the client. |
| **Exclusions** | Long-polling endpoints, WebSocket connections, file uploads/downloads exceeding 10 MB, and batch endpoints. |
| **Data Source** | `[CUSTOMIZE]` (e.g., application histogram metric `http_request_duration_seconds`) |

**Latency SLO Compliance:**

```
Latency SLO met when:
  count(requests where duration <= target) / count(total_requests) >= percentile_threshold

Example (P99 at 500ms):
  count(requests where duration <= 500ms) / count(total_requests) >= 0.99
```

---

### 2.4 Error Rate SLO

The error rate SLO constrains the proportion of requests that result in errors, measured independently from availability to capture partial failures and degraded responses.

| Parameter | Value |
|---|---|
| **Target Error Rate** | <= `[CUSTOMIZE]` % (e.g., 0.1%) |
| **Measurement Window** | 30-day rolling |
| **What Counts as an Error** | Any response with HTTP status 5xx. For gRPC services, any response with a non-OK status that is not `INVALID_ARGUMENT`, `NOT_FOUND`, `ALREADY_EXISTS`, `PERMISSION_DENIED`, or `UNAUTHENTICATED` (those are client errors). |
| **Exclusions** | Client errors (4xx / gRPC client-error codes), rate-limited requests (429), and requests to deprecated endpoints returning 410. |
| **Data Source** | `[CUSTOMIZE]` |

**Error Rate Calculation:**

```
Error Rate % = (server_errors / total_valid_requests) * 100
```

---

### 2.5 Throughput SLO

The throughput SLO sets a minimum baseline for the volume of requests the service must handle without degradation.

| Parameter | Value |
|---|---|
| **Minimum Sustained Throughput** | `[CUSTOMIZE]` requests/second (e.g., 500 RPS) |
| **Peak Throughput (Design Target)** | `[CUSTOMIZE]` requests/second (e.g., 2,000 RPS) |
| **Measurement Window** | 5-minute rolling average |
| **Degradation Threshold** | If throughput drops below the minimum for more than 5 consecutive minutes while availability remains above target, investigate capacity. If throughput drops below the minimum AND availability drops below target, count against the error budget. |
| **Data Source** | `[CUSTOMIZE]` |

---

## 3. Error Budget Calculation

The error budget is the maximum amount of unreliability permitted by the SLO within the measurement window. It converts an abstract percentage into a concrete, spendable quantity.

### 3.1 Worked Example: 99.9% Availability over 30 Days

```
Total minutes in 30 days:  30 days * 24 hours * 60 minutes = 43,200 minutes
Allowed unavailability:    43,200 * (1 - 0.999) = 43,200 * 0.001 = 43.2 minutes

Error budget = 43.2 minutes of downtime over a rolling 30-day window.
```

### 3.2 Error Budget Table by Target

| Availability Target | Allowed Downtime (30 days) | Allowed Downtime (per day, avg) |
|---|---|---|
| 99.0% | 432 minutes (7.2 hours) | 14.4 minutes |
| 99.5% | 216 minutes (3.6 hours) | 7.2 minutes |
| 99.9% | 43.2 minutes | 1.44 minutes |
| 99.95% | 21.6 minutes | 0.72 minutes |
| 99.99% | 4.32 minutes | 0.144 minutes (8.6 seconds) |

### 3.3 Request-Based Error Budget (Alternative)

When using request-based SLIs instead of time-based:

```
Monthly request volume (example):  10,000,000 requests
Availability target:               99.9%
Allowed failed requests:           10,000,000 * 0.001 = 10,000 failed requests

Error budget = 10,000 failed requests over a rolling 30-day window.
```

---

## 4. Error Budget Policy

The error budget policy defines escalating actions as the error budget is consumed. This policy is non-negotiable: when a threshold is crossed, the corresponding action **must** be taken. The service owner does not have discretion to defer.

### 4.1 Budget Consumption Thresholds

| Budget Consumed | Status | Required Actions |
|---|---|---|
| **0% -- 49%** | Healthy | Normal development velocity. No restrictions. |
| **50%** | Warning | 1. Engineering lead conducts a budget review within 24 hours. 2. All pending deployments for this service require an explicit reliability impact assessment added to the PR description. 3. No new feature deployments to this service until the review is complete. 4. Root cause analysis begins for the incidents that consumed budget. |
| **75%** | Critical | 1. All non-critical feature work for this service is frozen. 2. A reliability sprint is initiated: the team's next sprint is dedicated to reliability improvements (reducing error sources, adding circuit breakers, improving retries, fixing flaky dependencies). 3. Daily standups include budget burn rate review. 4. Escalation to Engineering Manager and Director. |
| **100%** | Exhausted | 1. **All feature work halts** for this service. No exceptions without VP-level approval. 2. The team works exclusively on reliability until the budget resets and the root causes are resolved. 3. Post-mortem required for every incident that consumed budget. 4. Service architecture review scheduled within 5 business days. 5. Stakeholders (Product, Leadership) notified that feature delivery for this service is paused. |

### 4.2 Budget Reset Policy

- The error budget resets on a **rolling 30-day window**. There is no hard monthly reset date; instead, incidents that occurred more than 30 days ago no longer count against the budget.
- After the budget is exhausted and subsequently recovers (old incidents roll off), the **freeze is not automatically lifted**. The engineering lead must confirm that the root causes have been addressed before resuming feature work.
- If the budget is exhausted in two consecutive 30-day windows, an architecture review is mandatory, and the service tier must be re-evaluated.

<!-- [CUSTOMIZE] Adjust reset policy, escalation titles, and approval levels to match your organization's structure. -->

---

## 5. Burn Rate Alerts

Burn rate alerts detect when the error budget is being consumed faster than expected. They translate the 30-day budget into actionable, time-sensitive alerts.

### 5.1 What Is Burn Rate?

```
Burn rate = (actual error rate) / (maximum error rate allowed by SLO)

If SLO = 99.9%, the maximum error rate = 0.1%.
If the current error rate = 1.0%, the burn rate = 1.0% / 0.1% = 10x.
A burn rate of 10x means the 30-day budget will be exhausted in 3 days.
```

### 5.2 Alert Configuration

| Alert Name | Burn Rate | Budget Exhaustion Horizon | Lookback Window (Long) | Lookback Window (Short) | Severity | Action |
|---|---|---|---|---|---|---|
| **Fast Burn** | 14.4x | ~1 hour | 1 hour | 5 minutes | Page (Critical) | Wake on-call. Immediate investigation. Likely active incident. |
| **Moderate Burn** | 6x | ~5 hours | 6 hours | 30 minutes | Page (High) | On-call investigates within 15 minutes. Likely degradation or elevated error rate. |
| **Slow Burn** | 3x | ~3 days (10 days at this rate) | 3 days | 6 hours | Ticket (Medium) | Create a ticket. Engineering lead reviews in next business day standup. May indicate a slow leak, flaky dependency, or gradual capacity issue. |
| **Budget Warning** | 1x | 30 days (exactly on pace) | 7 days | 1 day | Notification (Low) | Informational. Logged to Slack/dashboard. Budget is being consumed at the maximum sustainable rate. |

### 5.3 Multi-Window Strategy

Each burn rate alert uses two lookback windows to reduce false positives:

- **Long window:** Confirms the burn rate has been sustained. Prevents alerting on a single spike.
- **Short window:** Confirms the issue is still active. Prevents alerting on issues that have already recovered.

Both windows must exceed the burn rate threshold simultaneously for the alert to fire.

```yaml
# Example: Prometheus/Thanos alerting rule for fast burn (14.4x)
# [CUSTOMIZE] Adapt to your alerting platform (Datadog, Grafana, PagerDuty, etc.)
groups:
  - name: slo-burn-rate
    rules:
      - alert: SLOFastBurn
        expr: |
          (
            sum(rate(http_requests_total{status=~"5.."}[1h]))
            /
            sum(rate(http_requests_total[1h]))
          ) > (14.4 * 0.001)
          AND
          (
            sum(rate(http_requests_total{status=~"5.."}[5m]))
            /
            sum(rate(http_requests_total[5m]))
          ) > (14.4 * 0.001)
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "SLO fast burn: error budget will be exhausted in ~1 hour"
          runbook: "[CUSTOMIZE] link to runbook"
```

<!-- [CUSTOMIZE] Replace the Prometheus example with your monitoring stack's syntax. Configure notification channels per severity level. -->

---

## 6. SLO Review Process

### 6.1 Quarterly Review

Every SLO document is reviewed quarterly. The review is not optional. Schedule a recurring calendar event on the first Monday of each quarter.

**Review Agenda (60 minutes):**

| Time | Topic | Owner |
|---|---|---|
| 0:00 -- 0:10 | Budget consumption over the past quarter: total consumed, peak burn rate, number of incidents | SRE / Platform Lead |
| 0:10 -- 0:25 | SLO target evaluation: was the target too tight (constant firefighting) or too loose (no signal from alerts)? | Service Owner |
| 0:25 -- 0:40 | Latency and throughput trends: are percentiles drifting? Is capacity keeping pace with growth? | Service Owner |
| 0:40 -- 0:50 | Proposed target changes: any SLO adjustments for the next quarter, with justification | All |
| 0:50 -- 0:60 | Action items, next review date, document updates | All |

**Review Participants:**

- Service owner (required)
- Engineering manager (required)
- SRE / Platform representative (required)
- Product manager (recommended for Tier 1 services)
- On-call engineers for the service (recommended)

<!-- [CUSTOMIZE] Add any additional required attendees based on your organizational structure. -->

### 6.2 Trigger-Based Review

In addition to the quarterly cadence, an SLO review is triggered immediately when:

1. The error budget is exhausted.
2. A Sev-1 or Sev-2 incident occurs on the service.
3. A major architectural change is deployed (new database, new region, new dependency).
4. Traffic patterns change significantly (>50% increase or decrease in volume).
5. The service tier changes.

### 6.3 Review Outcomes

Every review must produce one of the following documented outcomes:

| Outcome | Meaning |
|---|---|
| **Maintain** | Current SLO targets are appropriate. No changes. |
| **Tighten** | Service has been comfortably within budget. Tighten the target to provide a stronger reliability guarantee. Requires architecture review to confirm the tighter target is sustainable. |
| **Relax** | Team has been in constant firefighting mode due to an overly aggressive target. Relax the target to a sustainable level. Requires product manager acknowledgment. |
| **Decompose** | The single SLO is insufficient. Split into multiple SLOs (e.g., separate read vs. write availability). |
| **Retire** | The service is being decommissioned. Archive the SLO document. |

---

## 7. SLO Document Maintenance

| Action | Frequency |
|---|---|
| Review SLO targets | Quarterly |
| Update error budget dashboard | Continuous (automated) |
| Validate alerting rules fire correctly | Monthly (synthetic test) |
| Reconcile service inventory with actual deployments | Quarterly |
| Archive SLOs for decommissioned services | Within 30 days of decommission |

---

## 8. Appendix: SLO Checklist

Before a service enters production, confirm every item:

- [ ] Service is listed in the service inventory (Section 1).
- [ ] Availability SLO target is defined with clear success/failure criteria.
- [ ] Latency SLO targets are defined for P50, P95, and P99.
- [ ] Error rate SLO is defined.
- [ ] Throughput SLO baseline is defined.
- [ ] Error budget is calculated and documented.
- [ ] Error budget policy thresholds (50%, 75%, 100%) are acknowledged by the team.
- [ ] Burn rate alerts are configured and tested (fast, moderate, slow).
- [ ] Dashboard exists showing real-time budget consumption.
- [ ] Quarterly review is scheduled on the team calendar.
- [ ] SLO document is approved by the service owner and engineering manager.
