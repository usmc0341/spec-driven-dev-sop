# =============================================================================
# Alert Baseline Module
# =============================================================================
# Provisions the minimum set of alert rules that every project environment must
# have. These alerts cover the most common failure modes: application errors,
# cost anomalies, security events, and background job health.
#
# All alerts are parameterized, connected to action groups, and include runbook
# descriptions. Every alert name follows the naming convention:
#   {project}-{environment}-{service}-{condition}
#
# Resources created:
#   - HTTP 5xx rate alert (per service)
#   - Cost anomaly alert
#   - Authentication failure spike alert
#   - Background job staleness alert (per job)
#   - Action Group for alert delivery
#
# Usage:
#
#   module "alerts" {
#     source                     = "../../observability"
#     project                    = "myapp"
#     environment                = "prod"
#     resource_group_name        = module.resource_group.resource_group_name
#     log_analytics_workspace_id = module.resource_group.log_analytics_workspace_id
#     owner                      = "backend-team"
#     cost_center                = "eng-platform"
#     notification_emails        = ["oncall@example.com"]
#     services                   = ["api", "worker"]
#     background_jobs = {
#       "sync-accounts" = { expected_interval_minutes = 60 }
#       "send-reports"  = { expected_interval_minutes = 1440 }
#     }
#   }
#
# =============================================================================

terraform {
  required_version = ">= 1.5.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.20.0" # [CUSTOMIZE: Pin to your organization's version]
    }
  }
}

# -----------------------------------------------------------------------------
# Variables
# -----------------------------------------------------------------------------

variable "project" {
  type        = string
  description = "Short name of the project. Used in alert rule names and descriptions."
}

variable "environment" {
  type        = string
  description = "Deployment stage (dev, staging, prod). Alert thresholds may vary by environment."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "resource_group_name" {
  type        = string
  description = "Name of the resource group where alert rules will be created."
}

variable "log_analytics_workspace_id" {
  type        = string
  description = "Azure resource ID of the Log Analytics Workspace to query for log-based alerts."
}

variable "owner" {
  type        = string
  description = "Team or individual responsible for responding to these alerts."
}

variable "cost_center" {
  type        = string
  description = "Finance cost-center code for the alert resources."
}

variable "notification_emails" {
  type        = list(string)
  description = "Email addresses that receive alert notifications. Use team distribution lists, not individual addresses."

  validation {
    condition     = length(var.notification_emails) > 0
    error_message = "At least one notification email is required."
  }
}

variable "notification_webhook_url" {
  type        = string
  description = "Webhook URL for alert delivery (e.g., Slack incoming webhook, PagerDuty integration). Leave empty to skip webhook notifications."
  default     = ""
}

# --- HTTP 5xx Alert Variables ---

variable "services" {
  type        = list(string)
  description = "List of service names to create HTTP 5xx alerts for. Each service gets its own alert rule."
  default     = ["api"]
}

variable "http_5xx_threshold_percent" {
  type        = number
  description = "Percentage of HTTP responses that are 5xx before the alert fires. Evaluated over the window period."
  default     = 5
}

variable "http_5xx_window_minutes" {
  type        = number
  description = "Evaluation window in minutes for the HTTP 5xx rate. Shorter windows detect spikes faster but may alert on transient errors."
  default     = 5
}

variable "http_5xx_min_requests" {
  type        = number
  description = "Minimum number of requests in the evaluation window before the 5xx rate is meaningful. Prevents alerting on low-traffic periods where 1 of 2 requests is a 5xx (50% rate)."
  default     = 10
}

# --- Cost Anomaly Alert Variables ---

variable "cost_alert_enabled" {
  type        = bool
  description = "Enable the cost anomaly alert. Disable for dev environments where cost spikes are expected during testing."
  default     = true
}

variable "daily_cost_threshold" {
  type        = number
  description = "Daily cost threshold in subscription currency. Alert fires when daily spend exceeds this amount. Set based on normal daily spend plus a reasonable buffer."
  default     = 50

  # [CUSTOMIZE: Set this per environment. Prod will be higher than dev.]
}

# --- Auth Failure Alert Variables ---

variable "auth_failure_baseline_per_hour" {
  type        = number
  description = "Normal hourly count of authentication failures. Alert fires when failures exceed 5x this baseline, indicating a potential credential stuffing attack or misconfiguration."
  default     = 10
}

# --- Background Job Alert Variables ---

variable "background_jobs" {
  type = map(object({
    expected_interval_minutes = number
  }))
  description = "Map of background job names to their expected run intervals in minutes. Alert fires if a job has not completed within 2x its expected interval (staleness check)."
  default     = {}
}

# --- Runbook URLs ---

variable "runbook_base_url" {
  type        = string
  description = "Base URL for runbook documentation. Alert descriptions will link to {base_url}/{alert-type}."
  default     = "[CUSTOMIZE: https://your-wiki.example.com/runbooks]"
}

# -----------------------------------------------------------------------------
# Tags (inline since this module creates its own resources)
# -----------------------------------------------------------------------------

module "tags" {
  source      = "../../tagging"
  project     = var.project
  environment = var.environment
  owner       = var.owner
  cost_center = var.cost_center
  managed_by  = "terraform"
}

# -----------------------------------------------------------------------------
# Action Group
# -----------------------------------------------------------------------------

resource "azurerm_monitor_action_group" "oncall" {
  name                = "${var.project}-${var.environment}-ag-oncall"
  resource_group_name = var.resource_group_name
  short_name          = substr("${var.project}-oncall", 0, 12)

  dynamic "email_receiver" {
    for_each = var.notification_emails
    content {
      name          = "email-${email_receiver.key}"
      email_address = email_receiver.value
    }
  }

  dynamic "webhook_receiver" {
    for_each = var.notification_webhook_url != "" ? [1] : []
    content {
      name        = "webhook-primary"
      service_uri = var.notification_webhook_url
    }
  }

  tags = module.tags.tags
}

# -----------------------------------------------------------------------------
# Alert: HTTP 5xx Rate (per service)
# -----------------------------------------------------------------------------

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "http_5xx" {
  for_each = toset(var.services)

  name                = "${var.project}-${var.environment}-${each.value}-5xx"
  resource_group_name = var.resource_group_name
  location            = "global"
  description         = "HTTP 5xx error rate for ${each.value} in ${var.environment} exceeds ${var.http_5xx_threshold_percent}%. Runbook: ${var.runbook_base_url}/http-5xx"

  evaluation_frequency = "PT${var.http_5xx_window_minutes}M"
  window_duration      = "PT${var.http_5xx_window_minutes}M"
  scopes               = [var.log_analytics_workspace_id]
  severity             = var.environment == "prod" ? 1 : 3

  criteria {
    query = <<-QUERY
      ContainerAppConsoleLogs
      | extend parsed = parse_json(Log_s)
      | where parsed.service == "${each.value}"
      | where isnotempty(parsed.status_code)
      | summarize
          total_requests = count(),
          error_requests = countif(toint(parsed.status_code) >= 500)
          by bin(TimeGenerated, ${var.http_5xx_window_minutes}m)
      | where total_requests >= ${var.http_5xx_min_requests}
      | extend error_rate = (error_requests * 100.0) / total_requests
      | where error_rate > ${var.http_5xx_threshold_percent}
    QUERY

    time_aggregation_method = "Count"
    operator                = "GreaterThan"
    threshold               = 0

    failing_periods {
      minimum_failing_periods_to_trigger_alert = 1
      number_of_evaluation_periods             = 1
    }
  }

  auto_mitigation_enabled = true

  action {
    action_groups = [azurerm_monitor_action_group.oncall.id]
  }

  tags = module.tags.tags
}

# -----------------------------------------------------------------------------
# Alert: Cost Anomaly (daily spend exceeds threshold)
# -----------------------------------------------------------------------------

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "cost_anomaly" {
  count = var.cost_alert_enabled ? 1 : 0

  name                = "${var.project}-${var.environment}-cost-anomaly"
  resource_group_name = var.resource_group_name
  location            = "global"
  description         = "Daily cost for ${var.project}-${var.environment} exceeded ${var.daily_cost_threshold} ${var.environment == "prod" ? "(production)" : ""}. Runbook: ${var.runbook_base_url}/cost-anomaly"

  evaluation_frequency = "PT1H"
  window_duration      = "PT24H"
  scopes               = [var.log_analytics_workspace_id]
  severity             = 2

  criteria {
    query = <<-QUERY
      AzureMetrics
      | where ResourceProvider == "MICROSOFT.COSTMANAGEMENT"
      | where MetricName == "ActualCost"
      | summarize daily_cost = sum(Total) by bin(TimeGenerated, 1d)
      | where daily_cost > ${var.daily_cost_threshold}
    QUERY

    time_aggregation_method = "Count"
    operator                = "GreaterThan"
    threshold               = 0

    failing_periods {
      minimum_failing_periods_to_trigger_alert = 1
      number_of_evaluation_periods             = 1
    }
  }

  auto_mitigation_enabled = true

  action {
    action_groups = [azurerm_monitor_action_group.oncall.id]
  }

  tags = module.tags.tags
}

# -----------------------------------------------------------------------------
# Alert: Authentication Failure Spike (5x baseline)
# -----------------------------------------------------------------------------

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "auth_failure_spike" {
  name                = "${var.project}-${var.environment}-auth-failure-spike"
  resource_group_name = var.resource_group_name
  location            = "global"
  description         = "Authentication failures for ${var.project}-${var.environment} exceeded 5x baseline (${var.auth_failure_baseline_per_hour * 5}/hour). Possible credential stuffing attack or misconfiguration. Runbook: ${var.runbook_base_url}/auth-failure-spike"

  evaluation_frequency = "PT15M"
  window_duration      = "PT1H"
  scopes               = [var.log_analytics_workspace_id]
  severity             = var.environment == "prod" ? 1 : 2

  criteria {
    query = <<-QUERY
      ContainerAppConsoleLogs
      | extend parsed = parse_json(Log_s)
      | where parsed.level == "warn" or parsed.level == "error"
      | where parsed.event == "auth.failure"
         or parsed.message has "authentication failed"
         or parsed.message has "unauthorized"
         or (isnotempty(parsed.status_code) and toint(parsed.status_code) == 401)
      | summarize failure_count = count() by bin(TimeGenerated, 1h)
      | where failure_count > ${var.auth_failure_baseline_per_hour * 5}
    QUERY

    time_aggregation_method = "Count"
    operator                = "GreaterThan"
    threshold               = 0

    failing_periods {
      minimum_failing_periods_to_trigger_alert = 1
      number_of_evaluation_periods             = 1
    }
  }

  auto_mitigation_enabled = true

  action {
    action_groups = [azurerm_monitor_action_group.oncall.id]
  }

  tags = module.tags.tags
}

# -----------------------------------------------------------------------------
# Alert: Background Job Stale (2x expected interval)
# -----------------------------------------------------------------------------

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "job_stale" {
  for_each = var.background_jobs

  name                = "${var.project}-${var.environment}-job-${each.key}-stale"
  resource_group_name = var.resource_group_name
  location            = "global"
  description         = "Background job '${each.key}' in ${var.project}-${var.environment} has not completed within 2x its expected interval (${each.value.expected_interval_minutes * 2} minutes). The job may be stuck, crashed, or its scheduler may have stopped. Runbook: ${var.runbook_base_url}/job-stale"

  evaluation_frequency = "PT${min(each.value.expected_interval_minutes, 60)}M"
  window_duration      = "PT${each.value.expected_interval_minutes * 2}M"
  scopes               = [var.log_analytics_workspace_id]
  severity             = var.environment == "prod" ? 2 : 3

  criteria {
    query = <<-QUERY
      ContainerAppConsoleLogs
      | extend parsed = parse_json(Log_s)
      | where parsed.event == "job.completed" or parsed.message has "job completed"
      | where parsed.job_name == "${each.key}"
      | summarize last_completion = max(TimeGenerated)
      | where last_completion < ago(${each.value.expected_interval_minutes * 2}m)
         or isnull(last_completion)
    QUERY

    time_aggregation_method = "Count"
    operator                = "GreaterThan"
    threshold               = 0

    failing_periods {
      minimum_failing_periods_to_trigger_alert = 1
      number_of_evaluation_periods             = 1
    }
  }

  auto_mitigation_enabled = false # Stale jobs should not auto-resolve; require manual confirmation

  action {
    action_groups = [azurerm_monitor_action_group.oncall.id]
  }

  tags = module.tags.tags
}

# -----------------------------------------------------------------------------
# Outputs
# -----------------------------------------------------------------------------

output "action_group_id" {
  description = "The Azure resource ID of the on-call action group. Use this to add additional alert rules that should notify the same team."
  value       = azurerm_monitor_action_group.oncall.id
}

output "http_5xx_alert_ids" {
  description = "Map of service name to HTTP 5xx alert rule resource ID."
  value       = { for k, v in azurerm_monitor_scheduled_query_rules_alert_v2.http_5xx : k => v.id }
}

output "auth_failure_alert_id" {
  description = "The Azure resource ID of the authentication failure spike alert rule."
  value       = azurerm_monitor_scheduled_query_rules_alert_v2.auth_failure_spike.id
}

output "job_stale_alert_ids" {
  description = "Map of job name to staleness alert rule resource ID."
  value       = { for k, v in azurerm_monitor_scheduled_query_rules_alert_v2.job_stale : k => v.id }
}
