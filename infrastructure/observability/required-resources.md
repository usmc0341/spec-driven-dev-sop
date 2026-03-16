---
title: Required Observability Resources
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-project-environments
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# Required Observability Resources

## Purpose

Observability is not a post-launch enhancement. Every project environment must have
these resources provisioned **before the first application deployment**. Without them,
you cannot trace failures, attribute costs, correlate logs, or respond to incidents.
These are non-negotiable prerequisites.

---

## Non-Optional Resources

### 1. Log Analytics Workspace (Per Project)

**What**: A dedicated Log Analytics Workspace scoped to the project.

**Why not share across projects**: Shared workspaces create several problems:

- **Access control bleed**: RBAC on a shared workspace gives all project teams access
  to all project logs. Log data often contains request payloads, user identifiers,
  and internal state that should be scoped to the owning team.
- **Cost attribution failure**: Log ingestion costs in a shared workspace cannot be
  broken down by project without complex query-based analysis. Per-project workspaces
  make cost visible in Azure Cost Management by resource.
- **Retention conflicts**: Different projects may have different compliance
  requirements for log retention. A shared workspace forces the longest retention
  period on all data.
- **Noisy neighbor queries**: Heavy log producers in a shared workspace slow down
  queries for all tenants.

**Provisioned by**: `infrastructure/terraform/modules/base-resource-group/` (created
automatically with every resource group).

**Configuration**:

| Setting             | Value                                               |
| ------------------- | --------------------------------------------------- |
| SKU                 | PerGB2018                                           |
| Retention           | 30 days minimum, 90 days recommended for production |
| Daily cap           | Not set by default; set if cost control is critical |

### 2. Application Insights

**What**: An Application Insights instance connected to the project's Log Analytics
Workspace, providing application-level telemetry (requests, dependencies, exceptions,
custom events).

**Configuration**:

| Setting             | Value                                               |
| ------------------- | --------------------------------------------------- |
| Application type    | web                                                 |
| Workspace mode      | Workspace-based (connected to project LAW)          |
| Sampling rate       | 100% for dev, 50% for staging, 20% for prod         |
| Retention           | Inherits from Log Analytics Workspace               |

**Sampling rate rationale**: Production generates orders of magnitude more telemetry
than dev. A 20% sampling rate captures statistically significant patterns while
controlling ingestion costs. Adjust upward during active debugging, then reset.

**Important**: Sampling rate is configured in the Application Insights resource, not
in the SDK. Server-side sampling ensures consistent behavior regardless of SDK
configuration.

```hcl
# Example: Application Insights with sampling
resource "azurerm_application_insights" "main" {
  name                = "${var.project}-${var.environment}-ai"
  location            = var.location
  resource_group_name = var.resource_group_name
  workspace_id        = var.log_analytics_workspace_id
  application_type    = "web"
  sampling_percentage = var.environment == "prod" ? 20 : (var.environment == "staging" ? 50 : 100)
  tags                = var.tags
}
```

### 3. Diagnostic Settings on All Resources

**What**: Every Azure resource that supports diagnostic settings must have them
configured to send logs and metrics to the project's Log Analytics Workspace.

**Why**: Without diagnostic settings, Azure resource logs (database slow queries,
Key Vault access audits, network flow logs) are silently discarded. You cannot
troubleshoot infrastructure issues if the telemetry was never collected.

**Resources that must have diagnostic settings**:

| Resource Type                    | Log Categories                                      |
| -------------------------------- | --------------------------------------------------- |
| Container App Environment        | ContainerAppConsoleLogs, ContainerAppSystemLogs      |
| PostgreSQL Flexible Server       | PostgreSQLLogs, PostgreSQLFlexSessions               |
| Key Vault                        | AuditEvent, AzurePolicyEvaluationDetails             |
| Virtual Network / NSG            | FlowLogEvent (if applicable)                        |
| Application Gateway / Front Door | AccessLog, FirewallLog (if applicable)              |

**All diagnostic settings also send AllMetrics.**

**Provisioned by**: Each Terraform module in `infrastructure/terraform/modules/`
creates diagnostic settings for its own resources. This is not optional -- it is part
of the module's resource set.

### 4. Budget Alert at 80%

**What**: A consumption budget alert scoped to the project's resource group, firing at
80% of the monthly budget and again at 100% forecasted.

**Why**: Cloud costs escalate silently. A misconfigured autoscaler, a logging spike,
or an orphaned resource can consume the monthly budget in days. The 80% actual
threshold provides a warning window. The 100% forecasted threshold catches trends
before they become overages.

**Provisioned by**: `infrastructure/terraform/modules/base-resource-group/` (created
automatically with every resource group).

**Configuration**:

| Setting              | Value                                              |
| -------------------- | -------------------------------------------------- |
| Budget scope         | Resource group                                     |
| Time grain           | Monthly                                            |
| First alert          | 80% actual spend                                   |
| Second alert         | 100% forecasted spend                              |
| Notification target  | Team email distribution list                       |
| Budget amount        | **[CUSTOMIZE: Set per project/environment]**       |

---

## Verification Before Production

Before any environment is promoted to production or receives live traffic, the
following checklist must be verified:

- [ ] Log Analytics Workspace exists and is receiving data (check with a test log query)
- [ ] Application Insights exists, is workspace-based, and sampling rate is configured
- [ ] Diagnostic settings exist on every resource (verify via Azure Resource Graph query)
- [ ] Budget alert exists with correct threshold and notification email
- [ ] At least one test alert has been triggered and received (send a test notification)
- [ ] Log retention meets compliance requirements (30 days minimum, project-specific max)
- [ ] All observability resources are tagged per tagging policy

### Azure Resource Graph Verification Query

Use this query to find resources missing diagnostic settings:

```kusto
resources
| where resourceGroup == "[CUSTOMIZE: resource-group-name]"
| where type !in ("microsoft.insights/diagnosticsettings", "microsoft.insights/components")
| join kind=leftouter (
    diagnosticSettings
    | where resourceGroup == "[CUSTOMIZE: resource-group-name]"
    | distinct properties.resourceId
) on $left.id == $right.properties_resourceId
| where isempty(properties_resourceId)
| project name, type, id
```

---

## Runbook Link Requirement

Every alert rule must include a `runbook_url` in its description or action group
configuration. An alert without a runbook is an alert that wakes someone up with no
guidance on how to respond.

Runbook requirements:

1. **Linked in alert description**: The alert's description field must contain a URL
   to the runbook. This URL appears in the notification email/Slack message.
2. **Runbook is up to date**: Runbooks are reviewed quarterly. Stale runbooks are
   worse than no runbook because they misdirect responders.
3. **Runbook follows standard template**: See `templates/` for the incident response
   runbook template (if defined), or at minimum include:
   - What the alert means
   - Severity assessment criteria
   - First-response steps
   - Escalation contacts
   - Links to relevant dashboards

---

## What Happens Without These Resources

| Missing Resource         | Consequence                                          |
| ------------------------ | ---------------------------------------------------- |
| Log Analytics Workspace  | No centralized logs; debugging requires per-resource Azure Portal navigation |
| Application Insights     | No request tracing, no dependency maps, no exception tracking |
| Diagnostic settings      | Infrastructure logs silently dropped; database slow queries invisible |
| Budget alert             | Cost overruns discovered at end-of-month billing review instead of in real time |

None of these consequences are acceptable for any environment, including dev. The cost
of provisioning these resources is negligible compared to the cost of operating without
them.

---

## References

- `infrastructure/terraform/modules/base-resource-group/` -- Provisions LAW and budget
- `infrastructure/observability/traceability-chain.md` -- How logs flow from code to alert
- `infrastructure/observability/alert-baseline.tf` -- Baseline alert rules
- `infrastructure/observability/drift-detection-pipeline.md` -- Infrastructure drift monitoring
