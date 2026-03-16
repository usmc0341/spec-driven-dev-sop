---
title: Feature Flag Standards
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define when and how to use feature flags, naming conventions, lifecycle
  management, mandatory retirement dates, CI enforcement, registry requirements,
  testing obligations, and retirement procedures. Feature flags are powerful but
  accumulate technical debt at an alarming rate. This standard ensures they are
  used deliberately, tracked rigorously, and retired promptly.
---

# Feature Flag Standards

> **Core Principle:** A feature flag is a temporary construct with a planned
> expiration date. If a flag does not have a retirement date, it is not a feature
> flag -- it is a configuration value and belongs in the configuration system.

---

## 1. When to Use Feature Flags

Feature flags are the correct tool for these situations:

| Use Case | Description | Example |
|---|---|---|
| **Incomplete features on trunk** | Merging partially-complete work to the main branch without exposing it to users. Enables trunk-based development. | A multi-sprint feature is merged daily behind a flag. Users never see it until the flag is enabled. |
| **Gradual rollouts** | Exposing a feature to an increasing percentage of users to detect issues before full rollout. | 1% --> 5% --> 25% --> 50% --> 100% over 2 weeks. |
| **A/B tests and experiments** | Running controlled experiments to measure the impact of a change on user behavior or system metrics. | New checkout flow shown to 50% of users; conversion rate compared. |
| **Operational toggles** | Enabling or disabling a feature in response to operational conditions without a deployment. | Disabling a resource-intensive recommendation engine during a traffic spike. |
| **Kill switches** | Instantly disabling a feature that is causing production issues. | Disabling a new payment provider integration that is returning errors. |

---

## 2. When NOT to Use Feature Flags

Feature flags are the wrong tool for these situations. Using them here creates
permanent hidden complexity.

| Anti-Pattern | Why It Is Wrong | Correct Approach |
|---|---|---|
| **Permanent configuration** | A flag that is never retired is a configuration value masquerading as a flag. It bypasses the configuration management system and its audit trail. | Use the application's configuration system (environment variables, config files, remote config service). |
| **Hiding technical debt** | Wrapping broken or deprecated code behind a flag instead of fixing or removing it. The flag becomes a permanent crutch. | Fix the code or remove it. File a ticket if it cannot be done now. |
| **Replacing a deployment strategy** | Using flags to simulate blue-green or canary deployments instead of building proper deployment infrastructure. | Invest in proper deployment tooling. Flags and deployment strategies serve different purposes. |
| **User-specific customization** | Using flags to give individual users different experiences permanently. This is a product feature, not a flag. | Build a proper user preferences or entitlements system. |
| **Authorization / permissions** | Using flags to control who can access what. This conflates feature management with access control. | Use the authorization system (RBAC, ABAC, entitlements). |

---

## 3. Naming Convention

Every feature flag follows a strict naming convention. Flags that do not conform
are rejected by the CI linter.

### 3.1 Pattern

```
{scope}_{feature}_{type}
```

| Segment | Allowed Values | Description |
|---|---|---|
| `scope` | `ops`, `exp`, `release` | The purpose category of the flag. |
| `feature` | Lowercase alphanumeric with underscores, max 50 characters | A concise, descriptive name for the feature. |
| `type` | `toggle`, `rollout`, `experiment`, `killswitch` | The behavioral type of the flag. |

### 3.2 Scope Definitions

| Scope | Meaning | Typical Lifetime | Example |
|---|---|---|---|
| `ops` | Operational toggle. Controls system behavior for reliability or performance reasons. | Reviewed quarterly. May be long-lived but must pass quarterly review. | `ops_recommendation_engine_killswitch` |
| `exp` | Experiment. Controls an A/B test or multivariate experiment. | Maximum 90 days. | `exp_checkout_redesign_experiment` |
| `release` | Release flag. Controls the visibility of a new feature during gradual rollout. | Maximum 30 days from full rollout. | `release_bulk_export_rollout` |

### 3.3 Examples

```
release_user_profile_v2_rollout        # Gradual rollout of new profile page
exp_onboarding_wizard_experiment       # A/B test of onboarding flow
ops_search_reindex_killswitch          # Kill switch for search reindexing
release_payment_method_apple_pay_toggle # Feature toggle for Apple Pay support
ops_rate_limiter_v2_toggle             # Operational toggle for new rate limiter
```

### 3.4 Naming Validation Regex

```
^(ops|exp|release)_[a-z0-9_]{1,50}_(toggle|rollout|experiment|killswitch)$
```

---

## 4. Lifecycle

Every feature flag progresses through a defined lifecycle. The current lifecycle
stage must be recorded in the flag registry.

```
Created --> Rollout --> Full Rollout --> Retired
   |                       |
   |                       +--> (flag removed from code, registry archived)
   |
   +--> Abandoned (feature cancelled, flag removed)
```

### 4.1 Lifecycle Stages

| Stage | Description | Registry Status |
|---|---|---|
| **Created** | The flag exists in code and the registry. It is disabled in all environments (default: off). The feature is under development. | `created` |
| **Rollout** | The flag is being enabled for an increasing percentage of users or environments. Monitoring is active. | `rolling_out` |
| **Full Rollout** | The flag is enabled for 100% of users in production. The feature is fully live. The retirement clock starts now. | `full_rollout` |
| **Retired** | The flag has been removed from code, the feature is unconditionally enabled (or unconditionally removed if the experiment lost), and the registry entry is archived. | `retired` |
| **Abandoned** | The feature was cancelled. The flag and all associated code paths are removed. | `abandoned` |

### 4.2 Stage Transitions

| Transition | Trigger | Required Actions |
|---|---|---|
| Created --> Rollout | Developer enables the flag in a non-production environment or begins percentage rollout. | Update registry status. Verify monitoring is in place for both flag-on and flag-off code paths. |
| Rollout --> Full Rollout | Flag reaches 100% in production. | Update registry status. Set retirement date (see Section 5). Notify the team. |
| Full Rollout --> Retired | Retirement date reached (or earlier). | Remove the flag from code. Remove the conditional branches. Update registry to archived. |
| Any --> Abandoned | Feature is cancelled. | Remove the flag from code. Remove both code paths (or keep the default path). Update registry to abandoned. |

---

## 5. Mandatory Retirement Dates

Every flag has a maximum allowed lifetime. These are hard deadlines, not guidelines.
Flags that exceed their retirement date are flagged as violations in CI and must be
addressed in the current sprint.

| Flag Type | Maximum Lifetime | Measured From |
|---|---|---|
| **Release flags** (`release_*`) | 30 days | Date of full rollout (100% in production) |
| **Experiment flags** (`exp_*`) | 90 days | Date the flag was created |
| **Operational flags** (`ops_*`) | No hard maximum, but must pass quarterly review | Date the flag was created; review every 90 days |

### 5.1 What Happens at Expiration

1. **Day of expiration:** CI emits a warning on every build. The flag owner receives a notification.
2. **7 days past expiration:** CI emits a blocking error. No PRs for the affected service can be merged until the flag is retired or an extension is granted.
3. **Extension:** The flag owner may request a one-time 14-day extension by documenting the reason in the flag registry and getting engineering manager approval. Only one extension is permitted.
4. **14 days past expiration (or 7 days past extension):** The flag is reported as a compliance violation in the engineering weekly report.

---

## 6. CI Enforcement

The CI pipeline enforces feature flag standards automatically.

### 6.1 Automated Checks

| Check | Trigger | Behavior |
|---|---|---|
| **Naming convention** | Every PR that adds or modifies a flag | Rejects flags that do not match the naming regex. |
| **Age check** | Every build | Warns on expired flags, blocks on flags 7+ days past expiration. |
| **Registry sync** | Every PR that adds a flag reference in code | Verifies the flag exists in the registry. Flags referenced in code but not in the registry are rejected. |
| **Stale flag inventory** | Weekly scheduled CI job | Generates a report of all flags, their age, and their lifecycle stage. Posts to the engineering channel. |
| **Code search for retired flags** | Every PR | Searches for references to flags with `retired` or `abandoned` status in the registry. Rejects PRs that re-introduce references to retired flags. |
| **Both-paths test coverage** | Every PR that references a flag | Verifies that tests exist for both the flag-on and flag-off code paths. Warns if coverage is missing. |

### 6.2 CI Configuration

```yaml
# [CUSTOMIZE] Example CI step for feature flag linting.
feature_flag_lint:
  script:
    - flag-lint check --registry ./flag-registry.yaml --source ./src/
    - flag-lint age-check --registry ./flag-registry.yaml --max-age-release 30 --max-age-experiment 90
    - flag-lint coverage --registry ./flag-registry.yaml --test-dir ./tests/
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

---

## 7. Flag Registry

Every feature flag must be registered in a central registry before it is referenced
in code. The registry is a version-controlled YAML file (or equivalent) stored in
the repository.

### 7.1 Registry Fields

```yaml
flags:
  - name: "release_bulk_export_rollout"
    description: "Gradual rollout of the bulk export feature for enterprise users."
    owner: "jane.doe"                        # Individual, not a team.
    team: "data-platform"                    # [CUSTOMIZE] Owning team.
    created_date: "2026-03-01"
    retirement_date: "2026-04-15"            # Calculated: full_rollout_date + 30 days.
    full_rollout_date: "2026-03-16"          # Date flag reached 100% in production.
    status: "full_rollout"                   # created | rolling_out | full_rollout | retired | abandoned
    flag_type: "release"                     # release | experiment | operational
    jira_ticket: "PROJ-1234"                 # [CUSTOMIZE] Issue tracker reference.
    rollout_strategy: "percentage"           # percentage | user_list | environment | all_or_nothing
    rollout_percentage: 100
    environments:
      dev: true
      staging: true
      production: true
    monitoring:
      dashboard: "https://[CUSTOMIZE]/d/bulk-export"
      alert: "release_bulk_export_error_rate_high"
    notes: "Full rollout completed 2026-03-16. Retirement planned for 2026-04-15."
```

### 7.2 Required Fields

| Field | Required | Description |
|---|---|---|
| `name` | Yes | Must match the naming convention (Section 3). |
| `description` | Yes | One-sentence description of what the flag controls. |
| `owner` | Yes | Individual responsible for the flag's lifecycle. Not a team. |
| `team` | Yes | Owning team for reporting. |
| `created_date` | Yes | ISO 8601 date. |
| `retirement_date` | Yes | Calculated from the flag type's maximum lifetime. |
| `status` | Yes | Current lifecycle stage. |
| `flag_type` | Yes | `release`, `experiment`, or `operational`. |
| `jira_ticket` | Yes | Link to the feature ticket or experiment hypothesis document. |
| `rollout_strategy` | Yes | How the flag is being rolled out. |
| `environments` | Yes | Per-environment enable/disable state. |
| `monitoring` | Yes | Links to the dashboard and alert for the feature. |

---

## 8. Testing Requirements

Every feature flag introduces a branch in the code. Both branches must be tested.
Untested flag paths are latent bugs waiting for a toggle.

### 8.1 Mandatory Tests

| Test Type | What to Test | Where |
|---|---|---|
| **Unit tests (flag ON)** | The feature works correctly when the flag is enabled. | CI |
| **Unit tests (flag OFF)** | The application behaves correctly (old behavior or graceful absence) when the flag is disabled. | CI |
| **Integration tests (flag ON)** | The feature integrates correctly with dependent services when enabled. | CI / Staging |
| **Integration tests (flag OFF)** | The application integrates correctly with dependent services when the flag is disabled. No broken dependencies. | CI / Staging |
| **Toggle test** | Toggle the flag on, verify the feature; toggle off, verify the old behavior; toggle on again, verify the feature. No state corruption. | Staging |
| **Default state test** | When the flag evaluation system is unavailable (SDK timeout, network partition), the application defaults to the safe state (flag OFF for release flags, flag ON for kill switches). | CI |

### 8.2 Testing Best Practices

1. **Parameterize tests** rather than duplicating them. Use the testing framework's parameterization feature to run the same test with the flag on and off.

```python
# Example: pytest parameterization
@pytest.mark.parametrize("bulk_export_enabled", [True, False])
def test_export_endpoint(bulk_export_enabled, mock_flag_service):
    mock_flag_service.set("release_bulk_export_rollout", bulk_export_enabled)
    response = client.get("/api/exports")
    if bulk_export_enabled:
        assert response.status_code == 200
        assert "bulk" in response.json()["export_types"]
    else:
        assert response.status_code == 200
        assert "bulk" not in response.json()["export_types"]
```

2. **Test the default/fallback behavior** when the flag service is unreachable. The application must not crash or behave unpredictably.

3. **Do not test flag evaluation logic** in application tests. Trust the flag SDK. Test the application's behavior given a flag value.

---

## 9. Retirement Procedure

When a flag reaches its retirement date (or the team decides to retire it early),
follow this procedure.

### 9.1 Pre-Retirement Checklist

- [ ] The flag has been at 100% rollout in production for the required period (30 days for release, etc.).
- [ ] No incidents have been attributed to the feature since full rollout.
- [ ] The flag owner has confirmed with the product manager that the feature is stable and will not be reverted.
- [ ] Both code paths (flag on and flag off) have been reviewed. The flag-off path will be removed.

### 9.2 Retirement Steps

| Step | Action | Owner |
|---|---|---|
| 1 | Update the flag registry: set `status` to `retired`. | Flag owner |
| 2 | Create a PR that removes the flag evaluation from the code. Replace the conditional with the flag-on code path (or remove both paths if the experiment lost). | Flag owner |
| 3 | Remove the flag-off code path entirely. Do not leave it commented out. | Flag owner |
| 4 | Remove the flag-off tests. Update the flag-on tests to be unconditional. | Flag owner |
| 5 | Remove the flag from the feature flag service / configuration. | Flag owner |
| 6 | Delete the flag definition in the flag registry YAML (or move to an `archived` section). | Flag owner |
| 7 | Merge the PR. Deploy. | Flag owner |
| 8 | Verify the application behaves correctly without the flag. | Flag owner |

### 9.3 Post-Retirement

- The archived registry entry is retained for historical reference (who created it, when it was active, what it controlled).
- If the feature needs to be reverted after the flag is retired, a new flag must be created. Resurrecting retired flags is not permitted.
- The weekly flag inventory report should reflect the reduction in active flags.

---

## 10. Flag Hygiene Dashboard

Maintain a dashboard (automated, not manual) that shows:

| Metric | Target |
|---|---|
| Total active flags | Trending downward or stable. Investigate if increasing. |
| Flags past retirement date | 0. Any non-zero value is a compliance issue. |
| Average flag age | < 30 days for release flags, < 60 days for experiment flags. |
| Flags without both-path test coverage | 0. |
| Flags without monitoring links | 0. |
| Flags created this month | Informational. Track for trend analysis. |
| Flags retired this month | Informational. Should roughly match flags created. |

<!-- [CUSTOMIZE] Link to your flag hygiene dashboard here. -->
