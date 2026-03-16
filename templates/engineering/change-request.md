# Change Request

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | Change Request Template                                      |
| **Owner**     | Engineering Lead                                             |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Template                                                     |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Formal template for requesting, reviewing, and tracking changes that carry elevated risk to production systems. Ensures that impact is assessed, stakeholders are informed, rollback is planned, and approval is documented before execution. |

---

## When Is a Formal Change Request Required?

Not every code change needs this form. Use the decision matrix below to determine whether a formal change request is required or whether the standard pull request process is sufficient.

| Scenario                                                      | Formal CR Required | Standard PR Sufficient |
|---------------------------------------------------------------|:------------------:|:----------------------:|
| Database migration (schema change, index change, data backfill) | Yes               |                        |
| Infrastructure change (VPC, DNS, load balancer, IAM policy)    | Yes               |                        |
| Third-party integration change (new vendor, credential rotation) | Yes              |                        |
| Production environment variable or secret change               | Yes               |                        |
| Service-to-service contract change (breaking)                  | Yes               |                        |
| Deployment pipeline or CI/CD configuration change              | Yes               |                        |
| Security-related change (auth flows, encryption, CSP headers)  | Yes               |                        |
| Feature flag toggle in production                              | Maybe*            | Maybe*                 |
| Application code change within existing contracts              |                    | Yes                    |
| Dependency version bump (non-breaking, passing tests)          |                    | Yes                    |
| Documentation-only change                                      |                    | Yes                    |

*Feature flag toggles require a CR if they affect more than 10% of users or touch payment/auth flows. Otherwise, standard PR is sufficient with a brief risk note.

---

## Change Request Form

### 1. Title

[CUSTOMIZE] Concise, descriptive title. Use the format: `[System/Service] - [Action] - [Target]`
Example: `Payment Service - Migrate - PostgreSQL 15 to 16`

### 2. Change Request ID

[CUSTOMIZE] CR-YYYY-NNN (e.g., CR-2026-042). Assign sequentially per calendar year.

### 3. Summary

[CUSTOMIZE] One paragraph (3-5 sentences) summarizing what is changing, why, and what the expected outcome is. A busy VP should be able to read this and understand the change without scrolling further.

### 4. Description

[CUSTOMIZE] Detailed technical description of the change. Include:

- **What is being changed:** Name specific systems, services, tables, configs, or infrastructure components.
- **How it will be changed:** Describe the mechanism (migration script, Terraform apply, manual console action, code deploy, etc.).
- **Scope of change:** Which environments (staging, production, all), which regions, which tenants.
- **Dependencies:** Other changes, services, or teams that must coordinate.

### 5. Reason for Change

[CUSTOMIZE] Explain the business or technical driver. Link to the originating ticket, ADR, incident report, or compliance requirement. If this is addressing a previous incident, reference the post-mortem.

- **Driver type:** [Bug fix / Feature requirement / Security remediation / Performance improvement / Compliance / Tech debt / Incident follow-up]
- **Originating ticket:** [Link]
- **ADR reference:** [ADR-NNN or N/A]

### 6. Impact and Risk Assessment

[CUSTOMIZE]

| Dimension            | Assessment                                                                        |
|----------------------|-----------------------------------------------------------------------------------|
| **User impact**      | [None / Degraded experience / Full outage for N users / Data loss risk]           |
| **Blast radius**     | [Single service / Multiple services / Entire platform]                            |
| **Estimated downtime** | [Zero / < 1 min / < 5 min / < 30 min / > 30 min]                               |
| **Data risk**        | [No data change / Read-only migration / Write migration / Destructive migration]  |
| **Reversibility**    | [Fully reversible / Partially reversible / Irreversible]                          |
| **Risk level**       | [Low / Medium / High / Critical]                                                  |

**Risk details:** [CUSTOMIZE] Describe the specific failure scenarios you have considered and what would happen in each.

### 7. Backup Plan

[CUSTOMIZE] What is the pre-change safety net?

- **Pre-change backup:** [e.g., Database snapshot taken at T-15 min, config backup stored in S3 bucket X]
- **Backup verified:** [ ] Yes, backup was tested for restorability
- **Backup location:** [Link or path]
- **Backup retention:** [Duration]

### 8. Proposed Action Plan

[CUSTOMIZE] Step-by-step execution plan. Number each step. Include commands, scripts, or runbook links where applicable. Each step should include an expected outcome and a verification check.

| Step | Action                          | Expected Outcome             | Verification                    | Estimated Duration |
|------|--------------------------------|-----------------------------|---------------------------------|--------------------|
| 1    | [CUSTOMIZE] [e.g., Take DB snapshot] | [Snapshot ID created]     | [Confirm snapshot in console]   | 5 min              |
| 2    | [CUSTOMIZE] [e.g., Apply migration]  | [Schema updated, 0 errors] | [Run validation query]          | 10 min             |
| 3    | [CUSTOMIZE] [e.g., Deploy service]   | [Healthy pods, 0 errors]  | [Check health endpoint + logs]  | 5 min              |
| 4    | [CUSTOMIZE] [e.g., Smoke test]       | [All smoke tests pass]    | [Automated test suite output]   | 3 min              |

### 9. Review and Approval

[CUSTOMIZE]

| Role                    | Name             | Approved | Date       | Notes                    |
|-------------------------|------------------|----------|------------|--------------------------|
| Change Requestor        | [CUSTOMIZE]      | N/A      | YYYY-MM-DD | Submitted                |
| Technical Reviewer      | [CUSTOMIZE]      | [ ]      | YYYY-MM-DD |                          |
| Security Reviewer       | [CUSTOMIZE]      | [ ]      | YYYY-MM-DD | Required if risk >= High |
| Operations/SRE Reviewer | [CUSTOMIZE]      | [ ]      | YYYY-MM-DD | Required for infra changes |
| Change Approver (Manager/Lead) | [CUSTOMIZE] | [ ]   | YYYY-MM-DD | Final sign-off           |

**Approval policy:**
- Low risk: Technical Reviewer + Change Approver.
- Medium risk: Technical Reviewer + Operations Reviewer + Change Approver.
- High/Critical risk: All reviewers required. 24-hour cooling period between approval and execution.

### 10. Change Agent

[CUSTOMIZE]

- **Executor:** [Name of the person who will perform the change]
- **On-call backup:** [Name of the person available if the executor is unavailable or needs help]
- **Escalation contact:** [Name and contact method for escalation during execution]

### 11. Change Date and Window

[CUSTOMIZE]

- **Proposed date:** YYYY-MM-DD
- **Proposed time window:** HH:MM - HH:MM (timezone)
- **Maintenance window required:** [ ] Yes / [ ] No
- **Blackout conflicts checked:** [ ] Yes (no conflicts with release freezes, holidays, or other scheduled changes)

### 12. Communication Plan

[CUSTOMIZE]

| When                     | Audience                 | Channel            | Message                                                |
|--------------------------|--------------------------|--------------------|---------------------------------------------------------|
| Before change (T-24h)   | Engineering team         | [e.g., Slack #eng] | Change scheduled: [summary], window: [time]             |
| Before change (T-24h)   | Affected stakeholders    | [e.g., Email]      | Planned maintenance notice                              |
| Start of change          | Engineering + SRE        | [e.g., Slack #ops] | Change CR-YYYY-NNN starting now                         |
| Completion (success)     | Engineering team         | [e.g., Slack #eng] | Change CR-YYYY-NNN completed successfully               |
| Completion (failure)     | Engineering + SRE + Mgmt | [e.g., Slack #inc] | Change CR-YYYY-NNN failed, rollback initiated           |
| Post-change (T+24h)     | Engineering team         | [e.g., Slack #eng] | 24h monitoring: all metrics nominal / issues observed   |

### 13. Implementation Plan

[CUSTOMIZE] Narrative description of the implementation approach. This supplements the step-by-step table in Section 8 with broader context.

- **Pre-implementation tasks:** [What must be true before you start? E.g., feature flag off, traffic drained, dependencies deployed.]
- **Implementation approach:** [Blue-green? Rolling? Big-bang? Canary? Manual?]
- **Monitoring during change:** [Which dashboards, alerts, or log queries will you watch?]
- **Success signal:** [How will you know the change is working? E.g., error rate returns to baseline within 5 minutes.]
- **Abort signal:** [What threshold or symptom triggers an immediate rollback? E.g., error rate > 1% for 2 minutes, latency P99 > 500ms.]

### 14. Testing Plan

[CUSTOMIZE]

| Test Phase        | Description                                                                 | Environment | Pass Criteria                     |
|-------------------|-----------------------------------------------------------------------------|-------------|-----------------------------------|
| Unit tests        | [Existing suite passes with change applied]                                 | CI          | 100% pass, 0 new failures        |
| Integration tests | [Service-to-service contracts verified]                                     | Staging     | All contract tests pass           |
| Migration dry-run | [Run migration against staging copy of production data]                     | Staging     | 0 errors, data integrity verified |
| Smoke tests       | [Critical user journeys exercised post-deploy]                              | Production  | All smoke tests pass              |
| Load/soak test    | [Verify performance under expected load for N hours] *(if applicable)*       | Staging     | Latency and error rates nominal   |

### 15. Success Criteria

[CUSTOMIZE] Define how you will objectively determine that the change succeeded. Each criterion must be measurable.

- [ ] [CUSTOMIZE] [e.g., Migration completes with 0 errors and 0 data discrepancies.]
- [ ] [CUSTOMIZE] [e.g., Service health check returns 200 within 60 seconds of deploy.]
- [ ] [CUSTOMIZE] [e.g., Error rate remains below 0.1% for 24 hours post-change.]
- [ ] [CUSTOMIZE] [e.g., P99 latency does not increase by more than 10% compared to pre-change baseline.]
- [ ] [CUSTOMIZE] [e.g., All automated smoke tests pass on production.]

### 16. Rollback Plan

[CUSTOMIZE] Detailed, step-by-step rollback instructions. This must be executable by the on-call engineer without the change requestor present.

**Rollback decision authority:** [CUSTOMIZE] [Name or role authorized to decide to rollback]

**Rollback trigger:** [CUSTOMIZE] [Specific conditions, e.g., "If error rate exceeds 0.5% for more than 3 consecutive minutes after deploy"]

| Step | Rollback Action                        | Expected Outcome                  | Verification                     | Estimated Duration |
|------|----------------------------------------|-----------------------------------|----------------------------------|--------------------|
| 1    | [CUSTOMIZE] [e.g., Revert deploy to previous version] | [Previous version running] | [Health check returns 200]       | 3 min              |
| 2    | [CUSTOMIZE] [e.g., Restore DB from snapshot]          | [Schema reverted]          | [Run validation query]           | 10 min             |
| 3    | [CUSTOMIZE] [e.g., Clear caches]                      | [Stale data purged]        | [Spot-check key records]         | 2 min              |
| 4    | [CUSTOMIZE] [e.g., Notify stakeholders]               | [Team aware of rollback]   | [Confirmation in Slack]          | 1 min              |

**Post-rollback actions:**
- [ ] Confirm all success criteria from Section 15 are re-evaluated against the rolled-back state.
- [ ] Open a post-mortem ticket if rollback was triggered.
- [ ] Communicate rollback completion to all stakeholders listed in Section 12.

---

## Post-Change Review

*Complete this section within 48 hours of change execution.*

| Question                                      | Answer       |
|-----------------------------------------------|-------------|
| Did the change complete within the planned window? | [ ] Yes / [ ] No |
| Were all success criteria met?                 | [ ] Yes / [ ] No |
| Was rollback required?                         | [ ] Yes / [ ] No |
| Were there any unexpected issues?              | [ ] Yes / [ ] No |
| Is follow-up work needed?                      | [ ] Yes / [ ] No |

**Notes:** [CUSTOMIZE] Brief summary of how the change went. If issues occurred, link to the incident or post-mortem ticket.

---

## Revision History

| Version | Date       | Author      | Changes                          |
|---------|------------|-------------|----------------------------------|
| 1.0     | 2026-03-16 | [CUSTOMIZE] | Initial template created         |
