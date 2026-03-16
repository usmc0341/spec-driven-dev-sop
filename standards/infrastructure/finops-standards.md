---
title: FinOps Standards
owner: "[CUSTOMIZE] Engineering Lead / Platform Team"
author: "[CUSTOMIZE] Your Name"
status: Active
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define cost management as a non-functional requirement with the same rigor as
  performance, security, and reliability. These standards establish mandatory cost
  tagging, visibility requirements, pre-deployment cost estimation, review cadences,
  rightsizing processes, dev environment controls, and cost ownership
  accountability. Cloud cost is not an afterthought -- it is an engineering
  constraint.
---

# FinOps Standards

> **Philosophy:** Cost is a non-functional requirement (NFR). It belongs in the
> architecture decision process alongside latency, availability, and security. A
> system that meets its SLOs but costs 10x more than projected is not well-engineered.
> Every engineer is responsible for the cost of the infrastructure they provision.

---

## 1. Cost Tagging

Every cloud resource must carry the tags defined in the organization's
[tagging policy](../../infrastructure/tagging/tagging-policy.md). Cost tagging is
the foundation of all FinOps practices. Without accurate tags, cost cannot be
allocated, anomalies cannot be investigated, and accountability is impossible.

### 1.1 Required Tags for Cost Allocation

The following tags from the tagging policy are specifically required for cost
allocation. They must be present on every billable resource.

| Tag Key | Purpose | Source |
|---|---|---|
| `project` | Allocates cost to a product or project. | tagging-policy.md |
| `environment` | Distinguishes dev/staging/prod costs. | tagging-policy.md |
| `owner` | Identifies the team responsible for the cost. | tagging-policy.md |
| `cost-center` | Maps to the finance cost-center code for budgeting. | tagging-policy.md |

### 1.2 Enforcement

- **Untagged resources are compliance violations.** They are flagged in the weekly compliance report and must be remediated within 5 business days.
- **CI enforcement:** The Terraform/IaC pipeline rejects `terraform plan` for resources missing required tags. This is enforced by policy-as-code (OPA, Sentinel, or equivalent). See [terraform-standards.md](../../infrastructure/terraform/terraform-standards.md).
- **Retroactive tagging:** Resources created before this policy was enforced are tagged as part of a one-time remediation sprint. After remediation, untagged resources are treated as violations.

### 1.3 Tag Auditing

| Audit | Frequency | Owner | Action on Violation |
|---|---|---|---|
| Automated tag compliance scan | Daily | Platform team | Untagged resources flagged in Slack/email. |
| Tag accuracy review (are tags correct, not just present?) | Monthly | Cost owner (Section 7) | Mislabeled resources corrected. |
| Orphaned resource scan (resources with tags pointing to deleted projects) | Weekly | Platform team | Resources flagged for decommission review. |

---

## 2. Visibility Before Production

Cost must be visible before a service reaches production. Launching a service
without cost observability is equivalent to launching without monitoring.

### 2.1 Per-Environment Cost Dashboard

Every environment (dev, staging, production) must have a cost dashboard showing:

| Panel | Description |
|---|---|
| **Daily cost by service** | Stacked bar chart or line chart showing cost per service per day. |
| **Cost by resource type** | Breakdown of cost by compute, storage, network, database, etc. |
| **Month-to-date total** | Running total for the current month. |
| **Projected month-end cost** | Linear projection based on current spend rate. |
| **Cost vs. budget** | Actual spend compared to the allocated budget with percentage utilization. |
| **Cost per transaction** | Total cost divided by total transactions (requests, jobs, events). This is the unit economics metric. |

<!-- [CUSTOMIZE] Use your cloud provider's cost explorer (AWS Cost Explorer, GCP Billing, Azure Cost Management) or a third-party tool (Kubecost, Infracost, CloudHealth, Vantage). -->

### 2.2 Budget Alerts

| Alert Threshold | Action |
|---|---|
| **80% of monthly budget** | Notification to the cost owner and engineering manager. Review spend trajectory. Identify any anomalies. |
| **100% of monthly budget** | Alert to the cost owner, engineering manager, and director. Mandatory review within 24 hours. No new resource provisioning until the review is complete (exceptions: incident response, security). |
| **120% of monthly budget** | Escalation to VP Engineering. Treated as a cost incident (see Section 7.3). |

### 2.3 Anomaly Detection

Configure automated anomaly detection to identify unexpected cost spikes:

| Parameter | Value |
|---|---|
| **Detection method** | `[CUSTOMIZE]` (Cloud provider native anomaly detection, or custom: flag daily cost >2x the 7-day average.) |
| **Alert channel** | `[CUSTOMIZE]` (Slack channel, PagerDuty, email) |
| **Response SLA** | Anomalies are investigated within 4 hours during business hours, next business day outside hours. |

### 2.4 Cost-Per-Transaction Metric

Every production service must track a cost-per-transaction (or cost-per-unit) metric:

```
cost_per_transaction = total_infrastructure_cost / total_transactions
```

This metric is displayed on the service's operational dashboard alongside latency
and error rate. It enables the team to detect cost efficiency degradation even when
total cost is within budget (e.g., cost per transaction doubles because of an
inefficient code change, but total cost stays flat because traffic is down).

---

## 3. Pre-Deployment Cost Estimation

Every infrastructure change must include a cost estimate before it is deployed.

### 3.1 Cost Impact in Pull Requests

Every PR that modifies infrastructure code (Terraform, CloudFormation, Pulumi,
Kubernetes manifests, or equivalent) must include a cost impact estimate. This is
automated via tools like Infracost or equivalent.

```yaml
# [CUSTOMIZE] Example CI step for cost estimation.
cost_estimate:
  stage: plan
  script:
    - infracost breakdown --path . --format json --out-file infracost.json
    - infracost comment github --path infracost.json --repo $REPO --pull-request $PR_NUMBER --behavior update
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      changes:
        - "terraform/**"
        - "infrastructure/**"
```

### 3.2 Approval Thresholds

| Monthly Cost Increase | Approval Required |
|---|---|
| < $100/month | No additional approval. Standard PR review. |
| $100 -- $500/month | Engineering manager acknowledgment in PR comment. |
| $500 -- $2,000/month | Engineering manager approval + cost owner review. |
| > $2,000/month | `[CUSTOMIZE]` Director or VP approval. Architecture review required. |

<!-- [CUSTOMIZE] Adjust the dollar thresholds to match your organization's scale. A startup may use $50/$200/$1,000. An enterprise may use $1,000/$5,000/$20,000. -->

### 3.3 Scale Projections

For any new service or significant infrastructure change, the PR must include cost
projections at 10x, 100x, and 1000x the current expected load. This prevents
deploying architectures with non-linear cost scaling.

| Scale | Expected Load | Estimated Monthly Cost | Cost Scaling Factor | Notes |
|---|---|---|---|---|
| **1x (current)** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | Baseline | |
| **10x** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` (e.g., 8x -- near-linear, acceptable) | `[CUSTOMIZE]` |
| **100x** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` (e.g., 60x -- sub-linear due to reserved capacity) | `[CUSTOMIZE]` |
| **1000x** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` (e.g., 400x -- architecture change needed at this scale) | `[CUSTOMIZE]` |

If the cost scaling factor is super-linear (e.g., 100x load = 200x cost), the
architecture must be reviewed before deployment.

---

## 4. Review Cadence

### 4.1 Weekly: Anomaly Report

| Parameter | Value |
|---|---|
| **Frequency** | Weekly (automated, delivered Monday morning) |
| **Content** | Cost anomalies detected in the past 7 days, untagged resource violations, orphaned resources, dev environment cost summary. |
| **Distribution** | Cost owners + engineering managers |
| **Action** | Anomalies must be acknowledged (explained or investigated) within 48 hours. |

### 4.2 Monthly: Cost Review Meeting

| Parameter | Value |
|---|---|
| **Frequency** | Monthly (recurring calendar event) |
| **Duration** | 30 minutes |
| **Attendees** | Cost owners for all services, engineering manager, finance representative `[CUSTOMIZE]` |
| **Agenda** | 1. Month-over-month cost change (total and per-service). 2. Budget vs. actual for each cost center. 3. Cost-per-transaction trends. 4. Anomaly review (unresolved from weekly reports). 5. Upcoming changes with significant cost impact. 6. Action items from previous meeting. |
| **Output** | Meeting notes with action items assigned to owners and due dates. |

### 4.3 Quarterly: Rightsizing Review

| Parameter | Value |
|---|---|
| **Frequency** | Quarterly (aligned with SLO review) |
| **Duration** | 60 minutes |
| **Scope** | All production resources. |
| **Activities** | 1. Review reserved capacity (RI/Savings Plans) utilization and coverage. 2. Identify over-provisioned resources (CPU <20% average, memory <30% average). 3. Identify under-provisioned resources (CPU >80% average, memory >80% average). 4. Review storage growth trends and archival opportunities. 5. Review data transfer costs and optimization opportunities. 6. Review dev/staging environment costs vs. budget. |
| **Output** | Rightsizing recommendations with estimated savings. Action items with owners and deadlines. |

---

## 5. Rightsizing Standards

### 5.1 Post-Launch Review

Every new service or significant infrastructure change must undergo a rightsizing
review **30 days after launch**. The initial provisioning is always an estimate;
30 days of production data reveals the actual resource requirements.

| Review Item | Metric | Action Threshold |
|---|---|---|
| **Compute (CPU)** | Average CPU utilization over 30 days | < 20% average: downsize. > 80% average: upsize. |
| **Compute (Memory)** | Average memory utilization over 30 days | < 30% average: downsize. > 80% average: upsize. |
| **Storage** | Storage utilization and growth rate | < 30% utilized with no growth trend: reduce allocation. > 80% utilized: plan expansion. |
| **Database** | IOPS utilization, connection pool usage, storage | < 20% IOPS average: consider smaller instance. > 80% IOPS average: upsize. |

### 5.2 Reserved Capacity

| Parameter | Policy |
|---|---|
| **Review frequency** | Quarterly |
| **Coverage target** | 70-80% of stable, predictable workloads covered by reserved capacity (RIs, Savings Plans, CUDs). |
| **Commitment term** | 1-year commitments preferred. 3-year only for workloads with >2 years of stable history and architecture confidence. |
| **Approval** | Reserved capacity purchases > $1,000/month require engineering manager + finance approval. `[CUSTOMIZE]` |

### 5.3 Idle Resource Detection

| Resource Type | "Idle" Definition | Detection Frequency | Action |
|---|---|---|---|
| **Compute instances** | < 5% average CPU for 7 consecutive days | Weekly | Flag to owner. If no response in 5 business days, schedule for termination. |
| **Load balancers** | Zero requests for 7 consecutive days | Weekly | Flag to owner. |
| **Elastic IPs / static IPs** | Unattached for 7 consecutive days | Weekly | Release. |
| **Storage volumes** | Unattached for 14 consecutive days | Weekly | Snapshot and delete. |
| **Database instances** | Zero connections for 7 consecutive days | Weekly | Flag to owner. |

### 5.4 Data Transfer Review

Data transfer costs are frequently overlooked and can represent 20% or more of the
cloud bill. Any service where data transfer exceeds 20% of total cost must undergo
a transfer optimization review.

| Optimization | Applicability |
|---|---|
| **Use private endpoints** | All inter-service communication within the same cloud provider. |
| **Use CDN for static assets** | Any static content served >1,000 times/day. |
| **Compress responses** | All HTTP APIs. |
| **Colocate services** | Services that exchange high volumes of data should be in the same region/availability zone. |
| **Cache at the edge** | Responses that are cacheable (same response for same request within a TTL). |

---

## 6. Development Environment Controls

Development and staging environments are cost leaks. Without controls, they
silently consume budget that could fund production infrastructure.

### 6.1 Auto-Shutdown

| Requirement | Policy |
|---|---|
| **Off-hours shutdown** | Non-production environments (dev, staging) are automatically shut down outside business hours. Default: weekdays 08:00-20:00 `[CUSTOMIZE]` in the team's primary timezone. |
| **Weekend shutdown** | Non-production environments are shut down on weekends unless an explicit exception is granted. |
| **Implementation** | Lambda/Cloud Function on a cron schedule, or Kubernetes CronJob that scales non-prod namespaces to zero. |
| **Override** | Developers can override the shutdown for a specific environment for up to 24 hours via a self-service tool (Slack bot, CLI command, etc.). The override is logged. |

### 6.2 Separate Budget

| Requirement | Policy |
|---|---|
| **Budget isolation** | Development and staging environments have their own budget, separate from production. |
| **Budget target** | Dev + staging combined should not exceed `[CUSTOMIZE]` 20% of production cost. |
| **Alert thresholds** | Same as production (80%, 100%, 120%). |

### 6.3 Long-Running Resource Justification

| Requirement | Policy |
|---|---|
| **Justification required** | Any non-production resource that runs continuously for >30 days requires a written justification filed as a ticket. |
| **Review** | The cost owner reviews long-running dev resources monthly. |
| **Default action** | Long-running dev resources without justification are terminated with 5 business days notice. |

---

## 7. Cost Responsibility

### 7.1 Designated Cost Owner

Every service in the service inventory has a designated cost owner. The cost owner
is accountable for the service's cloud spend.

| Field | Value |
|---|---|
| **Cost Owner** | `[CUSTOMIZE]` (The engineering manager or tech lead for the service. Same as the error budget owner where possible.) |
| **Responsibilities** | 1. Monitor the service's cost dashboard daily. 2. Investigate anomalies within 4 hours. 3. Attend the monthly cost review meeting. 4. Approve cost-impacting PRs above the threshold. 5. Conduct the quarterly rightsizing review. 6. Report cost concerns to the engineering manager. |

### 7.2 On-Call Cost Awareness

The on-call engineer is responsible for cost awareness during their rotation:

| Responsibility | Detail |
|---|---|
| **Cost anomaly response** | If a cost anomaly alert fires during the on-call rotation, the on-call engineer investigates alongside the cost owner. |
| **Runaway resource detection** | During incident response, the on-call engineer checks for runaway resources (auto-scaling gone wild, infinite retry loops creating resources, etc.). |
| **Post-incident cost review** | After any incident, the on-call engineer includes the cost impact in the incident report (additional resources spun up, data transfer spikes, etc.). |

### 7.3 Unexpected Cost Spikes as Incidents

An unexpected cost spike is treated as an incident with the following severity
mapping:

| Cost Spike | Severity | Response |
|---|---|---|
| **> 2x daily average** | Sev-3 (Low) | Investigate within 4 hours during business hours. |
| **> 5x daily average** | Sev-2 (Medium) | Investigate within 1 hour. Notify cost owner and engineering manager. |
| **> 10x daily average** | Sev-1 (High) | Immediate investigation. Incident response process activated. May indicate a security breach (crypto mining), runaway auto-scaling, or a misconfigured service. |

---

## 8. Cost Optimization Checklist

Before any new service reaches production, confirm:

- [ ] All resources are tagged per the tagging policy.
- [ ] Cost dashboard exists for the service with all required panels (Section 2.1).
- [ ] Budget is allocated and alerts are configured (80%, 100%).
- [ ] Cost-per-transaction metric is tracked.
- [ ] Pre-deployment cost estimate is documented in the PR or architecture document.
- [ ] Scale projections (10x, 100x, 1000x) are documented.
- [ ] 30-day post-launch rightsizing review is scheduled.
- [ ] Cost owner is assigned and documented in the service inventory.
- [ ] Dev/staging environments have auto-shutdown configured.
- [ ] Reserved capacity is evaluated for the workload.
