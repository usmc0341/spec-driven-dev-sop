---
title: "Runbook Template"
owner: "[CUSTOMIZE] SRE / Platform Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Canonical template for operational runbooks. Every production-facing service
  must have at least one runbook per alert that pages on-call. Runbooks are
  written for an engineer who has never seen the system before, operating under
  stress at 3 AM. Every instruction must be copy-pasteable and every decision
  point must produce a clear, binary signal.
---

# Runbook: [SERVICE/ALERT NAME]

> **Audience:** On-call engineers, incident commanders, and escalation contacts.
> **Writing standard:** Assume the reader has terminal access but zero prior
> context about this service. Every command must be copy-pasteable. Every
> decision must reduce to a yes/no check.

---

## Metadata

| Field               | Value                                                      |
|---------------------|------------------------------------------------------------|
| **Service**         | [CUSTOMIZE] Name of the service or component               |
| **Alert Name**      | [CUSTOMIZE] Exact alert name as it appears in the monitoring system |
| **Runbook Owner**   | [CUSTOMIZE] Team or individual responsible for maintenance  |
| **Last Drill Date** | [CUSTOMIZE] YYYY-MM-DD of last tabletop or live drill      |
| **Review Cadence**  | Quarterly, or after every incident that uses this runbook   |

---

## 1. Trigger

Describe the exact condition that activates this runbook. Be precise enough that
the on-call engineer knows, without ambiguity, that this is the correct runbook
to follow.

**Alert / Symptom:**
<!-- Example: PagerDuty alert "db-primary-connection-pool-exhausted" fires when
the connection pool utilization exceeds 90% for 5 consecutive minutes. -->

[CUSTOMIZE] Paste the exact alert name, threshold, and evaluation window.

**Where to see the alert:**
- Monitoring dashboard: [CUSTOMIZE] URL
- Alert channel: [CUSTOMIZE] Slack channel / PagerDuty service

**How to confirm the alert is real (not a false positive):**

1. Open the dashboard at [CUSTOMIZE: URL].
2. Verify that the metric [CUSTOMIZE: metric name] is above [CUSTOMIZE: threshold] for the past [CUSTOMIZE: window].
3. Check if the alert auto-resolved in the last 2 minutes. If yes, monitor for 10 minutes before closing.
4. If the metric is below threshold and no auto-resolve occurred, check for monitoring pipeline lag (see step 2 in Triage).

---

## 2. Severity Classification

Assign severity based on the impact matrix below. If unsure, **always round up**
to the higher severity. You can downgrade later; you cannot un-lose the first
15 minutes of an SEV-1.

| Severity | Criteria | Response SLA | Escalation Required |
|----------|----------|-------------|---------------------|
| **SEV-1** | Service fully unavailable to all users, data loss confirmed or likely, revenue impact > $[CUSTOMIZE]/min | Acknowledge: 5 min, Mitigate: 30 min | Immediate: Incident Commander + VP Engineering + affected team leads |
| **SEV-2** | Service degraded for >25% of users, single critical workflow blocked, no data loss confirmed | Acknowledge: 15 min, Mitigate: 1 hr | Within 15 min: Incident Commander + owning team lead |
| **SEV-3** | Service degraded for <25% of users, non-critical workflow impacted, workaround exists | Acknowledge: 30 min, Mitigate: 4 hr | Within 1 hr: Owning team on-call |

**For this runbook, the typical severity is:** [CUSTOMIZE] SEV-1 / SEV-2 / SEV-3

---

## 3. Triage Steps

Follow these steps in order. Each step produces a clear signal. Do not skip
steps even if you think you know the answer — under stress, assumptions kill.

### Step 1: Establish the blast radius

**Goal:** Determine how many users / systems are affected.

```bash
# [CUSTOMIZE] Replace with your actual observability query
# Example: Check error rate by endpoint over the last 15 minutes
curl -s "https://[MONITORING_HOST]/api/v1/query?query=rate(http_requests_total{status=~'5..'}[5m])" | jq '.data.result[] | {endpoint: .metric.endpoint, rate: .value[1]}'
```

**Signal:**
- If error rate is > [CUSTOMIZE: threshold] across all endpoints → SEV-1, proceed to Step 2.
- If error rate is > [CUSTOMIZE: threshold] on a single endpoint → SEV-2, proceed to Step 2.
- If error rate is within normal bounds → Possible false alarm. Check monitoring pipeline health (Step 2), then close if confirmed false.

### Step 2: Check monitoring pipeline health

**Goal:** Rule out a monitoring failure masquerading as a service issue.

```bash
# [CUSTOMIZE] Verify that recent metrics are arriving
curl -s "https://[MONITORING_HOST]/api/v1/query?query=up{job='[SERVICE_NAME]'}" | jq '.data.result[] | {instance: .metric.instance, up: .value[1]}'
```

**Signal:**
- If all instances report `up=1` and data is fresh (timestamp within last 2 min) → Monitoring is healthy. The alert is real.
- If instances report `up=0` or data is stale → Monitoring pipeline issue. Escalate to the observability team AND continue treating the service alert as real until confirmed otherwise.

### Step 3: Identify the failure domain

**Goal:** Narrow down whether the issue is application, infrastructure, or external dependency.

```bash
# [CUSTOMIZE] Check application health endpoint
curl -sf https://[SERVICE_HOST]/healthz | jq .

# [CUSTOMIZE] Check infrastructure (e.g., Kubernetes pod status)
kubectl get pods -n [NAMESPACE] -l app=[SERVICE_NAME] -o wide

# [CUSTOMIZE] Check external dependency status
curl -sf https://[DEPENDENCY_HOST]/status | jq .
```

**Signal:**
- Health endpoint returns unhealthy → Application issue. Go to Section 5 (Resolution Steps).
- Pods in CrashLoopBackOff / OOMKilled → Infrastructure issue. Go to Section 5, Infrastructure subsection.
- External dependency returning errors → External issue. Go to Section 5, External Dependency subsection.

### Step 4: Correlate with recent changes

**Goal:** Determine if a recent deployment or config change caused the issue.

```bash
# [CUSTOMIZE] Check recent deployments
kubectl rollout history deployment/[SERVICE_NAME] -n [NAMESPACE]

# [CUSTOMIZE] Check recent config changes
git log --oneline --since="2 hours ago" -- config/
```

**Signal:**
- Deployment occurred within the last [CUSTOMIZE: 2 hours] → Likely regression. Consider rollback (Section 5).
- Config change occurred within the last [CUSTOMIZE: 2 hours] → Likely misconfiguration. Consider config revert (Section 5).
- No recent changes → Organic failure. Continue with root cause analysis in Section 5.

---

## 4. Escalation Path

Escalate when any of the following conditions are true. Do not wait. Do not try
to be a hero. Escalation is not a sign of failure; delayed escalation is.

### When to Escalate

| Condition | Escalation Target | How to Contact |
|-----------|-------------------|----------------|
| You cannot determine the blast radius within 10 minutes | Incident Commander | [CUSTOMIZE] PagerDuty escalation policy / Slack: #incident-response |
| SEV-1 confirmed | VP Engineering + Incident Commander | [CUSTOMIZE] PagerDuty critical escalation / Phone tree |
| Root cause involves a system you do not own | Owning team on-call | [CUSTOMIZE] PagerDuty service for that team |
| Mitigation requires production database access | DBA on-call | [CUSTOMIZE] PagerDuty DBA escalation |
| Customer data exposure suspected | Security on-call + Legal | [CUSTOMIZE] PagerDuty security escalation. Do NOT discuss in public channels. |
| Issue persists > 30 minutes with no clear path to resolution | Engineering Director | [CUSTOMIZE] Phone / PagerDuty executive escalation |

### Escalation message template

When you escalate, include this information (copy-paste and fill in):

```
ESCALATION — [SERVICE_NAME] — [SEV-LEVEL]
When: [UTC timestamp when issue started]
What: [One-sentence description of the symptom]
Impact: [Number of users / systems affected, revenue estimate if known]
What I've tried: [Bulleted list of triage steps completed]
What I need: [Specific ask — access, expertise, approval, etc.]
Incident channel: [Link to Slack channel or war room]
```

---

## 5. Resolution Steps

### 5a. Rollback a Bad Deployment

Use this when triage Step 4 identified a recent deployment as the likely cause.

1. Confirm the previous known-good revision:
   ```bash
   # [CUSTOMIZE] Get rollout history
   kubectl rollout history deployment/[SERVICE_NAME] -n [NAMESPACE]
   ```
2. Execute the rollback:
   ```bash
   # [CUSTOMIZE] Roll back to the previous revision
   kubectl rollout undo deployment/[SERVICE_NAME] -n [NAMESPACE]
   ```
3. Monitor the rollout:
   ```bash
   kubectl rollout status deployment/[SERVICE_NAME] -n [NAMESPACE] --timeout=300s
   ```
4. Verify health (see Section 6).

### 5b. Revert a Configuration Change

Use this when triage Step 4 identified a recent config change as the likely cause.

1. Identify the offending change:
   ```bash
   # [CUSTOMIZE] View recent config changes with diffs
   git log --oneline -p --since="2 hours ago" -- config/
   ```
2. Revert the change:
   ```bash
   # [CUSTOMIZE] Revert the specific commit
   git revert [COMMIT_SHA] --no-edit
   git push origin main
   ```
3. Trigger a config reload or redeploy as required by the service.
4. Verify health (see Section 6).

### 5c. Restart the Service

Use this as a temporary mitigation when root cause is unclear but the service is
in a bad state (e.g., memory leak, deadlock, corrupted cache).

1. Perform a rolling restart (not a hard kill) to maintain availability:
   ```bash
   # [CUSTOMIZE] Rolling restart
   kubectl rollout restart deployment/[SERVICE_NAME] -n [NAMESPACE]
   ```
2. Monitor the restart:
   ```bash
   kubectl rollout status deployment/[SERVICE_NAME] -n [NAMESPACE] --timeout=300s
   ```
3. Verify health (see Section 6).
4. **Important:** A restart is a band-aid. File a follow-up ticket for root cause investigation.

### 5d. External Dependency Failure

Use this when triage Step 3 identified an external dependency as the failure domain.

1. Check the vendor's status page: [CUSTOMIZE: URL]
2. If the vendor confirms an outage:
   - Enable the circuit breaker / fallback if available: [CUSTOMIZE: how to enable]
   - Communicate to stakeholders that the issue is upstream.
   - Monitor the vendor's status page for resolution.
3. If the vendor does NOT confirm an outage:
   - Check network connectivity from the service to the dependency.
   - Check if credentials / API keys have expired: [CUSTOMIZE: where creds are stored, how to validate]
   - Escalate to the vendor's support channel: [CUSTOMIZE: support contact]

### 5e. [CUSTOMIZE: Service-Specific Resolution]

Add additional resolution procedures specific to this service. Follow the same
pattern: numbered steps, copy-pasteable commands, clear decision points.

---

## 6. Resolution Verification

Do not close the incident or silence the alert until every check below passes.

### Automated Checks

```bash
# [CUSTOMIZE] Verify the health endpoint returns healthy
curl -sf https://[SERVICE_HOST]/healthz | jq .

# [CUSTOMIZE] Verify error rate has returned to baseline
curl -s "https://[MONITORING_HOST]/api/v1/query?query=rate(http_requests_total{status=~'5..', job='[SERVICE_NAME]'}[5m])" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: normal error rate threshold]

# [CUSTOMIZE] Verify latency has returned to baseline
curl -s "https://[MONITORING_HOST]/api/v1/query?query=histogram_quantile(0.99, rate(http_request_duration_seconds_bucket{job='[SERVICE_NAME]'}[5m]))" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: p99 latency SLO, e.g., 0.5 seconds]
```

### Manual Checks

1. Confirm the original alert has auto-resolved or manually resolve it after verification.
2. Check the user-facing workflow end-to-end: [CUSTOMIZE: describe the critical user journey to test].
3. Review logs for the past 10 minutes to confirm no new errors related to the incident:
   ```bash
   # [CUSTOMIZE] Tail recent logs
   kubectl logs -n [NAMESPACE] -l app=[SERVICE_NAME] --since=10m | grep -i "error\|fatal\|panic" | tail -20
   ```
4. Monitor dashboards for 15 minutes after resolution to confirm stability.

### Sign-off

- [ ] Health endpoint returns healthy
- [ ] Error rate below SLO threshold for 15 consecutive minutes
- [ ] Latency below SLO threshold for 15 consecutive minutes
- [ ] No new error log entries related to the incident
- [ ] Original alert resolved
- [ ] Stakeholders notified of resolution

---

## 7. Post-Incident

After the incident is resolved:

1. **Within 1 hour:** Post a brief summary in the incident channel.
2. **Within 24 hours:** Create a post-incident review document using the [Post-Incident Template](../post-incident/post-incident-template.md).
3. **Within 5 business days:** Complete the full post-incident review with root cause, contributing factors, and corrective actions.
4. **Link:** [CUSTOMIZE] Post-incident document: `docs/incidents/INC-YYYY-NNN.md`

---

## Appendix: Related Resources

| Resource | Link |
|----------|------|
| Service dashboard | [CUSTOMIZE] URL |
| Service repository | [CUSTOMIZE] URL |
| On-call schedule | [CUSTOMIZE] URL |
| Dependency map | [CUSTOMIZE] URL |
| SLO dashboard | [CUSTOMIZE] URL |
| Previous incidents | [CUSTOMIZE] URL to incident archive |

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
