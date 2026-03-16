---
title: "Release Plan"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Draft
version: "0.1.0"
last_updated: "YYYY-MM-DD"
purpose: >
  Define the versioning policy, environment progression, promotion gates,
  release cadence, and rollout strategy so that every release is predictable,
  safe, and auditable.
---

# Release Plan — [CUSTOMIZE] Product Name

---

## 1. Versioning Policy

This project follows **[Semantic Versioning 2.0.0](https://semver.org/)**.

| Component | Format            | When to Increment                                        |
|-----------|-------------------|----------------------------------------------------------|
| MAJOR     | `X.0.0`           | Breaking change to public API, database schema migration that is not backward-compatible, or removal of a user-facing feature |
| MINOR     | `0.X.0`           | New feature, new API endpoint, or non-breaking enhancement |
| PATCH     | `0.0.X`           | Bug fix, security patch, documentation fix, dependency update with no behavior change |

### Pre-release Labels

| Label               | Example       | Use Case                                   |
|---------------------|---------------|--------------------------------------------|
| `-alpha.N`          | `1.0.0-alpha.1` | Internal testing, feature-incomplete      |
| `-beta.N`           | `1.0.0-beta.3`  | External beta testers, feature-complete   |
| `-rc.N`             | `1.0.0-rc.1`    | Release candidate, only bug fixes allowed |

### Tagging

- Every release is tagged in git: `git tag -a v1.2.3 -m "Release v1.2.3"`
- Tags trigger the CI/CD release pipeline.
- Tags are immutable. If a release is bad, publish a new PATCH version rather than moving the tag.

---

## 2. Environments

<!-- [CUSTOMIZE] Adjust environment names, URLs, and configurations to match your infrastructure. -->

| Environment    | Purpose                                    | URL                                      | Branch/Trigger             | Data                         |
|----------------|--------------------------------------------|------------------------------------------|----------------------------|------------------------------|
| **Local**      | Developer workstation                      | `http://localhost:3000`                  | Any branch                 | Seed data / local DB         |
| **Integration**| [CUSTOMIZE] Shared dev environment for feature branch testing | [CUSTOMIZE] `https://int.example.com` | Push to feature branch (optional) | Shared dev database, reset weekly |
| **Staging**    | Pre-production mirror                      | [CUSTOMIZE] `https://staging.example.com` | Merge to `main`          | Anonymized production data   |
| **Production** | Live user-facing environment               | [CUSTOMIZE] `https://app.example.com`   | Git tag `v*`               | Real user data               |

### Environment Parity

To minimize "works on my machine" issues:

- All environments use the **same Docker image** built from the same commit SHA.
- Environment-specific configuration is injected via environment variables, never baked into the image.
- Database schema must be identical across staging and production. Migrations run automatically on deployment.
- [CUSTOMIZE] Any additional parity rules for your project.

---

## 3. Promotion Gates

A release artifact must pass **every** gate before it can be promoted to the next environment. Failure at any gate blocks promotion.

### Local → Integration

| Gate                           | Tool / Method                    | Threshold                 |
|--------------------------------|----------------------------------|---------------------------|
| All unit tests pass            | `npm run test`                   | 0 failures                |
| Lint clean                     | `npm run lint`                   | 0 errors, 0 warnings     |
| Type-check clean               | `npm run typecheck`              | 0 errors                  |
| Code coverage meets minimum    | Coverage report                  | [CUSTOMIZE] >= 80% lines  |
| No high/critical vulnerabilities | `npm audit --audit-level=high` | 0 findings                |

### Integration → Staging

| Gate                           | Tool / Method                    | Threshold                 |
|--------------------------------|----------------------------------|---------------------------|
| All integration tests pass     | `npm run test:integration`       | 0 failures                |
| Database migrations apply cleanly | Migration dry-run on staging clone | 0 errors           |
| API contract tests pass        | [CUSTOMIZE] e.g., Pact, Dredd   | 0 contract violations     |
| PR approved by >= 1 reviewer   | GitHub PR review                 | Approved                  |
| No `FIXME` or `TODO` in diff   | CI grep check                    | 0 matches in diff         |

### Staging → Production

| Gate                           | Tool / Method                    | Threshold                 |
|--------------------------------|----------------------------------|---------------------------|
| E2E tests pass on staging      | `npm run test:e2e`               | 0 failures                |
| Performance test pass          | [CUSTOMIZE] k6/Artillery         | p95 < 500ms, 0% error rate |
| Lighthouse score               | Lighthouse CI                    | LCP < 2.5s, Perf > 90    |
| Security scan                  | [CUSTOMIZE] Snyk / Trivy         | 0 critical/high           |
| Smoke test on staging          | [CUSTOMIZE] Manual or automated  | All critical paths work   |
| Release notes drafted          | `CHANGELOG.md` or GitHub Release | Present                   |
| Product owner sign-off         | [CUSTOMIZE] Manual approval      | Approved                  |

---

## 4. Release Cadence

<!-- [CUSTOMIZE] Define how often you intend to release. -->

| Release Type       | Cadence                              | Notes                               |
|--------------------|--------------------------------------|--------------------------------------|
| **Regular release**| [CUSTOMIZE] e.g., Every 2 weeks (aligned with sprint end) | Includes new features and non-critical fixes |
| **Patch release**  | [CUSTOMIZE] e.g., As needed, within 48 hours of a confirmed bug | Bug fixes and security patches only |
| **Hotfix**         | [CUSTOMIZE] e.g., Within 4 hours for P0/P1 incidents | Emergency path: branch from production tag, fix, tag, deploy |

### Release Calendar

| Release   | Code Freeze       | Staging Deploy     | Production Deploy  | Status       |
|-----------|--------------------|--------------------|--------------------| -------------|
| [CUSTOMIZE] v1.0.0 | YYYY-MM-DD  | YYYY-MM-DD         | YYYY-MM-DD         | [CUSTOMIZE]  |
| [CUSTOMIZE] v1.1.0 | YYYY-MM-DD  | YYYY-MM-DD         | YYYY-MM-DD         | [CUSTOMIZE]  |
| [CUSTOMIZE] v1.2.0 | YYYY-MM-DD  | YYYY-MM-DD         | YYYY-MM-DD         | [CUSTOMIZE]  |

### Code Freeze Policy

- Code freeze begins **[CUSTOMIZE] 2 business days** before the production deploy date.
- During code freeze, only bug fixes and release-critical changes may be merged.
- All code-freeze exceptions require approval from [CUSTOMIZE] Engineering Lead.

---

## 5. Rollout Strategy

<!-- [CUSTOMIZE] How new versions are deployed to production users. -->

### Default: Rolling Deployment

| Parameter          | Value                                                      |
|--------------------|------------------------------------------------------------|
| Strategy           | [CUSTOMIZE] Rolling update / Blue-green / Canary           |
| Minimum healthy    | [CUSTOMIZE] e.g., 50% of instances must remain healthy     |
| Rollout speed      | [CUSTOMIZE] e.g., 1 instance at a time, 60-second pause between |
| Health check       | [CUSTOMIZE] e.g., `GET /health` returns 200 for 30 seconds |
| Auto-rollback      | [CUSTOMIZE] e.g., If error rate > 5% in the first 5 minutes, auto-rollback |

### Feature Flags

For high-risk features, use progressive rollout via feature flags:

| Stage              | Audience                          | Duration                | Criteria to Advance      |
|--------------------|-----------------------------------|-------------------------|--------------------------|
| Internal only      | Team members (allow-list)         | [CUSTOMIZE] 1-2 days   | No errors, positive feedback |
| Beta users         | Opted-in beta cohort (10%)        | [CUSTOMIZE] 3-5 days   | Error rate < 0.1%, no P1 bugs |
| General rollout    | 50% of users                      | [CUSTOMIZE] 2-3 days   | Metrics stable           |
| Full rollout       | 100% of users                     | Permanent               | Feature flag removed in next release |

### Rollback Procedure

1. **Detect:** Monitoring alerts on error rate, latency, or health check failures.
2. **Decide:** On-call engineer assesses severity. P0/P1 → immediate rollback.
3. **Execute:**
   ```bash
   # [CUSTOMIZE] Rollback command for your deployment platform
   # Example: ECS
   aws ecs update-service --cluster prod --service app --task-definition app:<previous-revision>

   # Example: Kubernetes
   kubectl rollout undo deployment/app -n production

   # Example: Vercel
   vercel rollback
   ```
4. **Verify:** Confirm health check passes and error rate returns to baseline.
5. **Communicate:** Post in [CUSTOMIZE] #incidents Slack channel within 15 minutes.
6. **Post-mortem:** Schedule within 48 hours; update the runbook.

---

## 6. Release Artifacts

Every production release must produce or update the following artifacts:

| Artifact                    | Location                                 | Responsible          |
|-----------------------------|------------------------------------------|----------------------|
| Git tag                     | Repository (`v1.2.3`)                    | Release engineer     |
| Docker image                | [CUSTOMIZE] e.g., ECR `app:v1.2.3`      | CI/CD pipeline       |
| Database migration record   | Migration table in production DB         | CI/CD pipeline       |
| CHANGELOG entry             | `CHANGELOG.md` in repo root             | Release engineer     |
| GitHub Release              | GitHub Releases page                     | CI/CD pipeline       |
| Release notes               | [CUSTOMIZE] e.g., Notion, Confluence     | Product manager      |
| Updated API documentation   | [CUSTOMIZE] e.g., `/docs` endpoint       | CI/CD pipeline       |
| Monitoring dashboard update | [CUSTOMIZE] e.g., Datadog, Grafana       | On-call engineer     |

### CHANGELOG Format

Follow [Keep a Changelog](https://keepachangelog.com/) format:

```markdown
## [1.2.3] - YYYY-MM-DD

### Added
- New feature description (#PR-number)

### Changed
- Enhancement description (#PR-number)

### Fixed
- Bug fix description (#PR-number)

### Security
- Security patch description (#PR-number)
```

---

## 7. Hotfix Process

When a critical issue is discovered in production:

```
Production tag (v1.2.3)
        │
        ├── Create hotfix branch: hotfix/v1.2.4
        │
        ├── Fix the issue (minimal change)
        │
        ├── Run full test suite
        │
        ├── Deploy to staging → verify
        │
        ├── Tag v1.2.4 → deploy to production
        │
        └── Cherry-pick fix back to main
```

| Step | Command                                                        |
|------|----------------------------------------------------------------|
| 1    | `git checkout -b hotfix/v1.2.4 v1.2.3`                       |
| 2    | Make the fix, commit                                           |
| 3    | `npm run lint && npm run typecheck && npm run test`            |
| 4    | Deploy to staging (follow staging promotion gates)             |
| 5    | `git tag -a v1.2.4 -m "Hotfix: <description>"`               |
| 6    | Deploy to production                                           |
| 7    | `git checkout main && git cherry-pick <hotfix-commit-sha>`    |

---

## Revision History

| Version | Date       | Author       | Changes                          |
|---------|------------|--------------|----------------------------------|
| 0.1.0   | YYYY-MM-DD | [CUSTOMIZE]  | Initial release plan             |
