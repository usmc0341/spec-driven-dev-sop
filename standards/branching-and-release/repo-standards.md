# Repository Standards

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | Repository Standards                               |
| Owner        | Engineering Lead [CUSTOMIZE]                        |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Define the standard repository structure, CODEOWNERS configuration, and change hygiene rules so every repository is navigable, consistently organized, and enforces appropriate review gates for sensitive changes. |

---

## 1. Scope

This standard applies to **all repositories** in the organization — application services, libraries, infrastructure-as-code, documentation sites, and internal tools. Repositories that deviate from this structure must document the deviation and rationale in a repository-level `ARCHITECTURE.md` or ADR.

---

## 2. Standard Repository Structure

Every repository must follow this directory structure. Not all directories are required — only those relevant to the repository's purpose. Directories that are not applicable should be omitted (not left empty).

```
{repository-root}/
├── .github/                      # GitHub-specific configuration
│   ├── workflows/                # CI/CD workflow definitions
│   │   ├── ci.yml                # Primary CI pipeline (lint, test, build)
│   │   ├── release.yml           # Release and tagging automation
│   │   └── security.yml          # Security scanning (SAST, dependency audit)
│   ├── PULL_REQUEST_TEMPLATE.md  # PR template with checklist
│   ├── ISSUE_TEMPLATE/           # Issue templates
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── config.yml
│   └── CODEOWNERS                # Code ownership definitions (see Section 3)
│
├── docs/                         # Project documentation
│   ├── adr/                      # Architecture Decision Records
│   │   ├── 0001-record-architecture-decisions.md
│   │   └── template.md
│   ├── runbooks/                 # Operational runbooks (referenced by alerts)
│   │   └── {service}/
│   │       ├── error-rate-high.md
│   │       └── ...
│   └── specs/                    # Feature specifications
│
├── api/                          # API contracts and definitions
│   ├── openapi.yaml              # OpenAPI/Swagger specification [CUSTOMIZE: or proto/ for gRPC]
│   ├── schemas/                  # JSON Schema definitions for request/response bodies
│   └── examples/                 # Example request/response payloads
│
├── src/ [CUSTOMIZE]              # Application source code
│   ├── {module-a}/               # Module/package structure per language conventions
│   ├── {module-b}/
│   └── ...
│
│   # --- OR for multi-service monorepos ---
│
├── services/ [CUSTOMIZE]         # Service directories (monorepo structure)
│   ├── {service-a}/
│   │   ├── src/
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── package.json (or equivalent)
│   ├── {service-b}/
│   └── ...
│
├── infra/                        # Infrastructure as Code
│   ├── terraform/ [CUSTOMIZE]    # Terraform modules and environments
│   │   ├── modules/
│   │   ├── environments/
│   │   │   ├── staging/
│   │   │   └── production/
│   │   └── backend.tf
│   ├── docker/                   # Dockerfiles (if not co-located with services)
│   │   └── Dockerfile
│   ├── k8s/ [CUSTOMIZE]          # Kubernetes manifests or Helm charts
│   │   ├── base/
│   │   └── overlays/
│   │       ├── staging/
│   │       └── production/
│   └── scripts/                  # Infrastructure automation scripts
│       ├── bootstrap.sh
│       └── teardown.sh
│
├── tests/                        # Test suites (if not co-located with source)
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── fixtures/                 # Shared test data and fixtures
│
├── scripts/                      # Developer and operational scripts
│   ├── setup.sh                  # Local development environment setup
│   ├── seed.sh                   # Database seeding for development
│   ├── migrate.sh                # Database migration runner
│   └── lint.sh                   # Linting wrapper (if not in CI config)
│
├── .gitignore                    # Git ignore rules
├── .env.example                  # Environment variable template (never commit .env)
├── CODEOWNERS                    # May also live at root (GitHub supports both)
├── LICENSE                       # Project license [CUSTOMIZE]
└── README.md                     # Project overview, setup instructions, links
```

### 2.1 Structure Selection Guide

| Repository Type | Source Directory | Recommended Structure |
|---|---|---|
| Single-service application | `src/` | Standard `src/` with module-level organization per language conventions. |
| Monorepo (multiple services) | `services/` | Each service is a self-contained directory under `services/` with its own `src/`, `tests/`, `Dockerfile`, and dependency manifest. |
| Library / SDK | `src/` or `lib/` | Standard `src/` or `lib/` per language package conventions. |
| Infrastructure-only | `infra/` | Primary code lives in `infra/`. `src/` is omitted. |
| Documentation site | `docs/` or `content/` | Primary content in `docs/` or `content/`. Build tooling in root. |

### 2.2 Directory Presence Rules

| Directory | Required For | Optional For | Never Present In |
|---|---|---|---|
| `.github/` | All GitHub-hosted repos | — | Non-GitHub repos (use equivalent: `.gitlab-ci.yml`, etc. [CUSTOMIZE]) |
| `docs/` | All repos | — | — |
| `docs/adr/` | Repos with architectural decisions | Small libraries, scripts | — |
| `docs/runbooks/` | Production-deployed services | Libraries, tools | — |
| `api/` | Services with public or internal API contracts | Libraries with programmatic API | CLI tools, infra repos |
| `src/` or `services/` | Application repos | — | Infra-only, docs-only repos |
| `infra/` | Self-deploying services, platform repos | Application repos using a separate infra repo | — |
| `tests/` | All repos with code (may be co-located with `src/` per language convention) | — | — |
| `scripts/` | Repos with operational or setup scripts | Repos where all automation is in CI | — |

---

## 3. CODEOWNERS

The `CODEOWNERS` file defines who must review changes to specific paths. It is the primary mechanism for ensuring that sensitive, security-critical, or cross-cutting changes receive review from the appropriate domain experts.

### 3.1 CODEOWNERS Location

The `CODEOWNERS` file lives at `.github/CODEOWNERS` (or repository root `CODEOWNERS`). GitHub reads both locations; prefer `.github/CODEOWNERS` for consistency.

### 3.2 Required CODEOWNERS Rules

Every repository must define owners for at least the following paths:

```
# ============================================================
# CODEOWNERS — {repository-name}
# ============================================================
# Each line defines a file pattern and the GitHub user(s) or
# team(s) required to review changes matching that pattern.
# The LAST matching pattern takes precedence.
# ============================================================

# --- Default owner for everything not matched below ---
*                                   @{org}/{engineering-team} [CUSTOMIZE]

# --- Security-sensitive paths ---
# Changes to auth, encryption, access control, secrets handling,
# and security configuration REQUIRE security team review.
**/auth/**                          @{org}/{security-team} [CUSTOMIZE]
**/security/**                      @{org}/{security-team}
**/crypto/**                        @{org}/{security-team}
**/encryption/**                    @{org}/{security-team}
**/rbac/**                          @{org}/{security-team}
**/access-control/**                @{org}/{security-team}
**/middleware/auth*                  @{org}/{security-team}
**/*secret*                         @{org}/{security-team}
**/*credential*                     @{org}/{security-team}

# --- Infrastructure and deployment ---
infra/**                            @{org}/{platform-team} [CUSTOMIZE]
.github/workflows/**                @{org}/{platform-team}
**/Dockerfile                       @{org}/{platform-team}
**/docker-compose*                  @{org}/{platform-team}
**/k8s/**                           @{org}/{platform-team}
**/terraform/**                     @{org}/{platform-team}
**/helm/**                          @{org}/{platform-team}

# --- API contracts ---
# Changes to public API definitions require API owner review
# to ensure backward compatibility and documentation accuracy.
api/**                              @{org}/{api-owners-team} [CUSTOMIZE]
**/openapi*                         @{org}/{api-owners-team}
**/proto/**                         @{org}/{api-owners-team}
**/*.graphql                        @{org}/{api-owners-team}

# --- Database schemas and migrations ---
**/migrations/**                    @{org}/{data-team} [CUSTOMIZE]
**/schema*                          @{org}/{data-team}

# --- Observability and telemetry ---
**/telemetry/**                     @{org}/{platform-team}
**/observability/**                 @{org}/{platform-team}
**/logging/**                       @{org}/{platform-team}
**/metrics/**                       @{org}/{platform-team}

# --- Documentation ---
docs/**                             @{org}/{engineering-team}
docs/adr/**                         @{org}/{engineering-lead} [CUSTOMIZE]
docs/runbooks/**                    @{org}/{sre-team} [CUSTOMIZE]

# --- Dependency manifests ---
# Package manager files affect the entire dependency tree and
# security surface. Require platform or security review.
package.json                        @{org}/{engineering-team}
package-lock.json                   @{org}/{engineering-team}
go.mod                              @{org}/{engineering-team}
go.sum                              @{org}/{engineering-team}
requirements.txt                    @{org}/{engineering-team}
Pipfile.lock                        @{org}/{engineering-team}
Cargo.lock                          @{org}/{engineering-team}
# [CUSTOMIZE: add language-specific dependency files]

# --- CI/CD configuration ---
.github/**                          @{org}/{platform-team}

# --- This file itself ---
.github/CODEOWNERS                  @{org}/{engineering-lead}
CODEOWNERS                          @{org}/{engineering-lead}
```

### 3.3 CODEOWNERS Maintenance Rules

1. **Every team referenced in CODEOWNERS must exist** in the GitHub organization as a team with the listed members.
2. **CODEOWNERS changes require engineering lead approval** (enforced by the CODEOWNERS file itself — last two lines above).
3. **Review at onboarding:** When a new engineer joins, verify they are added to the correct teams referenced in CODEOWNERS.
4. **Quarterly audit:** Verify CODEOWNERS teams are current, no orphaned references, and that coverage matches the actual directory structure.
5. **Monorepo services:** In monorepo structures, each service directory should have an owner entry (e.g., `services/billing/** @{org}/{billing-team}`).

---

## 4. Change Hygiene Rules

These rules ensure that changes are traceable, reviewed by the right people, and accompanied by appropriate documentation updates.

### 4.1 Architecture Changes Must Reference an ADR

Any pull request that introduces one or more of the following changes **must** reference an Architecture Decision Record (ADR) in the PR description:

| Change Type | ADR Required? | Example |
|---|---|---|
| New service or major component | Yes | Adding a notification service |
| New external dependency or integration | Yes | Integrating with a new payment provider |
| Change to data model that affects multiple services | Yes | Splitting a monolith table into separate bounded contexts |
| Change to authentication or authorization model | Yes | Migrating from API keys to OAuth |
| Technology choice (new language, framework, database) | Yes | Adopting GraphQL alongside REST |
| Infrastructure architecture change | Yes | Moving from EC2 to Kubernetes |
| Removal of a feature, service, or API endpoint | Yes | Deprecating and removing v1 API |
| Change to deployment strategy | Yes | Moving from blue-green to canary deploys |
| Bug fix, feature within existing architecture | No | Adding a filter to a list endpoint |
| Refactoring within an existing module | No | Extracting a helper function |
| Dependency version update | No | Upgrading React from 18.2 to 18.3 |

**ADR Reference Format in PR Description:**

```markdown
## Architecture Decision
This change implements [ADR-0015: Adopt Event Sourcing for Audit Trail](docs/adr/0015-adopt-event-sourcing-for-audit-trail.md).
```

If an ADR does not yet exist for the decision, the PR must include the ADR as part of the changeset (a new file in `docs/adr/`).

### 4.2 Public Contract Changes Need Compatibility Review

A "public contract" is any interface consumed by external clients or other services:

- REST API endpoints (OpenAPI definitions).
- gRPC service definitions (protobuf files).
- GraphQL schemas.
- Published event schemas (message queue contracts).
- Library public APIs (exported functions/classes/types).
- Database schemas shared across services (shared tables in monolith, published events in event-driven architecture).

**Rules for public contract changes:**

| Aspect | Requirement |
|---|---|
| **Backward compatibility** | Changes to existing endpoints/fields must be backward compatible. Removing fields, changing types, or altering behavior are breaking changes and require a major version bump per `branching-strategy.md` Section 4.1. |
| **Deprecation before removal** | Endpoints, fields, or features must be deprecated for at least one release cycle before removal. Deprecation must be documented in the API specification and communicated to consumers. [CUSTOMIZE: deprecation notification process] |
| **API versioning** | If a breaking change is necessary, it must be introduced in a new API version. The previous version must continue to function for the deprecation period. [CUSTOMIZE: versioning strategy — URL path, header, query parameter] |
| **Schema validation** | PR must include updated OpenAPI/protobuf/GraphQL schema files. CI validates that the schema change does not break existing contracts (using tools like `openapi-diff`, `buf breaking`, or equivalent [CUSTOMIZE]). |
| **Consumer notification** | Breaking changes require notification to all known consumers before the PR is merged. [CUSTOMIZE: notification channel — Slack, email, API changelog] |
| **Migration guide** | Breaking changes must include a migration guide in the PR description or linked documentation explaining what consumers need to change. |

**CODEOWNERS enforcement:** The `api/` directory and schema file patterns in CODEOWNERS ensure that API contract changes receive review from the API owners team.

### 4.3 Feature Changes Must Update Telemetry Mapping

Any PR that introduces, modifies, or removes a user-facing feature must include telemetry updates per `telemetry-requirements.md`:

| Change Type | Telemetry Update Required |
|---|---|
| New endpoint or user flow | Add metrics, traces, and alerts for the new flow. Update dashboard if new panels are needed. |
| Modified endpoint behavior | Verify existing telemetry still applies. Update if metric labels, span attributes, or alert thresholds need adjustment. |
| Removed endpoint or feature | Remove or update associated alerts to prevent false positives. Archive dashboard panels. Update runbooks. |
| New external integration | Add integration-specific metrics, traces, and alerts per the "External Integration Calls" template. |
| New background job | Add job-specific metrics, traces, and alerts per the "Background Jobs" template. |
| Performance change | Review latency alert thresholds. Update SLO targets if necessary. |

**PR Checklist Item:**

```markdown
- [ ] Telemetry mapping updated (metrics, traces, alerts) per telemetry-requirements.md
- [ ] Dashboard panels rendering in staging (if new panels added)
- [ ] Runbooks created/updated for new or changed alerts
```

---

## 5. Required Repository Files

Every repository must include the following files at minimum:

| File | Purpose | Required Content |
|---|---|---|
| `README.md` | Project overview and getting started guide. | Project name, one-paragraph description, prerequisites, setup instructions, how to run tests, how to deploy, link to documentation, link to contributing guide. |
| `.gitignore` | Prevent committing generated files, secrets, and OS artifacts. | Language-specific ignores + `.env`, `.DS_Store`, IDE files, `node_modules/` or equivalent, build output directories. |
| `.env.example` | Document required environment variables without secret values. | Every environment variable the application reads, with descriptions and example non-secret values. **Never commit `.env` — only `.env.example`.** |
| `.github/CODEOWNERS` | Code review ownership. | See Section 3. |
| `.github/PULL_REQUEST_TEMPLATE.md` | Standardize PR descriptions. | See Section 5.1. |
| `LICENSE` | Legal license. [CUSTOMIZE] | Organization's chosen license. |

### 5.1 Pull Request Template

Every repository must include a PR template at `.github/PULL_REQUEST_TEMPLATE.md`:

```markdown
## Summary
<!-- Brief description of what this PR does and why. 1-3 sentences. -->

## Changes
<!-- Bulleted list of specific changes. -->
-

## Related
<!-- Link to ticket, ADR, specification, or related PRs. -->
- Ticket: [CUSTOMIZE]-
- ADR: (if applicable)
- Spec: (if applicable)

## Type of Change
- [ ] Feature (new functionality)
- [ ] Fix (bug fix)
- [ ] Hotfix (emergency production fix)
- [ ] Refactor (code change that neither fixes a bug nor adds a feature)
- [ ] Chore (dependency update, CI change, tooling)
- [ ] Documentation
- [ ] Test

## Checklist
- [ ] Tests added/updated for the change
- [ ] Linting and type checking pass locally
- [ ] No secrets or credentials committed
- [ ] API contract changes are backward compatible (or breaking change is justified and documented)
- [ ] Architecture changes reference an ADR
- [ ] Telemetry mapping updated (if feature change)
- [ ] Runbooks created/updated (if new alerts introduced)
- [ ] PII Field Registry updated (if new PII fields introduced)
- [ ] Documentation updated (if user-facing behavior changed)

## Testing
<!-- How was this tested? What should the reviewer verify? -->

## Screenshots / Logs
<!-- If applicable, include screenshots or relevant log output. -->
```

---

## 6. Repository Configuration Checklist

When creating a new repository, configure the following:

- [ ] Repository created with standard structure (Section 2).
- [ ] `main` branch protection enabled: require PR, require 1+ approval, require CI passing, require up-to-date branch, include administrators.
- [ ] Auto-delete head branches on merge enabled.
- [ ] CODEOWNERS file in place with at least default owner and security paths.
- [ ] CI pipeline configured (`ci.yml`) with lint, test, build, and security scan stages.
- [ ] PR template in place.
- [ ] `.gitignore` configured for the project's language and tooling.
- [ ] `.env.example` created with all required environment variables documented.
- [ ] README.md created with setup instructions.
- [ ] Vulnerability alerts enabled (Dependabot or equivalent [CUSTOMIZE]).
- [ ] Secret scanning enabled. [CUSTOMIZE: GitHub secret scanning, or equivalent]
- [ ] Branch naming convention enforced (via CI check or branch protection pattern). [CUSTOMIZE]
- [ ] Required status checks configured in branch protection.
- [ ] Repository visibility set appropriately (private by default, public only with explicit approval).

---

## 7. Monorepo-Specific Standards

For repositories using the `services/` monorepo structure:

### 7.1 Service Isolation

- Each service under `services/` is a self-contained unit with its own dependency manifest, build configuration, test suite, and Dockerfile.
- Services must not import code directly from other services' `src/` directories. Shared code lives in a `packages/` or `libs/` directory at the repository root and is consumed as an internal dependency. [CUSTOMIZE: monorepo tool — Turborepo, Nx, Bazel, etc.]
- Each service has its own CI pipeline (or CI is configured to detect which services changed and run only affected pipelines).

### 7.2 CODEOWNERS for Monorepos

```
# Service-specific ownership
services/user-service/**            @{org}/{identity-team}
services/billing-service/**         @{org}/{billing-team}
services/notification-service/**    @{org}/{messaging-team}
# [CUSTOMIZE: add service-team mappings]

# Shared packages require broader review
packages/**                         @{org}/{engineering-lead}
libs/**                             @{org}/{engineering-lead}
```

### 7.3 Cross-Service Changes

Pull requests that modify multiple services must:

1. Be flagged in the PR title with `[cross-service]` prefix.
2. Include justification for why the change spans services rather than being decomposed.
3. Receive approval from the CODEOWNERS of each affected service.
4. Reference an ADR if the cross-service change introduces new coupling or shared patterns.

---

## 8. Related Documents

- `branching-strategy.md` — Branch naming, merge rules, and tagging.
- `telemetry-requirements.md` — Telemetry mapping referenced in change hygiene rules.
- `data-classification-policy.md` — Classification tiers referenced in CODEOWNERS security paths.
- `pii-field-registry-template.md` — PII registry referenced in PR checklist.
- Architecture Decision Records template. [CUSTOMIZE: link to ADR template]
