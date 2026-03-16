---
title: End-to-End Traceability Chain
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-production-services
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# End-to-End Traceability Chain

## Purpose

When an alert fires at 3 AM, the on-call engineer needs to trace from the alert
notification all the way back to the exact line of code that caused the issue, then
forward to the PR that introduced the change. This document defines the complete
10-step traceability chain and how to implement each link. If any link is missing,
the chain breaks and incident response degrades to guesswork.

---

## The 10-Step Chain

```
1. PR Merge
   |
2. CI Pipeline
   |
3. Image Tagged with Git SHA
   |
4. Container Registry
   |
5. Deployment Revision
   |
6. Structured Logs with correlation_id
   |
7. Log Analytics Workspace
   |
8. Alert Rule Fires
   |
9. Runbook Executed
   |
10. Git SHA -> PR (root cause identified)
```

---

## Step 1: PR Merge

**What happens**: A developer merges a pull request into the main branch (or a release
branch). The merge commit has a specific Git SHA.

**How to implement**:

- Enforce squash merge or merge commits (not rebase) so the merge SHA is stable and
  appears in the main branch history.
- PR title and number are captured in the merge commit message.
- Branch protection requires CI pass and at least one approval before merge.

**What to capture**: The merge commit SHA. This is the anchor for the entire chain.

```
# Example merge commit
abc1234 Merge PR #42: Add payment retry logic
```

**What breaks if missing**: Without a clean merge SHA, you cannot trace a deployed
image back to a specific PR. Rebase-and-fast-forward merges can work but require
additional tooling to map SHAs to PRs.

---

## Step 2: CI Pipeline

**What happens**: The merge triggers a CI pipeline that builds, tests, and packages
the application.

**How to implement**:

- CI triggers on push to main branch (or release branch).
- The pipeline checks out the exact merge commit SHA.
- Build artifacts include the SHA as metadata.
- Pipeline logs are retained for at least **[CUSTOMIZE: 90 days]**.

**What to capture**: The pipeline run ID, linked to the Git SHA.

```yaml
# GitHub Actions example
env:
  GIT_SHA: ${{ github.sha }}
  GIT_SHORT_SHA: ${{ github.sha | truncate(7) }}
```

**What breaks if missing**: Without CI, there is no verified build. Manual builds
from developer machines are not reproducible and cannot be audited.

---

## Step 3: Image Tagged with Git SHA

**What happens**: The CI pipeline builds a container image and tags it with the Git
SHA. This is the critical link between code and deployment artifact.

**How to implement**:

- Tag format: `{registry}/{project}/{service}:{git-sha}` (full 40-char SHA or 7-char
  short SHA, be consistent).
- Additionally tag with `latest` for convenience, but **never deploy `latest` to
  staging or production** -- always deploy the SHA-tagged image.
- The image label should also embed the SHA for inspection:

```dockerfile
# In Dockerfile
ARG GIT_SHA=unknown
LABEL org.opencontainers.image.revision=${GIT_SHA}
```

```yaml
# In CI pipeline
- name: Build and Tag Image
  run: |
    docker build \
      --build-arg GIT_SHA=${{ github.sha }} \
      --tag $REGISTRY/$PROJECT/$SERVICE:${{ github.sha }} \
      --tag $REGISTRY/$PROJECT/$SERVICE:latest \
      .
```

**What to capture**: The image digest and the SHA tag.

**What breaks if missing**: If images are tagged with `latest` or `v1.2.3` without a
SHA tag, you cannot determine which exact commit is running in production. Version
tags can be re-pointed; SHA tags are immutable.

---

## Step 4: Container Registry

**What happens**: The tagged image is pushed to the container registry.

**How to implement**:

- Use a private registry (Azure Container Registry, AWS ECR, GCP Artifact Registry).
- Enable image signing if available (Notary/cosign).
- Enable vulnerability scanning on push.
- Retain images for at least **[CUSTOMIZE: 90 days]** to support rollback.

```yaml
- name: Push Image
  run: |
    docker push $REGISTRY/$PROJECT/$SERVICE:${{ github.sha }}
    docker push $REGISTRY/$PROJECT/$SERVICE:latest
```

**What to capture**: The registry URL, repository path, and image digest.

**What breaks if missing**: Without a registry, images exist only in the CI runner's
local cache and are lost when the runner is recycled. No rollback capability.

---

## Step 5: Deployment Revision

**What happens**: The infrastructure deployment tool (Terraform, Helm, Azure CLI)
creates a new revision of the container app (or deployment) referencing the
SHA-tagged image.

**How to implement**:

- Container App revisions reference the image by SHA tag, not `latest`.
- The revision name or suffix includes the short SHA for identification.
- Deployment is triggered by CI after successful image push.

```yaml
# Azure Container App revision example
- name: Deploy New Revision
  run: |
    az containerapp update \
      --name myapp-prod-api \
      --resource-group myapp-prod-rg \
      --image $REGISTRY/$PROJECT/api:${{ github.sha }} \
      --revision-suffix ${{ github.sha | truncate(7) }}
```

**What to capture**: The revision name, which embeds the SHA.

**What breaks if missing**: If revisions are not tied to SHAs, you see a running
container but cannot determine what code it is executing. Rollback becomes "deploy
some older version and hope it's the right one."

---

## Step 6: Structured Logs with correlation_id

**What happens**: The running application emits structured (JSON) logs. Every log
entry includes at minimum:

| Field            | Source                                              |
| ---------------- | --------------------------------------------------- |
| `correlation_id` | Generated per inbound request or inherited from caller header |
| `git_sha`        | Injected at build time via environment variable     |
| `service`        | The service name (e.g., `api`, `worker`)            |
| `environment`    | The deployment environment (e.g., `prod`)           |
| `timestamp`      | ISO-8601 UTC                                        |
| `level`          | Structured log level (info, warn, error)            |
| `message`        | Human-readable description                          |

**How to implement**:

- Set `GIT_SHA` as an environment variable in the container app configuration
  (sourced from the image tag or build arg).
- Generate `correlation_id` in middleware for HTTP services. For background jobs,
  generate at job start.
- Propagate `correlation_id` in the `X-Correlation-ID` header on outbound HTTP calls.
- Use a structured logging library that outputs JSON.

```python
# Python example using structlog
import structlog
import os

structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)

logger = structlog.get_logger()

# In middleware or request handler:
logger.info(
    "request.received",
    correlation_id=request.headers.get("X-Correlation-ID", generate_id()),
    git_sha=os.environ.get("GIT_SHA", "unknown"),
    service="api",
    path=request.path,
)
```

**What breaks if missing**: Without `correlation_id`, you cannot trace a single user
request across multiple services. Without `git_sha` in logs, you cannot determine
which code version produced a specific log entry. Without structured logs, parsing
requires regex and breaks with every log format change.

---

## Step 7: Log Analytics Workspace

**What happens**: Structured logs flow from the container app's stdout/stderr into the
Log Analytics Workspace via the Container App Environment's built-in log driver.

**How to implement**:

- The Container App Environment is configured with the Log Analytics Workspace ID and
  key (handled by the `container-app-env` Terraform module).
- Container app logs appear in the `ContainerAppConsoleLogs` table.
- Application Insights telemetry (if configured) appears in standard AI tables.

**Querying across the chain**:

```kusto
# Find all logs for a specific correlation ID
ContainerAppConsoleLogs
| where Log_s contains "correlation_id"
| extend parsed = parse_json(Log_s)
| where parsed.correlation_id == "abc-123-def"
| project TimeGenerated, parsed.service, parsed.level, parsed.message, parsed.git_sha

# Find all errors from a specific deployment
ContainerAppConsoleLogs
| extend parsed = parse_json(Log_s)
| where parsed.git_sha == "abc1234"
| where parsed.level == "error"
| summarize count() by bin(TimeGenerated, 5m), tostring(parsed.message)
```

**What breaks if missing**: Without Log Analytics, logs exist only on the container's
ephemeral filesystem and are lost when the container restarts (which happens on every
deployment, scaling event, or crash).

---

## Step 8: Alert Rule Fires

**What happens**: An Azure Monitor alert rule detects an anomaly in the logs or
metrics (e.g., HTTP 5xx rate exceeds threshold) and triggers a notification.

**How to implement**:

- Alert rules are defined in Terraform (see `infrastructure/observability/alert-baseline.tf`).
- Each alert targets specific metrics or log queries.
- Alerts fire to an Action Group that sends notifications to the on-call channel.
- The alert description includes a link to the relevant runbook.

**What the alert notification contains**:

- Alert rule name (which encodes project, environment, service, and condition per
  naming conventions)
- Severity level
- Triggering condition details
- Link to the alert in Azure Portal
- Runbook URL from the description

**What breaks if missing**: Without alerts, anomalies are discovered by users (support
tickets) or by developers who happen to check dashboards. This is reactive, slow, and
unreliable.

---

## Step 9: Runbook Executed

**What happens**: The on-call engineer receives the alert, follows the runbook link,
and executes the documented response procedure.

**How to implement**:

- Every alert rule has a corresponding runbook.
- Runbooks are stored in version control alongside infrastructure code.
- Runbooks include the specific log queries to run, the git SHA lookup procedure, and
  escalation contacts.
- Runbooks are reviewed and updated quarterly.

**Runbook first-response steps** (generic template):

1. Acknowledge the alert in the monitoring system.
2. Run the provided log query to assess scope and severity.
3. Identify the `git_sha` from recent error logs.
4. Look up the git SHA to find the associated PR (step 10).
5. Determine if rollback is needed or if a hotfix is appropriate.
6. Communicate status in **[CUSTOMIZE: #incidents Slack channel or equivalent]**.

**What breaks if missing**: Without a runbook, the responder spends the first 15-30
minutes of an incident figuring out how to investigate instead of investigating. In a
P1 incident, this delay is the difference between a 15-minute resolution and a
1-hour outage.

---

## Step 10: Git SHA to PR (Root Cause Identified)

**What happens**: The on-call engineer takes the `git_sha` from the logs or the
container revision and traces it back to the originating PR.

**How to implement**:

```bash
# Find the PR that introduced a specific commit
git log --oneline --all --source | grep abc1234

# If using GitHub, search directly:
gh pr list --search "abc1234" --state merged

# Or use the GitHub API / UI:
# https://github.com/{org}/{repo}/commit/abc1234
# The commit page shows which PR it was part of
```

- The PR contains the code diff, the review discussion, and the linked issue.
- This gives the responder full context on what changed and why.
- From here, the responder can determine if a revert or hotfix is needed.

**What breaks if missing**: Without the SHA-to-PR link, the responder must `git bisect`
or manually read through recent commits. This is slow and error-prone, especially when
multiple PRs merged between deployments.

---

## Chain Verification Checklist

Before a service is promoted to production, verify every link:

- [ ] PRs produce merge commits with stable SHAs
- [ ] CI pipeline triggers on merge and captures the SHA
- [ ] Container images are tagged with the Git SHA
- [ ] Images are pushed to a private registry with retention policy
- [ ] Deployment revisions reference SHA-tagged images
- [ ] Application emits structured JSON logs with `correlation_id` and `git_sha`
- [ ] Logs flow to Log Analytics Workspace (verify with a query)
- [ ] Alert rules exist for baseline conditions (5xx, cost, auth failures, stale jobs)
- [ ] Every alert rule has a runbook URL in its description
- [ ] Git SHA can be traced to a PR via `git log` or GitHub search

**If any box is unchecked, the service is not ready for production.**

---

## Diagram: Information Flow

```
Developer -> PR -> Merge Commit (SHA: abc1234)
                        |
                   CI Pipeline
                        |
                   Docker Build
                   (tag: abc1234)
                        |
                Container Registry
                   (stores image)
                        |
                  Deploy Revision
                 (revision: abc1234)
                        |
                  Running Container
                        |
              Structured Logs (JSON)
              {correlation_id, git_sha, ...}
                        |
               Log Analytics Workspace
                        |
                    Alert Rule
                  (5xx rate > 5%)
                        |
                   Notification
                  (email/Slack)
                        |
                    Runbook
                  (log query, triage)
                        |
                  git_sha -> PR #42
                  (root cause found)
```

---

## References

- `infrastructure/observability/required-resources.md` -- Resources that support this chain
- `infrastructure/observability/alert-baseline.tf` -- Baseline alert rules
- `infrastructure/tagging/naming-conventions.md` -- How alert names encode context
- `standards/` -- Structured logging standards (if defined)
