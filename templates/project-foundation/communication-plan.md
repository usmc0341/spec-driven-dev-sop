---
title: "Communication Plan"
owner: "[CUSTOMIZE] Product Manager / Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Draft
version: "0.1.0"
last_updated: "YYYY-MM-DD"
purpose: >
  Define the rhythm of team ceremonies, identify stakeholder audiences, and
  specify what communication is required around each release so that no one
  is surprised and everyone has the information they need.
---

# Communication Plan — [CUSTOMIZE] Product Name

---

## 1. Ceremony Rhythm

<!-- [CUSTOMIZE] Adjust ceremonies, cadence, and participants to fit your team. -->

### 1.1 Recurring Ceremonies

| Ceremony                  | Cadence            | Duration   | Participants                          | Purpose                                   | Artifact                        |
|---------------------------|--------------------|------------|---------------------------------------|-------------------------------------------|---------------------------------|
| [CUSTOMIZE] Daily Standup | Daily (weekdays)   | 15 min     | [CUSTOMIZE] All engineers             | Surface blockers, sync on in-progress work | None (verbal only)             |
| [CUSTOMIZE] Sprint Planning | [CUSTOMIZE] Every 2 weeks | 60 min | [CUSTOMIZE] PM, Eng Lead, Engineers | Select sprint scope from prioritized backlog | Sprint backlog                 |
| [CUSTOMIZE] Backlog Refinement | [CUSTOMIZE] Weekly | 45 min | [CUSTOMIZE] PM, Eng Lead, 1-2 Engineers | Clarify upcoming stories, estimate effort | Refined stories with estimates |
| [CUSTOMIZE] Sprint Review / Demo | [CUSTOMIZE] Every 2 weeks | 30 min | [CUSTOMIZE] Entire team + stakeholders | Demonstrate completed work, collect feedback | Demo recording + notes        |
| [CUSTOMIZE] Retrospective | [CUSTOMIZE] Every 2 weeks | 45 min | [CUSTOMIZE] All engineers, PM        | Identify improvements to process          | Action items with owners        |
| [CUSTOMIZE] Architecture Review | [CUSTOMIZE] Monthly | 60 min | [CUSTOMIZE] Eng Lead, Senior Engineers | Review design decisions, address tech debt | Updated SDD or ADRs           |
| [CUSTOMIZE] Stakeholder Update | [CUSTOMIZE] Monthly | 30 min | [CUSTOMIZE] PM, Eng Lead, Exec Sponsor | High-level progress, risks, asks         | Status slide deck              |

### 1.2 Ceremony Details

#### Daily Standup

- **Format:** Each participant answers: (1) What did I complete since last standup? (2) What will I work on next? (3) Any blockers?
- **Rules:**
  - Timebox strictly to 15 minutes. Take detailed discussions offline.
  - [CUSTOMIZE] e.g., If remote, use async standup in Slack #daily-standup by 10:00 AM local time.
  - Blockers are escalated to the Engineering Lead immediately, not deferred to the next day.
- **Tool:** [CUSTOMIZE] e.g., Slack (async), Zoom (sync), in-person

#### Sprint Planning

- **Input:** Prioritized and refined backlog, team capacity for the sprint.
- **Process:**
  1. PM presents the sprint goal (1 sentence describing what is true at sprint end).
  2. Team pulls stories from the top of the backlog until capacity is filled.
  3. Each story is assigned an owner.
  4. Stories are broken into tasks with estimated hours (optional — depends on team preference).
- **Output:** Sprint backlog with committed scope and sprint goal.
- **Tool:** [CUSTOMIZE] e.g., Linear, Jira, GitHub Projects

#### Sprint Review / Demo

- **Audience:** Internal team + [CUSTOMIZE] stakeholders (product, design, exec sponsor).
- **Format:**
  1. PM restates the sprint goal.
  2. Engineers demo completed features on staging environment.
  3. Stakeholders ask questions and provide feedback.
  4. PM notes any scope changes or new insights.
- **Recording:** [CUSTOMIZE] e.g., Record on Zoom, store in Google Drive / Notion.

#### Retrospective

- **Format:** [CUSTOMIZE] e.g., Start/Stop/Continue, 4Ls (Liked/Learned/Lacked/Longed for), or Sailboat.
- **Rules:**
  - Blameless. Focus on systems, not individuals.
  - Every retro must produce at least 1 concrete action item with an owner and due date.
  - Review previous action items at the start of each retro.
- **Tool:** [CUSTOMIZE] e.g., EasyRetro, Miro, FigJam

---

## 2. Stakeholder Audiences

<!-- [CUSTOMIZE] Identify everyone who needs to know about project progress
     and what level of detail they need. -->

| Audience                   | Examples                              | Information Needs                          | Preferred Channel          | Cadence             |
|----------------------------|---------------------------------------|--------------------------------------------|----------------------------|---------------------|
| [CUSTOMIZE] Core Team      | [CUSTOMIZE] Engineers, PM, Designer   | Detailed: tasks, blockers, technical decisions | [CUSTOMIZE] Slack #dev, standup | Daily              |
| [CUSTOMIZE] Extended Team  | [CUSTOMIZE] QA, DevOps, Support       | Moderate: sprint scope, upcoming changes, known issues | [CUSTOMIZE] Sprint review, release notes | Per sprint |
| [CUSTOMIZE] Leadership     | [CUSTOMIZE] VP Eng, CTO, CEO         | High-level: milestones, risks, budget, timeline | [CUSTOMIZE] Monthly update email/meeting | Monthly    |
| [CUSTOMIZE] Customers (Beta) | [CUSTOMIZE] Beta program participants | Feature announcements, known issues, feedback requests | [CUSTOMIZE] Email, in-app notification | Per release |
| [CUSTOMIZE] External Partners | [CUSTOMIZE] API consumers, integrators | API changes, deprecations, migration guides | [CUSTOMIZE] Developer newsletter, changelog | Per release |

### Escalation Path

When an issue cannot be resolved at the current level, escalate using this chain:

```
Individual Contributor
        │
        ▼
Engineering Lead
        │
        ▼
[CUSTOMIZE] VP of Engineering
        │
        ▼
[CUSTOMIZE] CTO
```

**Escalation criteria:**
- Blocker unresolved for > [CUSTOMIZE] 4 hours → escalate to Engineering Lead.
- Risk to sprint goal → escalate to PM + Engineering Lead.
- Risk to release date → escalate to Leadership.
- Security incident → immediately escalate to [CUSTOMIZE] Security Lead + CTO.

---

## 3. Required Release Communication

Every release to production MUST include the following communication items. Skipping any item blocks the release.

### 3.1 Pre-Release Communication

| Item                              | Audience              | Channel                      | Timing                 | Owner                  |
|-----------------------------------|-----------------------|------------------------------|------------------------|------------------------|
| Release preview                   | Core Team             | [CUSTOMIZE] Slack #releases  | [CUSTOMIZE] 2 days before deploy | Engineering Lead |
| Migration/downtime notice (if any)| All stakeholders      | [CUSTOMIZE] Email + Slack    | [CUSTOMIZE] 48 hours before | Engineering Lead      |
| Feature flag rollout plan         | Core Team             | [CUSTOMIZE] Sprint review    | [CUSTOMIZE] 1 sprint before | PM                   |

### 3.2 Release-Day Communication

| Item                              | Audience              | Channel                      | Timing                 | Owner                  |
|-----------------------------------|-----------------------|------------------------------|------------------------|------------------------|
| Deployment start notification     | Core Team             | [CUSTOMIZE] Slack #releases  | At deploy start        | Release engineer       |
| Deployment complete + smoke test  | Core Team             | [CUSTOMIZE] Slack #releases  | At deploy complete     | Release engineer       |
| Release notes (internal)          | Extended Team         | [CUSTOMIZE] Slack #releases  | Within 1 hour of deploy | PM                    |

### 3.3 Post-Release Communication

| Item                              | Audience              | Channel                      | Timing                 | Owner                  |
|-----------------------------------|-----------------------|------------------------------|------------------------|------------------------|
| Changelog update                  | All (public)          | GitHub Releases + CHANGELOG.md | Same day as deploy   | Release engineer       |
| Customer-facing release notes     | Customers             | [CUSTOMIZE] Blog, email, in-app | [CUSTOMIZE] Within 24 hours | PM / Marketing    |
| API migration guide (if breaking) | External Partners     | [CUSTOMIZE] Developer docs   | [CUSTOMIZE] 2 weeks before deprecation | Engineering Lead |
| Metrics report (post-launch)      | Leadership            | [CUSTOMIZE] Email / dashboard | [CUSTOMIZE] 1 week after deploy | PM               |
| Retrospective action items        | Core Team             | [CUSTOMIZE] Retro board      | [CUSTOMIZE] Next retro | Scrum Master / Eng Lead |

### 3.4 Incident Communication

If a release causes an incident:

| Item                              | Audience              | Channel                      | Timing                 | Owner                  |
|-----------------------------------|-----------------------|------------------------------|------------------------|------------------------|
| Incident declared                 | Core Team             | [CUSTOMIZE] Slack #incidents | Immediately            | On-call engineer       |
| Status update                     | All stakeholders      | [CUSTOMIZE] Status page      | Every [CUSTOMIZE] 30 min | Incident commander   |
| Resolution notification           | All stakeholders      | [CUSTOMIZE] Slack + email    | At resolution          | Incident commander     |
| Post-mortem report                | Core Team + Leadership | [CUSTOMIZE] Notion / Confluence | Within [CUSTOMIZE] 48 hours | Incident commander |

---

## 4. Communication Templates

### 4.1 Release Notes Template

```markdown
# Release v[X.Y.Z] — [Date]

## Highlights
- [1-2 sentence summary of the most important change]

## What's New
- **[Feature Name]:** [Brief description of what users can now do]
- **[Feature Name]:** [Brief description]

## Improvements
- [Enhancement description]

## Bug Fixes
- [Bug fix description] (#issue-number)

## Breaking Changes
- [Description of breaking change and migration path]

## Known Issues
- [Description of known issue and workaround if available]
```

### 4.2 Stakeholder Update Template

```markdown
# [Product Name] — Monthly Update — [Month Year]

## Status: [On Track / At Risk / Off Track]

## Key Accomplishments
- [Accomplishment 1]
- [Accomplishment 2]

## Upcoming Milestones
| Milestone        | Target Date | Status     |
|------------------|-------------|------------|
| [Milestone 1]    | [Date]      | [Status]   |
| [Milestone 2]    | [Date]      | [Status]   |

## Risks & Asks
| Risk/Ask         | Impact      | Mitigation / Request |
|------------------|-------------|----------------------|
| [Risk 1]         | [Impact]    | [Mitigation]         |

## Metrics
| Metric           | Current     | Target     |
|------------------|-------------|------------|
| [Metric 1]       | [Value]     | [Target]   |
```

---

## 5. Tools and Channels

<!-- [CUSTOMIZE] List the communication tools your team uses. -->

| Purpose                  | Tool                                | Notes                             |
|--------------------------|-------------------------------------|-----------------------------------|
| Real-time chat           | [CUSTOMIZE] e.g., Slack             | Channels: #dev, #releases, #incidents |
| Video meetings           | [CUSTOMIZE] e.g., Zoom, Google Meet |                                   |
| Project management       | [CUSTOMIZE] e.g., Linear, Jira     |                                   |
| Documentation            | [CUSTOMIZE] e.g., Notion, Confluence |                                  |
| Code review              | [CUSTOMIZE] e.g., GitHub PRs       |                                   |
| Design collaboration     | [CUSTOMIZE] e.g., Figma            |                                   |
| Status page              | [CUSTOMIZE] e.g., Statuspage.io    | Public-facing incident updates    |
| Email                    | [CUSTOMIZE] e.g., Gmail, Outlook   | External stakeholder communication |

---

## Revision History

| Version | Date       | Author       | Changes                          |
|---------|------------|--------------|----------------------------------|
| 0.1.0   | YYYY-MM-DD | [CUSTOMIZE]  | Initial communication plan       |
