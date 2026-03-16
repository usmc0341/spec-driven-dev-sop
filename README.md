# Spec-Driven Development SOP

> A Claude Code plugin and complete engineering framework that takes a software project from product idea to production operations. 29 skills, 4 agents, and 150+ documents covering requirements, architecture, security, infrastructure, observability, and everything in between.

---

## Installation

### Option 1: Install from GitHub (Recommended)

From inside Claude Code, add this repo as a marketplace and install:

```
/plugin marketplace add invite-networks/spec-driven-dev-sop
/plugin install spec-driven-dev-sop
```

For private repos, set `GITHUB_TOKEN` in your environment first.

### Option 2: Add to a Project

Add to your project's `.claude/settings.json` so the plugin loads automatically for everyone on that project:

```json
{
  "extraKnownMarketplaces": {
    "invite-networks": {
      "source": {
        "source": "github",
        "repo": "invite-networks/spec-driven-dev-sop"
      }
    }
  },
  "enabledPlugins": {
    "spec-driven-dev-sop@invite-networks": true
  }
}
```

Commit that file to the project repo. Anyone who trusts the project folder gets the plugin.

### Option 3: Load Locally (Development / Testing)

```bash
claude --plugin-dir /path/to/spec-driven-dev-sop
```

Use `/reload-plugins` inside Claude Code to pick up changes without restarting.

---

## Usage

### Skills

Once installed, invoke any skill with `/spec-driven-dev-sop:<skill-name>`:

```
/spec-driven-dev-sop:new-project-bootstrap    # Walk through the 12-step new project protocol
/spec-driven-dev-sop:srs-generator            # Generate requirements from a PRD
/spec-driven-dev-sop:threat-modeler            # Run STRIDE-PCLV threat analysis
/spec-driven-dev-sop:terraform-reviewer        # Review Terraform code
/spec-driven-dev-sop:openapi-linter            # Validate an OpenAPI spec
/spec-driven-dev-sop:security-code-reviewer    # Review code for security compliance
/spec-driven-dev-sop:runbook-generator         # Generate an operational runbook
/spec-driven-dev-sop:uml-generator             # Generate Mermaid diagrams from an SDD
```

### Agents

Four agents are dispatched automatically by Claude Code when their trigger conditions are met — no manual invocation needed:

| Agent | Triggers When |
|-------|---------------|
| **terraform-reviewer** | Terraform or IaC files are created or modified |
| **security-reviewer** | Code touches auth, endpoints, data access, or secret handling |
| **openapi-reviewer** | OpenAPI specs are created or modified |
| **checklist-verifier** | You ask to verify readiness (e.g., "are we ready to release?") |

### Typical Workflow

```
1. /spec-driven-dev-sop:new-project-bootstrap   # Set up project docs
2. /spec-driven-dev-sop:srs-generator           # PRD -> SRS
3. /spec-driven-dev-sop:uml-generator           # SDD -> diagrams
4. /spec-driven-dev-sop:threat-modeler           # Security analysis
5. Write code — agents auto-review Terraform, security, and API specs
6. "Are we ready to release?" — checklist-verifier agent runs automatically
```

---

## The Problem

Most engineering teams reinvent the wheel on every project. Requirements are underspecified. Architecture decisions are undocumented. Security reviews happen too late. Observability gets bolted on after the first outage. Migration scripts break production because nobody wrote the safety rules down.

This repository fixes that. It provides a **single, ordered protocol** with ready-to-use templates, enforceable standards, and gate checklists so that every project starts with the right artifacts and follows a consistent engineering process from day one.

## What This Is

A **thinking framework** and **process toolkit** containing:

- **Templates** you fork into your project and fill in the `[CUSTOMIZE]` sections
- **Standards** that define the engineering baseline (coding, security, observability, data, infrastructure)
- **Checklists** that serve as quality gates before code is written, merged, or deployed
- **Knowledge patterns** and **anti-patterns** learned from real production incidents
- **Infrastructure modules** (Terraform) that enforce tagging, observability, and security from the first resource
- **Runbooks** and **incident response templates** for when things go wrong
- **Skills** for AI-assisted development with Claude Code

## What This Is Not

- **Not a code generator.** No application scaffolding or boilerplate code.
- **Not a starter kit.** No framework opinions, no language lock-in.
- **Not a style guide alone.** Coding standards are included, but this covers the full lifecycle.

---

## Quick Start

### Starting a New Project

```
1. Fork this repo (or copy it into your project)
2. Read new-project-protocol.md and follow it step by step
3. Fill in [CUSTOMIZE] sections in each template
4. Use the checklists as gates before each milestone
```

The [New Project Protocol](new-project-protocol.md) is the authoritative 12-step sequence. Here's the condensed version:

| Step | Action | Key Artifact |
|------|--------|--------------|
| 1 | Fork and customize `CLAUDE.md` for your stack | Project-level CLAUDE.md |
| 2 | Read all applicable standards | Override documentation |
| 3 | Complete the Product Requirements Document | `PRD.md` |
| 4 | Derive the Software Requirements Specification | `SRS.md` with FR-XXX IDs |
| 5 | Write the Software Design Document | `SDD.md` with component model |
| 6 | Write Architecture Decision Records | `ADR-001.md`, `ADR-002.md`, ... |
| 7 | Generate UML diagrams from the SDD | Mermaid `.mmd` files |
| 8 | Define API contracts (contract-first) | `openapi.yaml` + contract specs |
| 9 | Complete the threat model (STRIDE-PCLV) | Threat register + diagrams |
| 10 | Define telemetry requirements per feature | Metrics, traces, alerts |
| 11 | Write implementation plans with checkbox syntax | Executable plans |
| 12 | Verify all gate checklists pass | Go / No-Go decision |

### Which Templates Do I Need?

Not every project needs every template. The protocol includes a [decision matrix](new-project-protocol.md#decision-tree-required-vs-optional-templates-by-project-type) covering five project types:

| | API Service | CLI Tool | Frontend App | Data Pipeline | Library/SDK |
|---|:-:|:-:|:-:|:-:|:-:|
| PRD / SRS / SDD | Required | Required | Required | Required | Required |
| OpenAPI Spec | Required | -- | Optional | -- | Optional |
| Wireframes / User Flows | Optional | -- | Required | -- | -- |
| Threat Model | Required | Optional | Required | Required | Optional |
| SLO Definitions | Required | Optional | Required | Required | Optional |
| Accessibility | -- | -- | Required | -- | -- |
| Chaos Engineering | Required | -- | Optional | Required | -- |

---

## Repository Structure

```
spec-driven-dev-sop/
|
|-- templates/                    # Fork these into your project
|   |-- project-foundation/       #   PRD, SRS, SDD, roadmap, release plan, implementation plan
|   |-- adr/                      #   Architecture Decision Record template + index
|   |-- engineering/              #   Change requests, PR checklists, review rubrics, user stories
|   |-- api/                      #   OpenAPI starter, contract specs, event contracts, deprecation policy
|   |-- ux/                       #   Wireframes, user flows, Mermaid standards
|   |-- slo/                      #   SLO definitions, error budget policy
|   |-- vendor/                   #   Third-party vendor risk assessment
|   |-- compliance/               #   Regulatory compliance assessment (GDPR, HIPAA, PCI, etc.)
|
|-- standards/                    # Read these, override where needed
|   |-- coding/                   #   Coding standards, logging, testing, dependencies, API design,
|   |                             #   feature flags, accessibility (WCAG 2.1 AA)
|   |-- security/                 #   Security requirements, secure coding, threat modeling (STRIDE-PCLV),
|   |                             #   incident response, exception register
|   |-- observability/            #   Telemetry requirements, structured log schema, dashboard baselines
|   |-- data/                     #   Data classification, retention, PII registry, migration safety rules
|   |-- branching-and-release/    #   Trunk-based development, repo structure, CODEOWNERS
|   |-- operations/               #   Chaos engineering, game days
|   |-- infrastructure/           #   FinOps, cost management
|
|-- infrastructure/               # Deploy these with your project
|   |-- tagging/                  #   Tagging policy, naming conventions, Terraform enforcement module
|   |-- terraform/                #   Standards, output conventions, 4 reusable modules:
|   |   |-- modules/              #     base-resource-group, container-app-env, postgres-flexible, key-vault
|   |-- observability/            #   Required resources, traceability chain, alert baselines (.tf)
|   |-- security/                 #   Network isolation, encryption, secret management, credential patterns
|
|-- checklists/                   # Use these as quality gates
|   |-- SRS-document-checklist.md
|   |-- implementation-readiness-checklist.md
|   |-- security-gate-checklist.md
|   |-- testing-plan-checklist.md
|   |-- release-readiness-checklist.md
|   |-- documentation-quality-checklist.md
|   |-- infrastructure-launch-checklist.md
|   |-- knowledge-capture-checklist.md
|
|-- knowledge/                    # Learn from these
|   |-- patterns/                 #   8 patterns: idempotency, credential encryption, sync cycle,
|   |                             #   contract-first, ports-and-adapters, audit append-only,
|   |                             #   worker subsystem gating, row-level locking
|   |-- anti-patterns/            #   6 anti-patterns: noop rate limiter, auth disabled by default,
|   |                             #   env var credentials, exclude-none updates, generic actor
|   |                             #   attribution, test data in production
|   |-- runbooks/                 #   Runbook template + 3 starter runbooks (external integration,
|   |                             #   database connectivity, auth failure spike)
|   |-- post-incident/            #   Post-incident review template
|   |-- decision-log/             #   Decision log template, DEPENDENCIES tracker
|   |-- claude-specific/          #   Prompt patterns, failure modes, skill effectiveness, backport protocol
|
|-- skills/                       # AI-assisted development skills (Claude Code)
|   |-- public/                   #   docx, pptx, xlsx, pdf, frontend-design, product-self-knowledge
|   |-- domain/                   #   threat-modeler, srs-generator, uml-generator, openapi-linter,
|   |                             #   terraform-reviewer, runbook-generator, doc-coauthoring,
|   |                             #   post-release-reviewer
|   |-- meta/                     #   skill-creator, brand-guidelines
|
|-- uml/                          # Mermaid diagram templates (7 diagram types)
|-- onboarding/                   # Developer, ops, and reviewer onboarding guides
```

---

## Key Concepts

### Contract-First Development

Define your JSON Schema and OpenAPI spec **before** writing implementation code. The API contract is the source of truth. Implementation follows the contract, not the other way around. Contract tests verify the implementation matches the spec. See [`knowledge/patterns/contract-first-pattern.md`](knowledge/patterns/contract-first-pattern.md).

### Traceability

Every requirement traces from a **PRD goal** through **SRS requirements** (FR-XXX IDs) to **verification methods** (tests, contract checks, manual validation). The [requirements traceability matrix](templates/project-foundation/requirements-traceability-matrix.md) is the map. If a requirement can't be traced to a test, it's not verified. If a test can't be traced to a requirement, it may be testing nothing useful.

### Gate Checklists

Eight checklists serve as quality gates at different stages. Every item is a **verifiable boolean** -- yes or no, not "somewhat." A failing gate blocks progress until resolved or an exception is documented.

| Gate | When |
|------|------|
| [SRS Document](checklists/SRS-document-checklist.md) | After writing the SRS |
| [Implementation Readiness](checklists/implementation-readiness-checklist.md) | Before coding starts |
| [Security Gate](checklists/security-gate-checklist.md) | Before merge to main |
| [Testing Plan](checklists/testing-plan-checklist.md) | Before merge to main |
| [Release Readiness](checklists/release-readiness-checklist.md) | Before production deployment |
| [Documentation Quality](checklists/documentation-quality-checklist.md) | Any document review |
| [Infrastructure Launch](checklists/infrastructure-launch-checklist.md) | Before first deployment |
| [Knowledge Capture](checklists/knowledge-capture-checklist.md) | After release |

### `[CUSTOMIZE]` Markers

Every template uses `[CUSTOMIZE]` to mark sections that require project-specific content. When you fork a template into your project:

1. Fill in every `[CUSTOMIZE]` section
2. Remove the `[CUSTOMIZE]` marker once complete
3. If any markers remain in a finalized document, it's not done

### Error Budgets and SLOs

SLO targets are defined **before** system design, not after the first incident. They drive architectural decisions (how much redundancy, what caching strategy, whether you need multi-region). The [SLO template](templates/slo/slo-definition-template.md) includes error budget calculations, burn rate alerting, and a deployment freeze policy tied to budget consumption.

---

## Standards at a Glance

| Area | Key Rules |
|------|-----------|
| **Coding** | Type annotations on public APIs. Structured logging on all operational events. 80% test coverage minimum, 100% on security logic. |
| **Security** | Auth on every non-public endpoint. Schema validation on all inputs. Never log secrets. Parameterized queries only. STRIDE-PCLV threat model required. |
| **Observability** | Correlation ID from request to response to logs to alerts. Every alert links to a runbook. Dashboards operational before production traffic. |
| **Data** | Four classification tiers (Public/Internal/Confidential/Restricted). PII field registry. Migration safety rules (never rename a column in one step). |
| **Infrastructure** | Required tags on every resource. Remote Terraform state from day one. Private endpoints for databases in production. Managed identity preferred over secrets. |
| **API Design** | Idempotency keys on writes. Standard error envelope. Pagination with enforced max page size. Correlation ID in headers. 201 for creates, 204 for deletes. |
| **Accessibility** | WCAG 2.1 AA minimum. Automated CI checks (axe-core, Lighthouse >= 90). Keyboard navigation. Screen reader testing before ship. |
| **Cost** | Budget alerts before production. Cost-per-transaction tracked as a metric. 10x/100x/1000x cost projections before architecture is finalized. |

---

## Infrastructure Modules

Four production-ready Terraform modules (Azure) are included under `infrastructure/terraform/modules/`:

| Module | Resources | Key Features |
|--------|-----------|--------------|
| **base-resource-group** | Resource Group, Log Analytics Workspace, Budget Alert | Required tags enforced, budget notification |
| **container-app-env** | Container Apps Environment, Diagnostic Settings | Log Analytics integration, internal-only ingress by default |
| **postgres-flexible** | PostgreSQL Flexible Server, Diagnostic Settings | Geo-redundant backup in prod, private endpoint, encryption at rest |
| **key-vault** | Key Vault, Diagnostic Settings | RBAC auth (not access policies), soft delete + purge protection enforced |

All modules inherit tags from the [tagging policy module](infrastructure/tagging/tagging_policy.tf) and wire diagnostic settings to Log Analytics.

---

## Plugin Architecture

This repo is a [Claude Code plugin](https://code.claude.com/docs/en/plugins.md) with 29 skills and 4 agents.

### Skills (29)

Invoke any skill with `/spec-driven-dev-sop:<name>`:

| Category | Skill | Purpose |
|----------|-------|---------|
| **Bootstrap** | `new-project-bootstrap` | Walk through the full 12-step new project protocol |
| **Requirements** | `srs-generator` | Generate SRS with FR-XXX requirement IDs from a PRD |
| | `requirements-tracer` | Trace requirements from PRD through SRS to tests |
| | `spec-completeness-checker` | Verify spec documents are complete |
| **Architecture** | `uml-generator` | Generate 7 Mermaid diagram types from a SDD |
| | `adr-generator` | Create Architecture Decision Records |
| | `context-builder` | Build context for a new conversation about a project |
| **Security** | `threat-modeler` | STRIDE-PCLV threat analysis with ABD, ADD, APD, threat register |
| | `security-code-reviewer` | Review code for security compliance |
| **API** | `openapi-linter` | Validate OpenAPI specs against API design standards |
| | `api-contract-diff` | Diff API contracts for breaking changes |
| **Infrastructure** | `terraform-reviewer` | Review Terraform for standards compliance |
| | `db-migration-reviewer` | Review database migration files for safety |
| | `slo-reviewer` | Review SLO definitions and error budget policies |
| **Operations** | `runbook-generator` | Generate operational runbooks from feature descriptions |
| | `changelog-generator` | Generate changelogs from git history |
| | `implementation-plan-generator` | Create executable implementation plans |
| **Documents** | `doc-coauthoring` | Structured co-authoring workflow for specs and proposals |
| | `docx` / `pptx` / `xlsx` / `pdf` | Create or manipulate office documents |
| **UI** | `frontend-design` | Production-grade web UI, accessible, responsive |
| | `brand-guidelines` | Apply organizational visual identity to artifacts |
| **Knowledge** | `product-self-knowledge` | Prevent hallucination on internal product details |
| | `post-release-reviewer` | Harvest patterns and lessons after implementation |
| | `post-release-knowledge-extractor` | Extract reusable knowledge from completed work |
| **Meta** | `skill-creator` | Create or improve SKILL.md files |
| | `skill-quality-evaluator` | Evaluate skill output consistency |

### Agents (4)

Agents are dispatched automatically by Claude Code when their trigger conditions are met:

| Agent | Trigger |
|-------|---------|
| `terraform-reviewer` | Terraform or IaC files created/modified |
| `security-reviewer` | Code touches auth, endpoints, data access, or secrets |
| `openapi-reviewer` | OpenAPI specs created/modified |
| `checklist-verifier` | User asks to verify readiness against SOP checklists |

### Plugin Manifest

The plugin is defined in [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json). The [`CLAUDE.md`](CLAUDE.md) at the repo root provides navigation instructions for Claude Code.

---

## Versioning

This repo uses [semantic versioning](https://semver.org/). The current version is in [`VERSION`](VERSION).

| Change Type | Example | Impact |
|-------------|---------|--------|
| **Major** | Template structure changed, metadata format changed | Projects must restructure artifacts |
| **Minor** | New template added, existing template improved | Projects should review and adopt |
| **Patch** | Typo fix, clarification | No action needed |

Every project records which SOP version it was bootstrapped from in its project-level `CLAUDE.md`. See [`CHANGELOG.md`](CHANGELOG.md) for the full history.

---

## Contributing

Learnings from real projects should flow back into this SOP. The [`backport protocol`](knowledge/claude-specific/backport-protocol.md) defines the full process:

1. After each post-release review, identify new patterns, anti-patterns, and template improvements
2. Write them up following the existing format (metadata header, technology-agnostic, `[CUSTOMIZE]` markers)
3. Open a PR against this repo with a CHANGELOG.md version bump

### Contribution Checklist

- [ ] New documents follow the metadata header format (title, owner, author, status, version, last_updated, purpose)
- [ ] Patterns and anti-patterns are technology-agnostic
- [ ] Templates include `[CUSTOMIZE]` markers on project-specific sections
- [ ] No company-specific or product-specific references
- [ ] CHANGELOG.md updated with a summary of changes

