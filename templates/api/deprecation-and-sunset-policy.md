---
title: API Deprecation and Sunset Policy
owner: "[CUSTOMIZE] API Platform Lead / Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define the process, timelines, communication requirements, and technical
  implementation for deprecating and sunsetting API versions and endpoints.
  Consumers depend on API stability. This policy ensures that breaking changes
  are communicated early, supported for a defined period, and retired gracefully
  with clear migration paths.
---

# API Deprecation and Sunset Policy

> **Guiding Principle:** An API is a contract. Breaking a contract without notice
> destroys trust. Deprecation is the notice; sunset is the termination. Both must
> be deliberate, well-communicated, and generous with time.

---

## 1. Deprecation vs. Sunset: Definitions

These two terms are distinct and must not be used interchangeably.

| Term | Definition | What Happens |
|---|---|---|
| **Deprecation** | A public declaration that an API version, endpoint, or feature is no longer recommended and will be removed in the future. | The deprecated resource continues to function normally. Responses include deprecation headers. Documentation is updated. Consumers are notified. No behavior change. |
| **Sunset** | The actual removal of the API version, endpoint, or feature. After the sunset date, the resource no longer functions. | The resource returns `410 Gone`. Consumers that have not migrated will experience errors. |

**Timeline relationship:**

```
Deprecation Announced                              Sunset Date
       |                                                |
       v                                                v
  [--- Support Window (resource works normally) ---][--- 410 Gone ---]
       |                                                |
  Deprecation header added                         Resource removed
  Docs updated                                     410 response with body
  Consumers notified                               410 logged for monitoring
```

The support window between deprecation and sunset is the minimum support window
defined in Section 2.

---

## 2. Minimum Support Windows

The support window is the minimum time between the deprecation announcement and the
sunset date. These are minimums, not targets. Longer windows are always acceptable.

| Change Type | Minimum Support Window | Description |
|---|---|---|
| **Minor version deprecation** | 3 months | Deprecating a minor version (e.g., v2.1 in favor of v2.2). Minor versions should have small migration effort. |
| **Major version deprecation** | 12 months | Deprecating a major version (e.g., v1 in favor of v2). Major versions may require significant consumer migration. |
| **Individual endpoint deprecation** | 6 months | Removing or replacing a single endpoint within a version. |
| **Field/parameter deprecation** | 3 months | Removing a field from a response or a parameter from a request. |
| **Authentication method deprecation** | 12 months | Changing authentication mechanisms (e.g., API key to OAuth). Security-sensitive change that requires consumer code changes. |

<!-- [CUSTOMIZE] Adjust support windows based on your consumer base. If you have enterprise consumers with long release cycles, consider extending the major version window to 18 or 24 months. If you are in pre-market with no external consumers, you may shorten these windows significantly. -->

### 2.1 Support Window Exceptions

| Exception | Allowed Window | Conditions |
|---|---|---|
| **Security vulnerability** | Immediate (0 days) | The deprecated resource has an actively exploited security vulnerability that cannot be patched without removal. Requires CISO or VP Engineering approval. All consumers must be individually notified. |
| **Legal/compliance requirement** | 30 days | A regulatory requirement mandates removal. Legal counsel must confirm. |
| **Zero active consumers** | 30 days | Monitoring confirms zero requests to the resource in the past 90 days. |

---

## 3. Required HTTP Headers

When a resource is deprecated, the following HTTP headers **must** be included in
every response from the deprecated resource. These headers are machine-readable
and enable consumers to detect deprecations programmatically.

### 3.1 Deprecation Header (RFC 8594)

```http
Deprecation: Sun, 01 Jun 2025 00:00:00 GMT
```

- **When to add:** On the deprecation announcement date.
- **Value:** The date when the resource was deprecated (ISO 8601 / HTTP-date format).
- **Specification:** [RFC 8594 - The Deprecation HTTP Header Field](https://www.rfc-editor.org/rfc/rfc8594).

### 3.2 Sunset Header

```http
Sunset: Mon, 01 Sep 2025 00:00:00 GMT
```

- **When to add:** On the deprecation announcement date (the sunset date is known at deprecation time).
- **Value:** The date when the resource will be removed and begin returning `410 Gone`.
- **Specification:** [RFC 8594 - Sunset Header](https://www.rfc-editor.org/rfc/rfc8594).

### 3.3 Link Header (Successor Version)

```http
Link: <https://api.example.com/v2/users>; rel="successor-version"
```

- **When to add:** On the deprecation announcement date.
- **Value:** A URL pointing to the replacement resource. If there is no direct replacement, point to the migration guide.
- **Relation type:** `successor-version` for version upgrades, `alternate` for endpoint replacements within the same version.

### 3.4 Complete Header Example

```http
HTTP/1.1 200 OK
Content-Type: application/json
Deprecation: Sun, 01 Jun 2025 00:00:00 GMT
Sunset: Mon, 01 Sep 2025 00:00:00 GMT
Link: <https://api.example.com/v2/users>; rel="successor-version"
Link: <https://docs.example.com/migration/v1-to-v2>; rel="deprecation"

{
  "data": { ... }
}
```

---

## 4. Consumer Notification Schedule

Headers are necessary but not sufficient. Consumers must also be notified through
direct communication channels.

### 4.1 Notification Timeline

| Timing | Notification | Channel | Content |
|---|---|---|---|
| **At deprecation** | Deprecation announcement | Email to registered API consumers, developer portal banner, changelog entry, API status page, Slack/Teams webhook `[CUSTOMIZE]` | What is deprecated, why, what replaces it, sunset date, migration guide link, support contact. |
| **60 days before sunset** | Sunset warning | Email to all consumers, developer portal banner (prominent), targeted email to consumers still calling the deprecated resource (identified via monitoring). | Reminder of sunset date, migration guide link, list of breaking changes, support contact, offer of migration assistance. |
| **30 days before sunset** | Final notice | Email to all consumers (marked urgent), developer portal banner (critical), direct outreach to high-volume consumers still using the deprecated resource. | Final reminder, explicit statement that the resource will return 410 after the sunset date, migration deadline, escalation contact. |
| **7 days before sunset** | Last-chance notice | Email (urgent) + direct contact (phone/Slack) for consumers still making requests. | Explicit warning: "Your integration will break in 7 days." Offer emergency migration support. |
| **Sunset day** | Sunset confirmation | Email to all consumers, changelog, status page. | Confirmation that the resource now returns 410. Successor resource details. Support contact for issues. |

### 4.2 Notification Content Template

```markdown
Subject: [ACTION REQUIRED] API Deprecation Notice: [Resource Name]

## What Is Changing
[Resource name/version] is deprecated and will be sunset on [date].

## Why
[Brief explanation: security improvement, architectural modernization, etc.]

## What Replaces It
[Successor resource with link. Migration guide link.]

## Timeline
- Deprecated: [date]
- Sunset: [date]
- 410 Gone response begins: [date]

## What You Need to Do
1. Review the migration guide: [link]
2. Update your integration to use [successor resource].
3. Test in the sandbox/staging environment: [link]
4. Complete migration before [sunset date].

## Need Help?
- Migration guide: [link]
- Support: [email/Slack channel] [CUSTOMIZE]
- Office hours: [schedule, if applicable]
```

---

## 5. Usage Monitoring Before Sunset

Before executing a sunset, the API team must verify that consumers have migrated.
Sunsetting a resource that is still in active use is a breaking change, not a
sunset.

### 5.1 Required Monitoring

| Metric | Purpose | Threshold for Sunset Approval |
|---|---|---|
| **Request volume (daily)** | How many requests is the deprecated resource still receiving? | Zero requests for 14 consecutive days, OR explicit acknowledgment from all remaining consumers. |
| **Unique consumers (daily)** | How many distinct API keys/clients are still calling the resource? | Zero unique consumers for 14 consecutive days. |
| **Request trend** | Is traffic declining as expected? | Declining trend since deprecation. Flat or increasing trend requires investigation. |
| **Consumer identification** | Who are the remaining consumers? | All remaining consumers have been individually contacted. |

### 5.2 Sunset Decision Matrix

| Remaining Traffic | Action |
|---|---|
| **Zero requests for 14 days** | Proceed with sunset. |
| **< 1% of pre-deprecation traffic, all consumers contacted** | Proceed with sunset. The 410 response body includes migration instructions. |
| **1-10% of pre-deprecation traffic** | Delay sunset by 30 days. Intensify outreach to remaining consumers. Re-evaluate. |
| **> 10% of pre-deprecation traffic** | Delay sunset. Escalate to engineering management. Investigate why migration is not happening. Consider extending the support window. |

<!-- [CUSTOMIZE] Adjust the percentage thresholds based on your consumer base and risk tolerance. -->

---

## 6. Sunset Execution

### 6.1 The 410 Gone Response

After the sunset date, the deprecated resource returns `410 Gone` with a JSON body
that helps consumers understand what happened and where to go.

```http
HTTP/1.1 410 Gone
Content-Type: application/json
Sunset: Mon, 01 Sep 2025 00:00:00 GMT
Link: <https://api.example.com/v2/users>; rel="successor-version"

{
  "error": {
    "code": "RESOURCE_SUNSET",
    "message": "This API endpoint has been sunset as of 2025-09-01. It is no longer available.",
    "successor": "https://api.example.com/v2/users",
    "migration_guide": "https://docs.example.com/migration/v1-to-v2",
    "support": "api-support@example.com",
    "sunset_date": "2025-09-01"
  }
}
```

**Requirements for the 410 response:**

| Requirement | Detail |
|---|---|
| **Status code** | `410 Gone` (not `404 Not Found`). 410 explicitly communicates intentional removal. |
| **Response body** | JSON body with successor URL, migration guide, and support contact. |
| **Sunset header** | Still included to confirm the sunset date. |
| **Link header** | Points to the successor resource. |
| **Logging** | Every 410 response must be logged with the consumer identifier (API key, client ID) for monitoring. |

### 6.2 410 Response Maintenance Period

The 410 response endpoint must be maintained for a minimum of **6 months** after the
sunset date. This gives consumers a clear signal and migration path even after the
sunset.

After the 6-month maintenance period:
- The endpoint may return `404 Not Found` (the resource genuinely no longer exists).
- The 410 log data is retained for 12 months for audit purposes.

### 6.3 410 Monitoring

| Metric | Purpose | Action |
|---|---|---|
| **410 response count (daily)** | Track how many consumers are still hitting the sunset endpoint. | If 410s persist beyond 30 days post-sunset, directly contact the consumers. |
| **Unique consumers receiving 410** | Identify which consumers have not migrated. | Direct outreach to each consumer. |
| **410 trend** | Is the 410 traffic declining? | Flat or increasing trend requires investigation and escalation. |

---

## 7. Documentation Requirements

### 7.1 At Deprecation

- [ ] API reference documentation for the deprecated resource is updated with a deprecation banner.
- [ ] The deprecation banner includes the sunset date and a link to the successor.
- [ ] A migration guide is published covering every breaking change, field mapping, and behavioral difference between the old and new resource.
- [ ] The changelog is updated with the deprecation entry.
- [ ] The API status page reflects the deprecation.

### 7.2 At Sunset

- [ ] API reference documentation for the sunset resource is moved to an "Archived" section or removed.
- [ ] The migration guide remains accessible (it is still useful for consumers who encounter the 410).
- [ ] The changelog is updated with the sunset entry.

---

## 8. Internal Process

### 8.1 Deprecation Approval

Before announcing a deprecation, the following approvals are required:

| Approver | What They Confirm |
|---|---|
| **API Platform Lead** `[CUSTOMIZE]` | Technical feasibility of the sunset timeline. Successor resource is ready or will be ready before the sunset date. |
| **Product Manager** | Business impact is acceptable. Consumer communication plan is adequate. |
| **Engineering Manager** | Team has capacity to support migration and handle consumer inquiries. |

### 8.2 Deprecation Tracking

Every deprecation is tracked as a project (not a single ticket) with the following milestones:

| Milestone | Due Date |
|---|---|
| Successor resource available | Before deprecation announcement |
| Migration guide published | At deprecation announcement |
| Deprecation headers deployed | At deprecation announcement |
| First consumer notification sent | At deprecation announcement |
| 60-day notification sent | 60 days before sunset |
| 30-day notification sent | 30 days before sunset |
| 7-day notification sent | 7 days before sunset |
| Usage monitoring confirms readiness | 14 days before sunset |
| Sunset executed (410 deployed) | Sunset date |
| 410 monitoring reviewed | 30 days after sunset |
| 410 endpoint decommissioned | 6 months after sunset |

<!-- [CUSTOMIZE] Add any additional milestones specific to your organization's release process. -->

---

## 9. Versioning Strategy Alignment

This policy works in conjunction with the API versioning strategy defined in the
API Contract Specification. Key alignment points:

| Versioning Rule | Deprecation Implication |
|---|---|
| Major versions (v1, v2) are supported concurrently for the support window. | When v2 launches, v1 is deprecated (not sunset). The 12-month clock starts. |
| Minor versions within a major version are backwards-compatible. | Minor version deprecations are rare. They occur when a non-breaking change requires consumers to update (e.g., a field name change using a new minor version). |
| Breaking changes require a new major version. | Breaking changes are never introduced into an existing version. They are always a new version, triggering the deprecation of the old version. |

---

## 10. Checklist: Deprecation Readiness

Before announcing a deprecation, confirm every item:

- [ ] Successor resource is deployed and available in production.
- [ ] Migration guide is written, reviewed, and published.
- [ ] Deprecation headers are implemented and deployed.
- [ ] Consumer notification content is drafted and reviewed.
- [ ] Usage monitoring is in place for the deprecated resource.
- [ ] Sunset date is calculated based on the minimum support window.
- [ ] Deprecation tracking project is created with all milestones.
- [ ] Engineering manager, product manager, and API platform lead have approved.
- [ ] Developer portal documentation is updated.
- [ ] Changelog entry is drafted.
