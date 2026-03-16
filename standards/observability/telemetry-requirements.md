# Telemetry Requirements

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | Telemetry Requirements Standard                    |
| Owner        | Engineering / Platform Team [CUSTOMIZE]             |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Define per-feature telemetry obligations for metrics, traces, and alerts so every production feature ships with observable, actionable instrumentation from day one. |

---

## 1. Scope

Every feature that reaches production **must** ship with telemetry covering three pillars:

1. **Metrics** — what to count and measure.
2. **Traces** — distributed spans and context propagation.
3. **Alerts** — thresholds, severity, ownership, and runbook links.

No feature may be marked "done" in a sprint review unless the telemetry checklist below is satisfied and the corresponding dashboards render data in the staging environment.

---

## 2. Alert Naming Convention

All alerts follow a strict dot-delimited naming pattern:

```
{service}.{component}.{condition}
```

| Segment     | Description                                | Examples                          |
|-------------|--------------------------------------------|-----------------------------------|
| `service`   | Deployment unit or microservice name       | `api-gateway`, `billing-worker`   |
| `component` | Logical subsystem within the service       | `auth`, `payments`, `scheduler`   |
| `condition` | What is wrong — past tense or threshold    | `error-rate-high`, `latency-p99-exceeded`, `queue-depth-critical` |

**Examples of fully qualified alert names:**

- `api-gateway.auth.error-rate-high`
- `billing-worker.invoicing.job-stalled`
- `user-service.profile.latency-p99-exceeded`

Every alert **must** include a `runbook` field linking to the corresponding runbook in the operations documentation. Alerts without runbook links will be rejected in code review.

---

## 3. Per-Feature Telemetry Template

When writing a feature specification or completing implementation, copy the template below into the feature document and fill in every row.

### 3.1 Metrics

| Metric Name | Type (Counter / Gauge / Histogram / Summary) | Description | Labels | Unit | Alert Threshold | Dashboard Panel |
|---|---|---|---|---|---|---|
| `{service}.{component}.requests_total` | Counter | Total requests handled | `method`, `status`, `endpoint` | count | See alert table | Service Health |
| `{service}.{component}.request_duration_seconds` | Histogram | Latency per request | `method`, `endpoint` | seconds | P99 > SLO | Service Health |
| `{service}.{component}.errors_total` | Counter | Errors by type | `error_type`, `endpoint` | count | >1% of traffic sustained 5 min | Service Health |
| `{service}.{component}.inflight_requests` | Gauge | Currently processing | `endpoint` | count | >80% capacity | Infrastructure |
| *Add feature-specific metrics here* | | | | | | |

### 3.2 Traces

| Span Name | Parent Span | Attributes | Events | Status Codes |
|---|---|---|---|---|
| `{component}.handle_request` | Root / Ingress | `user.id`, `request.id`, `tenant.id` [CUSTOMIZE] | `validation.complete`, `authz.checked` | OK, ERROR |
| `{component}.call_downstream` | `handle_request` | `downstream.service`, `downstream.method` | `request.sent`, `response.received` | OK, ERROR, TIMEOUT |
| `{component}.db_query` | `handle_request` | `db.system`, `db.statement` (sanitized), `db.operation` | `query.start`, `query.end` | OK, ERROR |
| `{component}.publish_event` | `handle_request` | `messaging.system`, `messaging.destination` | `message.published` | OK, ERROR |
| *Add feature-specific spans here* | | | | |

**Context Propagation Requirements:**

- All outbound HTTP calls **must** propagate `traceparent` and `tracestate` headers (W3C Trace Context).
- All message queue publishes **must** include trace context in message attributes/headers.
- Background jobs **must** link back to the originating trace via `trace_id` and create a new child span under the originating span.
- Database queries **must** be captured as child spans with sanitized statement attributes (no literal parameter values).

### 3.3 Alerts

| Alert Name | Severity | Condition | Duration | Who Is Paged | Runbook Link | Notification Channel |
|---|---|---|---|---|---|---|
| `{service}.{component}.error-rate-high` | P2 - High | Error rate > 1% of total requests | 5 min sustained | On-call engineer | `docs/runbooks/{service}/{component}-error-rate-high.md` | [CUSTOMIZE: #alerts-critical Slack, PagerDuty] |
| `{service}.{component}.latency-p99-exceeded` | P2 - High | P99 latency > SLO target | 5 min sustained | On-call engineer | `docs/runbooks/{service}/{component}-latency-p99.md` | [CUSTOMIZE] |
| `{service}.{component}.job-stalled` | P1 - Critical | No successful run in 2x scheduled interval | Immediate | On-call engineer + team lead | `docs/runbooks/{service}/{component}-job-stalled.md` | [CUSTOMIZE] |
| `{service}.{component}.dependency-down` | P2 - High | Downstream error rate > 50% | 3 min sustained | On-call engineer | `docs/runbooks/{service}/{component}-dependency-down.md` | [CUSTOMIZE] |
| *Add feature-specific alerts here* | | | | | | |

**Severity Definitions:**

| Severity | Label | Response Time | Escalation |
|---|---|---|---|
| P1 | Critical | 15 min acknowledge, 1 hr mitigate | Immediate page; escalate to engineering lead after 30 min |
| P2 | High | 30 min acknowledge, 4 hr mitigate | Page on-call; escalate after 2 hr |
| P3 | Medium | Next business day | Slack notification; ticket created |
| P4 | Low | Within current sprint | Ticket created; no notification |

---

## 4. Starter Telemetry Categories

The following categories are **mandatory** for any service shipping to production. Each must have at least the listed metrics, traces, and alerts defined before the production readiness review.

### 4.1 Authentication Events

| Aspect | Requirements |
|---|---|
| **Metrics** | `auth.login_attempts_total` (labels: `method`, `result`), `auth.token_refresh_total`, `auth.session_duration_seconds` (histogram), `auth.mfa_challenge_total` (labels: `type`, `result`) |
| **Traces** | Span for each auth flow step: credential validation, MFA challenge, token issuance, session creation. Each span carries `user.id` (hashed if PII policy requires) and `auth.method`. |
| **Alerts** | `{service}.auth.failure-rate-high` — auth failures > 5x rolling baseline in 10 min window (P2). `{service}.auth.brute-force-detected` — >20 failures from single IP in 5 min (P1, also triggers security event). |
| **Runbooks** | Auth failure triage, brute-force response, token service degradation. |

### 4.2 External Integration Calls

| Aspect | Requirements |
|---|---|
| **Metrics** | `integration.requests_total` (labels: `partner`, `method`, `status`), `integration.request_duration_seconds` (histogram, labels: `partner`), `integration.circuit_breaker_state` (gauge: 0=closed, 1=half-open, 2=open) |
| **Traces** | Dedicated span per outbound call with attributes: `peer.service`, `http.method`, `http.status_code`, `http.url` (sanitized — no tokens/keys in path). Retry attempts are child spans. |
| **Alerts** | `{service}.integration.{partner}.error-rate-high` — >5% errors sustained 5 min (P2). `{service}.integration.{partner}.circuit-open` — circuit breaker opened (P2). `{service}.integration.{partner}.latency-degraded` — P95 > 2x baseline for 10 min (P3). |
| **Runbooks** | Partner escalation contacts, circuit breaker manual override, fallback activation. |

### 4.3 Background Jobs

| Aspect | Requirements |
|---|---|
| **Metrics** | `jobs.executions_total` (labels: `job_name`, `result`), `jobs.duration_seconds` (histogram), `jobs.queue_depth` (gauge), `jobs.last_success_timestamp` (gauge) |
| **Traces** | Each job execution is a new trace linked to originating request trace if applicable. Spans: `job.dequeue`, `job.execute`, `job.complete` or `job.fail`. Attributes include `job.name`, `job.attempt`, `job.queue`. |
| **Alerts** | `{service}.jobs.{job_name}.stalled` — no success in 2x scheduled interval (P1). `{service}.jobs.{job_name}.failure-rate-high` — >10% failure rate over 1 hr (P2). `{service}.jobs.queue-depth-critical` — depth > threshold for 15 min (P2). |
| **Runbooks** | Job replay procedure, dead-letter queue drain, manual trigger instructions. |

### 4.4 Data Mutations

| Aspect | Requirements |
|---|---|
| **Metrics** | `data.mutations_total` (labels: `entity`, `operation`), `data.mutation_duration_seconds` (histogram), `data.mutation_errors_total` (labels: `entity`, `error_type`) |
| **Traces** | Mutation operations are spans under the request trace. Attributes: `db.operation` (CREATE/UPDATE/DELETE), `db.table`, `mutation.entity_id` (if non-PII), `mutation.fields_changed_count`. No raw field values in span attributes. |
| **Alerts** | `{service}.data.mutation-error-rate-high` — >0.5% mutation errors sustained 5 min (P2). `{service}.data.write-latency-degraded` — P95 write latency > 2x baseline for 10 min (P3). |
| **Runbooks** | Database connection pool exhaustion, migration rollback, data consistency verification. |

### 4.5 Error Rates by Endpoint

| Aspect | Requirements |
|---|---|
| **Metrics** | `http.server.requests_total` (labels: `method`, `route`, `status`), `http.server.request_duration_seconds` (histogram, labels: `method`, `route`), `http.server.response_size_bytes` (histogram) |
| **Traces** | Root span per inbound request. Attributes: `http.method`, `http.route`, `http.status_code`, `http.request_content_length`, `user.id` (hashed). Error spans include `exception.type`, `exception.message` (sanitized). |
| **Alerts** | `{service}.http.{route}.error-rate-high` — 5xx rate > 1% sustained 5 min (P2). `{service}.http.global.error-rate-critical` — aggregate 5xx > 5% sustained 3 min (P1). `{service}.http.{route}.latency-p99-exceeded` — P99 > SLO for 5 min (P2). |
| **Runbooks** | Per-endpoint error triage, upstream dependency check, rollback procedure. |

---

## 5. Telemetry Review Checklist

Before any feature moves to production, the following must be verified:

- [ ] All metrics from the telemetry template are emitting in staging.
- [ ] All traces show correct parent-child relationships and context propagation across service boundaries.
- [ ] All alerts are configured with correct thresholds, severity, ownership, and runbook links.
- [ ] Dashboard panels are rendering metric data (see `dashboard-requirements.md`).
- [ ] Runbook for each alert exists and has been reviewed by at least one on-call engineer.
- [ ] PII is not leaked in metric labels, span attributes, or log fields (cross-reference `pii-field-registry-template.md`).
- [ ] Cardinality of metric labels has been assessed — no unbounded label values (e.g., user IDs as label values are forbidden).
- [ ] Trace sampling configuration is documented — default 100% in staging, [CUSTOMIZE: production sampling rate, e.g., 10% baseline with tail-based sampling for errors].

---

## 6. Instrumentation Standards

### 6.1 Metric Naming

- Use snake_case.
- Prefix with the logical service or component name.
- Suffix with the unit: `_seconds`, `_bytes`, `_total`, `_ratio`.
- Histograms use the measured unit as suffix (e.g., `_seconds`, `_bytes`).
- Counters always end in `_total`.

### 6.2 Span Naming

- Use dot-delimited names: `{component}.{operation}`.
- Operations use verb form: `handle_request`, `call_downstream`, `execute_query`.
- Never include variable data (IDs, paths) in span names — use attributes instead.

### 6.3 Attribute Naming

- Follow OpenTelemetry semantic conventions where applicable.
- Custom attributes use `{domain}.{attribute}` format (e.g., `billing.plan_id`, `tenant.tier`).
- Never store raw PII in attributes — hash or mask per the PII field registry.

---

## 7. Tooling References

| Concern | Recommended Tooling [CUSTOMIZE] |
|---|---|
| Metrics collection | Prometheus / OpenTelemetry Collector |
| Tracing backend | Jaeger / Tempo / Honeycomb / Datadog APM |
| Alerting | Prometheus Alertmanager / PagerDuty / Opsgenie |
| Dashboards | Grafana / Datadog Dashboards |
| Log aggregation | See `structured-log-schema.md` |

---

## 8. Exceptions and Waivers

Any deviation from this standard requires:

1. Written justification in the feature specification.
2. Approval from the platform/observability team lead.
3. A follow-up ticket with a deadline to close the telemetry gap (maximum one sprint after launch).

No feature may launch with zero telemetry. Partial coverage may be accepted with an approved waiver and remediation plan.
