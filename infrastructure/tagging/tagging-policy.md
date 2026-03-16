---
title: Resource Tagging Policy
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-cloud-resources
owner: "[CUSTOMIZE: platform-team or infra-lead]"
---

# Resource Tagging Policy

## Purpose

Every cloud resource created within this organization must carry a defined set of
tags. Tags are the foundation for cost allocation, operational ownership, incident
response, and audit compliance. A resource without required tags is a resource that
cannot be traced, billed, or triaged.

This policy is **enforced at pipeline time**. Non-compliant resources will fail the
`terraform plan` step, blocking deployment.

---

## Required Tags

These tags **must** be present on every resource. Omitting any one of them causes the
CI pipeline to reject the change.

| Tag Key        | Description                                        | Allowed Values / Format                              |
| -------------- | -------------------------------------------------- | ---------------------------------------------------- |
| `project`      | The short name of the project or product            | Lowercase alphanumeric with hyphens, max 63 chars    |
| `environment`  | Deployment stage                                    | Enum: `dev`, `staging`, `prod`                       |
| `owner`        | Team or individual responsible for the resource     | Lowercase, hyphens allowed (e.g., `backend-team`)    |
| `cost-center`  | Finance cost-center code for billing allocation     | Lowercase alphanumeric with hyphens, max 63 chars    |
| `managed-by`   | The IaC tool or process that manages this resource  | Enum: `terraform`, `bicep`, `pulumi`, `manual`       |

### Tag Value Conventions

All tag values must conform to the following rules:

1. **Lowercase only** -- no uppercase characters permitted.
2. **Hyphens as separators** -- no underscores, spaces, or camelCase.
3. **Maximum 63 characters** -- this aligns with the most restrictive cloud provider
   label limits (Kubernetes labels, Azure tags, GCP labels).
4. **ASCII alphanumeric plus hyphens** -- no special characters, no unicode.
5. **Must not start or end with a hyphen**.

Regex for validation:

```
^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$
```

---

## Recommended Tags

These tags are not enforced but strongly encouraged. They provide additional
operational and compliance value.

| Tag Key               | Description                                          | Suggested Format                                     |
| --------------------- | ---------------------------------------------------- | ---------------------------------------------------- |
| `version`             | Application or module version deployed               | Semver string (e.g., `1.4.2`)                        |
| `created-at`          | ISO-8601 date the resource was first provisioned     | `YYYY-MM-DD` (e.g., `2026-03-16`)                   |
| `data-classification` | Sensitivity level of data stored or processed        | Enum: `public`, `internal`, `confidential`, `restricted` |

---

## Enforcement Mechanism

### Pipeline-Level Enforcement

Tagging is enforced via the `tagging_policy` Terraform module (see
`infrastructure/tagging/tagging_policy.tf`). Every root module must invoke this
module and pass its tags through it.

At `terraform plan` time, the module runs lifecycle preconditions that check:

1. All required tag keys are present.
2. No required tag value is empty.
3. All values match the allowed format (regex above).
4. Enum-restricted tags contain only allowed values.

If any check fails, the plan outputs a clear error message identifying the missing or
invalid tag and the pipeline exits with a non-zero status.

### CI Pipeline Integration

```yaml
# [CUSTOMIZE: Adjust to your CI system -- GitHub Actions, GitLab CI, Azure DevOps]
steps:
  - name: Terraform Format Check
    run: terraform fmt -check -recursive

  - name: Terraform Validate
    run: terraform validate

  - name: Terraform Plan (includes tag enforcement)
    run: terraform plan -detailed-exitcode -out=tfplan
    # Exit code 2 = changes detected (success)
    # Exit code 1 = error (including tag policy violations) -> pipeline fails
```

### What Happens on Non-Compliance

| Scenario                                | Result                                               |
| --------------------------------------- | ---------------------------------------------------- |
| Missing required tag                    | `terraform plan` fails with precondition error       |
| Empty tag value                         | `terraform plan` fails with precondition error       |
| Invalid enum value                      | `terraform plan` fails with precondition error       |
| Tag value exceeds 63 chars              | `terraform plan` fails with precondition error       |
| Tag value contains uppercase            | `terraform plan` fails with precondition error       |
| Missing recommended tag                 | Warning in plan output; pipeline continues           |

---

## Tagging Existing Resources

For resources that predate this policy:

1. Audit all existing resources using cloud provider tag reports.
2. Add missing tags in a dedicated PR per resource group.
3. Set a remediation deadline of **[CUSTOMIZE: 30 days]** from policy adoption.
4. After the deadline, any untagged resource is flagged for decommission review.

---

## Exceptions

There are no blanket exceptions. If a resource type does not support tags (rare), the
owning team must document this in the project's infrastructure README and apply tags
to the nearest parent resource that does support them.

Temporary exception requests require:

1. Written justification in a PR comment.
2. Approval from **[CUSTOMIZE: infra-lead or platform-team-lead]**.
3. A remediation date no more than 14 days out.
4. A tracking issue linked in the PR.

---

## Auditing

- **Weekly**: Automated cloud inventory scan checks for untagged resources.
  Results posted to **[CUSTOMIZE: #infra-alerts Slack channel or equivalent]**.
- **Monthly**: Cost allocation report broken down by `cost-center` and `project` tags
  reviewed by **[CUSTOMIZE: finance or engineering management]**.
- **Quarterly**: Full tag compliance audit as part of infrastructure review.

---

## References

- `infrastructure/tagging/tagging_policy.tf` -- Terraform enforcement module
- `infrastructure/tagging/naming-conventions.md` -- Naming patterns that complement tags
- `infrastructure/terraform/terraform-standards.md` -- Module standards including tag propagation
