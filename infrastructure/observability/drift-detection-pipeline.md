---
title: Infrastructure Drift Detection Pipeline
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-terraform-managed-infrastructure
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# Infrastructure Drift Detection Pipeline

## Purpose

Infrastructure drift occurs when the actual state of cloud resources diverges from
what Terraform state and configuration declare. Drift is caused by manual changes in
the Azure Portal, scripts run outside of Terraform, Azure platform updates, or
Terraform state corruption. Undetected drift leads to failed deployments, security
regressions, and "works on my machine" infrastructure debugging.

This document defines two complementary mechanisms for detecting and addressing drift:

1. **PR-time plan**: Every infrastructure PR shows exactly what will change.
2. **Scheduled drift detection**: A daily pipeline checks for unexpected differences.

---

## PR-Time Plan (Every Infrastructure PR)

### How It Works

Every pull request that modifies files under `infrastructure/` triggers a CI step that
runs `terraform plan` and posts the plan output as a PR comment. Reviewers see the
exact resource changes before approving.

### Pipeline Configuration

```yaml
# [CUSTOMIZE: Adjust to your CI system -- GitHub Actions example shown]
name: Terraform Plan on PR

on:
  pull_request:
    paths:
      - "infrastructure/**"

permissions:
  pull-requests: write
  contents: read

env:
  TF_VERSION: "1.5.7" # [CUSTOMIZE: Match your pinned version]

jobs:
  plan:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        environment: [dev, staging, prod]
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: ${{ env.TF_VERSION }}

      - name: Azure Login
        uses: azure/login@v2
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}
          # [CUSTOMIZE: Use workload identity federation for production]

      - name: Terraform Init
        working-directory: infrastructure/environments/${{ matrix.environment }}
        run: terraform init

      - name: Terraform Plan
        id: plan
        working-directory: infrastructure/environments/${{ matrix.environment }}
        run: |
          terraform plan -detailed-exitcode -no-color -out=tfplan 2>&1 | tee plan_output.txt
          echo "exitcode=$?" >> $GITHUB_OUTPUT
        continue-on-error: true

      - name: Post Plan as PR Comment
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const plan = fs.readFileSync(
              'infrastructure/environments/${{ matrix.environment }}/plan_output.txt',
              'utf8'
            );
            const exitCode = '${{ steps.plan.outputs.exitcode }}';

            let status;
            if (exitCode === '0') {
              status = '**No changes detected** for `${{ matrix.environment }}`';
            } else if (exitCode === '2') {
              status = '**Changes detected** for `${{ matrix.environment }}`';
            } else {
              status = '**Plan failed** for `${{ matrix.environment }}`';
            }

            const body = `### Terraform Plan: \`${{ matrix.environment }}\`

            ${status}

            <details>
            <summary>Plan Output (click to expand)</summary>

            \`\`\`
            ${plan.substring(0, 60000)}
            \`\`\`

            </details>`;

            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: body,
            });

      - name: Fail on Plan Error
        if: steps.plan.outputs.exitcode == '1'
        run: exit 1
```

### What Reviewers Check

When reviewing a plan comment on a PR:

1. **No unexpected destroys**: Any `-` (destroy) line must be intentional and explained
   in the PR description.
2. **No unexpected replacements**: `~` with `forces replacement` means the resource
   will be destroyed and recreated. This causes downtime for stateful resources.
3. **Tag compliance**: New resources include all required tags.
4. **Naming compliance**: New resource names follow the naming convention.
5. **Change count is reasonable**: If a PR should change 3 resources but the plan shows
   15, investigate.

---

## Scheduled Daily Drift Detection

### How It Works

A scheduled pipeline runs `terraform plan` against each environment daily (outside of
any PR context). If the plan detects differences between the Terraform state and actual
cloud resources, it means drift has occurred and a notification is sent.

### Pipeline Configuration

```yaml
# [CUSTOMIZE: Adjust to your CI system -- GitHub Actions example shown]
name: Daily Drift Detection

on:
  schedule:
    # Run daily at 06:00 UTC (before the workday starts)
    # [CUSTOMIZE: Adjust timing for your team's timezone]
    - cron: "0 6 * * *"
  workflow_dispatch: # Allow manual trigger

env:
  TF_VERSION: "1.5.7"

jobs:
  drift-check:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        environment: [dev, staging, prod]
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: ${{ env.TF_VERSION }}

      - name: Azure Login
        uses: azure/login@v2
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}

      - name: Terraform Init
        working-directory: infrastructure/environments/${{ matrix.environment }}
        run: terraform init

      - name: Terraform Plan (drift check)
        id: drift
        working-directory: infrastructure/environments/${{ matrix.environment }}
        run: |
          terraform plan -detailed-exitcode -no-color 2>&1 | tee drift_output.txt
          echo "exitcode=$?" >> $GITHUB_OUTPUT
        continue-on-error: true

      - name: Notify on Drift
        if: steps.drift.outputs.exitcode == '2'
        # [CUSTOMIZE: Replace with your notification mechanism]
        run: |
          echo "DRIFT DETECTED in ${{ matrix.environment }}"
          # Post to Slack
          curl -X POST "${{ secrets.SLACK_WEBHOOK_URL }}" \
            -H 'Content-Type: application/json' \
            -d '{
              "text": "Infrastructure drift detected in `${{ matrix.environment }}` for project `[CUSTOMIZE: project-name]`. Plan output shows unexpected changes. See workflow run: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}"
            }'

      - name: Notify on Plan Failure
        if: steps.drift.outputs.exitcode == '1'
        run: |
          echo "PLAN FAILED for ${{ matrix.environment }}"
          curl -X POST "${{ secrets.SLACK_WEBHOOK_URL }}" \
            -H 'Content-Type: application/json' \
            -d '{
              "text": "Terraform plan FAILED for `${{ matrix.environment }}`. This may indicate state corruption or provider issues. Immediate investigation required. See: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}"
            }'

      - name: Upload Drift Report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: drift-report-${{ matrix.environment }}
          path: infrastructure/environments/${{ matrix.environment }}/drift_output.txt
          retention-days: 30
```

### Notification Channel

Drift detection notifications are sent to:

- **Primary**: **[CUSTOMIZE: #infra-alerts Slack channel or equivalent]**
- **Secondary**: Email to **[CUSTOMIZE: infra-team distribution list]**
- **Escalation**: If drift is not addressed within 24 hours, escalate to
  **[CUSTOMIZE: infra-lead or engineering manager]**

---

## Response SLA

| Drift Type                          | SLA           | Action                                |
| ----------------------------------- | ------------- | ------------------------------------- |
| Production drift (any)              | 4 hours       | Investigate and either revert manual change or update Terraform |
| Staging drift                       | 24 hours      | Investigate and remediate             |
| Dev drift                           | 24 hours      | Investigate; may be acceptable if intentional |
| Plan failure (any environment)      | 4 hours       | Investigate; may indicate state corruption |

### Response Procedure

1. **Acknowledge**: Post in **[CUSTOMIZE: #infra-alerts]** that you are investigating.
2. **Identify cause**: Review the plan output to determine what changed.
   - If a resource attribute changed: check Azure Activity Log for who/what made the
     change.
   - If a resource was deleted: determine if it was intentional.
   - If state is corrupted: consider `terraform state pull` and manual state repair.
3. **Remediate**:
   - **Manual change was incorrect**: Run `terraform apply` to revert cloud state to
     match Terraform configuration.
   - **Manual change was necessary**: Update Terraform configuration to match the
     desired state, submit a PR, and apply.
   - **State corruption**: Restore state from backup or use `terraform import` for
     affected resources.
4. **Document**: Add a brief entry to the drift log (a shared document or issue
   tracker) recording what drifted, why, and how it was resolved.

---

## Preventing Drift

Drift detection is a safety net, not a substitute for process discipline:

1. **All changes through Terraform**: No manual changes in the Azure Portal for any
   resource managed by Terraform. If a change is urgent, make it manually AND submit
   a PR to update Terraform configuration within 24 hours.
2. **Restrict Azure Portal write access**: In production, limit the number of users
   with write access to the resource group. Use Terraform or CI service principals
   for all modifications.
3. **Tag manual resources**: Any resource created outside of Terraform must have
   `managed-by = manual` and should be imported into Terraform state within
   **[CUSTOMIZE: 14 days]**.

---

## References

- `infrastructure/terraform/terraform-standards.md` -- Plan review requirements
- `infrastructure/tagging/tagging-policy.md` -- managed-by tag for tracking IaC coverage
- `infrastructure/observability/required-resources.md` -- Observability prerequisites
