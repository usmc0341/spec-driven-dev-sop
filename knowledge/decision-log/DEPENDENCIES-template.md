---
title: "Dependencies Register Template"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Template for tracking every non-standard dependency in a project. A
  "non-standard dependency" is any library, framework, service, or tool that is
  not part of the language's standard library or the organization's default
  toolchain. This register ensures that every dependency has a documented reason
  for inclusion, known alternatives, and a scheduled review cadence. It is the
  first place to look when evaluating upgrade urgency, license compliance, and
  supply chain risk.
---

# Dependencies Register

> **Scope:** Every non-standard dependency added to the project must have an
> entry in this register. "Non-standard" means anything that is not:
> - Part of the language's standard library (e.g., `os`, `fmt`, `path` in Go; `fs`, `http` in Node.js)
> - Part of the organization's blessed default toolchain (defined in [CUSTOMIZE: link to approved toolchain document])
>
> **Instructions:**
> 1. Add an entry when you add a dependency to `package.json`, `go.mod`, `requirements.txt`, `Cargo.toml`, or equivalent.
> 2. Fill in every column. If "Alternatives Considered" is "none", explain why in the "Why Chosen" column.
> 3. Review the full register quarterly (see Review Process below).
> 4. Trigger an immediate review for any dependency when: a known CVE is published, the maintainer announces end of support, or the dependency has not had a release in 12 months.

---

## Dependency Table

| Dependency | Version | Purpose | Why Chosen | Alternatives Considered | Known Limitations | Last Reviewed |
|------------|---------|---------|------------|------------------------|-------------------|---------------|
| [CUSTOMIZE] Example: `zod` | `3.22.4` | Runtime schema validation for API request/response bodies | Type-safe, composable API; first-class TypeScript support; small bundle size (14KB); actively maintained (weekly releases) | `io-ts` (steeper learning curve, FP-heavy API), `yup` (weaker TypeScript inference), `ajv` (JSON Schema-based, less ergonomic for TS) | No native support for recursive types without workaround; bundle size is non-trivial for edge functions | 2026-03-01 |
| [CUSTOMIZE] Example: `pino` | `8.19.0` | Structured JSON logging | Fastest Node.js logger in benchmarks; structured output integrates directly with our log pipeline; minimal API surface | `winston` (slower, larger dependency tree), `bunyan` (unmaintained), `console.log` (no structure, no levels) | Pretty-printing requires a separate `pino-pretty` dev dependency; child logger serialization adds ~2% overhead | 2026-03-01 |
| [CUSTOMIZE] Example: `drizzle-orm` | `0.30.1` | SQL query builder and ORM | Type-safe SQL with zero runtime overhead; supports raw SQL escape hatch; excellent PostgreSQL support | `Prisma` (heavier runtime, slower cold start), `Knex` (no type safety), `TypeORM` (decorator-heavy, poor TS inference) | Ecosystem is younger than Prisma; fewer community plugins; migration tooling is less mature | 2026-02-15 |
| [CUSTOMIZE] Example: `bullmq` | `5.1.0` | Job queue for background task processing | Redis-backed, supports delayed jobs, retries, priorities, and rate limiting; battle-tested at scale | `bee-queue` (simpler but fewer features), `agenda` (MongoDB-backed, not Redis), `pgboss` (PostgreSQL-backed, adds DB load) | Requires a Redis instance; dashboard (Bull Board) is a separate package; no built-in dead letter queue visualization | 2026-02-15 |
| | | | | | | |
| | | | | | | |
| | | | | | | |

---

## Review Process

### Quarterly Review

**Cadence:** First week of every quarter (January, April, July, October).

**Reviewer:** [CUSTOMIZE] The tech lead or designated dependency owner for the project.

**Procedure:**

1. **For each dependency in the table:**
   - Check the current version against the latest available version.
   - Check for any published CVEs since the last review (use `npm audit`, `pip-audit`, `govulncheck`, or equivalent).
   - Check the project's GitHub for maintenance signals: recent commits, open issue response time, release frequency.
   - Check if the license has changed (some projects change licenses on major version bumps).
   - Update the "Last Reviewed" column with today's date.

2. **Flag dependencies that meet any of the following criteria:**
   - Known CVE with severity >= HIGH that affects our usage.
   - No release in the past 12 months (potential abandonment).
   - Maintainer has announced end of life or end of support.
   - License has changed to one that conflicts with our usage (e.g., switched from MIT to AGPL).
   - A clearly superior alternative has emerged since the original selection.

3. **For each flagged dependency, take one of the following actions:**
   - **Upgrade:** If a patch/minor upgrade resolves the issue, apply it.
   - **Plan migration:** If a major upgrade or replacement is needed, file a ticket with a target date.
   - **Accept risk:** If the dependency is end-of-life but no migration path exists yet, document the risk in the "Known Limitations" column and set a deadline for migration.
   - **Remove:** If the dependency is no longer used, remove it from the project and this register.

4. **Record the review outcome** in the Review History section below.

### Triggered Review

A review is triggered immediately (do not wait for the quarterly cadence) when:

| Trigger | Action |
|---------|--------|
| **CVE published** with severity >= HIGH affecting a dependency in this register | Assess impact within 24 hours. Patch within 72 hours if exploitable. |
| **Maintainer announces end of support** | File a migration ticket within 1 week. |
| **Dependency causes a production incident** | Add findings to the post-incident review and file a migration or configuration ticket. |
| **License change detected** | Assess compliance impact within 1 week. Escalate to Legal if the new license is restrictive. |

---

## License Compatibility Matrix

For reference, the following license types are pre-approved for use:

| License | Commercial Use | Modification | Distribution | Patent Grant | Approved |
|---------|---------------|-------------|-------------|-------------|----------|
| MIT | Yes | Yes | Yes | No | Yes |
| Apache 2.0 | Yes | Yes | Yes | Yes | Yes |
| BSD 2-Clause | Yes | Yes | Yes | No | Yes |
| BSD 3-Clause | Yes | Yes | Yes | No | Yes |
| ISC | Yes | Yes | Yes | No | Yes |
| MPL 2.0 | Yes | Yes | Yes (file-level) | Yes | Yes (with review) |
| LGPL 2.1/3.0 | Yes | Yes | Yes (with conditions) | No | Requires Legal review |
| GPL 2.0/3.0 | Yes | Yes | Yes (copyleft) | No | **Not approved** for proprietary software |
| AGPL 3.0 | Yes | Yes | Yes (network copyleft) | No | **Not approved** |
| SSPL | No | No | No | No | **Not approved** |
| BSL / BUSL | Varies | Varies | Varies | No | **Requires Legal review** |

If a dependency uses a license not listed here, escalate to [CUSTOMIZE: Legal contact / compliance team] before adding it.

---

## Dependency Health Scorecard

Use this scorecard during quarterly reviews to objectively assess each dependency.

| Signal | Healthy | Warning | Critical |
|--------|---------|---------|----------|
| **Release frequency** | Release within last 3 months | Last release 3-12 months ago | No release in 12+ months |
| **Open CVEs** | None | Low/Medium severity | High/Critical severity |
| **Issue response time** | Maintainer responds within 1 week | Responses take 1-4 weeks | Issues unanswered for 4+ weeks |
| **Bus factor** | 3+ active maintainers | 2 active maintainers | 1 maintainer or corporate-backed with uncertain future |
| **Test coverage** | CI passes, tests visible | CI exists but flaky | No CI or tests |
| **License** | Permissive (MIT, Apache, BSD) | Weak copyleft (MPL, LGPL) | Strong copyleft or non-OSI |
| **Our usage depth** | Thin wrapper, easily replaceable | Moderate integration | Deep integration, would require major refactor to replace |

---

## Review History

| Date | Reviewer | Dependencies Reviewed | Issues Found | Actions Taken |
|------|----------|-----------------------|-------------|---------------|
| [CUSTOMIZE] YYYY-MM-DD | [Name] | All | [CUSTOMIZE] e.g., "bullmq 3.x EOL announced" | [CUSTOMIZE] e.g., "Filed PROJ-456 to upgrade to bullmq 5.x by Q2" |
| | | | | |
| | | | | |

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
