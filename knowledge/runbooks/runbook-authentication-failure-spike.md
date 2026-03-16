---
title: "Runbook: Authentication Failure Spike"
owner: "[CUSTOMIZE] SRE / Platform Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Operational runbook for diagnosing and responding to authentication failure
  spikes. Covers triage to distinguish between credential stuffing attacks,
  expired secrets/certificates, misconfiguration, and legitimate user issues.
  Includes response procedures for each root cause and escalation criteria for
  confirmed attacks versus operational errors.
---

# Runbook: Authentication Failure Spike

> **Audience:** On-call engineers, incident commanders, security on-call.
> **Assumption:** You have terminal access, read access to the monitoring system,
> and read access to authentication logs. For blocking IPs or modifying auth
> configuration, you need security team approval or incident commander
> authorization.

---

## 1. Trigger

This runbook applies when the following condition is met:

| Alert / Symptom | Threshold | Evaluation Window |
|-----------------|-----------|-------------------|
| `auth-failure-spike` | Authentication failure count exceeds **5x the rolling 24-hour baseline** | 10-minute rolling window |

**Supporting symptoms that may co-occur:**

| Symptom | Significance |
|---------|-------------|
| Login page latency spike | Auth service under load from attack or misconfiguration |
| Account lockout count spike | Users being locked out — indicates either attack or legitimate credential issue |
| Geographic anomaly in auth failures | Failures concentrated from unusual regions — suggests credential stuffing |
| Single endpoint failure spike | Failures isolated to one endpoint (e.g., API auth vs. web login) — suggests misconfiguration or expired service credential |
| Success rate unchanged despite failure spike | Failures are additive (attack traffic) not replacement (broken auth) |

**Where to see the alert:**
- Authentication dashboard: [CUSTOMIZE] URL
- Alert channel: [CUSTOMIZE] #security-alerts or PagerDuty service name

**Typical severity:** SEV-2 initially. Escalate to SEV-1 if confirmed credential stuffing attack with account compromise, or if legitimate users are unable to authenticate.

---

## 2. Severity Classification

| Severity | Condition |
|----------|-----------|
| **SEV-1** | All users unable to authenticate (auth service down or critically misconfigured); confirmed account takeover in progress; data breach suspected |
| **SEV-2** | Auth failure rate elevated but some users can still authenticate; credential stuffing detected but no confirmed compromise; expired secret affecting one service |
| **SEV-3** | Auth failures elevated for a small user segment; intermittent failures with workaround available; single non-critical service affected |

---

## 3. Triage Steps

The goal of triage is to answer one question: **Is this an attack, an operational error, or a legitimate user issue?** The answer determines which response path to follow.

### Step 1: Characterize the failure pattern

**Goal:** Determine the shape of the failure spike to narrow the root cause.

```bash
# [CUSTOMIZE] Get auth failure count over the last 30 minutes, broken down by 1-minute buckets
curl -s "https://[MONITORING_HOST]/api/v1/query_range?query=sum(rate(auth_failures_total[1m]))&start=$(date -u -v-30M '+%Y-%m-%dT%H:%M:%SZ')&end=$(date -u '+%Y-%m-%dT%H:%M:%SZ')&step=60" | jq '.data.result[0].values[] | {time: .[0], rate: .[1]}'

# [CUSTOMIZE] Get auth failures broken down by failure reason
curl -s "https://[MONITORING_HOST]/api/v1/query?query=sum(rate(auth_failures_total[10m])) by (reason)" | jq '.data.result[] | {reason: .metric.reason, rate: .value[1]}'

# [CUSTOMIZE] Get auth failures broken down by endpoint/method
curl -s "https://[MONITORING_HOST]/api/v1/query?query=sum(rate(auth_failures_total[10m])) by (endpoint, method)" | jq '.data.result[] | {endpoint: .metric.endpoint, method: .metric.method, rate: .value[1]}'
```

**Record these values:**
- Failure rate (current): _______________
- Failure rate (baseline): _______________
- Multiplier (current / baseline): _______________
- Dominant failure reason: _______________
- Affected endpoint(s): _______________

**Signal interpretation:**

| Pattern | Likely Cause | Next Step |
|---------|-------------|-----------|
| Failures reason = "invalid_credentials", spread across many distinct users/IPs | Credential stuffing attack | Go to Step 2a |
| Failures reason = "invalid_credentials", concentrated on few accounts | Brute force on specific accounts | Go to Step 2a |
| Failures reason = "expired_token" or "invalid_signature" | Expired secret or signing key | Go to Step 2b |
| Failures reason = "invalid_client" or "unauthorized_client" | Service credential misconfiguration | Go to Step 2b |
| Failures across all reasons, sudden onset correlated with deployment | Deployment broke auth | Go to Step 2c |
| Failures reason = "account_locked" spike | Downstream effect of one of the above | Determine the upstream cause first |

### Step 2a: Investigate credential stuffing / brute force

**Goal:** Confirm whether the failure pattern matches an attack.

```bash
# [CUSTOMIZE] Get the top source IPs for auth failures in the last 10 minutes
curl -s "https://[MONITORING_HOST]/api/v1/query?query=topk(20, sum(rate(auth_failures_total[10m])) by (source_ip))" | jq '.data.result[] | {ip: .metric.source_ip, rate: .value[1]}'

# [CUSTOMIZE] Check geographic distribution of failing IPs
# (Requires a GeoIP-enriched log or separate lookup)
curl -s "https://[MONITORING_HOST]/api/v1/query?query=sum(rate(auth_failures_total[10m])) by (geo_country)" | jq '.data.result[] | {country: .metric.geo_country, rate: .value[1]}'

# [CUSTOMIZE] Check if the same usernames are being targeted repeatedly
# Example: query auth logs for the most frequently failing usernames
curl -s "https://[LOG_HOST]/api/search" -d '{
  "query": "event.type:auth_failure AND @timestamp:[now-10m TO now]",
  "aggs": {"top_users": {"terms": {"field": "username", "size": 20}}}
}' | jq '.aggregations.top_users.buckets[] | {username: .key, count: .doc_count}'

# [CUSTOMIZE] Check if any targeted accounts have succeeded (account compromise indicator)
curl -s "https://[LOG_HOST]/api/search" -d '{
  "query": "event.type:auth_success AND username:([LIST_OF_TARGETED_USERNAMES]) AND @timestamp:[now-10m TO now]",
  "size": 50
}' | jq '.hits.hits[]._source | {username: .username, source_ip: .source_ip, timestamp: .["@timestamp"]}'
```

**Attack confirmation checklist:**

- [ ] Failures come from many distinct IPs (distributed attack) OR a few IPs with very high volume (focused attack)
- [ ] Many distinct usernames are being tried (credential list) OR one account is targeted (brute force)
- [ ] Failure reasons are predominantly "invalid_credentials"
- [ ] Source IPs are concentrated in unexpected geographic regions
- [ ] Auth success rate for legitimate users is unchanged (attack traffic is additive)
- [ ] User-agent strings are uniform or synthetic

If 3+ of the above are checked → **Confirmed attack.** Go to Section 4, Response A.

If targeted accounts also show successful logins from unusual IPs → **Confirmed account compromise.** Immediately escalate to SEV-1 and go to Section 4, Response A with compromise addendum.

### Step 2b: Investigate expired secrets / misconfiguration

**Goal:** Determine if a credential, certificate, or signing key has expired or been misconfigured.

```bash
# [CUSTOMIZE] Check auth service JWT signing key expiry
kubectl exec -n [NAMESPACE] deployment/[AUTH_SERVICE] -- cat /etc/auth/jwt-signing-key.json | jq '.expiry'

# [CUSTOMIZE] Check OAuth client credentials in secrets manager
aws secretsmanager describe-secret --secret-id "[AUTH_SERVICE]-oauth-client-secret" --query '{LastRotated: LastRotatedDate, NextRotation: NextRotationDate}' --output table

# [CUSTOMIZE] Check TLS certificate expiry for auth endpoints
echo | openssl s_client -connect [AUTH_HOST]:443 -servername [AUTH_HOST] 2>/dev/null | openssl x509 -noout -dates

# [CUSTOMIZE] Check if the auth provider (IdP) has changed their signing keys
# For OIDC: compare the cached JWKS with the live JWKS
kubectl exec -n [NAMESPACE] deployment/[AUTH_SERVICE] -- curl -s https://[IDP_HOST]/.well-known/jwks.json | jq '.keys[].kid'
# Compare with the cached version:
kubectl exec -n [NAMESPACE] deployment/[AUTH_SERVICE] -- cat /tmp/cached-jwks.json | jq '.keys[].kid'

# [CUSTOMIZE] Check for recent config changes to auth settings
git log --oneline --since="4 hours ago" -- config/auth/ config/oauth/ config/jwt/
```

**Signal:**

| Finding | Cause | Next Step |
|---------|-------|-----------|
| JWT signing key expired | Expired signing key | Section 4, Response B |
| OAuth client secret rotation date is past | Expired OAuth secret | Section 4, Response B |
| TLS cert expired on auth endpoint | Expired TLS certificate | Section 4, Response B |
| JWKS key IDs differ between cached and live | IdP rotated keys, service has stale cache | Section 4, Response B |
| Recent config change to auth settings | Misconfiguration | Section 4, Response C |

### Step 2c: Investigate deployment-related auth breakage

**Goal:** Determine if a recent deployment broke authentication.

```bash
# [CUSTOMIZE] Check recent deployments of the auth service
kubectl rollout history deployment/[AUTH_SERVICE] -n [NAMESPACE] | tail -5

# [CUSTOMIZE] Check recent deployments of services that depend on auth
for svc in [SERVICE_1] [SERVICE_2] [SERVICE_3]; do
  echo "--- $svc ---"
  kubectl rollout history deployment/$svc -n [NAMESPACE] | tail -3
done

# [CUSTOMIZE] Diff the auth-related config between current and previous revision
kubectl rollout history deployment/[AUTH_SERVICE] -n [NAMESPACE] --revision=[CURRENT] -o json | jq '.spec.template.spec.containers[0].env' > /tmp/auth-env-current.json
kubectl rollout history deployment/[AUTH_SERVICE] -n [NAMESPACE] --revision=[PREVIOUS] -o json | jq '.spec.template.spec.containers[0].env' > /tmp/auth-env-previous.json
diff /tmp/auth-env-previous.json /tmp/auth-env-current.json
```

**Signal:**
- Recent deployment correlates with failure start → Deployment regression. Go to Section 4, Response C.
- No recent deployments → Not deployment-related. Re-evaluate Steps 2a and 2b.

---

## 4. Response by Root Cause

### Response A: Credential Stuffing / Brute Force Attack

**Severity:** SEV-2 if no account compromise. SEV-1 if account compromise confirmed.

**Immediate actions (within 15 minutes):**

1. **Enable enhanced rate limiting on the auth endpoint:**
   ```bash
   # [CUSTOMIZE] Apply aggressive rate limiting via WAF or reverse proxy
   # Example: AWS WAF rate rule
   aws wafv2 update-rate-based-rule --name auth-rate-limit --scope REGIONAL --rate-limit 100 --action Block

   # Example: Nginx rate limit (if applicable)
   # Add to nginx config: limit_req zone=auth burst=10 nodelay;
   ```

2. **Block the most aggressive source IPs (if concentrated):**
   ```bash
   # [CUSTOMIZE] Add IPs to the WAF blocklist
   # Example: AWS WAF IP set
   aws wafv2 update-ip-set --name blocked-auth-attackers --scope REGIONAL --addresses "[IP_1]/32" "[IP_2]/32" "[IP_3]/32"
   ```

3. **Enable CAPTCHA on the login flow (if not already active):**
   ```bash
   # [CUSTOMIZE] Enable CAPTCHA via feature flag
   curl -X PUT "https://[FEATURE_FLAG_HOST]/api/flags/auth-captcha-enabled" -H "Authorization: Bearer [TOKEN]" -d '{"enabled": true}'
   ```

4. **Escalate to Security on-call:**
   ```
   SECURITY ESCALATION — Credential Stuffing Attack
   When: [UTC timestamp]
   Scale: [Number of distinct IPs, number of targeted accounts]
   Account compromise: [Yes/No — if yes, list affected accounts]
   Actions taken: [Rate limiting enabled, IPs blocked, CAPTCHA enabled]
   Auth failure dashboard: [URL]
   Incident channel: [Slack link]
   ```

**If account compromise is confirmed (additional steps):**

5. **Force password reset on compromised accounts:**
   ```bash
   # [CUSTOMIZE] Force password reset via admin API
   for user in [COMPROMISED_USER_1] [COMPROMISED_USER_2]; do
     curl -X POST "https://[AUTH_ADMIN_API]/users/$user/force-password-reset" -H "Authorization: Bearer [ADMIN_TOKEN]"
   done
   ```

6. **Revoke all active sessions for compromised accounts:**
   ```bash
   # [CUSTOMIZE] Revoke sessions
   for user in [COMPROMISED_USER_1] [COMPROMISED_USER_2]; do
     curl -X POST "https://[AUTH_ADMIN_API]/users/$user/revoke-sessions" -H "Authorization: Bearer [ADMIN_TOKEN]"
   done
   ```

7. **Notify affected users** via the out-of-band communication channel (email from a known sender, NOT via the potentially compromised account).

8. **Preserve logs for forensic analysis.** Do not delete or rotate auth logs until Security has confirmed they have captured what they need.

**Escalation trigger for confirmed attack:**
- Escalate to Security on-call immediately (do not wait for Step 1 completion).
- If account compromise is confirmed, escalate to Security Lead + Legal (potential data breach notification obligations).
- If the attack is sustained (> 1 hour) and rate limiting is insufficient, escalate to Infrastructure Lead for additional mitigation (CDN-level blocking, geo-blocking).

### Response B: Expired Secrets / Certificates

**Severity:** SEV-2 typically. SEV-1 if the expired secret prevents all authentication.

1. **Identify the expired credential** (from Step 2b findings):
   - JWT signing key
   - OAuth client secret
   - TLS certificate
   - IdP JWKS cache

2. **Rotate the expired credential:**

   For JWT signing key:
   ```bash
   # [CUSTOMIZE] Generate a new signing key and deploy it
   # The specific method depends on your auth service implementation.
   # Example: trigger key rotation via admin endpoint
   kubectl exec -n [NAMESPACE] deployment/[AUTH_SERVICE] -- curl -X POST http://localhost:[ADMIN_PORT]/admin/rotate-signing-key
   ```

   For OAuth client secret:
   ```bash
   # [CUSTOMIZE] After regenerating the secret in the IdP dashboard:
   aws secretsmanager update-secret --secret-id "[AUTH_SERVICE]-oauth-client-secret" --secret-string "[NEW_SECRET_VALUE]"

   # Restart the service to pick up the new secret
   kubectl rollout restart deployment/[AUTH_SERVICE] -n [NAMESPACE]
   kubectl rollout status deployment/[AUTH_SERVICE] -n [NAMESPACE] --timeout=300s
   ```

   For TLS certificate:
   ```bash
   # [CUSTOMIZE] Renew the certificate
   # If using cert-manager:
   kubectl delete certificate [CERT_NAME] -n [NAMESPACE]
   # cert-manager will automatically re-issue

   # If manually managed:
   # Upload the new cert and restart the service
   kubectl create secret tls [SECRET_NAME] --cert=new-cert.pem --key=new-key.pem -n [NAMESPACE] --dry-run=client -o yaml | kubectl apply -f -
   kubectl rollout restart deployment/[AUTH_SERVICE] -n [NAMESPACE]
   ```

   For stale IdP JWKS cache:
   ```bash
   # [CUSTOMIZE] Clear the JWKS cache
   kubectl exec -n [NAMESPACE] deployment/[AUTH_SERVICE] -- curl -X POST http://localhost:[ADMIN_PORT]/admin/clear-jwks-cache

   # Or restart the service
   kubectl rollout restart deployment/[AUTH_SERVICE] -n [NAMESPACE]
   ```

3. **Verify auth is working** (Section 5).

4. **Follow-up:** File a ticket to fix the automated rotation that failed. Ensure monitoring alerts on credential expiry with at least 14 days lead time.

**Escalation trigger for operational error:**
- Escalate to the auth service owning team if rotation requires code changes.
- Escalate to the IdP vendor if the issue is on their side (e.g., they rotated keys without notice).
- Do NOT escalate to Security unless there is evidence of compromise.

### Response C: Misconfiguration / Deployment Regression

**Severity:** SEV-2 typically. SEV-1 if all users are affected.

1. **Roll back the offending deployment:**
   ```bash
   # [CUSTOMIZE] Roll back the auth service
   kubectl rollout undo deployment/[AUTH_SERVICE] -n [NAMESPACE]
   kubectl rollout status deployment/[AUTH_SERVICE] -n [NAMESPACE] --timeout=300s
   ```

   Or, if the issue is in a dependent service:
   ```bash
   # [CUSTOMIZE] Roll back the dependent service
   kubectl rollout undo deployment/[AFFECTED_SERVICE] -n [NAMESPACE]
   kubectl rollout status deployment/[AFFECTED_SERVICE] -n [NAMESPACE] --timeout=300s
   ```

2. **If the issue is a config change (not a deployment):**
   ```bash
   # [CUSTOMIZE] Revert the config change
   git revert [COMMIT_SHA] --no-edit
   git push origin main
   # Trigger config reload or redeployment
   ```

3. **Verify auth is working** (Section 5).

4. **Follow-up:** File a ticket to investigate why the deployment/config change broke auth. Add auth-specific integration tests to the CI pipeline for the service.

---

## 5. Resolution Verification

Do not close the incident until all checks pass.

```bash
# [CUSTOMIZE] Verify auth failure rate has returned to baseline
curl -s "https://[MONITORING_HOST]/api/v1/query?query=sum(rate(auth_failures_total[5m]))" | jq '.data.result[0].value[1]'
# Expected: within 2x of the 24-hour baseline

# [CUSTOMIZE] Verify auth success rate is normal
curl -s "https://[MONITORING_HOST]/api/v1/query?query=sum(rate(auth_successes_total[5m])) / (sum(rate(auth_successes_total[5m])) + sum(rate(auth_failures_total[5m])))" | jq '.data.result[0].value[1]'
# Expected: > [CUSTOMIZE: normal success rate, e.g., 0.95]

# [CUSTOMIZE] Verify login latency is normal
curl -s "https://[MONITORING_HOST]/api/v1/query?query=histogram_quantile(0.99, rate(auth_request_duration_seconds_bucket[5m]))" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: p99 latency SLO]

# [CUSTOMIZE] Verify no users are still locked out (if lockouts occurred)
curl -s "https://[AUTH_ADMIN_API]/users?locked=true&locked_since=$(date -u -v-1H '+%Y-%m-%dT%H:%M:%SZ')" -H "Authorization: Bearer [ADMIN_TOKEN]" | jq '.total_count'
# Expected: 0 (or known pre-existing count)
```

**Manual verification:**

1. Log in as a test user from a known-good IP.
2. Verify OAuth/SSO flow works end-to-end (if applicable).
3. Check that previously locked-out users can log in after password reset (if lockouts occurred).
4. Monitor dashboards for 30 minutes after resolution (longer than usual because auth failures can have delayed cascading effects).

**Sign-off checklist:**

- [ ] Auth failure rate within 2x of baseline for 30 consecutive minutes
- [ ] Auth success rate above SLO for 30 consecutive minutes
- [ ] Login latency below SLO
- [ ] No unexpected account lockouts
- [ ] Rate limiting / CAPTCHA / IP blocks reviewed and adjusted to appropriate ongoing levels
- [ ] (If attack) Security on-call has confirmed they have the data they need
- [ ] (If attack with compromise) Affected users notified and passwords reset
- [ ] Stakeholders notified of resolution

---

## 6. Escalation Summary

| Root Cause | Escalation Target | When to Escalate |
|------------|-------------------|------------------|
| Credential stuffing (no compromise) | Security on-call | Immediately upon confirmation |
| Credential stuffing (with compromise) | Security Lead + Legal + Incident Commander | Immediately upon confirmation — SEV-1 |
| Sustained attack (> 1 hr) | Infrastructure Lead + Security Lead | When rate limiting alone is insufficient |
| Expired secret (operational) | Auth service team | When rotation requires code changes |
| Expired IdP key (vendor) | Vendor support | Immediately; parallel to internal mitigation |
| Deployment regression | Deploying team | After rollback, for root cause investigation |
| All users locked out | Incident Commander + Auth service team | Immediately — SEV-1 |

---

## 7. Post-Incident

1. Create a post-incident review: [Post-Incident Template](../post-incident/post-incident-template.md)
2. For attacks:
   - Share threat intelligence (IPs, patterns, user-agents) with the Security team for blocklist updates.
   - Evaluate whether additional controls are needed (MFA enforcement, credential breach detection, bot detection).
   - Review rate limiting thresholds and adjust if they were insufficient.
3. For operational errors:
   - Add automated expiry monitoring for all auth-related secrets and certificates.
   - Add auth-specific smoke tests to the deployment pipeline.
   - Review the credential rotation runbook and ensure it covers the scenario encountered.
4. Update this runbook with any new findings.

---

## Appendix: Authentication Failure Reason Reference

| Reason Code | Meaning | Typical Cause |
|-------------|---------|---------------|
| `invalid_credentials` | Username exists but password is wrong | User error, credential stuffing, brute force |
| `user_not_found` | Username does not exist in the system | Typo, credential stuffing with random usernames |
| `account_locked` | Account temporarily locked due to too many failures | Consequence of attack or repeated user error |
| `expired_token` | JWT or session token has expired | Normal expiry, clock skew, or signing key rotation |
| `invalid_signature` | Token signature does not match | Signing key mismatch, token tampering, key rotation |
| `invalid_client` | OAuth client ID or secret is invalid | Misconfiguration, expired client secret |
| `unauthorized_client` | OAuth client not authorized for the requested grant | Misconfiguration, scope change |
| `mfa_required` | MFA challenge not completed | User hasn't completed MFA, client doesn't support MFA |
| `mfa_failed` | MFA code incorrect | User error, time drift on TOTP |

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
