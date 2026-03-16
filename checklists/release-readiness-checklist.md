# Release Readiness Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Release Readiness Checklist                        |
| **Owner**      | Release Manager                                    |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist verifying that all technical, operational, and communication prerequisites are satisfied before a release is deployed to production. A single unchecked item blocks the release. |

---

## When to Use

Run this checklist after the release branch passes the testing-plan-checklist and before the production deployment is initiated. The release manager owns the checklist; each section is verified by the designated role.

---

## CI / CD Pipeline

- [ ] **All CI gates passed** -- The release branch build shows a green status across all CI stages: lint, unit tests, integration tests, contract tests, security tests, acceptance tests, and static analysis. Verification: the CI dashboard URL for the release build shows all stages passed with zero failures.
- [ ] **Build artifact integrity verified** -- The deployment artifact (container image, package, binary) was produced by the CI pipeline from the release branch commit SHA. The artifact is signed or has a verifiable checksum. Verification: the artifact registry shows the artifact tagged with the release branch commit SHA, and the checksum matches the CI build output.
- [ ] **No manual CI overrides** -- No CI gate was manually bypassed or force-merged. Verification: the merge history for the release branch shows no force-merges, and the CI pipeline shows no manually-skipped stages.

## Security Scans

- [ ] **Security scans passed or exceptions documented** -- SAST, DAST, SCA, and container image scans have completed. All findings are either resolved or documented in the exceptions register with: exception ID, finding description, risk rating, risk owner, mitigation plan, and review date. Verification: the security scan dashboard shows zero unacknowledged high/critical findings; each exception has a complete register entry.
- [ ] **No new critical or high CVEs** -- No dependency introduced in this release has an unpatched CVE with CVSS >= 7.0 unless a documented exception exists. Verification: the SCA report for the release artifact shows zero unacknowledged high/critical CVEs.

## Operational Readiness

- [ ] **Runbooks reviewed and updated** -- Every runbook referenced by the features in this release has been reviewed for accuracy against the current implementation. New runbooks have been written for new failure modes. Verification: each runbook linked from the release notes has a "Last Reviewed" date within 7 days of the release date and the reviewer is identified.
- [ ] **Rollback procedure verified (tested)** -- The rollback procedure has been executed at least once in a non-production environment (staging or pre-production). The rollback restored the previous version successfully, and any database migrations were reversed without data loss. Verification: a rollback test execution log exists showing the steps performed, the environment used, the outcome (success/failure), and the time to complete.
- [ ] **Rollback time within SLA** -- The tested rollback completes within the team's agreed maximum rollback window (default: 15 minutes for stateless services, 30 minutes for services with schema migrations). Verification: the rollback test log shows a total duration within the agreed window.

## Release Documentation

- [ ] **Release notes written** -- Release notes exist and include: version number, release date, summary of changes (features, fixes, improvements), breaking changes (if any), migration instructions (if any), and known issues. Verification: the release notes document is linked from the release ticket and contains all required sections.
- [ ] **Breaking changes highlighted** -- If the release contains breaking changes, they are called out in a dedicated section of the release notes with migration instructions. Affected consumers have been notified at least 5 business days before the release. Verification: the release notes contain a "Breaking Changes" section (even if empty stating "None"), and notification records exist for any breaking changes.

## Stakeholder Communication

- [ ] **Stakeholder communication sent** -- A release notification has been sent to all stakeholders identified in the release plan. The notification includes: release date/time, summary of changes, expected impact, and contact information for issues. Verification: the communication (email, Slack message, or equivalent) is timestamped before the deployment window opens.
- [ ] **Support team briefed** -- The customer support or help desk team has been briefed on user-facing changes, known issues, and escalation paths. Verification: a briefing record (meeting notes or written summary acknowledgment) exists with the support team lead's sign-off.

## Monitoring and Alerting

- [ ] **Monitoring alerts active** -- All monitoring alerts relevant to the release are active and targeting the production environment. New alerts defined in the telemetry requirements are configured and verified in a non-production environment. Verification: the monitoring dashboard shows all release-related alerts in "active" status; new alerts have been triggered in staging to confirm they fire correctly.
- [ ] **Dashboard updated** -- Production dashboards include panels for any new metrics, endpoints, or services introduced by this release. Verification: the dashboard URL is accessible and displays the new panels with data from the staging or canary environment.
- [ ] **On-call briefed** -- The on-call engineer(s) covering the release window have been briefed on: what is being deployed, what to watch for (key metrics, error patterns), how to roll back, and the escalation path. Verification: a briefing record exists (meeting notes, written checklist acknowledgment, or chat transcript) signed by the on-call engineer.
- [ ] **Escalation path confirmed** -- The escalation path from on-call to feature-team lead to engineering manager is documented and all individuals have confirmed availability during the release window. Verification: the escalation document lists names, contact methods, and availability confirmations for each tier.

---

## Addendum Gates

- [ ] **Error budget policy in place** -- For any service with an SLO, the error budget policy is documented and the team is briefed before first production deployment. Verification: `templates/slo/error-budget-policy.md` is completed and team acknowledgment is recorded.
- [ ] **First game day scheduled** -- For any service with an SLO, a game day (tabletop or staging chaos experiment) is scheduled before or within 30 days of production launch. Verification: game day calendar entry or ticket exists with a date.
- [ ] **Vendor risk assessments complete** -- All third-party integrations included in this release have a completed vendor risk assessment per `templates/vendor/vendor-integration-risk-assessment.md`. Verification: assessment documents exist for each vendor with risk rating and approval.
- [ ] **Cost projection reviewed and budget alert active** -- Infrastructure cost projections have been reviewed and budget alerts are confirmed active per `standards/infrastructure/finops-standards.md`. Verification: budget alert is firing test notifications; cost projection document exists.
- [ ] **Accessibility gate passed** -- For any UI-bearing release, automated CI accessibility checks pass (zero WCAG AA violations, Lighthouse >= 90) and manual screen reader testing is completed for primary user flows. Verification: CI accessibility report and manual test sign-off exist.
- [ ] **Deprecated API endpoints carrying correct headers** -- Any deprecated API endpoints in this release carry the correct `Deprecation`, `Sunset`, and `Link` headers per `templates/api/deprecation-and-sunset-policy.md`. Verification: integration test validates header presence on deprecated endpoints.

## Go / No-Go Decision

| Criterion                          | Status      |
|------------------------------------|-------------|
| All CI gates passed                | Pass / Fail |
| Security scans clean               | Pass / Fail |
| Runbooks current                   | Pass / Fail |
| Rollback tested                    | Pass / Fail |
| Release notes complete             | Pass / Fail |
| Stakeholders notified              | Pass / Fail |
| Monitoring active                  | Pass / Fail |
| On-call briefed                    | Pass / Fail |

**Decision:** [ ] GO / [ ] NO-GO

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| Release Manager   |      |      |           |
| Engineering Lead   |      |      |           |
| Security Lead     |      |      |           |
| On-Call Engineer  |      |      |           |

All items must pass before the production deployment proceeds.
