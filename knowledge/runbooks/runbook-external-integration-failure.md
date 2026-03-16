---
title: "Runbook: External Integration Failure"
owner: "[CUSTOMIZE] SRE / Platform Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Operational runbook for diagnosing and resolving failures in external service
  integrations, including timeouts, authentication errors, rate limiting, and
  complete vendor outages. Covers the standard triage sequence, common root
  causes with resolution steps for each, and circuit breaker / fallback
  activation procedures.
---

# Runbook: External Integration Failure

> **Audience:** On-call engineers, incident commanders.
> **Assumption:** You have terminal access, can query the monitoring system, and
> have read access to the secrets manager. You do not need prior knowledge of
> the specific integration that is failing.

---

## 1. Trigger

This runbook applies when any of the following conditions are observed:

| Alert / Symptom | Threshold | Evaluation Window |
|-----------------|-----------|-------------------|
| `integration-error-rate-high` | Error rate for any external integration exceeds 10% of requests | 5-minute rolling window |
| `integration-timeout-spike` | Timeout count for any external integration exceeds 5x the 24-hour baseline | 10-minute rolling window |
| `integration-auth-failure-spike` | Authentication/authorization failure count exceeds 3x baseline | 5-minute rolling window |
| `integration-circuit-breaker-open` | Circuit breaker transitions from closed to open for any integration | Instantaneous |
| Manual report | Engineers or users report that a feature relying on an external service is not working | N/A |

**Where to see the alert:**
- Dashboard: [CUSTOMIZE] URL to integration health dashboard
- Alert channel: [CUSTOMIZE] #integrations-alerts or PagerDuty service name

**Typical severity:** SEV-2 (degraded functionality for users who depend on the integration). Escalate to SEV-1 if the integration is in the critical path for all users (e.g., payment processor, primary auth provider).

---

## 2. Severity Classification

| Severity | Condition |
|----------|-----------|
| **SEV-1** | Payment processing, primary authentication, or data pipeline integration is fully down; no fallback is active; revenue or data loss is occurring |
| **SEV-2** | Non-critical integration is down or critical integration is degraded but fallback is active and functioning |
| **SEV-3** | Non-critical integration experiencing intermittent errors; user impact is minimal; workaround exists |

---

## 3. Triage Steps

### Step 1: Identify the failing integration

**Goal:** Determine which specific integration is failing and the type of failure.

```bash
# [CUSTOMIZE] Query error rates grouped by integration
curl -s "https://[MONITORING_HOST]/api/v1/query?query=sum(rate(integration_requests_total{status='error'}[5m])) by (integration_name)" | jq '.data.result[] | {integration: .metric.integration_name, error_rate: .value[1]}'
```

**Record:**
- Integration name: _______________
- Error type (timeout / auth / 5xx / connection refused): _______________
- Error rate: _______________
- Start time (UTC): _______________

### Step 2: Check the vendor status page

**Goal:** Determine if the vendor has a known outage before investing time in internal investigation.

| Integration | Status Page URL | Support Contact |
|-------------|----------------|-----------------|
| [CUSTOMIZE] Payment Processor | [CUSTOMIZE] https://status.stripe.com | [CUSTOMIZE] support channel |
| [CUSTOMIZE] Email Service | [CUSTOMIZE] https://status.sendgrid.com | [CUSTOMIZE] support channel |
| [CUSTOMIZE] Auth Provider | [CUSTOMIZE] https://status.auth0.com | [CUSTOMIZE] support channel |
| [CUSTOMIZE] Storage Service | [CUSTOMIZE] https://status.aws.amazon.com | [CUSTOMIZE] AWS support |
| [CUSTOMIZE] Search Service | [CUSTOMIZE] https://status.algolia.com | [CUSTOMIZE] support channel |

**Signal:**
- Vendor reports an incident → Vendor-side outage. Skip to Section 4, Cause A.
- Vendor reports all systems operational → Continue to Step 3.
- Vendor status page is itself unreachable → Treat as vendor-side outage AND continue internal investigation in parallel.

### Step 3: Validate credentials and tokens

**Goal:** Determine if the failure is caused by expired, rotated, or revoked credentials.

```bash
# [CUSTOMIZE] Check when the integration credentials were last rotated
# Example using AWS Secrets Manager:
aws secretsmanager describe-secret --secret-id "[INTEGRATION_NAME]-api-key" --query '{LastRotated: LastRotatedDate, NextRotation: NextRotationDate}' --output table

# [CUSTOMIZE] Attempt a minimal authenticated request to the vendor API
# Example: a read-only health or account endpoint
curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $(aws secretsmanager get-secret-value --secret-id '[INTEGRATION_NAME]-api-key' --query 'SecretString' --output text)" "https://[VENDOR_API]/v1/account"
```

**Signal:**
- HTTP 401 / 403 → Credential issue. Skip to Section 4, Cause B.
- HTTP 200 from manual test but application still failing → Application-side issue. Skip to Step 4.
- HTTP 5xx from manual test → Vendor-side issue. Skip to Section 4, Cause A.
- Connection timeout from manual test → Network issue. Skip to Step 4.

### Step 4: Check network path

**Goal:** Determine if there is a network-level issue between our infrastructure and the vendor.

```bash
# [CUSTOMIZE] DNS resolution check
dig +short [VENDOR_API_HOST]

# [CUSTOMIZE] TCP connectivity check
nc -zv [VENDOR_API_HOST] 443 -w 5

# [CUSTOMIZE] Check if egress firewall rules have changed recently
# Example for AWS Security Groups:
aws ec2 describe-security-groups --group-ids [SG_ID] --query 'SecurityGroups[0].IpPermissionsEgress'

# [CUSTOMIZE] Check if there is a proxy / NAT gateway issue
# Example: Check NAT gateway status
aws ec2 describe-nat-gateways --filter "Name=state,Values=available" --query 'NatGateways[*].{Id:NatGatewayId,State:State,PublicIp:NatGatewayAddresses[0].PublicIp}'
```

**Signal:**
- DNS resolution fails → DNS issue. Check DNS configuration, then escalate to network team.
- TCP connection refused or times out → Firewall, security group, or NAT issue. Skip to Section 4, Cause C.
- TCP connects but HTTP fails → TLS or application-layer issue. Check certificate validity, then skip to Section 4, Cause C.

### Step 5: Check application-side configuration

**Goal:** Determine if an application-level change caused the failure.

```bash
# [CUSTOMIZE] Check recent deployments that might have changed integration config
kubectl rollout history deployment/[SERVICE_NAME] -n [NAMESPACE] | tail -5

# [CUSTOMIZE] Check recent config changes
git log --oneline --since="4 hours ago" -- config/integrations/

# [CUSTOMIZE] Check if rate limiting is in effect
curl -s "https://[MONITORING_HOST]/api/v1/query?query=integration_rate_limit_remaining{integration='[INTEGRATION_NAME]'}" | jq '.data.result[0].value[1]'
```

**Signal:**
- Recent deployment correlates with failure start → Deployment regression. Skip to Section 4, Cause D.
- Rate limit remaining is 0 or near 0 → Rate limiting. Skip to Section 4, Cause E.
- No recent changes, no rate limiting → Intermittent vendor issue or undiscovered internal bug. Escalate if unresolved after 15 minutes.

---

## 4. Common Causes and Resolution

### Cause A: Vendor-Side Outage

**Confirmed by:** Vendor status page reports incident, or manual API call returns 5xx / times out, or vendor status page is unreachable.

**Resolution steps:**

1. Activate the circuit breaker if it has not already tripped automatically:
   ```bash
   # [CUSTOMIZE] Manually open the circuit breaker
   # Example: Feature flag system
   curl -X PUT "https://[FEATURE_FLAG_HOST]/api/flags/integration-[NAME]-circuit-breaker" -H "Authorization: Bearer [TOKEN]" -d '{"enabled": true}'
   ```

2. Activate the fallback behavior:
   ```bash
   # [CUSTOMIZE] Enable fallback mode
   # Example: Switch to backup provider or graceful degradation
   curl -X PUT "https://[FEATURE_FLAG_HOST]/api/flags/integration-[NAME]-fallback" -H "Authorization: Bearer [TOKEN]" -d '{"enabled": true, "variant": "graceful-degradation"}'
   ```

3. Notify stakeholders:
   ```
   INTEGRATION OUTAGE — [INTEGRATION_NAME]
   Status: Vendor-confirmed outage
   Impact: [Describe user-facing impact]
   Fallback: [Active / Not available]
   Vendor ETA: [From status page, or "No ETA provided"]
   Our action: Monitoring. Will update every 30 minutes.
   ```

4. Monitor the vendor status page. When the vendor reports resolution:
   - Verify the integration is healthy using Step 3's manual API call.
   - Close the circuit breaker / disable fallback mode.
   - Verify end-to-end health (Section 6).

5. If the vendor does not resolve within [CUSTOMIZE: 2 hours] and there is no fallback, escalate to SEV-1 and engage the vendor's premium support.

### Cause B: Expired or Invalid Credentials

**Confirmed by:** HTTP 401/403 on manual API test, or secrets manager shows credentials past their rotation date.

**Resolution steps:**

1. Determine the credential type:
   - API key → Regenerate in the vendor's dashboard.
   - OAuth client secret → Rotate in the vendor's dashboard.
   - OAuth access token → Force token refresh.
   - mTLS certificate → Check expiry, regenerate if expired.

2. For API key or client secret rotation:
   ```bash
   # [CUSTOMIZE] After generating a new key in the vendor dashboard:
   aws secretsmanager update-secret --secret-id "[INTEGRATION_NAME]-api-key" --secret-string "[NEW_KEY_VALUE]"
   ```

3. Trigger the application to reload credentials:
   ```bash
   # [CUSTOMIZE] Rolling restart to pick up new credentials
   kubectl rollout restart deployment/[SERVICE_NAME] -n [NAMESPACE]
   kubectl rollout status deployment/[SERVICE_NAME] -n [NAMESPACE] --timeout=300s
   ```

4. For OAuth token refresh issues:
   ```bash
   # [CUSTOMIZE] Force a token refresh by clearing the cached token
   kubectl exec -n [NAMESPACE] deployment/[SERVICE_NAME] -- curl -X POST http://localhost:[ADMIN_PORT]/admin/clear-token-cache
   ```

5. Verify the integration is healthy (Section 6).

6. **Root cause follow-up:** File a ticket to investigate why automatic rotation failed. Ensure the rotation schedule in secrets manager is configured correctly.

### Cause C: Network Path Failure

**Confirmed by:** TCP connection refused/timed out, DNS resolution failure, or TLS handshake failure.

**Resolution steps:**

1. If DNS resolution is failing:
   ```bash
   # [CUSTOMIZE] Check if the DNS resolver is healthy
   dig @[DNS_SERVER] [VENDOR_API_HOST]

   # [CUSTOMIZE] Try an alternative DNS resolver
   dig @8.8.8.8 [VENDOR_API_HOST]
   ```
   If internal DNS is failing, escalate to the network/infrastructure team.

2. If the firewall or security group is blocking traffic:
   ```bash
   # [CUSTOMIZE] Check if a recent change removed the egress rule
   aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceType,AttributeValue=AWS::EC2::SecurityGroup --start-time "$(date -u -v-4H '+%Y-%m-%dT%H:%M:%SZ')" --query 'Events[*].{Time:EventTime,Name:EventName,User:Username}'
   ```
   If a rule was removed, restore it. If the change was intentional, escalate to the team that made the change.

3. If the NAT gateway is unhealthy or IP has changed:
   ```bash
   # [CUSTOMIZE] Check NAT gateway health
   aws ec2 describe-nat-gateways --nat-gateway-ids [NAT_GW_ID]
   ```
   If the NAT gateway is in a failed state, failover to a backup NAT gateway or recreate it. Escalate to the infrastructure team.

4. If TLS is failing:
   ```bash
   # [CUSTOMIZE] Check the vendor's TLS certificate
   echo | openssl s_client -connect [VENDOR_API_HOST]:443 -servername [VENDOR_API_HOST] 2>/dev/null | openssl x509 -noout -dates
   ```
   If the vendor's certificate has changed and you are using certificate pinning, update the pinned certificate. If the vendor's certificate is expired, contact the vendor.

5. Verify the integration is healthy (Section 6).

### Cause D: Deployment Regression

**Confirmed by:** Recent deployment correlates with the start of integration failures.

**Resolution steps:**

1. Confirm the correlation:
   ```bash
   # [CUSTOMIZE] Get the deployment timestamp
   kubectl rollout history deployment/[SERVICE_NAME] -n [NAMESPACE] --revision=[LATEST_REVISION]
   ```

2. Roll back:
   ```bash
   kubectl rollout undo deployment/[SERVICE_NAME] -n [NAMESPACE]
   kubectl rollout status deployment/[SERVICE_NAME] -n [NAMESPACE] --timeout=300s
   ```

3. Verify the integration is healthy (Section 6).

4. File a ticket to investigate the regression. Common causes:
   - Changed request/response serialization format.
   - Updated SDK version with breaking changes.
   - Modified timeout or retry configuration.
   - Changed the endpoint URL or API version.

### Cause E: Rate Limiting

**Confirmed by:** Rate limit remaining is 0, vendor returns HTTP 429, or logs show "rate limit exceeded" messages.

**Resolution steps:**

1. Determine the rate limit window and reset time:
   ```bash
   # [CUSTOMIZE] Check rate limit headers from a recent response
   curl -s -D - "https://[VENDOR_API]/v1/[ENDPOINT]" -H "Authorization: Bearer [TOKEN]" -o /dev/null 2>&1 | grep -i "rate-limit\|x-ratelimit\|retry-after"
   ```

2. If the rate limit resets soon (< 15 minutes), wait and monitor.

3. If the rate limit window is long or the issue is recurring:
   - Enable request queuing/throttling on our side:
     ```bash
     # [CUSTOMIZE] Reduce the outgoing request rate
     curl -X PUT "https://[FEATURE_FLAG_HOST]/api/flags/integration-[NAME]-throttle" -H "Authorization: Bearer [TOKEN]" -d '{"enabled": true, "variant": "50-percent"}'
     ```
   - Identify the source of excessive requests:
     ```bash
     # [CUSTOMIZE] Find which endpoint or caller is generating the most requests
     curl -s "https://[MONITORING_HOST]/api/v1/query?query=topk(5, sum(rate(integration_requests_total{integration='[NAME]'}[5m])) by (endpoint, caller))" | jq '.data.result[] | {endpoint: .metric.endpoint, caller: .metric.caller, rate: .value[1]}'
     ```
   - Fix the root cause: caching, deduplication, batching, or reducing polling frequency.

4. If the rate limit is insufficient for legitimate traffic, contact the vendor to request a higher limit.

5. Verify the integration is healthy (Section 6).

---

## 5. Circuit Breaker and Fallback Documentation

### Circuit Breaker Configuration

[CUSTOMIZE] Document the circuit breaker configuration for each integration:

| Integration | Circuit Breaker | Failure Threshold | Recovery Timeout | Half-Open Requests |
|-------------|----------------|-------------------|------------------|--------------------|
| [CUSTOMIZE] Payment Processor | Resilience4j / Hystrix / Custom | 50% failures over 10 requests | 60 seconds | 3 |
| [CUSTOMIZE] Email Service | Feature flag manual | N/A (manual activation) | N/A | N/A |
| [CUSTOMIZE] Auth Provider | No circuit breaker (critical path) | N/A | N/A | N/A |

### Fallback Behavior Per Integration

[CUSTOMIZE] Document what happens when each integration is unavailable:

| Integration | Fallback Mode | User Experience | Data Consistency Impact |
|-------------|--------------|-----------------|------------------------|
| [CUSTOMIZE] Payment Processor | Queue payments for retry | User sees "Payment processing, we'll confirm shortly" | Eventual consistency; payments processed when vendor recovers |
| [CUSTOMIZE] Email Service | Queue emails in dead letter | User does not receive email until vendor recovers; no in-app impact | Emails delivered late but not lost |
| [CUSTOMIZE] Search Service | Fall back to database full-text search | Degraded search quality, slower results | No data impact |
| [CUSTOMIZE] Analytics Service | Drop analytics events silently | No user impact | Analytics data gap for outage duration |

### How to Manually Activate / Deactivate Circuit Breaker

```bash
# [CUSTOMIZE] Open circuit (block all requests to the integration)
curl -X PUT "https://[FEATURE_FLAG_HOST]/api/flags/integration-[NAME]-circuit-breaker" \
  -H "Authorization: Bearer [TOKEN]" \
  -d '{"enabled": true}'

# [CUSTOMIZE] Close circuit (resume normal operation)
curl -X PUT "https://[FEATURE_FLAG_HOST]/api/flags/integration-[NAME]-circuit-breaker" \
  -H "Authorization: Bearer [TOKEN]" \
  -d '{"enabled": false}'
```

---

## 6. Resolution Verification

Do not close the incident until all checks pass.

```bash
# [CUSTOMIZE] Verify the integration error rate has returned to baseline
curl -s "https://[MONITORING_HOST]/api/v1/query?query=rate(integration_requests_total{integration='[NAME]',status='error'}[5m])" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: baseline error rate, e.g., 0.01]

# [CUSTOMIZE] Verify latency is normal
curl -s "https://[MONITORING_HOST]/api/v1/query?query=histogram_quantile(0.99, rate(integration_request_duration_seconds_bucket{integration='[NAME]'}[5m]))" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: p99 latency SLO]

# [CUSTOMIZE] Verify the circuit breaker is closed (normal operation)
curl -s "https://[MONITORING_HOST]/api/v1/query?query=integration_circuit_breaker_state{integration='[NAME]'}" | jq '.data.result[0].value[1]'
# Expected: 0 (closed)
```

**Manual verification:**

1. Trigger a user-facing action that uses the integration and confirm it succeeds end-to-end.
2. Review logs for the past 10 minutes to confirm no new integration errors.
3. Monitor for 15 minutes to confirm stability.

**Sign-off checklist:**

- [ ] Integration error rate below baseline for 15 consecutive minutes
- [ ] Integration latency below SLO for 15 consecutive minutes
- [ ] Circuit breaker in closed (normal) state
- [ ] Fallback mode deactivated (if it was activated)
- [ ] End-to-end user journey verified
- [ ] Stakeholders notified of resolution

---

## 7. Post-Incident

1. Create a post-incident review: [Post-Incident Template](../post-incident/post-incident-template.md)
2. If this was a vendor outage, evaluate whether additional fallback capability is needed.
3. If this was a credential issue, review the credential rotation automation.
4. If this was a rate limiting issue, review caching and request optimization.
5. Update this runbook with any new findings.

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
