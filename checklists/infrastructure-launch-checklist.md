# Infrastructure Launch Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Infrastructure Launch Checklist                    |
| **Owner**      | Infrastructure Lead                                |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist verifying that all infrastructure resources meet tagging, observability, security, cost management, and compliance standards before a new environment or service is launched into staging or production. |

---

## When to Use

Run this checklist at two milestones:

1. **Before promoting infrastructure-as-code (IaC) to staging** -- All items must pass or have a documented exception.
2. **Before promoting IaC to production** -- All items must pass; exceptions require security-lead and engineering-lead sign-off.

The infrastructure engineer runs the checklist; the infrastructure lead and security lead review.

---

## Resource Tagging

- [ ] **All required tags on every resource** -- Every provisioned resource (compute, storage, networking, managed service) carries the full set of required tags: `environment` (dev/staging/prod), `service` (service name), `owner` (team name), `cost-center` (finance code), `managed-by` (terraform/pulumi/manual), `created-date` (ISO 8601). Verification: run the tagging compliance script or cloud-provider policy evaluation; the report shows zero non-compliant resources.
- [ ] **Tag values from controlled vocabulary** -- Tag values for `environment`, `managed-by`, and `owner` are drawn from the approved controlled vocabulary list maintained in the infrastructure standards document. No free-text values are used for these tags. Verification: the compliance report shows zero tag-value violations.
- [ ] **No untagged resources** -- A sweep of the target resource group, account, or project shows zero resources missing any required tag. Verification: the cloud-provider tag-compliance policy or custom script reports 100 % compliance.

## Observability -- Logging

- [ ] **Log Analytics workspace created and diagnostics wired** -- A centralized log analytics workspace (Azure Log Analytics, AWS CloudWatch Logs, GCP Cloud Logging) exists for the environment. Every resource that supports diagnostic logging has diagnostics enabled and shipping to the workspace. Verification: the IaC plan shows diagnostic settings on each applicable resource; a test log query returns results from each resource category within the last hour.
- [ ] **Log retention configured** -- Log retention periods are set per the data retention policy: minimum 30 days hot storage, 90 days warm, 365 days archive for production; 7 days for dev. Verification: the workspace or log group configuration shows the correct retention values.

## Observability -- Application Performance

- [ ] **Application Insights (or equivalent APM) configured** -- An APM tool (Azure Application Insights, Datadog APM, New Relic, or equivalent) is configured for every application service. The instrumentation SDK is integrated and emitting traces, metrics, and dependency calls. Verification: the APM dashboard shows live telemetry from each service in the target environment; a sample request produces an end-to-end trace.
- [ ] **Sampling rate appropriate** -- The APM sampling rate is configured per environment: 100 % for dev/staging (to aid debugging), adaptive sampling or 10-25 % for production (to manage cost and volume). Verification: the APM configuration file or environment variable shows the correct sampling rate.

## Cost Management

- [ ] **Budget alert configured and verified** -- A budget alert is configured for the resource group, subscription, or account at the approved monthly spend threshold. The alert triggers notifications at 50 %, 80 %, and 100 % of the budget. Verification: the budget alert exists in the cloud console or IaC; a test notification has been received at the configured channel (email, Slack, PagerDuty) within the last 7 days.
- [ ] **Cost anomaly detection enabled** -- The cloud provider's cost anomaly detection service is enabled for the target account/subscription. Verification: the anomaly detection configuration is active in the cloud console or IaC.
- [ ] **Right-sizing reviewed** -- Compute and database resource SKUs have been reviewed against actual or projected workload. No resource is provisioned at more than 2x the expected peak requirement without a documented justification. Verification: the infrastructure engineer has documented the expected peak load and the chosen SKU with a utilization ratio <= 2x.

## Secrets Management

- [ ] **Key Vault (or equivalent) created** -- A dedicated secrets management service (Azure Key Vault, AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault) exists for the environment. Verification: the IaC plan or cloud console shows the vault resource in the target environment.
- [ ] **No environment-variable secrets in staging or production** -- No secret (database password, API key, encryption key, connection string containing credentials) is stored as a plaintext environment variable in staging or production configurations. All secrets are retrieved from the vault at runtime. Verification: a scan of deployment manifests, app settings, and environment configuration files for the staging and production environments returns zero plaintext secret values; every secret reference points to a vault URI or secret-provider class.
- [ ] **Vault access policies follow least privilege** -- Only the application's managed identity and authorized operators have access to the vault. No wildcard access policies exist. Verification: the vault access policy or IAM policy lists only explicitly named identities, each with the minimum required permissions (e.g., "get" and "list" for application, "get/set/delete" for operators).

## Network Security

- [ ] **Private endpoints for production databases and vaults** -- All production database services and secret vaults are accessible only via private endpoints (Azure Private Link, AWS PrivateLink, GCP Private Service Connect). No public IP is exposed. Verification: the resource's networking configuration shows public access disabled and a private endpoint connection in "Approved" state.
- [ ] **Network isolation matches requirements** -- The network topology matches the architecture document: services in the correct subnets, network security groups (NSGs) or security groups restrict traffic to only the required ports and source ranges, and no overly permissive rules (0.0.0.0/0 ingress on non-public ports) exist. Verification: the NSG/security-group rule set matches the approved network design document; a scan shows zero rules allowing unrestricted ingress on non-public ports.
- [ ] **TLS enforced on all endpoints** -- All ingress points (load balancers, API gateways, application endpoints) require TLS 1.2 or higher. HTTP-to-HTTPS redirection is enabled where applicable. Verification: an SSL scan (e.g., sslyze, testssl.sh) of each public endpoint shows TLS 1.2+ enforced and no support for deprecated protocols.

## Infrastructure Drift Detection

- [ ] **Drift detection active** -- An automated process (Terraform Cloud drift detection, AWS Config rules, Azure Policy, or equivalent) runs at least daily to detect differences between the declared IaC state and the actual cloud resource state. Verification: the drift detection tool is configured and has produced at least one successful scan in the last 24 hours.
- [ ] **Drift alerts routed** -- When drift is detected, an alert is sent to the infrastructure team's notification channel. Verification: a simulated drift event (or the last real drift event) produced a notification in the expected channel.

## Alerting and Runbooks

- [ ] **All alerts have runbook links** -- Every monitoring alert (availability, performance, error rate, resource utilization) includes a link to the corresponding runbook in its description or annotations. Verification: an audit of all configured alerts shows a non-empty runbook URL field for each; each URL resolves to an accessible runbook document.
- [ ] **Alert thresholds documented** -- Each alert's threshold is documented in the infrastructure standards or the service's operational document with the rationale for the chosen value. Verification: the alert configuration values match the documented thresholds.

## Identity and Access

- [ ] **Managed identity used where supported** -- Every application service that supports managed identity (Azure Managed Identity, AWS IAM Roles for Service Accounts, GCP Workload Identity) uses it for authenticating to other cloud services. No service-principal secret or static credential is used where managed identity is available. Verification: the application configuration and IaC show managed-identity bindings for each service-to-service interaction; no static credential exists in the deployment configuration.
- [ ] **Human access uses MFA** -- All human operator access to the cloud environment requires multi-factor authentication. Verification: the identity provider configuration enforces MFA for all users in the infrastructure-access group.

---

## Sign-Off

| Role                | Name | Date | Pass/Fail |
|---------------------|------|------|-----------|
| Infrastructure Engineer |  |      |           |
| Infrastructure Lead |      |      |           |
| Security Lead       |      |      |           |
| Engineering Lead    |      |      |           |

All items must pass or have a signed exception before the environment is promoted.
