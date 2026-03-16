# Dashboard Requirements

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | Dashboard Requirements Standard                    |
| Owner        | Engineering / Platform Team [CUSTOMIZE]             |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Define the mandatory dashboard views, metric panels, and alert baselines that must exist before any service is approved for production deployment. |

---

## 1. Scope

Every service deployed to production **must** have the dashboard views described in this document operational and rendering live data before the production readiness review is approved. Dashboards serve as the primary interface for operational awareness and incident triage.

Dashboard tooling: [CUSTOMIZE: e.g., Grafana, Datadog Dashboards, New Relic, CloudWatch Dashboards]

---

## 2. Required Dashboard Views

Four dashboard categories are mandatory. Each category contains specific panels that must be present, rendering data, and connected to the alerting pipeline.

### 2.1 Service Health Dashboard

**Purpose:** Real-time view of how the service is performing from the perspective of its consumers.

| Panel | Metric(s) | Visualization | Time Range Default | Notes |
|---|---|---|---|---|
| **Error Rate** | `http.server.requests_total` where `status >= 500` / total requests | Time series (line), percentage | Last 1 hour | Show both instantaneous rate and 5-minute rolling average. Threshold line at 1% (warning) and 5% (critical). |
| **Latency P50 / P95 / P99** | `http.server.request_duration_seconds` histogram quantiles | Time series (line), three series overlaid | Last 1 hour | P50 in green, P95 in yellow, P99 in red. SLO threshold line overlaid. Include latency by route as a drill-down table below. |
| **Throughput (RPS)** | `http.server.requests_total` rate | Time series (line) | Last 1 hour | Requests per second, broken out by `method` and aggregated. Include a 24-hour comparison overlay (same hour previous day) as a dashed line. |
| **Error Breakdown** | `http.server.requests_total` where `status >= 400`, grouped by `status` and `route` | Stacked bar or table | Last 1 hour | Separate 4xx (client errors) from 5xx (server errors). Top-10 error routes by volume. |
| **Apdex Score** (optional but recommended) | Computed from `request_duration_seconds` with satisfied < T, tolerating < 4T [CUSTOMIZE: T value] | Single stat with sparkline | Last 1 hour | Color: green > 0.94, yellow > 0.85, red below. |
| **Active Requests** | `http.server.inflight_requests` gauge | Time series (line) | Last 1 hour | Show current inflight alongside max capacity line. |
| **Dependency Health** | `integration.requests_total` by `partner` and `status` | Status matrix or multi-stat | Last 1 hour | Green/yellow/red per downstream dependency based on error rate and latency. |

### 2.2 Infrastructure Health Dashboard

**Purpose:** Resource utilization and capacity view for the underlying compute, memory, connections, and storage.

| Panel | Metric(s) | Visualization | Time Range Default | Notes |
|---|---|---|---|---|
| **CPU Utilization** | Container/instance CPU usage percentage | Time series (line), per-instance | Last 6 hours | Threshold lines at 70% (warning) and 90% (critical). Include average across all instances. |
| **Memory Utilization** | Container/instance memory usage percentage and absolute bytes | Time series (line), per-instance | Last 6 hours | Show both percentage and absolute. Threshold at 80% (warning) and 95% (critical). |
| **Database Connection Pool** | Active connections, idle connections, pool size, wait queue depth | Time series (stacked area) | Last 6 hours | Active + idle + waiting. Alert threshold when active > 80% of pool max. |
| **Database Query Performance** | `db_duration_ms` P50/P95/P99, queries per second | Time series (line) | Last 6 hours | Breakdown by `db_operation` type. Slow query threshold line. |
| **Disk I/O and Storage** | Disk read/write throughput, disk usage percentage | Time series (line) | Last 24 hours | Threshold at 85% disk usage. Include growth rate projection if tooling supports. |
| **Network I/O** | Inbound/outbound bytes per second, packet error rate | Time series (line) | Last 6 hours | Packet errors should be near zero; any sustained packet errors trigger investigation. |
| **Container / Instance Count** | Running instances, desired count, pending | Time series (line) with stat | Last 24 hours | Show scaling events. Alert if running < desired for > 5 min. |
| **Message Queue Depth** | `jobs.queue_depth` per queue | Time series (line) | Last 6 hours | Alert threshold per queue. Consumer lag indicator. |

### 2.3 Business Metrics Dashboard

**Purpose:** Track product-level activity that indicates whether the application is functioning correctly from a business perspective. These metrics serve as early warning signals — a drop in signups or purchases may indicate a technical issue before error rates spike.

| Panel | Metric(s) | Visualization | Time Range Default | Notes |
|---|---|---|---|---|
| **User Registrations** [CUSTOMIZE] | `business.registrations_total` | Time series + stat | Last 24 hours | Compare to same period previous week. Alert on >50% drop from rolling 7-day average. |
| **Active Sessions** [CUSTOMIZE] | `business.active_sessions` gauge | Time series + stat | Last 24 hours | Correlate with throughput — if throughput is steady but sessions drop, investigate. |
| **Key Transaction Volume** [CUSTOMIZE] | `business.transactions_total` by `type` | Time series (line) | Last 24 hours | Track core business transactions (orders, payments, messages sent, etc.). Alert on >30% drop. |
| **Key Transaction Success Rate** [CUSTOMIZE] | Success / total for critical flows | Time series (percentage) | Last 24 hours | E.g., checkout completion rate, payment success rate. Alert on drop below baseline. |
| **Revenue Indicators** [CUSTOMIZE] | `business.revenue_cents_total` or equivalent | Time series + cumulative stat | Last 24 hours | Daily cumulative overlay. Budget anomaly alert at 20% below daily average. |
| **Feature Flag Status** (optional) | Active flags, percentage of traffic per variant | Table | Current state | Correlate feature flag changes with metric shifts during incident investigation. |

> **Note:** Business metric panels are inherently [CUSTOMIZE]-heavy. Work with product and business stakeholders to identify the 4-6 metrics that best indicate "the product is working." Update this dashboard as the product evolves.

### 2.4 Security Events Dashboard

**Purpose:** Concentrated view of security-relevant activity for both real-time monitoring and audit review.

| Panel | Metric(s) | Visualization | Time Range Default | Notes |
|---|---|---|---|---|
| **Authentication Attempts** | `auth.login_attempts_total` by `result` (success/failure) | Time series (stacked) | Last 24 hours | Overlay failure rate as percentage. |
| **Auth Failure Rate** | Failed / total authentication attempts | Time series (percentage) | Last 6 hours | Threshold line at baseline. Alert at 5x baseline in 10 min window. |
| **Failed Auth by Source IP** | `auth.login_attempts_total` where `result=failure`, grouped by masked IP | Top-N table | Last 1 hour | Top 20 source IPs by failure count. Supports brute-force detection. |
| **Authorization Denials** | `authz.denials_total` by `resource`, `action` | Time series + table | Last 24 hours | Spikes indicate misconfiguration or probing. |
| **Token Operations** | `auth.token_refresh_total`, `auth.token_revocation_total` | Time series | Last 24 hours | Unusual spikes in revocations may indicate compromise. |
| **Rate Limiting Events** | `ratelimit.triggered_total` by `endpoint`, `client` | Time series + table | Last 6 hours | Identify clients hitting rate limits repeatedly. |
| **Security Event Log Stream** | Last N log entries with `event_category = "security"` | Log panel / table | Last 1 hour | Filterable. Links to full log entry. |
| **API Key Usage** [CUSTOMIZE] | Requests by API key or service account | Table | Last 24 hours | Identify unused keys, anomalous usage patterns. |

---

## 3. Alert Baselines

The following alert rules are **mandatory** for every production service. Each alert must be configured in the alerting system and connected to the appropriate notification channel before production deployment.

### 3.1 Mandatory Alert Definitions

| Alert Name | Condition | Duration | Severity | Runbook Link | Notification Channel |
|---|---|---|---|---|---|
| `{service}.http.error-rate-high` | 5xx error rate > 1% of total requests | Sustained 5 min | P2 - High | `docs/runbooks/{service}/error-rate-high.md` | [CUSTOMIZE: e.g., #alerts-critical Slack + PagerDuty] |
| `{service}.http.error-rate-critical` | 5xx error rate > 5% of total requests | Sustained 3 min | P1 - Critical | `docs/runbooks/{service}/error-rate-critical.md` | [CUSTOMIZE: PagerDuty + phone escalation] |
| `{service}.http.latency-p99-exceeded` | P99 request latency exceeds SLO target [CUSTOMIZE: e.g., 500ms for API, 2s for web] | Sustained 5 min | P2 - High | `docs/runbooks/{service}/latency-p99-exceeded.md` | [CUSTOMIZE] |
| `{service}.jobs.{job_name}.stalled` | No successful background job completion in 2x the scheduled interval | Immediate (0 min) | P1 - Critical | `docs/runbooks/{service}/job-stalled.md` | [CUSTOMIZE] |
| `{service}.auth.failure-spike` | Authentication failure rate > 5x rolling baseline | Within 10 min window | P2 - High | `docs/runbooks/{service}/auth-failure-spike.md` | [CUSTOMIZE: security channel + on-call] |
| `{service}.auth.brute-force-detected` | > 20 auth failures from single source in 5 min | Immediate | P1 - Critical | `docs/runbooks/{service}/brute-force-response.md` | [CUSTOMIZE: security incident channel] |
| `{service}.infra.cpu-high` | CPU utilization > 90% | Sustained 10 min | P3 - Medium | `docs/runbooks/{service}/cpu-high.md` | [CUSTOMIZE: Slack only] |
| `{service}.infra.memory-high` | Memory utilization > 95% | Sustained 5 min | P2 - High | `docs/runbooks/{service}/memory-high.md` | [CUSTOMIZE] |
| `{service}.infra.disk-high` | Disk usage > 85% | Sustained 15 min | P2 - High | `docs/runbooks/{service}/disk-high.md` | [CUSTOMIZE] |
| `{service}.infra.db-connections-exhausted` | Active DB connections > 80% of pool max | Sustained 5 min | P2 - High | `docs/runbooks/{service}/db-connections.md` | [CUSTOMIZE] |
| `{service}.business.budget-anomaly` | Revenue/transaction volume > 20% below daily rolling average | Sustained 1 hour | P3 - Medium | `docs/runbooks/{service}/budget-anomaly.md` | [CUSTOMIZE: business + engineering channel] |
| `{service}.business.transaction-drop` | Key transaction volume drops > 30% from 7-day rolling average | Sustained 30 min | P2 - High | `docs/runbooks/{service}/transaction-drop.md` | [CUSTOMIZE] |

### 3.2 Alert Requirements Checklist

Every alert configured in the system **must** include all of the following fields. Alerts missing any field will be rejected during the production readiness review.

| Required Field | Description | Example |
|---|---|---|
| **Title** | Human-readable alert name following the `{service}.{component}.{condition}` convention. | `user-service.auth.failure-spike` |
| **Description** | One to three sentences explaining what this alert means, what it indicates, and the potential impact. | `"Authentication failure rate has exceeded 5x the rolling 7-day baseline within a 10-minute window. This may indicate a credential stuffing attack or an issue with the identity provider."` |
| **Severity** | P1 (Critical), P2 (High), P3 (Medium), or P4 (Low) per the severity table in `telemetry-requirements.md`. | `P2 - High` |
| **Runbook Link** | Absolute or repo-relative link to the runbook that describes triage and remediation steps for this specific alert. | `docs/runbooks/user-service/auth-failure-spike.md` |
| **Notification Channel** | Where the alert notification is sent. Must include at least one monitored channel. | `#alerts-critical (Slack)`, `PagerDuty on-call schedule: user-service-primary` |
| **Owner** | Team or individual responsible for responding to this alert. | `Identity Team` or `@oncall-user-service` |
| **Threshold** | Exact numeric threshold and comparison operator. | `> 5x rolling_baseline within 10m` |
| **Duration / Window** | How long the condition must persist before the alert fires. | `Sustained 5 min` or `Within 10 min window` |
| **Auto-Resolve** | Whether the alert auto-resolves when the condition clears, and after how long. | `Auto-resolve after 10 min below threshold` |
| **Silencing Rules** | Conditions under which the alert should be silenced (e.g., during planned maintenance). | `Silence during maintenance windows tagged {service}` |

---

## 4. Dashboard Organization

### 4.1 Naming Convention

```
{service} — {category}
```

Examples:
- `user-service — Service Health`
- `user-service — Infrastructure`
- `user-service — Business Metrics`
- `user-service — Security Events`
- `platform — Cross-Service Overview` (aggregated view)

### 4.2 Dashboard Hierarchy

```
Platform Overview (all services)
├── {service-a} — Service Health
│   ├── {service-a} — Infrastructure
│   ├── {service-a} — Business Metrics
│   └── {service-a} — Security Events
├── {service-b} — Service Health
│   ├── {service-b} — Infrastructure
│   ├── {service-b} — Business Metrics
│   └── {service-b} — Security Events
└── Shared Infrastructure
    ├── Database Cluster Health
    ├── Message Queue Health
    ├── Cache Cluster Health
    └── CDN / Edge Health [CUSTOMIZE]
```

### 4.3 Cross-Service Overview Dashboard

In addition to per-service dashboards, a **Platform Overview** dashboard must aggregate:

| Panel | Content |
|---|---|
| Service Status Matrix | Green/yellow/red per service based on error rate and latency against SLO |
| Aggregate Error Rate | Combined 5xx rate across all services |
| Aggregate Latency | P99 across all services, broken out per service |
| Deployment Events | Annotated on time series — correlate deploys with metric changes |
| Active Alerts | List of currently firing alerts with severity and duration |
| On-Call Info | Current on-call engineer(s) from PagerDuty/Opsgenie schedule |

---

## 5. SLO Integration

Dashboards must display SLO compliance alongside raw metrics.

| SLO Panel | Description |
|---|---|
| **Error Budget Remaining** | Percentage of error budget consumed in the current window (rolling 30 days). Color: green > 50% remaining, yellow > 20%, red below. |
| **SLO Burn Rate** | Rate at which error budget is being consumed. Alert if burn rate projects budget exhaustion before window ends. |
| **SLO Compliance History** | Monthly SLO compliance over the last 12 months. Trend line. |

SLO targets are defined per service in the service specification. [CUSTOMIZE: link to SLO definitions document or embed targets here.]

Default SLO targets if not otherwise specified:

| Metric | Target |
|---|---|
| Availability (non-5xx responses) | 99.9% over 30-day rolling window |
| Latency P99 | < 500ms for APIs, < 2s for web page loads [CUSTOMIZE] |
| Background Job Success Rate | > 99.5% over 7-day rolling window |

---

## 6. Dashboard Review and Maintenance

| Activity | Frequency | Owner |
|---|---|---|
| Verify all panels render data | Every deployment | Deploying engineer |
| Review alert thresholds against actual traffic patterns | Monthly | On-call team lead |
| Update business metric panels | When product metrics change | Product + Engineering |
| Full dashboard audit (remove stale panels, add missing coverage) | Quarterly | Platform team |
| SLO target review | Quarterly | Engineering leadership |

---

## 7. Production Readiness Checklist — Dashboards

Before a service is approved for production, the following must be verified:

- [ ] Service Health dashboard exists and all panels render data in staging.
- [ ] Infrastructure Health dashboard exists and all panels render data.
- [ ] Business Metrics dashboard exists with at least 3 product-relevant panels.
- [ ] Security Events dashboard exists and displays auth/authz event data.
- [ ] All mandatory alerts from Section 3.1 are configured and tested (fire and resolve verified in staging).
- [ ] Every alert has a title, description, severity, runbook link, and notification channel.
- [ ] Runbooks for all alerts exist and have been reviewed by at least one on-call engineer.
- [ ] SLO panels display error budget and burn rate.
- [ ] Cross-service overview dashboard includes the new service.
- [ ] Dashboard access control is configured (read access for engineering, write access for dashboard owners only).
- [ ] Deployment annotations are configured to appear on time series panels.
