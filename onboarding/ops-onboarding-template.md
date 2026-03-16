# Ops Onboarding Guide

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Template**   | Ops / SRE Onboarding                               |
| **Version**    | 1.0.0                                              |
| **Updated**    | 2026-03-16                                         |
| **Owner**      | `[CUSTOMIZE]` Platform / SRE Lead                  |
| **Audience**   | New operations and SRE team members                |
| **Status**     | Template                                           |

---

## 1. Core Responsibilities

<!-- [CUSTOMIZE] Replace these responsibilities with the actual scope of your ops/SRE team. Be specific about which systems this role owns versus shares with dev teams. -->

As an operations team member, you are responsible for:

| Area                        | Description                                                                                          | Shared With           |
|-----------------------------|------------------------------------------------------------------------------------------------------|-----------------------|
| Infrastructure provisioning | Create, update, and decommission cloud resources via IaC (Terraform, Pulumi, CloudFormation).        | `[CUSTOMIZE]`         |
| Deployment pipelines        | Own CI/CD pipeline health, deployment gates, rollback procedures, and artifact management.            | `[CUSTOMIZE]`         |
| Incident response           | Act as first responder for P1/P2 alerts; triage, mitigate, communicate, and drive post-incident review. | `[CUSTOMIZE]`         |
| Monitoring and alerting     | Maintain dashboards, alert rules, SLO definitions, and error-budget tracking.                        | `[CUSTOMIZE]`         |
| Capacity planning           | Monitor resource utilization trends and plan scaling actions before saturation.                       | `[CUSTOMIZE]`         |
| Security operations         | Patch management, secret rotation, access reviews, and vulnerability scan triage.                    | `[CUSTOMIZE]` SecOps  |
| Cost management             | Review cloud spend weekly; identify and act on optimization opportunities.                           | `[CUSTOMIZE]` Finance |
| Runbook maintenance         | Keep operational runbooks current and validated via periodic gameday exercises.                       | `[CUSTOMIZE]`         |

---

## 2. Operational Setup

Complete these steps to gain the access and tooling required for day-to-day operations work.

<!-- [CUSTOMIZE] Replace every step with your actual provisioning process, tools, and approval workflows. -->

### 2.1 Access Provisioning

| System                          | Access Level       | How to Request                                                     | Approver              |
|---------------------------------|--------------------|--------------------------------------------------------------------|----------------------|
| Cloud Console (AWS/GCP/Azure)   | Read + Write       | `[CUSTOMIZE]` Submit access request in your IAM portal             | `[CUSTOMIZE]`        |
| Kubernetes Cluster              | `ops` namespace    | `[CUSTOMIZE]` Request kubeconfig from platform team                | `[CUSTOMIZE]`        |
| CI/CD Platform (GitHub Actions) | Admin on ops repos | `[CUSTOMIZE]` Team lead adds you to the `ops` GitHub team          | `[CUSTOMIZE]`        |
| Secrets Manager (Vault/SSM)     | Read (prod paths)  | `[CUSTOMIZE]` Request Vault policy attachment                      | `[CUSTOMIZE]`        |
| Incident Management (PagerDuty) | On-call responder  | `[CUSTOMIZE]` Ops lead adds you to the rotation                    | `[CUSTOMIZE]`        |
| Monitoring (Datadog/Grafana)    | Editor             | `[CUSTOMIZE]` SSO auto-provision or manual invite                  | `[CUSTOMIZE]`        |
| Log Aggregator (ELK/CloudWatch) | Read               | `[CUSTOMIZE]` Bundled with cloud console access                    | `[CUSTOMIZE]`        |
| Status Page (Statuspage.io)     | Maintainer         | `[CUSTOMIZE]` Request from comms team                              | `[CUSTOMIZE]`        |

### 2.2 Install Ops Toolchain

```bash
# [CUSTOMIZE] Replace with your actual CLI tools and install commands

# Cloud CLI
brew install awscli         # or gcloud, az
aws configure sso           # [CUSTOMIZE] SSO start URL and region

# Kubernetes
brew install kubectl helm k9s
aws eks update-kubeconfig --name your-cluster --region us-east-1  # [CUSTOMIZE]

# Infrastructure as Code
brew install terraform       # or pulumi, cdktf

# Observability
brew install datadog-agent   # [CUSTOMIZE] or install your metrics agent

# Incident tooling
brew install pagerduty-cli   # [CUSTOMIZE] or your incident CLI
```

### 2.3 Verify Access

Run these checks to confirm your setup is working:

```bash
# [CUSTOMIZE] Replace with your actual verification commands
aws sts get-caller-identity                       # Cloud identity
kubectl get namespaces                            # K8s access
terraform init -backend=false                     # IaC toolchain
curl -s https://api.pagerduty.com/users/me \
  -H "Authorization: Token token=YOUR_TOKEN" | jq .  # Incident platform
```

### 2.4 Clone Ops Repositories

```bash
# [CUSTOMIZE] Replace with your actual infra and ops repo URLs
git clone git@github.com:your-org/infrastructure.git
git clone git@github.com:your-org/kubernetes-manifests.git
git clone git@github.com:your-org/runbooks.git
git clone git@github.com:your-org/monitoring-config.git
```

---

## 3. Key Monitoring Surfaces

<!-- [CUSTOMIZE] Replace every URL, dashboard name, and description with your actual monitoring infrastructure. -->

| Surface                     | Tool             | URL / Location                                        | What It Shows                                          | Alert Threshold                     |
|-----------------------------|------------------|-------------------------------------------------------|--------------------------------------------------------|-------------------------------------|
| System Health Dashboard     | Grafana          | `[CUSTOMIZE]` `https://grafana.internal/d/sys-health` | CPU, memory, disk, network for all hosts               | CPU > 80% for 5 min                |
| API Latency Dashboard       | Datadog          | `[CUSTOMIZE]` `https://app.datadoghq.com/dash/api`    | p50, p95, p99 latency by endpoint                      | p99 > 500ms for 3 min              |
| Error Rate Dashboard        | Grafana          | `[CUSTOMIZE]` `https://grafana.internal/d/err-rate`   | 5xx rate, 4xx rate, exception counts                   | 5xx > 1% of traffic for 2 min      |
| Database Dashboard          | CloudWatch / PgH | `[CUSTOMIZE]` `https://grafana.internal/d/db`         | Connection pool, query latency, replication lag        | Replication lag > 30s               |
| Queue Depth Dashboard       | Datadog          | `[CUSTOMIZE]` `https://app.datadoghq.com/dash/queue`  | Message backlog, consumer lag, DLQ depth                | DLQ depth > 0                       |
| Deployment Pipeline         | GitHub Actions   | `[CUSTOMIZE]` `https://github.com/your-org/your-proj` | Build status, deploy progress, rollback history        | Deploy failure                      |
| Uptime / SLO Tracker        | Datadog SLOs     | `[CUSTOMIZE]` `https://app.datadoghq.com/slo`         | SLO burn rate, remaining error budget                  | Budget burn > 2x                    |
| Cost Dashboard              | AWS Cost Explorer| `[CUSTOMIZE]` `https://console.aws.amazon.com/cost`   | Daily and monthly spend by service and tag             | Weekly spend > 110% of forecast     |
| Security Scan Results       | Snyk / Trivy     | `[CUSTOMIZE]` `https://app.snyk.io/org/your-org`      | Vulnerability counts by severity                       | Any critical or high unpatched > 7d |
| Synthetic Monitoring        | Datadog Synth    | `[CUSTOMIZE]` `https://app.datadoghq.com/synthetics`  | External uptime probes, SSL expiry, DNS resolution     | Probe failure from 2+ locations     |

---

## 4. Day-2 Operations Schedule

Organize recurring operational tasks by cadence to ensure nothing is missed.

### Daily

| Task                                          | Owner              | Runbook / Procedure                      |
|-----------------------------------------------|--------------------|------------------------------------------|
| Review overnight alerts and acknowledge/close  | On-call engineer   | `[CUSTOMIZE]` `runbooks/alert-triage.md` |
| Check deployment pipeline for failed builds    | On-call engineer   | `[CUSTOMIZE]` CI/CD dashboard URL        |
| Verify backup completion (DB, blob store)      | On-call engineer   | `[CUSTOMIZE]` `runbooks/backup-verify.md`|
| Review DLQ depth and reprocess or discard      | On-call engineer   | `[CUSTOMIZE]` `runbooks/dlq-triage.md`   |
| Scan security advisory feeds                   | On-call engineer   | `[CUSTOMIZE]` `runbooks/sec-advisory.md` |

### Weekly

| Task                                          | Owner              | Runbook / Procedure                        |
|-----------------------------------------------|--------------------|--------------------------------------------|
| Review SLO burn rates and error budgets        | SRE Lead           | `[CUSTOMIZE]` SLO tracker URL              |
| Review cloud cost report and flag anomalies    | Ops Lead           | `[CUSTOMIZE]` Cost dashboard URL           |
| Rotate any expiring short-lived credentials    | Security delegate  | `[CUSTOMIZE]` `runbooks/secret-rotation.md`|
| Review open incident follow-up actions         | On-call engineer   | `[CUSTOMIZE]` Incident tracker URL         |
| Validate synthetic monitor coverage            | SRE Lead           | `[CUSTOMIZE]` Synthetic dashboard URL      |

### Monthly

| Task                                          | Owner              | Runbook / Procedure                        |
|-----------------------------------------------|--------------------|--------------------------------------------|
| Capacity review and scaling recommendations    | SRE Lead           | `[CUSTOMIZE]` `runbooks/capacity-review.md`|
| Patch non-critical dependencies                | Ops engineer       | `[CUSTOMIZE]` `runbooks/patching.md`       |
| Runbook review: verify 3 runbooks are current  | Rotating assignee  | `[CUSTOMIZE]` Runbook index                |
| Access review: audit IAM roles and permissions | Security delegate  | `[CUSTOMIZE]` `runbooks/access-review.md`  |
| Disaster recovery table-top exercise           | SRE Lead           | `[CUSTOMIZE]` `runbooks/dr-exercise.md`    |

### Quarterly

| Task                                          | Owner              | Runbook / Procedure                        |
|-----------------------------------------------|--------------------|--------------------------------------------|
| Full disaster recovery test (failover + back)  | SRE Lead + Team    | `[CUSTOMIZE]` `runbooks/dr-full-test.md`   |
| SLO target review and adjustment               | SRE Lead + PM      | `[CUSTOMIZE]` SLO governance doc           |
| Gameday exercise (inject real failure)          | SRE Lead           | `[CUSTOMIZE]` `runbooks/gameday.md`        |
| Infrastructure cost optimization sprint         | Ops Lead + Finance | `[CUSTOMIZE]` Cost optimization playbook   |
| On-call retrospective and rotation adjustment   | SRE Lead           | `[CUSTOMIZE]` Retro template               |
| Toolchain version upgrade assessment            | Ops engineer       | `[CUSTOMIZE]` Upgrade checklist            |

---

## 5. Escalation Contacts

<!-- [CUSTOMIZE] Replace all names, roles, and contact methods with your actual escalation chain. Keep this table current — stale contacts during an incident cost minutes. -->

| Level   | Role / Team                    | Contact Method                                       | Response SLA     | When to Escalate                                              |
|---------|--------------------------------|------------------------------------------------------|------------------|---------------------------------------------------------------|
| L0      | On-Call Engineer               | `[CUSTOMIZE]` PagerDuty auto-page                    | 5 min ack        | Automated alert fires                                         |
| L1      | SRE Lead                       | `[CUSTOMIZE]` Slack DM + phone                       | 15 min ack       | L0 cannot mitigate within 15 min or impact is P1              |
| L2      | Engineering Manager            | `[CUSTOMIZE]` Slack DM + phone                       | 30 min ack       | Customer-facing impact > 15 min or data integrity risk        |
| L3      | VP of Engineering              | `[CUSTOMIZE]` Phone call                             | 30 min ack       | Full outage > 30 min or regulatory/compliance breach          |
| L4      | CTO / Executive                | `[CUSTOMIZE]` Phone call + SMS                       | 1 hr ack         | Revenue-impacting outage > 1 hr or security breach            |
| --      | Security Team                  | `[CUSTOMIZE]` `#security-incidents` Slack + PagerDuty| 15 min ack       | Any suspected security incident, regardless of severity       |
| --      | Database On-Call               | `[CUSTOMIZE]` PagerDuty service                      | 10 min ack       | DB replication lag > 60s, connection exhaustion, data loss     |
| --      | Platform / Infra On-Call       | `[CUSTOMIZE]` PagerDuty service                      | 10 min ack       | K8s node failures, cloud provider incidents, network issues   |
| --      | External: Cloud Provider       | `[CUSTOMIZE]` Support console + TAM contact          | Per support tier | Cloud-side incident confirmed; need provider-side remediation |
| --      | External: CDN / DNS Provider   | `[CUSTOMIZE]` Support portal                         | Per SLA          | CDN or DNS propagation issues affecting global availability   |

### Escalation Protocol

1. **Acknowledge** the alert within the response SLA.
2. **Assess** impact: number of users affected, revenue impact, data integrity risk.
3. **Mitigate** using the relevant runbook. Prefer safe mitigations (feature flags, traffic shifting) over risky ones (rollback, manual DB changes).
4. **Communicate** in the incident channel: what you know, what you are doing, when the next update will be.
5. **Escalate** to the next level if you cannot mitigate within the SLA or if impact is broader than initially assessed.
6. **Resolve** and update the status page. Transition the incident to post-incident review.

---

*Once you have completed this guide, you are ready to join the on-call rotation. Welcome to the ops team.*
