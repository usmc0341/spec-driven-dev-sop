# Claude Code Bootstrap Prompt — Spec-Driven Development SOP Repository

> **Instructions for Claude Code:** You are creating a reusable Spec-Driven Development SOP
> repository from scratch. This repository will serve as the foundation for all future software
> development projects. Work through every checkbox in order. For each file, generate real,
> substantive content — not placeholders. Every document should be immediately usable on a real
> project without requiring structural changes, only `[CUSTOMIZE]` sections need filling in.
>
> **Working directory:** Create all files under `spec-driven-dev-sop/`
>
> **Commit strategy:** Commit after each phase is complete.
>
> **Quality bar:** Every document must include a metadata header (title, owner, author, status,
> version, last_updated, purpose). Every template must have clearly marked `[CUSTOMIZE]` sections
> so the next user knows exactly what to fill in. Every checklist item must be a real, testable
> gate — not aspirational language. Write as if a senior engineer will pick this up tomorrow on
> a brand new project and needs to produce a reviewable artifact within an hour.

---

## Phase 1 — Repository Root

- [ ] Create `spec-driven-dev-sop/` root directory
- [ ] Create `spec-driven-dev-sop/README.md`
  - What this repo is and why it exists
  - How to use it when starting a new project (ordered steps referencing new-project-protocol.md)
  - Directory map with one-line purpose per section
  - Versioning and update policy (projects track which SOP version they were started from)
  - How to contribute: backporting learnings from projects back into this repo
  - What this repo is NOT (not a code generator, not a starter kit — it is a thinking framework)
- [ ] Create `spec-driven-dev-sop/CLAUDE.md`
  - Instructions specifically for Claude Code on how to navigate and apply this repo
  - Which files to read first when starting a new project
  - How to apply templates (fork and customize into the project repo, never edit SOP originals)
  - How to identify which skills to invoke for which tasks
  - Always read SKILL.md before invoking any skill
  - The ordered protocol: read standards → customize templates → generate UML →
    write implementation plans → execute plans
  - How to handle ambiguity: when to ask vs when to proceed with documented conventions
  - How to identify when a decision warrants an ADR vs a decision log entry
- [ ] Create `spec-driven-dev-sop/new-project-protocol.md`
  - Ordered SOP for starting any new software project
  - Step 1: Fork CLAUDE.md into the new project repo and customize for the stack
  - Step 2: Read all applicable standards documents and note any that need project overrides
  - Step 3: Complete the PRD template — no implementation starts without an approved PRD
  - Step 4: Complete the SRS from the PRD (invoke srs-generator skill)
  - Step 5: Complete the SDD with component model, data flow, and architectural constraints
  - Step 6: Write ADRs for every significant architecture decision before implementation
  - Step 7: Generate the full UML library from the SDD (invoke uml-generator skill)
  - Step 8: Complete the API contract spec and OpenAPI starter if applicable
  - Step 9: Complete the threat model (invoke threat-modeler skill)
  - Step 10: Complete telemetry requirements per feature before writing any code
  - Step 11: Write implementation plans with checkbox syntax Claude Code can execute
  - Step 12: Verify all required checklists pass before merging to main
  - Decision tree: which templates are required vs optional by project type
    (API service, CLI tool, frontend app, data pipeline, library/SDK)
  - Definition of "done" for the bootstrap phase before sprint 1 begins
- [ ] Create `spec-driven-dev-sop/CHANGELOG.md`
  - Versioned change log format (semantic versioning)
  - How projects record which SOP version they were bootstrapped from
  - Policy for when projects should re-sync with updated SOP templates
  - Breaking vs non-breaking changes to templates

---

## Phase 2 — Templates: Project Foundation

- [ ] Create `spec-driven-dev-sop/templates/project-foundation/CLAUDE.md`
  - Template for the project-level CLAUDE.md Claude Code reads in every project
  - `[CUSTOMIZE]` sections: project overview and intent, commands (setup, quality gates,
    docker, database, frontend, integration tests), architecture description,
    key patterns in use, code style and tooling choices, environment setup
  - Pre-filled sections: commit conventions, testing conventions, logging requirements,
    how to run a single test, how to run only integration tests
  - Section for recording which SOP version this project was bootstrapped from
  - Section for project-specific gotchas and non-obvious decisions
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/PRD.md`
  - Metadata header
  - Product summary `[CUSTOMIZE]`
  - Problem statement — structure as: current state, pain points, risk if unaddressed `[CUSTOMIZE]`
  - Goals — numbered, each must be measurable `[CUSTOMIZE]`
  - Non-goals — explicit list of what this project will NOT do in v1 `[CUSTOMIZE]`
  - Personas — with name, role, and primary motivation for each `[CUSTOMIZE]`
  - Scope: in scope vs out of scope `[CUSTOMIZE]`
  - Key features — functional description, not technical `[CUSTOMIZE]`
  - Success metrics — how you will know the product is working `[CUSTOMIZE]`
  - Constraints — technical, regulatory, organizational `[CUSTOMIZE]`
  - Dependencies — external systems, teams, approvals required `[CUSTOMIZE]`
  - Approval criteria — who must sign off and what constitutes approval
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/SRS.md`
  - Metadata header
  - Scope section `[CUSTOMIZE]`
  - Functional requirements structured by domain group
    (use FR-100, FR-200 numbering with sub-requirements FR-101, FR-102)
  - Non-functional requirements:
    - Performance (response time targets, throughput)
    - Reliability (idempotency, retry policies, availability targets)
    - Security (auth requirements, data protection, input validation)
    - Maintainability (type checking, ADR requirements, contract stability)
    - Operability (telemetry, runbooks, rollback procedures)
  - Assumptions `[CUSTOMIZE]`
  - Constraints `[CUSTOMIZE]`
  - Traceability link to requirements-traceability-matrix.md
  - Instructions for requirement ID assignment and numbering conventions
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/requirements-traceability-matrix.md`
  - Metadata header
  - Table: PRD Goal | SRS Requirement IDs | Contract and Design Artifacts | Verification Strategy
  - Instructions for maintaining traceability as requirements evolve during development
  - Policy: every SRS requirement must trace to at least one verification method
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/SDD.md`
  - Metadata header
  - System context — one paragraph explaining what the system does and why `[CUSTOMIZE]`
  - Component model — numbered list of major components with one-sentence purpose each `[CUSTOMIZE]`
  - Data flow — numbered steps from input to output through the system `[CUSTOMIZE]`
  - Architectural constraints — decisions that are non-negotiable `[CUSTOMIZE]`
  - Failure modes and handling — for each major component: what fails and how `[CUSTOMIZE]`
  - Quality attributes — security, reliability, operability, maintainability
  - Deployment model `[CUSTOMIZE]`
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/implementation-plan.md`
  - Metadata header
  - How to write implementation plans Claude Code can execute
  - Conventions:
    - `- [ ]` for each step Claude Code should complete
    - Each step starts with an imperative verb (Create, Implement, Update, Write, Run, Verify)
    - Every code-producing step ends with a verification command and expected output
    - Every section ends with a git commit instruction and message
    - Test-first: write failing tests before implementation for significant logic
  - Phase structure: chunk work into cohesive groups of 5–10 steps
  - "REQUIRED: use superpowers:executing-plans" directive at the top of executable plans
  - Example populated mini-plan showing the conventions in action
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/roadmap.md`
  - Metadata header
  - Current phase with objectives, status, and delivered capabilities `[CUSTOMIZE]`
  - Future releases with target dates, objectives, and planned capabilities `[CUSTOMIZE]`
  - Roadmap risks — what could delay or derail `[CUSTOMIZE]`
  - Mitigations — how each risk is being addressed `[CUSTOMIZE]`
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/release-plan.md`
  - Metadata header
  - Versioning policy (semantic versioning, what constitutes a breaking change)
  - Environments: local developer, integration, staging, production `[CUSTOMIZE]`
  - Promotion gates (CI checks, contract lint, security scan, checklist, rollback verified)
  - Release cadence `[CUSTOMIZE]`
  - Rollout strategy (blue/green, canary, feature flags — choose one and document) `[CUSTOMIZE]`
  - Release artifacts (tagged images, changelog, updated runbooks, signed-off checklist)
- [ ] Create `spec-driven-dev-sop/templates/project-foundation/communication-plan.md`
  - Metadata header
  - Recurring ceremony rhythm `[CUSTOMIZE]`
  - Stakeholder audiences and what each needs to know `[CUSTOMIZE]`
  - Required release communication items (contract changes, policy changes, operational impact)

---

## Phase 3 — Templates: ADR

- [ ] Create `spec-driven-dev-sop/templates/adr/ADR-000-template.md`
  - Metadata header
  - Status field (Proposed / Accepted / Superseded / Deprecated)
  - Context — the problem, constraints, and forces at play
  - Decision — the chosen approach stated clearly in one paragraph
  - Consequences — positive and negative outcomes, including what becomes harder
  - Alternatives considered — summary of each rejected option and why rejected
  - Guidance comments explaining how to write each section well
- [ ] Create `spec-driven-dev-sop/templates/adr/ADR-index-template.md`
  - Table: ADR ID | Title | Status | Date | Summary (one sentence)
  - Instructions for keeping the index current
  - Policy: every architecture-impacting change references an ADR before merge

---

## Phase 4 — Templates: Engineering Process

- [ ] Create `spec-driven-dev-sop/templates/engineering/change-request.md`
  - All required sections: Title, Summary, Description, Reason, Impact and Risks,
    Backup Plan, Proposed Action, Review, Change Agent, Change Date, Communication Plan,
    Implementation Plan, Testing Plan, Success Criteria, Rollback Plan
  - Instructions for when a formal change request is required vs a standard PR
- [ ] Create `spec-driven-dev-sop/templates/engineering/pull-request-checklist.md`
  - Required checks:
    - Story or requirement ID linked
    - Acceptance criteria validated by test evidence
    - Tests added or updated (unit, integration, contract as applicable)
    - Logging and telemetry changes reviewed
    - Security impact reviewed
    - API or schema contracts updated if changed
    - ADR reference included for architecture-impacting changes
    - Documentation updated
    - Rollback impact documented
  - Reviewer confirmation section (correctness, security, operability)
- [ ] Create `spec-driven-dev-sop/templates/engineering/definition-of-ready-done.md`
  - Definition of Ready (7 criteria a story must meet before development starts):
    user story with business objective and ACs, dependencies identified,
    contracts identified, security impact documented, telemetry expectations defined,
    test approach identified, UX artifact exists for user-facing behavior, rollback assessed
  - Definition of Done (7 criteria before a story is accepted):
    ACs verified by test evidence, all required tests pass, logging and telemetry implemented,
    security checks pass, documentation and ADR references updated, rollback steps documented,
    PR checklist and review rubric completed
- [ ] Create `spec-driven-dev-sop/templates/engineering/review-rubric.md`
  - Five scoring dimensions on a 0–5 scale:
    Correctness, Security, Maintainability, Operability, UX Clarity
  - What each score means for each dimension (concrete descriptions, not abstract)
  - Remediation thresholds: score below 3 in any dimension requires fixes before approval,
    security score below 4 requires security owner sign-off
- [ ] Create `spec-driven-dev-sop/templates/engineering/user-stories-template.md`
  - Format: As a [persona], I can [action] so that [outcome]
  - Acceptance criteria structure: numbered, each independently testable
  - Common anti-patterns in acceptance criteria (vague language, non-testable statements)
  - Example stories with strong vs weak acceptance criteria

---

## Phase 5 — Templates: API and Contracts

- [ ] Create `spec-driven-dev-sop/templates/api/openapi-starter.yaml`
  - OpenAPI 3.1 skeleton
  - Standard error envelope component: `error_code`, `message`, `correlation_id`
  - Standard list envelope component: `items`, `page`, `page_size`, `total`
  - `x-correlation-id` request and response header defined
  - URL path versioning convention (`/v1/`)
  - Bearer JWT security scheme defined
  - Example endpoint pair (GET collection + GET single resource) showing all conventions
  - Health check endpoints: `GET /health/live` and `GET /health/ready`
  - Comments explaining every convention so the developer understands the why
- [ ] Create `spec-driven-dev-sop/templates/api/api-contract-spec.md`
  - Contract style (REST over HTTPS, OpenAPI 3.1, JSON payloads)
  - Endpoint inventory table format `[CUSTOMIZE]`
  - API behavior constraints:
    - Idempotency keys required for all write-side actions
    - All errors follow the standard error envelope shape
    - Correlation ID propagated in request and response headers
    - List endpoints support page and page_size (max page_size enforced)
    - Authorization scopes enforced per endpoint
  - Versioning policy (URL path encoding, minor vs major increment rules,
    what constitutes a breaking change, migration note requirements)
  - Reference artifact pointer to openapi file
- [ ] Create `spec-driven-dev-sop/templates/api/event-contract-template.md`
  - When to use event contracts (async communication, audit events, integration events)
  - Event schema structure: schema_version, event_type, occurred_at, payload, correlation_id
  - Versioning rules: immutable once released, additive optional fields are minor,
    required field changes or removals are major, enum expansion is minor only
  - Compatibility matrix format
  - CI validation requirement (schema must be valid JSON, checked in pipeline)
  - Naming conventions: PascalCase event types, `EntityAction.v1` format
  - Example event schema with all required fields
- [ ] Create `spec-driven-dev-sop/templates/api/data-contracts.md`
  - Contract principles (explicit JSON Schema, immutable versions, breaking = major)
  - Data contract inventory format `[CUSTOMIZE]`
  - Event contract inventory format `[CUSTOMIZE]`
  - Compatibility rules (minor: additive optional fields only; major: everything else)
  - Validation requirements (CI validates schema integrity, integration tests validate
    producer and consumer behavior, contract changes require architecture review)
- [ ] Create `spec-driven-dev-sop/templates/api/idempotency-requirements.md`
  - When idempotency is required: all write-side operations that may be retried
  - Idempotency key structure: caller-generated UUID, sent as header or body field
  - Server behavior: store key on first receipt, return cached result on duplicate
  - Replay window policy: how long to retain idempotency keys
  - Row-level locking for concurrent duplicate prevention
  - Test requirements: verify that duplicate submission returns identical result without
    side effects

---

## Phase 6 — Templates: UX

- [ ] Create `spec-driven-dev-sop/templates/ux/wireframes-template.md`
  - Screen inventory table: Screen Name | Route | Purpose `[CUSTOMIZE]`
  - Per-screen documentation format: required controls, states (loading, empty, error),
    failure states, user actions
  - Mermaid wireframe example using flowchart syntax
  - UX principles section `[CUSTOMIZE]`
- [ ] Create `spec-driven-dev-sop/templates/ux/user-flows-template.md`
  - Numbered flow format with step-by-step narrative
  - Mermaid flowchart for each flow
  - Starter flow categories (customize all): happy path, error path, admin configuration,
    first-time setup, edge case handling
  - Instructions for validating flows against the SRS requirements
- [ ] Create `spec-driven-dev-sop/templates/ux/mermaid-standards.md`
  - Rule 1: double-quote any label containing special characters, punctuation, or spaces
    in parentheses — `["Label with (parens)"]` not `[Label with (parens)]`
  - Rule 2: use `<br>` for line breaks inside labels, never `\n`
  - Rule 3: always declare diagram direction explicitly (`flowchart LR` or `flowchart TD`)
  - Rule 4: use stable, short node IDs (`A`, `B`, `AuthSvc`) — never auto-generated
  - Rule 5: keep labels concise — max 5 words, details go in documentation prose
  - Valid and invalid examples for every rule
  - Common mistakes that break Mermaid rendering

---

## Phase 7 — Standards: Coding

- [ ] Create `spec-driven-dev-sop/standards/coding/coding-standards.md`
  - Scope: applies to all services and libraries in any project using this SOP
  - General rules:
    - Type annotations mandatory on all public functions and class attributes
    - Every module has a header docstring: author, purpose, creation date
    - Complex or non-obvious logic requires inline explanation comments
    - Structured logging required for all operationally meaningful events
    - Public interfaces require contract tests
    - No hidden side effects in utility or helper functions
    - Prefer explicit dependencies over global state
    - Deterministic behavior: same input always produces same output
  - Code documentation requirements:
    - Gratuitous use of comments — err on the side of over-documentation
    - Every function: what it does, parameters, return value, exceptions raised
    - Every class: its invariants and ownership
  - Style and tooling: language-specific linting and formatting tools listed `[CUSTOMIZE]`
  - Design rules: business logic separated from transport layer, domain models in shared
    packages, avoid tight coupling between layers
- [ ] Create `spec-driven-dev-sop/standards/coding/logging-requirements.md`
  - Required structured log fields for every log entry:
    - `timestamp` (ISO 8601 UTC)
    - `level` (DEBUG / INFO / WARNING / ERROR)
    - `service` (service name)
    - `operation` (function or operation name)
    - `correlation_id` (end-to-end trace identifier)
    - `outcome` (SUCCESS / FAILURE / PARTIAL)
    - `actor_id` when available
    - `error_code` when available
  - Required event categories that must be logged:
    - Authentication and authorization decisions (success and failure)
    - External integration calls (start, success, failure with duration)
    - Data mutations (create, update, delete with before/after for critical records)
    - Background job execution (start, completion, failure)
    - Schema or contract validation failures
  - Log level guidelines:
    - DEBUG: internal state useful only during active development
    - INFO: normal operational events (service start, job completion, external calls)
    - WARNING: unexpected but handled conditions (retry, fallback used, deprecated path)
    - ERROR: failures requiring investigation (unhandled exception, external service down)
  - Logging safety rules:
    - Never log authentication tokens, API keys, or secrets of any kind
    - Never log passwords, even hashed
    - Redact or mask PII fields (email, name, phone) per the PII field registry
    - Log enough context for forensic investigation without violating the above
- [ ] Create `spec-driven-dev-sop/standards/coding/testing-requirements.md`
  - Test layers and what each covers:
    - Unit tests: domain logic, policy evaluation, pure functions — no external dependencies
    - Integration tests: API endpoint behavior, database operations, external service
      interactions using real or containerized dependencies; marked with integration marker
    - Contract tests: JSON Schema validation, OpenAPI compatibility
    - Security tests: auth token validation, permission enforcement, input rejection
    - Observability tests: structured log output, metric emission
    - Acceptance tests: end-to-end happy-path flows against a running stack
  - Coverage thresholds:
    - Minimum 80% line coverage for all service code
    - Minimum 90% line coverage for critical paths (auth, payments, data mutations)
    - 100% coverage for security-sensitive validation logic
  - Test commands convention: projects must provide `make test`, `make test-integration`,
    `make test-contracts`, and `make acceptance` targets
  - Test naming: test names must describe the behavior being tested, not the method name
    (`test_rejects_expired_token` not `test_validate_token`)
  - Test data: no shared mutable state between tests, each test sets up its own data
  - Entry criteria: ACs defined, test data strategy documented, failure paths identified
  - Exit criteria: suite passes, coverage thresholds met, no skipped tests without explanation
- [ ] Create `spec-driven-dev-sop/standards/coding/dependency-management-policy.md`
  - Selection principles:
    - Prefer mature, actively maintained libraries with clear ownership
    - Minimize dependency count for critical paths
    - Avoid packages with abandoned or low-activity maintenance
    - Evaluate license compatibility before adding any dependency
  - Version management:
    - Pin all direct dependencies to exact or tightly bounded versions
    - Maintain lockfiles for fully reproducible builds
    - Review transitive dependency risk quarterly
  - Update cadence:
    - Patch updates: apply monthly
    - Minor updates: apply quarterly with regression testing
    - Critical security patches: apply within 48 hours of disclosure
  - Security controls:
    - Automated dependency vulnerability scanning required in CI pipeline
    - High and critical CVEs block release unless exception is approved and documented
    - Exception process: document CVE, rationale, compensating controls, expiry date
- [ ] Create `spec-driven-dev-sop/standards/coding/api-design-standards.md`
  - Idempotency: all write-side endpoints that may be retried require idempotency keys
  - Standard error envelope: `error_code` (machine-readable string), `message`
    (human-readable), `correlation_id` (trace identifier) — no raw exception messages
  - Pagination: all list endpoints support `page` (1-indexed) and `page_size`,
    enforce a maximum `page_size`, return `total` count in envelope
  - Correlation ID: accept as request header, echo in response header, include in all logs
  - CORS: explicit origin allowlist only, never wildcard in non-local environments,
    CORS is not an authentication control
  - Input validation: schema validation on all write endpoints, reject and log invalid payloads
  - HTTP status codes: 201 for creates, 204 for deletes with no body, 422 for validation errors,
    409 for conflicts, 401 for missing auth, 403 for insufficient permission
  - Sensitive fields: never return secrets, tokens, or encrypted values in API responses

---

## Phase 8 — Standards: Security

- [ ] Create `spec-driven-dev-sop/standards/security/security-requirements.md`
  - Authentication and authorization:
    - All non-public endpoints require authentication
    - Authorization enforces least-privilege (role-based or scope-based)
    - Callback and webhook endpoints use signed tokens with expiry and audience validation
    - Dev-mode auth bypass permitted only in local development environments
  - Data protection:
    - TLS required for all external and internal service traffic
    - Secrets stored only in managed secret providers, never in source control or env vars
    - Sensitive data encrypted at rest; classification determines encryption tier
    - PII minimized in email content, logs, and error messages
  - Input and protocol security:
    - JSON schema validation on all write endpoints
    - Request size limits enforced
    - Rate limiting required on all public-facing endpoints
  - Detection and response:
    - Security-relevant actions emit immutable audit events
    - Alerting configured for auth failure spikes, unusual access patterns
    - Incident response runbooks maintained and tested
  - Governance:
    - Exception register required for any deviation from these standards
    - Threat model updated when new trust boundaries are introduced
- [ ] Create `spec-driven-dev-sop/standards/security/secure-coding-standards.md`
  - Mandatory standards:
    - Use schema validation (e.g. Pydantic, Zod, JSON Schema) at all input boundaries
    - Enforce authentication and authorization on every protected endpoint
    - Disable debug mode and auto-reload in production
    - Never log secrets, tokens, or credentials at any log level
    - Use parameterized queries — never concatenate user input into query strings
    - Validate token signature, audience, issuer, and expiry on every protected request
    - Implement idempotency keys on all write-side operations that may be retried
    - Restrict CORS to explicit origin allowlist; CORS is not an auth control
    - Encrypt sensitive third-party credentials stored in a database; never return in API
    - Apply row-level or record-level access scoping to prevent cross-tenant data leakage
  - Dependency hygiene (see dependency-management-policy.md)
  - Code review security checklist:
    - Authorization check present on every protected endpoint
    - Input schema validation present on every write endpoint
    - Error handling avoids disclosing internal structure or stack traces
    - Logging includes correlation ID and excludes secrets
    - Tests cover at least one adversarial input path per endpoint
  - Evidence requirements: security-sensitive changes must include test coverage for
    expected and adversarial paths, and reference the relevant threat model impact
- [ ] Create `spec-driven-dev-sop/standards/security/threat-model-requirements.md`
  - Framework: STRIDE-PCLV (Spoofing, Tampering, Repudiation, Information Disclosure,
    Denial of Service, Elevation of Privilege, Physical Compromise, Supply Chain,
    Lifecycle Persistence, Reverse Engineering)
  - Active categories for most software projects: S, T, R, I, D, E, C (supply chain)
  - What must be modeled: every trust boundary, every external integration,
    every authentication surface, every data store, every background process
  - Required outputs:
    - Authorization Boundary Diagram (ABD) — zones, trust boundaries, data flows
    - Attack-Defense Diagram (ADD) — threats mapped to controls, gaps highlighted
    - Attack Path Diagram (APD) — critical and high-severity attack paths
    - Threat register — all identified threats with severity, likelihood, risk score,
      mitigation status, and owner
  - Severity scoring: Risk = Severity (1–5) × Likelihood (1–5); Critical ≥ 15, High 10–14
  - Update triggers: new external integration, new authentication surface, new trust boundary,
    significant architecture change, any Critical threat added to register
  - Threat model review required before any production deployment
- [ ] Create `spec-driven-dev-sop/standards/security/exceptions-register-template.md`
  - Required fields: Exception ID, Standard or Control Bypassed, Rationale,
    Risk Assessment, Compensating Controls, Owner, Approval Date, Expiration Date, Status
  - Governance rules:
    - Every exception must have an expiration date (max 90 days without re-review)
    - Expired exceptions are release blockers
    - Exceptions without compensating controls are rejected
    - All exceptions require approval from a security or engineering lead
  - Active exceptions table `[CUSTOMIZE]`
- [ ] Create `spec-driven-dev-sop/standards/security/incident-response-template.md`
  - Incident lifecycle phases: Preparation, Detection and Analysis, Containment and
    Eradication, Recovery, Post-Incident Review
  - Severity model:
    - SEV-1: active exploitation, widespread outage, or data integrity compromise
    - SEV-2: major degradation or high-risk vulnerability without confirmed exploitation
    - SEV-3: contained issue with limited impact and known workaround
  - Immediate actions checklist (first 30 minutes):
    - Establish incident commander
    - Capture timeline and evidence (do not modify or delete)
    - Apply temporary mitigation if available
    - Notify stakeholders per communication plan
  - Recovery steps: validate service integrity, rotate affected secrets, confirm audit trail
  - Post-incident review: required within 5 business days for SEV-1 and SEV-2

---

## Phase 9 — Standards: Observability

- [ ] Create `spec-driven-dev-sop/standards/observability/telemetry-requirements.md`
  - Template for per-feature telemetry requirements — fill this in before writing code
  - Required sections per feature:
    - Metrics: what to count, what to measure duration of, what to alert on
    - Traces: what spans to emit, what context to propagate
    - Alerts: thresholds, severity, who is paged, linked runbook
  - Starter feature categories every project should define telemetry for:
    - Authentication and authorization events
    - External integration calls (each integration gets its own metrics)
    - Background job / worker execution
    - Data mutation operations (create, update, delete rates and latencies)
    - Error rates by endpoint and error type
  - Alert naming convention: `{service}.{component}.{condition}` e.g. `api.auth.failure_spike`
  - Runbook link requirement: every alert must link to a runbook before shipping
- [ ] Create `spec-driven-dev-sop/standards/observability/structured-log-schema.md`
  - All required fields with types, descriptions, and population rules
  - Correlation ID propagation chain: inbound request → all service calls → DB operations
    → outbound responses → background jobs spawned
  - PII handling: fields that must be masked or omitted, masking format conventions
  - Field presence rules: when each optional field is required vs truly optional
  - Example log entries for each required event category
- [ ] Create `spec-driven-dev-sop/standards/observability/dashboard-requirements.md`
  - Minimum required dashboard views before any production deployment:
    - Service health (error rate, latency P50/P95/P99, request throughput)
    - Infrastructure health (CPU, memory, connection pool utilization)
    - Business metrics (key domain events — what matters to the product)
    - Security events (auth failures, permission denials, anomaly indicators)
  - Alert baseline:
    - Service error rate exceeds 1% sustained over 5 minutes
    - P99 latency exceeds SLO target
    - No successful background job run within 2× expected interval
    - Auth failure rate spike (5× baseline over 10 minutes)
    - Budget anomaly (cloud spend 20% above daily average)
  - Every alert must have: title, description, severity, runbook link, notification channel

---

## Phase 10 — Standards: Data

- [ ] Create `spec-driven-dev-sop/standards/data/data-classification-policy.md`
  - Four classification tiers with definitions:
    - Public: freely shareable, no harm if disclosed
    - Internal: organizational use only, not for external sharing
    - Confidential: limited distribution, business or personal impact if disclosed
    - Restricted: highly sensitive, regulatory or severe personal impact if disclosed
  - Handling rules per tier:
    - Storage: encryption required at Confidential and above
    - Transmission: TLS required at Internal and above, mTLS at Restricted
    - Logging: Confidential fields masked, Restricted fields never logged
    - Access control: explicit allowlist at Confidential and above
  - Classification decision tree (flowchart format)
  - Examples of data in each tier (generic, not project-specific)
  - Review trigger: any new data field or model must be classified before deployment
- [ ] Create `spec-driven-dev-sop/standards/data/data-retention-policy.md`
  - Minimum retention periods by general data type:
    - Operational records (transactions, events): minimum 24 months
    - Audit and compliance records: minimum 36 months
    - Security logs: minimum 12 months
    - User-generated content: per product requirements and regulatory requirements `[CUSTOMIZE]`
    - Temporary or cache data: maximum 30 days unless business need documented
  - PII-specific retention limits (must not retain longer than necessary for stated purpose)
  - Backup requirements: daily backups, minimum 30-day retention, quarterly restore test
  - Deletion verification: deleted data must be confirmed removed from backups within
    one retention cycle
- [ ] Create `spec-driven-dev-sop/standards/data/pii-field-registry-template.md`
  - Purpose: enumerate every field that contains personal data so it can be protected
  - Table columns: Field Name | Model/Table | Classification | Log Rule | API Exposure Rule
    | Encryption Required | Retention Limit
  - Pre-populated examples: email address, display name, IP address, phone number
  - Review trigger: any new model or field added that stores user-identifiable information
  - Integration with logging-requirements.md (masking rules must be implemented in logging)

---

## Phase 11 — Standards: Branching and Release

- [ ] Create `spec-driven-dev-sop/standards/branching-and-release/branching-strategy.md`
  - Trunk-based development: `main` is the trunk, always deployable
  - No direct push to `main` — all changes via pull request
  - Branch naming conventions:
    - Feature work: `feature/<ticket-id>-<short-description>`
    - Bug fixes: `fix/<ticket-id>-<short-description>`
    - Hotfixes: `hotfix/<issue-description>`
    - Release stabilization: `release/<major.minor>` only when needed
  - Merge rules: required checks must pass, at least one approval, squash merge default
  - Tagging policy: semantic versioning, tags correspond to signed release artifacts,
    release notes required for every tag
  - Branch hygiene: delete branches after merge, no long-lived feature branches
- [ ] Create `spec-driven-dev-sop/standards/branching-and-release/repo-standards.md`
  - Standard repository structure:
    - `docs/` — all documentation artifacts (product, design, requirements, security)
    - `api/` — OpenAPI specs and JSON Schema contracts
    - `src/` or `services/` — application source code `[CUSTOMIZE per stack]`
    - `infra/` — infrastructure as code (Terraform, Bicep, etc.)
    - `tests/` — cross-service or acceptance tests
    - `scripts/` — CLI scripts and automation
    - `.github/` or CI config — pipeline definitions
  - CODEOWNERS requirements: security-sensitive paths require security owner review
  - Change hygiene:
    - Architecture-impacting changes reference an ADR before merge
    - Public contract changes require compatibility review
    - Feature changes update telemetry mapping before merge

---

## Phase 12 — Infrastructure: Tagging and Naming

- [ ] Create `spec-driven-dev-sop/infrastructure/tagging/tagging-policy.md`
  - Required tags on every cloud resource:
    - `project` — matches repository name, lowercase, hyphens
    - `environment` — enum: `dev`, `staging`, `prod` (no freeform values)
    - `owner` — team name or owner email
    - `cost-center` — for billing attribution and chargebacks
    - `managed-by` — enum: `terraform`, `bicep`, `pulumi`, `manual`
  - Recommended tags:
    - `version` — application version deployed to this resource
    - `created-at` — ISO date the resource was first created
    - `data-classification` — highest classification of data the resource handles
  - Enforcement: tags enforced at plan/apply time via policy module, not advisory warnings
  - Tag value conventions: lowercase, hyphens not underscores, max 63 characters
  - Non-compliance consequence: pipeline fails, resource not created or updated
- [ ] Create `spec-driven-dev-sop/infrastructure/tagging/naming-conventions.md`
  - Standard pattern: `{project}-{environment}-{service-or-resource-type}`
  - Resource-specific conventions:
    - Resource groups: `{project}-{environment}-rg`
    - Container app environments: `{project}-{environment}-cae`
    - Container apps: `{project}-{environment}-{service}`
    - Databases: `{project}-{environment}-db`
    - Key Vaults: `{project}-{environment}-kv`
    - Log Analytics: `{project}-{environment}-law`
    - Alert rules: `{project}-{environment}-{service}-{condition}`
  - Why consistent naming enables log correlation: the full chain from resource name
    to log query to alert rule to runbook depends on predictable names
  - Character limit reference by common resource type
- [ ] Create `spec-driven-dev-sop/infrastructure/tagging/tagging_policy.tf`
  - Reusable Terraform module that enforces required tags
  - Input variables for all required tag values
  - Local validation that all required tags are non-empty
  - Lifecycle precondition that fails with a clear error message if tags are missing
  - Output: tag map that downstream modules pass to every resource's `tags` argument
  - Usage example with all required inputs shown

---

## Phase 13 — Infrastructure: Terraform

- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/terraform-standards.md`
  - Module boundary rules:
    - Each logical infrastructure unit gets its own module (database, app runtime, networking)
    - Modules are reusable and parameterized — no hardcoded project names inside modules
    - Use modules from this repo's `modules/` directory before reaching for public registries
  - State management:
    - Remote state backend required from day one — never local state on shared projects
    - State backend configured before any resources created
    - State locking enabled (DynamoDB for S3 backend, storage account lock for Azure)
  - Workspace strategy:
    - Recommended: separate state files per environment (dev.tfstate, staging.tfstate, prod.tfstate)
    - Workspace alternative documented with tradeoffs
  - Provider version pinning: exact version required (`= 3.x.x` not `>= 3.x`)
  - Required files in every module: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`
  - `terraform fmt` and `terraform validate` required as CI pipeline steps
  - `terraform plan` output reviewed for unexpected drift before any apply
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/outputs-conventions.md`
  - Every module must expose: `resource_id`, `resource_name`
  - Modules with connection endpoints expose: `endpoint` or `connection_string`
  - All outputs have a `description` field explaining their purpose
  - Sensitive outputs (passwords, keys) marked with `sensitive = true`
  - Outputs consumed by other modules use the module output reference pattern
    (`module.database.resource_id`) not hardcoded IDs
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/base-resource-group/main.tf`
  - Resource group with all required tags via tagging_policy module
  - Log Analytics Workspace (non-optional, created alongside every resource group)
  - Budget alert at configurable threshold with email notification
  - Outputs: resource_group_name, resource_group_id, log_analytics_workspace_id,
    log_analytics_workspace_key
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/base-resource-group/variables.tf`
  - All required tag values as input variables with descriptions
  - Budget threshold variable with sensible default
  - Budget notification email variable
  - Location variable
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/base-resource-group/outputs.tf`
  - resource_group_name, resource_group_id, log_analytics_workspace_id,
    log_analytics_workspace_key (sensitive)
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/base-resource-group/versions.tf`
  - Terraform and provider version constraints
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/container-app-env/main.tf`
  - Container Apps Environment with Log Analytics integration
  - Diagnostic settings sending logs to Log Analytics workspace
  - Tags inherited from tagging_policy module
  - Internal-only ingress by default, external opt-in
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/container-app-env/variables.tf`
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/container-app-env/outputs.tf`
  - container_app_environment_id, container_app_environment_name, default_domain
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/container-app-env/versions.tf`
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/postgres-flexible/main.tf`
  - PostgreSQL Flexible Server (Azure) or equivalent managed database resource
  - Backup retention policy (minimum 7 days, configurable)
  - Geo-redundant backup for production environments
  - Encryption at rest enabled
  - Private endpoint (no public network access by default)
  - Diagnostic settings to Log Analytics
  - Tags inherited from tagging_policy module
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/postgres-flexible/variables.tf`
  - sku_name, storage_mb, backup_retention_days, geo_redundant_backup, admin_username
  - administrator_password marked sensitive
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/postgres-flexible/outputs.tf`
  - server_id, server_name, fqdn, connection_string (sensitive)
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/postgres-flexible/versions.tf`
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/key-vault/main.tf`
  - Key Vault with RBAC authorization model (not access policies)
  - Soft delete enabled and non-configurable (enforced via lifecycle)
  - Purge protection enabled and non-configurable (enforced via lifecycle)
  - Diagnostic settings to Log Analytics
  - Tags inherited from tagging_policy module
  - Network rules: default deny, explicit allowlist
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/key-vault/variables.tf`
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/key-vault/outputs.tf`
  - key_vault_id, key_vault_name, key_vault_uri
- [ ] Create `spec-driven-dev-sop/infrastructure/terraform/modules/key-vault/versions.tf`

---

## Phase 14 — Infrastructure: Observability and Security

- [ ] Create `spec-driven-dev-sop/infrastructure/observability/required-resources.md`
  - Non-optional from day one — these must exist before any application is deployed:
    - Log Analytics Workspace (one per project, not shared across unrelated projects)
    - Application Insights or equivalent APM (with sampling rate defined)
    - Diagnostic settings enabled on every cloud resource that supports them
    - Budget alert before spend reaches 80% of monthly limit
  - Why Log Analytics must not be shared across unrelated projects (blast radius, cost allocation)
  - How to verify observability is complete before any production deployment
  - Runbook link requirement: every alert rule must include a link to its runbook
- [ ] Create `spec-driven-dev-sop/infrastructure/observability/traceability-chain.md`
  - The complete chain every project must implement:
    1. PR merge triggers CI pipeline
    2. CI pipeline builds container image tagged with git SHA and version
    3. Image pushed to registry tagged with environment label
    4. Deployment targets container with revision named after the git SHA
    5. Running service emits structured logs including correlation_id and service version
    6. Log Analytics ingests logs queryable by correlation_id and revision
    7. Alert fires on anomaly condition
    8. Alert links to runbook that links to the log query
    9. Log query identifies the exact revision that caused the issue
    10. Git SHA in revision name links back to the exact PR and code change
  - How to implement each link in the chain
  - What breaks if any link is missing and why it matters
- [ ] Create `spec-driven-dev-sop/infrastructure/observability/alert-baseline.tf`
  - Terraform resources for baseline alert rules:
    - Service health alert: HTTP 5xx rate above threshold sustained over 5 minutes
    - Cost anomaly alert: budget threshold breach
    - Auth failure spike: authentication failure rate 5× baseline over 10 minutes
    - Background job stale: no successful job completion within 2× expected interval
  - All alerts parameterized (thresholds as variables)
  - All alerts include action group for notification
  - All alerts include description pointing to runbook location
- [ ] Create `spec-driven-dev-sop/infrastructure/observability/drift-detection-pipeline.md`
  - Required CI step: `terraform plan` runs on every PR targeting infrastructure paths
  - Output: plan stored as PR comment, reviewed before any merge
  - Scheduled drift detection: `terraform plan` runs on a schedule (daily recommended)
    against live environments; alerts if plan shows unexpected changes
  - Notification channel for drift alerts `[CUSTOMIZE]`
  - Drift response SLA: unexpected drift investigated within 24 hours
- [ ] Create `spec-driven-dev-sop/infrastructure/security/network-isolation-requirements.md`
  - Requirements by environment tier:
    - Development: less restrictive, public endpoints acceptable for developer velocity
    - Staging: mirrors production isolation requirements
    - Production: databases and internal services private by default, no public access
  - Private endpoint requirements: databases and key vaults in production must use
    private endpoints, not public network access
  - Allowed public exposure in production: API endpoints only (with auth), health check endpoints
  - VNet integration requirements for compute resources in production
- [ ] Create `spec-driven-dev-sop/infrastructure/security/encryption-requirements.md`
  - Encryption at rest:
    - All storage resources encrypted at rest (platform-managed keys minimum)
    - Confidential-classified data: customer-managed keys required in production
    - Application-level encryption (e.g. Fernet) required when storing third-party credentials
      in a relational database
  - Encryption in transit:
    - TLS 1.2 minimum on all connections; TLS 1.3 preferred
    - Internal service-to-service traffic: TLS required in staging and production
  - Key management:
    - Encryption keys stored in Key Vault, not in application config or source code
    - Key rotation schedule: annually for data-at-rest keys, 90 days for signing keys
- [ ] Create `spec-driven-dev-sop/infrastructure/security/secret-management-policy.md`
  - Non-negotiable rules:
    - No secrets in source control under any circumstances (use pre-commit hooks to enforce)
    - No secrets in environment variables in staging or production environments
    - All secrets stored in a managed secret provider (Key Vault, AWS Secrets Manager, etc.)
    - Managed identity / workload identity preferred over client secrets wherever supported
    - Client secrets used only when managed identity is not supported by the target service
  - Secret rotation requirements by type:
    - Database passwords: rotate every 90 days
    - API keys and client secrets: rotate every 90 days or on team member departure
    - Signing keys: rotate every 90 days
    - Webhook secrets: rotate every 180 days
  - Emergency rotation procedure: how to rotate a secret suspected of being compromised
- [ ] Create `spec-driven-dev-sop/infrastructure/security/credential-encryption-pattern.md`
  - When to use application-level encryption vs Key Vault references:
    - Use application-level encryption when credentials are stored in a relational database
      and need to be retrieved at runtime by the application
    - Use Key Vault references when the platform supports direct injection at runtime
  - Application-level encryption pattern:
    - Use a well-established symmetric encryption library (Fernet, AES-GCM)
    - Derive encryption key from application master secret, never hardcode
    - Encrypt before insert, decrypt after fetch — never store plaintext
    - Never return encrypted or plaintext credential fields in API responses
    - Never log credential fields at any log level (not even DEBUG)
  - Key rotation procedure for application-level encryption:
    - Re-encrypt all stored credentials with the new key
    - Update the master secret in the managed secret provider
    - Verify all services can decrypt successfully before removing old key

---

## Phase 15 — Checklists

- [ ] Create `spec-driven-dev-sop/checklists/SRS-document-checklist.md`
  - Every item phrased as a verifiable boolean (yes/no, not "somewhat")
  - Items:
    - All functional requirements have unique IDs in the FR-XXX format
    - Every functional requirement is a testable statement of system behavior
    - All non-functional requirements have measurable success criteria
    - Every assumption is explicitly stated and reviewed by a stakeholder
    - Every constraint is documented with its source (regulatory, technical, organizational)
    - Traceability links from SRS requirements to PRD goals exist for every requirement
    - Security requirements reference the threat model
    - Operational requirements reference the telemetry requirements document
- [ ] Create `spec-driven-dev-sop/checklists/implementation-readiness-checklist.md`
  - Items:
    - User story has a testable acceptance criteria for every scenario
    - API and data contracts are reviewed and approved (no implementation-first schemas)
    - UX artifact exists for every user-facing behavior change
    - Telemetry requirements defined for this feature before any code written
    - Security impact assessed and documented
    - Test approach identified (which layers, what data, what failure paths)
    - All Definition of Ready criteria met
    - Rollback impact assessed (can this be reverted without a migration?)
- [ ] Create `spec-driven-dev-sop/checklists/security-gate-checklist.md`
  - Items:
    - Threat model impact reviewed for this change
    - Secure coding standards applied (see secure-coding-standards.md)
    - Authentication check present on every new or modified protected endpoint
    - Authorization check appropriate for the data being accessed or modified
    - Input validation present at all new entry points
    - Secrets handling validated (no new secrets in source, env vars, or logs)
    - Security tests written and passing for auth paths
    - Exceptions register updated if any standard is temporarily bypassed
- [ ] Create `spec-driven-dev-sop/checklists/testing-plan-checklist.md`
  - Items:
    - Unit tests cover all core domain logic branches
    - Integration tests cover all new API endpoints and database operations
    - Contract tests validate all new or modified JSON Schema and OpenAPI specs
    - Security tests cover token validation, permission enforcement, invalid input rejection
    - Observability tests verify required log fields are emitted
    - Acceptance tests cover the primary happy path end to end
    - Regression strategy documented (what existing tests cover the changed area)
    - All tests pass in CI with no skips unexplained
- [ ] Create `spec-driven-dev-sop/checklists/release-readiness-checklist.md`
  - Items:
    - All CI quality gates passed (lint, type check, test, security scan, contract validation)
    - Security scans passed or approved exceptions documented in exceptions register
    - Runbooks reviewed and updated for any changed behavior
    - Rollback procedure verified (tested, not just documented)
    - Release notes written including contract changes, policy changes, operational impact
    - Stakeholder communication sent or scheduled
    - Monitoring alerts confirmed active for this release's scope
    - On-call team briefed if release introduces operational risk
- [ ] Create `spec-driven-dev-sop/checklists/documentation-quality-checklist.md`
  - Items:
    - Metadata header present with all required fields and correct values
    - Scope, assumptions, and constraints explicitly stated (not implied)
    - All requirements use measurable language (no "fast", "reliable", "scalable" without metrics)
    - Artifacts link to related contracts, ADRs, and diagrams where applicable
    - All Mermaid diagrams follow mermaid-standards.md conventions
    - Document version number updated when content changes
    - `[CUSTOMIZE]` sections are filled in (no template placeholders remain in a finalized doc)
- [ ] Create `spec-driven-dev-sop/checklists/infrastructure-launch-checklist.md`
  - Items:
    - All required tags applied to every resource (verified via `terraform plan` output)
    - Log Analytics Workspace created and all resource diagnostic settings wired to it
    - Application Insights or APM configured with sampling rate defined
    - Budget alert configured and notification verified
    - Key Vault created; no secrets stored in environment variables in staging/production
    - Private endpoints configured for databases and key vaults in production
    - Drift detection pipeline active and alerting on unexpected plan changes
    - All alert rules have runbook links before going live
    - Network isolation verified matches requirements for the environment tier
    - Managed identity used wherever supported (no unnecessary client secrets)
- [ ] Create `spec-driven-dev-sop/checklists/knowledge-capture-checklist.md`
  - Items:
    - Runbook written for every feature or integration that can fail operationally
    - Decision log entry created for every non-obvious choice made during implementation
    - Any patterns discovered that aren't in `knowledge/patterns/` have been documented
    - Any anti-patterns encountered that aren't in `knowledge/anti-patterns/` have been documented
    - Post-release review scheduled within one week of shipping
    - Backport candidates identified and listed for this SOP repo
    - DEPENDENCIES file updated with any new significant library choices and rationale

---

## Phase 16 — Knowledge: Patterns

- [ ] Create `spec-driven-dev-sop/knowledge/patterns/idempotency-pattern.md`
  - Problem: write operations are retried by callers and must not produce duplicate side effects
  - When to use: any endpoint or background job that processes payments, sends notifications,
    creates records, or triggers external actions
  - Implementation:
    - Caller generates a UUID idempotency key and sends it with the request
    - Server checks for existing record with that key before processing
    - On first receipt: process and store result alongside the key
    - On duplicate: return the stored result without reprocessing
    - Row-level locking prevents concurrent duplicate processing
  - Key storage: store key, timestamp, and serialized result; set expiry after retention window
  - Test requirements: verify that submitting twice returns identical response without
    creating duplicate records or triggering duplicate side effects
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/credential-encryption-pattern.md`
  - Problem: third-party API keys and credentials must be stored in a relational database
    but must never be readable in plaintext from logs, API responses, or direct DB queries
  - Implementation: symmetric encryption (e.g. Fernet) with key derived from application secret
  - Encrypt on write, decrypt on read — the application never stores plaintext
  - API layer: never include encrypted or decrypted credential fields in any response body
  - Logging layer: never log credential fields at any level
  - Key rotation: re-encrypt all stored credentials with new key, verify, then retire old key
  - Test requirements: encrypt → store → retrieve → decrypt → verify round-trip; verify field
    does not appear in API response; verify field does not appear in logs
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/sync-cycle-pattern.md`
  - Problem: sync logic is called from multiple entry points (API trigger, worker schedule,
    CLI script) and tends to diverge over time
  - Solution: single authoritative sync module; all callers invoke it, none duplicate the logic
  - Module responsibilities: credential loading, connection setup, per-item sync loop,
    result aggregation, error isolation per item
  - Caller responsibilities: decide when to invoke, pass configuration, log the result
  - Required modes: baseline (snapshot without side effects), delta (detect and apply changes),
    dry-run (report what would change without making changes)
  - Test requirements: test the module directly, not via each caller; callers have thin tests
    verifying they invoke the module with correct arguments
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/contract-first-pattern.md`
  - Problem: implementation-first development produces APIs that are hard to test, version,
    and consume; contracts get retrofitted and don't reflect actual behavior
  - Solution: define JSON Schema and OpenAPI before writing any implementation code
  - Order of operations:
    1. Write JSON Schema for every request and response body
    2. Write OpenAPI spec referencing those schemas
    3. Add CI gate that validates schema files are syntactically valid
    4. Write implementation to match the contract (not the other way around)
    5. Write contract tests that verify the implementation matches the spec
  - Breaking change definition: any change that could cause a valid existing consumer to fail
  - Versioning trigger: any breaking change increments the major version
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/ports-and-adapters-pattern.md`
  - Problem: business logic is coupled to infrastructure (database, HTTP, message queue),
    making it hard to test and hard to replace implementation details
  - Solution: define abstract interfaces (ports) for all external dependencies; provide
    concrete implementations (adapters) that are injected at runtime
  - Structure: domain layer (pure business logic, no imports from infrastructure),
    ports layer (abstract interfaces), adapters layer (concrete implementations),
    application layer (wires them together via dependency injection)
  - Testing benefit: swap real adapters for in-memory or mock adapters in unit tests;
    integration tests use real adapters against real infrastructure
  - Dependency injection: use the framework's DI mechanism (FastAPI Depends, NestJS providers,
    Spring beans) rather than manual wiring
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/audit-append-only-pattern.md`
  - Problem: audit logs that can be modified or deleted are not trustworthy for compliance
    or forensic purposes
  - Rules:
    - Audit table has no UPDATE or DELETE permitted at the application layer
    - Corrections are made by appending a new annotation event, not editing the original
    - Every audit event has: correlation_id, actor_id (specific user, not generic system),
      timestamp (UTC), outcome, and enough context to reconstruct what happened
  - DB-level enforcement options: row-level security policy, trigger that prevents UPDATE/DELETE
  - Actor attribution: the actor must be the actual user identity, not a generic service name
  - Test requirements: verify that a second write with the same correlation_id creates a new
    record rather than updating the existing one
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/worker-subsystem-gating-pattern.md`
  - Problem: a monolithic worker tick loop causes all subsystems to fail together and makes
    it impossible to tune individual subsystem intervals
  - Solution: each subsystem has its own interval, state record, and error isolation
  - State table: subsystem_name (PK), last_run_at, last_status, last_error, run_count
  - Per-subsystem gating: check elapsed time since last_run_at before executing
  - Error isolation: one subsystem throwing an exception does not prevent other subsystems
    from executing in the same tick
  - Enable/disable flags: each subsystem can be disabled independently without redeployment
  - Stale detection: alert if any enabled subsystem has not had a successful run within
    a configurable multiple of its expected interval (typically 2–3×)
- [ ] Create `spec-driven-dev-sop/knowledge/patterns/row-level-locking-pattern.md`
  - Problem: concurrent requests read the same record, both decide to mutate it, and one
    overwrites the other's change without knowing a conflict occurred
  - Solution: pessimistic locking — acquire a row-level lock before reading for update
  - Implementation: `SELECT ... FOR UPDATE` in SQL, `with_for_update()` in SQLAlchemy ORM,
    equivalent in other ORMs
  - Transaction boundary: lock acquired inside a transaction, released on commit or rollback
  - Deadlock prevention: always acquire locks in a consistent order when multiple rows
    are locked in the same transaction
  - When NOT to use: read-heavy operations where contention would be prohibitive;
    use optimistic locking (compare-and-swap) in those cases instead
  - Test requirements: test concurrent access with two threads; verify second thread waits
    and sees the result of the first thread's mutation

---

## Phase 17 — Knowledge: Anti-Patterns

- [ ] Create `spec-driven-dev-sop/knowledge/anti-patterns/avoid-noop-rate-limiter.md`
  - Description: a rate limiter stub or placeholder that accepts all requests without
    throttling — common when rate limiting is "planned for later" and never implemented
  - Why it happens: developer defers real implementation, placeholder passes tests,
    gets forgotten before production
  - Why it matters: no protection against callback flooding, credential stuffing,
    denial of service via legitimate-looking traffic patterns
  - Detection: search for rate limit implementations that always return True/allow
  - Fix: implement real rate limiting from the beginning using a sliding window counter
    with Redis or an in-memory counter; define rate limits per endpoint type before launch
  - Test requirement: verify that exceeding the rate limit returns 429 Too Many Requests
- [ ] Create `spec-driven-dev-sop/knowledge/anti-patterns/avoid-auth-disabled-default.md`
  - Description: an authentication toggle feature flag that defaults to disabled,
    meaning any environment that forgets to set the flag is completely unauthenticated
  - Why it happens: auth is added late, disabled for easier local development,
    default is never changed before shipping to non-local environments
  - Why it matters: any internet-accessible staging or production deployment without the
    flag explicitly set is fully open
  - Fix: auth enabled by default; explicit opt-out for local development only;
    startup validation that refuses to start if the environment is not local and auth is off
  - Test requirement: verify the service rejects requests with no auth token in staging/prod
    configuration; verify it accepts them in local-only configuration
- [ ] Create `spec-driven-dev-sop/knowledge/anti-patterns/avoid-env-var-credentials.md`
  - Description: storing third-party API keys, database passwords, and other credentials
    as plain environment variables in non-local environments
  - Why it happens: env vars are convenient, well-supported by all frameworks, and work fine
    locally; the security implications only become apparent when something leaks
  - Why it matters: environment variables appear in error pages, container introspection,
    CI logs, crash dumps, and anywhere the process environment is exposed
  - Fix: use a managed secret provider (Key Vault, Secrets Manager) with runtime injection
    via managed identity or workload identity wherever the platform supports it;
    env vars acceptable only for non-sensitive configuration in local development
  - Acceptable exception: local development only, never staging or production
- [ ] Create `spec-driven-dev-sop/knowledge/anti-patterns/avoid-exclude-none-partial-updates.md`
  - Description: using `exclude_none=True` (or equivalent) when serializing a partial
    update payload, which silently drops fields the caller explicitly set to null
  - Why it happens: `exclude_none=True` is a common default in tutorials and feels "safe"
    because it avoids sending unnecessary fields
  - Why it matters: if a caller sends `{"field": null}` intending to clear a field,
    the server silently ignores it and the field retains its old value with no error
  - Fix: use `exclude_unset=True` for partial update payloads — this excludes fields the
    caller didn't include at all, but preserves explicitly sent null values
  - Test requirement: verify that sending `{"field": null}` sets the field to null in the
    database and the subsequent GET returns null for that field
- [ ] Create `spec-driven-dev-sop/knowledge/anti-patterns/avoid-generic-actor-attribution.md`
  - Description: recording a generic string like "system", "service", "email-action-user",
    or a service account name as the actor in audit events for user-initiated actions
  - Why it happens: auth context is not threaded through to the audit layer; it's easier
    to use a static string than to resolve the actual user identity
  - Why it matters: audit trails are unusable for compliance, dispute resolution, or
    forensic investigation when the actor is not the actual person who took the action
  - Fix: thread the authenticated user identity (user ID, email, or subject claim) from
    the auth layer through to every audit event; if identity is unavailable, record why
    (e.g. "system-initiated" with a reason) rather than a misleading generic string
  - Test requirement: verify that a user action records the user's actual identifier
    in the audit event actor field
- [ ] Create `spec-driven-dev-sop/knowledge/anti-patterns/avoid-test-data-in-production.md`
  - Description: seed data, fixture data, or demo data enabled by default in all environments,
    meaning test records with predictable IDs and known tokens exist in production
  - Why it happens: developers enable seeding for convenience during development and
    the flag never gets explicitly disabled for other environments
  - Why it matters: predictable test data is a reconnaissance aid for attackers;
    known action tokens in production are a security vulnerability
  - Fix: seed fixtures disabled by default; startup validation checks the environment
    and refuses to seed if not in a designated development environment;
    separate migration seeds (required schema data) from fixture seeds (test data)
  - Test requirement: verify that the seeding function is not callable in production
    configuration without an explicit override

---

## Phase 18 — Knowledge: Runbooks and Post-Incident

- [ ] Create `spec-driven-dev-sop/knowledge/runbooks/runbook-template.md`
  - Required sections:
    - **Trigger:** what alert fires or what symptom a user reports to indicate this runbook applies
    - **Severity:** SEV-1, SEV-2, or SEV-3 per the incident severity model
    - **Triage steps:** numbered, executable steps in order; each step produces a clear
      signal (log query, metric check, health endpoint response)
    - **Escalation path:** when to escalate, who to contact, how
    - **Resolution steps:** numbered steps to resolve the issue
    - **Resolution verification:** how to confirm the issue is resolved (not just "it seems fixed")
    - **Post-incident link:** pointer to the post-incident template for follow-up
  - Instructions: write triage steps as if for someone who has never seen this system before
  - Requirement: every feature that can fail operationally needs a runbook before it ships
- [ ] Create `spec-driven-dev-sop/knowledge/runbooks/runbook-external-integration-failure.md`
  - Starter runbook for when a third-party API or external service becomes unavailable
  - Trigger: integration call failure rate spike, timeout spike, auth error spike
  - Triage: check integration status page, check credentials validity, check network path
  - Common causes and resolution steps for each
  - Circuit breaker and fallback behavior documentation placeholder
- [ ] Create `spec-driven-dev-sop/knowledge/runbooks/runbook-database-connectivity.md`
  - Starter runbook for database connection or query failures
  - Trigger: DB error rate spike, connection pool exhaustion, slow query alerts
  - Triage: check connection count, identify long-running queries, check disk and CPU
  - Immediate mitigation: restart affected service, kill blocking queries (with approval)
  - Resolution: connection leak fix, pool tuning, query optimization
- [ ] Create `spec-driven-dev-sop/knowledge/runbooks/runbook-authentication-failure-spike.md`
  - Starter runbook for authentication failure rate spikes
  - Trigger: auth failure count exceeds 5× baseline over 10 minutes
  - Triage: distinguish between credential stuffing, expired secrets, and misconfiguration
  - Response steps for each root cause category
  - Escalation trigger for confirmed attack vs operational error
- [ ] Create `spec-driven-dev-sop/knowledge/post-incident/post-incident-template.md`
  - Required sections:
    - Incident summary (one paragraph, who was affected, for how long, severity)
    - Timeline (UTC timestamps, what happened, who noticed, what was done)
    - Impact assessment (users affected, data affected, revenue impact if known)
    - Root cause (the specific technical or process failure that caused the incident)
    - Contributing factors (conditions that made the root cause possible or worse)
    - What went well (detection speed, response, communication, tooling)
    - What went poorly (gaps in detection, response delays, communication failures)
    - Corrective actions (specific, assigned to a person, with a due date — not vague)
    - Lessons learned (what the team now knows that they didn't before)
  - Deadline: draft completed within 5 business days of incident resolution
  - Distribution: shared with all stakeholders, stored in repo under `docs/incidents/`

---

## Phase 19 — Knowledge: Decision Log and Claude-Specific

- [ ] Create `spec-driven-dev-sop/knowledge/decision-log/decision-log-template.md`
  - Lightweight format for decisions that don't warrant a full ADR:
    - Date, author, context (one paragraph), decision (one sentence),
      alternatives considered (bulleted list), tradeoffs accepted, outcome
  - When to use a decision log vs a full ADR:
    - Decision log: library selection, default value choices, naming conventions,
      configuration parameter values, anything reversible without a migration
    - Full ADR: system architecture, data persistence strategy, auth approach,
      communication patterns, anything that affects other teams or external contracts
  - Requirement: one decision log entry per non-obvious decision made during implementation
- [ ] Create `spec-driven-dev-sop/knowledge/decision-log/DEPENDENCIES-template.md`
  - Table columns: Dependency | Version | Purpose | Why Chosen | Alternatives Considered
    | Known Limitations | Last Reviewed
  - Instructions: populate for every direct dependency that is not a de facto standard
  - Review trigger: any dependency approaching end of support or with a known CVE
  - Review cadence: full review quarterly during dependency management policy cycle
- [ ] Create `spec-driven-dev-sop/knowledge/claude-specific/prompt-patterns.md`
  - Implementation plan checkbox syntax:
    - `- [ ]` at the start of every step Claude Code should execute
    - Each step begins with an imperative verb (Create, Implement, Run, Verify, Write)
    - Verification steps include the exact command and expected output
    - Commit instructions at the end of each section with a specific commit message
  - Directive patterns that improve reliability:
    - `"REQUIRED: use superpowers:executing-plans"` for multi-step plans
    - `"REQUIRED: read SKILL.md before using any skill"`
    - `"Do not create placeholder content — generate substantive, immediately usable artifacts"`
    - `"Commit after each phase is complete"`
  - Spec structure patterns that produce better output:
    - Lead with context (what and why) before constraints (how)
    - State the quality bar explicitly at the top of every prompt
    - Use `[CUSTOMIZE]` to mark sections Claude Code should leave for the human
    - Phase-gated prompts prevent context overload in long tasks
  - Failure recovery patterns:
    - "Continue from Phase N — previous phases are committed" for session resumption
    - "Verify all previous checklist items before proceeding" for quality checkpoints
- [ ] Create `spec-driven-dev-sop/knowledge/claude-specific/failure-modes-and-corrections.md`
  - Failure: generating thin placeholder content instead of substantive documents
    - Trigger: output contains phrases like "add your X here" or generic boilerplate
    - Correction: add explicit quality bar to prompt with a concrete test
      ("would a senior engineer be able to use this tomorrow without asking anyone?")
  - Failure: skipping SKILL.md before using a skill
    - Trigger: output from skill doesn't match expected format
    - Correction: always add "REQUIRED: read SKILL.md before invoking any skill" to prompts
      that involve skill usage
  - Failure: losing track of progress in long implementation plans
    - Trigger: Claude Code re-does completed steps or skips ahead
    - Correction: verify with `git log --oneline` after each phase; use phase-gated prompts
      rather than one massive prompt
  - Failure: generating broad scope output that leaves half the artifacts unfinished
    - Trigger: some files are detailed and others have one-line placeholder content
    - Correction: reduce scope per session; complete each phase before starting the next;
      verify file count and spot-check three files before declaring a phase done
  - Failure: using project-specific examples that don't generalize
    - Trigger: template output contains references to a specific company, product, or domain
    - Correction: write prompts that explicitly say "project-agnostic, no specific company names"
- [ ] Create `spec-driven-dev-sop/knowledge/claude-specific/skill-effectiveness-log.md`
  - Purpose: track which skills produce reliable output and which need more scaffolding
  - Table columns: Skill Name | Task Type | Reliability (High/Medium/Low) | Notes
    | Last Validated | Recommended Prompt Additions
  - Starter entries: docx, pptx, xlsx, pdf, frontend-design, threat-modeler, doc-coauthoring
  - Update instructions: update this log whenever a skill produces unexpected output
    or when a prompt pattern significantly improves skill output
- [ ] Create `spec-driven-dev-sop/knowledge/claude-specific/backport-protocol.md`
  - Trigger: run this protocol after every post-release review
  - Step 1: list every decision made during implementation that differs from SOP templates
    → create a decision log entry for each
  - Step 2: list every pattern used that is not in `knowledge/patterns/`
    → write a pattern doc for each reusable one
  - Step 3: list every anti-pattern encountered that is not in `knowledge/anti-patterns/`
    → write an anti-pattern doc for each
  - Step 4: list every prompt pattern that worked better than existing documented patterns
    → update `claude-specific/prompt-patterns.md`
  - Step 5: list every template section that needed significant rework after customization
    → update the template so the next project doesn't need the same rework
  - Step 6: open a PR against this SOP repo with all updates, version bump in CHANGELOG.md
  - PR checklist for backport contributions:
    - New documents follow the metadata header format
    - Patterns and anti-patterns are technology-agnostic (no project-specific references)
    - Templates include `[CUSTOMIZE]` markers on all project-specific sections
    - CHANGELOG.md updated with a summary of changes

---

## Phase 20 — Skills Directory

> Create SKILL.md files for each skill. Each SKILL.md should include:
> trigger conditions (when Claude Code should invoke this skill), input requirements,
> output format and quality expectations, step-by-step usage instructions, and
> a quality checklist Claude Code should verify before considering the skill output complete.

- [ ] Create `spec-driven-dev-sop/skills/public/docx/SKILL.md`
  - Trigger: any request to create, read, edit, or produce a `.docx` Word document
  - Includes guidance on formatting, tables of contents, headings, page numbers
- [ ] Create `spec-driven-dev-sop/skills/public/pptx/SKILL.md`
  - Trigger: any mention of slides, deck, presentation, or `.pptx` file
  - Includes guidance on layout, speaker notes, slide structure
- [ ] Create `spec-driven-dev-sop/skills/public/xlsx/SKILL.md`
  - Trigger: any request involving spreadsheets, `.xlsx`, `.csv` manipulation or creation
- [ ] Create `spec-driven-dev-sop/skills/public/pdf/SKILL.md`
  - Trigger: any mention of PDF creation, reading, merging, splitting, or form filling
- [ ] Create `spec-driven-dev-sop/skills/public/frontend-design/SKILL.md`
  - Trigger: any request for web components, UI pages, dashboards, or visual artifacts
  - Quality guidance: production-grade output, no generic AI aesthetics,
    accessible color contrast, responsive layout
- [ ] Create `spec-driven-dev-sop/skills/public/product-self-knowledge/SKILL.md`
  - Trigger: any response that would include specific facts about the org's own products,
    APIs, pricing, or capabilities
  - Purpose: consult this before answering to prevent hallucination on internal details
- [ ] Create `spec-driven-dev-sop/skills/domain/threat-modeler/SKILL.md`
  - Trigger: threat modeling, security assessment, attack surface analysis, STRIDE mention
  - Inputs: system architecture description, component list, trust boundaries
  - Outputs: ABD, ADD, APD, unified threat model, threat register workbook, report
  - Quality checklist: all trust boundaries covered, all external integrations modeled,
    all auth surfaces included, severity scores justified
- [ ] Create `spec-driven-dev-sop/skills/domain/doc-coauthoring/SKILL.md`
  - Trigger: requests to write documentation, proposals, specs, or decision docs
  - Structured co-authoring workflow: context transfer → draft → review → verify
- [ ] Create `spec-driven-dev-sop/skills/domain/srs-generator/SKILL.md`
  - Trigger: "generate SRS", "write requirements", after PRD is approved
  - Input: completed PRD template
  - Output: SRS with FR-XXX requirement IDs, measurable NFRs, traceability links
  - Quality checklist: every PRD goal has at least one SRS requirement, all NFRs measurable,
    no requirements without IDs
- [ ] Create `spec-driven-dev-sop/skills/domain/uml-generator/SKILL.md`
  - Trigger: "generate UML", "create diagrams", after SDD is complete
  - Input: completed SDD
  - Output: use case, class, sequence, state, activity, data flow, architecture overview
    diagrams as Mermaid syntax
  - Mermaid standards enforcement: double-quote special chars, `<br>` not `\n`,
    explicit direction, stable node IDs
- [ ] Create `spec-driven-dev-sop/skills/domain/openapi-linter/SKILL.md`
  - Trigger: "validate OpenAPI", "review API spec", or when openapi-starter.yaml is modified
  - Checks: standard error envelope present, pagination envelope present, correlation ID
    header defined, security schemes defined, all paths versioned, 201 for creates not 200,
    no inline schemas (use $ref), all operations have operationId
- [ ] Create `spec-driven-dev-sop/skills/domain/terraform-reviewer/SKILL.md`
  - Trigger: any IaC file created or modified, or "review terraform"
  - Checks: required tags present, provider versions pinned, remote state configured,
    no hardcoded resource names, diagnostic settings wired, no public access without justification,
    managed identity used where supported, outputs documented
- [ ] Create `spec-driven-dev-sop/skills/domain/runbook-generator/SKILL.md`
  - Trigger: "write a runbook", new feature shipping, release readiness checklist gate
  - Input: feature description, telemetry requirements for the feature, known failure modes
  - Output: populated runbook following the runbook-template.md structure
  - Quality checklist: trigger condition specific enough to distinguish from other runbooks,
    triage steps executable without prior knowledge, resolution verification step present
- [ ] Create `spec-driven-dev-sop/skills/domain/post-release-reviewer/SKILL.md`
  - Trigger: after any implementation plan is completed, before closing out a project phase
  - Input: completed implementation artifacts, any noted decisions or surprises during build
  - Output: draft decision log entries, list of patterns worth adding to knowledge/patterns/,
    list of anti-patterns worth adding to knowledge/anti-patterns/, draft lessons learned
  - This skill feeds the backport-protocol.md process
- [ ] Create `spec-driven-dev-sop/skills/meta/skill-creator/SKILL.md`
  - Trigger: "create a skill", "improve a skill", "evaluate skill performance"
  - Covers: writing SKILL.md files, running evals, measuring output consistency
- [ ] Create `spec-driven-dev-sop/skills/meta/brand-guidelines/SKILL.md`
  - Trigger: any artifact that should reflect organizational visual identity
  - Covers: applying colors, typography, and logo usage to generated documents

---

## Phase 21 — UML Templates

- [ ] Create `spec-driven-dev-sop/uml/use-case-diagram-template.mmd`
  - Mermaid flowchart LR showing personas and interactions
  - Placeholder actors: Primary User, Admin User, External System
  - Placeholder use cases covering: create, read, update, delete, configure, monitor
  - `[CUSTOMIZE]` comment blocks explaining what to replace
  - Follows all mermaid-standards.md rules
- [ ] Create `spec-driven-dev-sop/uml/class-diagram-template.mmd`
  - Mermaid classDiagram with generic core domain entities
  - Entities: Entity (the primary domain object), Policy, AuditEvent, User
  - Relationships with cardinality labels
  - `[CUSTOMIZE]` comments on every entity and attribute
- [ ] Create `spec-driven-dev-sop/uml/sequence-diagram-template.mmd`
  - Mermaid sequenceDiagram for the primary write-path operation
  - Participants: Client, API, Service, Repository, Database
  - Shows: request validation, auth check, business logic, persistence, audit, response
  - `[CUSTOMIZE]` comments on each step
- [ ] Create `spec-driven-dev-sop/uml/state-diagram-template.mmd`
  - Mermaid stateDiagram-v2 for a generic entity lifecycle
  - States: PENDING, ACTIVE, SUSPENDED, COMPLETED, CANCELED
  - Transitions with trigger labels
  - `[CUSTOMIZE]` comments on states and transitions
- [ ] Create `spec-driven-dev-sop/uml/activity-diagram-template.mmd`
  - Mermaid flowchart TD showing a generic business process
  - Includes: trigger, happy path, decision node, error path, completion
  - `[CUSTOMIZE]` comments throughout
- [ ] Create `spec-driven-dev-sop/uml/data-flow-diagram-template.mmd`
  - Mermaid flowchart LR showing data sources, processing, and destinations
  - External systems, internal services, and data stores as labeled nodes
  - `[CUSTOMIZE]` comments on every node and edge
- [ ] Create `spec-driven-dev-sop/uml/architecture-overview-template.mmd`
  - Mermaid flowchart TB showing layered system architecture
  - Zones: External / Untrusted, Edge / API, Application, Data, Observability
  - Trust boundary annotations
  - `[CUSTOMIZE]` comments on every component

---

## Phase 22 — Onboarding Templates

- [ ] Create `spec-driven-dev-sop/onboarding/developer-onboarding-template.md`
  - Metadata header
  - Prerequisites table: tool, minimum version, installation link `[CUSTOMIZE]`
  - One-time setup steps (numbered, executable) `[CUSTOMIZE]`
  - Run with Docker section (recommended approach) `[CUSTOMIZE]`
  - Run without Docker section (optional, for specific use cases) `[CUSTOMIZE]`
  - Local runtime defaults table: service, port, URL `[CUSTOMIZE]`
  - Port override instructions
  - Day-to-day commands: the canonical set of `make` or script commands `[CUSTOMIZE]`
  - Common failure signatures table:
    - Column 1: Error message or symptom (exact text where possible)
    - Column 2: Most likely cause
    - Column 3: Resolution steps
    - `[CUSTOMIZE]` — pre-populate with 5–10 most common local setup failures
  - Troubleshooting flow: ordered steps when something is broken
  - Auth boundary note if applicable `[CUSTOMIZE]`
  - First contribution checklist
- [ ] Create `spec-driven-dev-sop/onboarding/ops-onboarding-template.md`
  - Metadata header
  - Core responsibilities `[CUSTOMIZE]`
  - Operational setup steps: dashboards, alerts, backup validation, runbook access `[CUSTOMIZE]`
  - Key monitoring surfaces table: surface, what to watch, alert threshold `[CUSTOMIZE]`
  - Day-2 operations schedule: daily, weekly, monthly, quarterly activities
  - Escalation contacts and channels `[CUSTOMIZE]`
- [ ] Create `spec-driven-dev-sop/onboarding/reviewer-onboarding-template.md`
  - Metadata header
  - Reviewer expectations: what reviewing means, what it does not mean
  - Required review steps referencing the review rubric and PR checklist
  - Key review artifacts with paths: review rubric, PR checklist, secure coding standards,
    testing plan
  - Common review pitfalls: approving without checking security, skipping contract review
    when endpoints change, missing ADR reference for architecture changes

---

## Phase 23 — Final Verification

- [ ] Verify every file has a metadata header: title, owner, author, status, version,
  last_updated, purpose
- [ ] Verify every template has `[CUSTOMIZE]` markers on all project-specific sections
- [ ] Verify every checklist item is a testable boolean gate (no aspirational language)
- [ ] Verify `new-project-protocol.md` references every template in the correct order
  and includes a decision tree for required vs optional templates by project type
- [ ] Verify `CLAUDE.md` explains how to navigate the repo, when to read which files,
  and how to invoke skills
- [ ] Verify every directory under `skills/` has a SKILL.md
- [ ] Verify all Mermaid diagrams in `uml/` follow all rules in `mermaid-standards.md`
- [ ] Verify all four Terraform modules have `main.tf`, `variables.tf`, `outputs.tf`,
  and `versions.tf`
- [ ] Verify no document contains references to any specific company, product name,
  or project that would make it non-generic
- [ ] Spot-check quality: pick one template from each of these categories and verify it
  meets the quality bar — could a senior engineer use it tomorrow on a real project?
  - One project foundation template (PRD, SRS, or SDD)
  - One standards document (coding, security, or observability)
  - One knowledge pattern
  - One infrastructure Terraform module
- [ ] Create `spec-driven-dev-sop/VERSION` containing `0.1.0` and today's date
- [ ] Final commit: `feat: initial scaffold of spec-driven-dev-sop v0.1.0`

---

## Phase 24 — Templates: SLO and Error Budget

- [ ] Create `spec-driven-dev-sop/templates/slo/slo-definition-template.md`
  - Metadata header
  - Instructions: SLO targets must be defined and approved before system design begins,
    not after the first incident; these targets drive architectural decisions
  - Service inventory table: list every service component that needs an SLO `[CUSTOMIZE]`
  - Per-service SLO definition block:
    - Availability SLO: target percentage (e.g. 99.9%), measurement window (rolling 30 days),
      what counts as "available" (specific health check endpoint or response code criteria)
    - Latency SLO: P50, P95, P99 targets in milliseconds, measurement window,
      which endpoints are included (all, or a defined subset of critical paths)
    - Error Rate SLO: acceptable error rate percentage, error classification
      (what counts as an error vs expected behavior)
    - Throughput SLO (if applicable): minimum requests per second the system must sustain
  - Error budget calculation:
    - Formula: Error Budget = (1 - SLO target) × measurement window in minutes
    - Example worked calculation for a 99.9% availability SLO over 30 days = 43.2 minutes
    - Error budget tracking: how remaining budget is measured and surfaced
  - Error budget policy — required policy decisions before go-live:
    - At 50% budget consumed: trigger engineering review, no new feature deployments
      without explicit approval
    - At 75% budget consumed: freeze all non-critical deployments, initiate reliability sprint
    - At 100% budget consumed (budget exhausted): all discretionary feature work halts,
      full engineering focus on reliability until budget partially recovers
    - Budget reset policy: does the budget reset monthly, or is it a rolling window?
  - Burn rate alerting thresholds:
    - Fast burn alert: consuming budget at a rate that would exhaust it in 1 hour
    - Slow burn alert: consuming budget at a rate that would exhaust it in 3 days
    - Alert channels and escalation path per burn rate severity
  - SLO review cadence: review targets quarterly; adjust based on observed reliability
    and business feedback; record all target changes with rationale in the decision log
  - `[CUSTOMIZE]` sections: service names, specific target percentages, measurement windows,
    error budget policy thresholds, escalation contacts

- [ ] Create `spec-driven-dev-sop/templates/slo/error-budget-policy.md`
  - Metadata header
  - Purpose: make error budget policy a first-class governance artifact, not a vague intention
  - Error budget owner: who is accountable for the budget (engineering lead, product lead,
    or shared) — must be named, not a generic role `[CUSTOMIZE]`
  - Budget consumption tracking: how the team monitors current budget consumption
    (dashboard link, metric name, alert rule) `[CUSTOMIZE]`
  - Policy enforcement: who has authority to override the deployment freeze when budget
    is critically low, and what approval process is required
  - Incident attribution: how incidents are attributed to budget consumption
    (manual entry, automated from incident duration and impact scope)
  - Exemptions: what types of work are exempt from the deployment freeze (security patches,
    data loss prevention, compliance-mandated changes)
  - Recovery definition: what consumption rate must be sustained before the freeze lifts
  - Reporting: monthly error budget report format, audience, and distribution

---

## Phase 25 — Standards: Database Migration

- [ ] Create `spec-driven-dev-sop/standards/data/database-migration-standards.md`
  - Metadata header
  - Core philosophy: migrations are the highest-risk operation in a deployment;
    a bad migration can corrupt data or cause downtime that takes hours to recover from;
    every migration decision must be deliberate and reviewed

  - **Pre-market (pre-production launch) migration behavior:**
    - During pre-market development, destructive migrations are acceptable:
      rename columns, drop tables, restructure schemas freely
    - No backwards-compatibility requirement — old code and new code do not need to coexist
    - Seed data and test fixtures may be dropped and rebuilt with each migration
    - Migration rollback is done by dropping and recreating the database in development
    - Speed is the priority; safety patterns are good practice but not required gates
    - Exception: if the pre-market system has real user data (beta users, pilot customers),
      apply the post-market standards immediately regardless of product launch status

  - **Post-market (production data exists) migration behavior — non-negotiable rules:**
    - Rule 1 — Never rename a column in a single step. Add the new column, backfill it,
      deploy code that reads from both, then drop the old column in a later release.
      A rename is always three separate migrations across two deployments.
    - Rule 2 — Never add a NOT NULL column without a default. Adding a NOT NULL column
      with no default requires a full table rewrite on most engines. Add the column as
      nullable first, backfill a value, then add the NOT NULL constraint in a later migration.
    - Rule 3 — Never drop a column, table, or index in the same migration that removes
      the code referencing it. Deploy the code change first (ignoring the column),
      then drop the column in a subsequent migration after the deployment is stable.
    - Rule 4 — All migrations must be backwards-compatible across at least one deployment cycle.
      The old version of the application must be able to run against the new schema
      without errors. This enables zero-downtime deployments and safe rollbacks.
    - Rule 5 — Never perform a migration that requires a full table lock on a large table
      during peak traffic without a maintenance window. Use lock-free migration techniques
      (concurrent index creation, online schema change tools) for tables > 1 million rows.
    - Rule 6 — Every migration must have a documented rollback procedure. If a migration
      cannot be rolled back (e.g. data was deleted), this must be explicitly approved
      and documented before the migration runs.
    - Rule 7 — Data deletion migrations require a two-phase approach: soft delete first
      (mark records as deleted, stop all writes), verify no code references the data,
      then hard delete in a subsequent release after a defined retention window.

  - Migration file requirements (all environments):
    - Unique sequential identifier (timestamp or sequential integer)
    - Descriptive name explaining what the migration does and why
    - Both `upgrade` and `downgrade` functions (even if downgrade raises NotImplemented
      with an explanation, it must be present)
    - No application logic in migrations — schema changes only; data backfills in
      separate scripts or idempotent data migration files
    - No external service calls in migrations (no API calls, no email sends)

  - CI gates:
    - Migrations run against a clean schema on every PR to catch syntax errors
    - Migrations run against a schema at the previous release version to validate
      backwards compatibility
    - Migration rollback tested (downgrade then upgrade) on every PR
    - Large table migrations flagged automatically (table size check before migration runs)

  - Production migration procedure:
    - All migrations reviewed by a second engineer before production execution
    - Dry run against a production-scale dataset (staging with production data volume)
    - Backup taken immediately before migration runs
    - Monitoring dashboards open during migration execution
    - Rollback decision authority designated before migration begins
    - Post-migration verification steps documented and executed

  - Testing requirements:
    - Unit tests verify migration upgrades and downgrades cleanly
    - Integration tests verify application behavior against the migrated schema
    - Data integrity assertions run post-migration to verify expected row counts and
      constraint compliance

---

## Phase 26 — Standards: Feature Flags

- [ ] Create `spec-driven-dev-sop/standards/coding/feature-flag-standards.md`
  - Metadata header
  - Purpose: feature flags are a deployment safety tool and a product experimentation tool;
    without standards they accumulate as permanent technical debt and become a reliability risk

  - When to use a feature flag:
    - Incomplete features being merged to trunk (trunk-based development)
    - Gradual rollouts where a rollback must be instant (circuit breaker)
    - A/B tests or experiments with defined end dates
    - Operational toggles for behavior that may need to be disabled under load
    - Kill switches for third-party integrations that may need to be bypassed

  - When NOT to use a feature flag:
    - As a permanent configuration mechanism (use environment variables or database config)
    - To hide technical debt indefinitely
    - To replace a proper deployment strategy

  - Flag naming convention:
    - Format: `{scope}_{feature_description}_{flag_type}`
    - Scope: `ops` (operational), `exp` (experiment), `release` (release gate)
    - Example: `ops_payment_gateway_enabled`, `exp_new_checkout_flow`, `release_v2_api`
    - All lowercase, underscores only, no special characters

  - Flag lifecycle — every flag must progress through these stages:
    - **Created:** flag defined with a mandatory retirement date set at creation time
    - **Rollout:** flag enabled for a percentage of traffic or specific environments
    - **Full rollout:** flag enabled for all traffic; code still conditioned on the flag
    - **Retired:** flag removed from code and flagging system; behavior is permanent

  - Mandatory retirement date:
    - Release flags: retire within 30 days of full rollout or at the next release, whichever comes first
    - Experiment flags: retire within 90 days of creation (experiment must conclude)
    - Operational kill switches: no automatic retirement; reviewed quarterly; retired
      when the risk they guard against is resolved

  - CI enforcement:
    - Flag age check: CI fails if any release or experiment flag is older than its
      maximum age without being retired
    - Flag inventory: automated report of all active flags with age and owner
    - Code search: CI warns when a flag key appears in code but not in the flag registry

  - Flag registry: every flag must be registered with:
    - Flag key (matches code usage exactly)
    - Flag type (release / experiment / operational)
    - Owner (team or individual)
    - Created date
    - Retirement date (mandatory)
    - Description of what behavior the flag controls
    - Rollout status

  - Testing requirements:
    - Tests must cover both flag-on and flag-off code paths
    - Integration tests run with flags in their default-off state
    - A separate test suite or CI job validates flag-on behavior

  - Retirement procedure:
    - Remove all code conditioned on the flag (not just the flag check — remove dead paths)
    - Remove the flag from the registry
    - Deploy and verify the now-permanent behavior
    - PR description includes the flag key being retired so it can be searched in history

---

## Phase 27 — Templates: API Deprecation and Sunset Policy

- [ ] Create `spec-driven-dev-sop/templates/api/deprecation-and-sunset-policy.md`
  - Metadata header
  - Purpose: every API that is versioned will eventually need old versions removed;
    without a formal policy, deprecated endpoints exist indefinitely and become
    an unquantified liability

  - Deprecation vs sunset distinction:
    - **Deprecation:** the endpoint or version still works but is officially unsupported;
      consumers are notified and given a migration path
    - **Sunset:** the endpoint or version is permanently removed and returns 410 Gone

  - Minimum support window by version type:
    - Minor version deprecation: minimum 3 months of support after deprecation announcement
    - Major version deprecation: minimum 12 months of support after deprecation announcement
    - Individual endpoint deprecation: minimum 6 months after deprecation announcement
    - `[CUSTOMIZE]` — adjust windows based on consumer SLAs and contract obligations

  - Required deprecation signals in API responses:
    - `Deprecation` header: RFC 8594 format, contains the deprecation date as an HTTP date
    - `Sunset` header: RFC 8594 format, contains the planned removal date as an HTTP date
    - `Link` header: points to migration documentation (`rel="successor-version"` or `rel="deprecation"`)
    - Example header set for a deprecated endpoint:
      ```
      Deprecation: Sat, 01 Jan 2026 00:00:00 GMT
      Sunset: Tue, 01 Jul 2026 00:00:00 GMT
      Link: <https://docs.example.com/migrate-v1-to-v2>; rel="successor-version"
      ```

  - Consumer notification requirements:
    - Email or changelog notification to all known API consumers at deprecation announcement
    - Second notification at 60 days before sunset
    - Final notification at 30 days before sunset
    - Notification must include: what is being removed, what replaces it, migration guide link,
      exact sunset date, and contact for questions

  - Usage monitoring before sunset:
    - Monitor traffic to deprecated endpoints; do not sunset while active traffic exists
    - Define "active" threshold: any consumer with > N requests per day in the 30 days
      before the planned sunset date
    - If active traffic exists at the sunset date, extend sunset by 30 days and re-notify

  - Sunset execution:
    - Return `410 Gone` with a body containing: error_code, message explaining the removal,
      link to migration guide, and contact information
    - Maintain `410 Gone` responses for a minimum of 6 months after sunset
      (do not reuse the path for something else during this window)
    - Log all `410 Gone` responses to identify consumers who missed the sunset

  - `[CUSTOMIZE]` — specific version currently deprecated, sunset dates, migration guide URLs

---

## Phase 28 — Templates: Third-Party Vendor and Integration Risk

- [ ] Create `spec-driven-dev-sop/templates/vendor/vendor-integration-risk-assessment.md`
  - Metadata header
  - Purpose: every third-party dependency is a risk vector — for availability, security,
    data compliance, and cost; this assessment must be completed before any integration
    is built, not after it becomes load-bearing

  - Vendor identification:
    - Vendor name and product/service being integrated
    - Vendor's primary support contact and account manager `[CUSTOMIZE]`
    - Assessment date and assessor `[CUSTOMIZE]`

  - Data access assessment:
    - What data does this vendor access, store, or process on our behalf?
    - Does any of this data include PII, financial data, or regulated data?
    - What data classification tier applies to the data shared with this vendor?
    - Where does the vendor store our data (region, country)?
    - Does vendor data residency comply with our regulatory obligations?
    - Does the vendor sub-process our data to fourth parties, and if so, who?

  - Security posture:
    - Does the vendor provide a SOC 2 Type II report or equivalent certification?
      If yes, what is the report date and coverage period?
    - Does the vendor disclose their security practices and incident response policy?
    - Has the vendor had a publicly disclosed breach in the last 3 years?
      If yes, describe and assess relevance to our use case.
    - What authentication does the vendor use for API access (OAuth2, API key, mTLS)?
    - Does the vendor support IP allowlisting or other network-level restrictions?

  - Availability and reliability:
    - Does the vendor publish an SLA? What is the guaranteed uptime?
    - Does the vendor publish a public status page?
    - What is our application's behavior when the vendor is unavailable?
      (Degrade gracefully, queue requests, fail fast, or hard fail?)
    - Have we implemented a circuit breaker for this integration?
    - What is the maximum acceptable outage duration for this vendor before our SLO is impacted?

  - Cost and commercial risk:
    - What is the pricing model (per-request, per-seat, tiered)?
    - What are the rate limits and overage costs?
    - Is there a contractual minimum commitment?
    - What is the cost projection at 10×, 100×, and 1000× current usage?
    - Are there usage caps that would cause our service to fail if reached?

  - Exit strategy:
    - What would migration away from this vendor require in terms of engineering effort?
    - Is our integration encapsulated behind an abstraction layer (adapter pattern)?
      If yes, how long would a migration take? If no, document the coupling.
    - Are there viable alternative vendors if this one is discontinued or acquired?
    - Is any vendor-specific data format or schema used that would require transformation?

  - Contractual review:
    - Has legal reviewed the vendor's terms of service and data processing agreement (DPA)?
    - Are the vendor's liability limits acceptable given the criticality of the integration?
    - Does the vendor's contract include a data deletion or return guarantee on termination?

  - Risk rating and decision:
    - Overall risk rating: Low / Medium / High / Critical
    - Decision: Approved / Approved with conditions / Rejected
    - Conditions or mitigations required before integration goes to production `[CUSTOMIZE]`
    - Review date: vendor risk assessments reviewed annually or on any material change

---

## Phase 29 — Standards: Accessibility

- [ ] Create `spec-driven-dev-sop/standards/coding/accessibility-requirements.md`
  - Metadata header
  - Baseline standard: WCAG 2.1 Level AA is the minimum for all user interfaces
    produced by or for this organization; this is both a legal obligation in most
    jurisdictions and an ethical requirement; it is not optional

  - Scope: applies to all web interfaces, mobile applications, and any other digital
    product that a human user interacts with directly; does not apply to internal
    developer tooling, CLI tools, or machine-to-machine APIs

  - Automated testing requirements (run in CI on every PR):
    - Axe-core or equivalent integrated into the component test suite
    - Lighthouse accessibility audit with a minimum score of 90 required to pass CI
    - Pa11y or similar for full-page automated checks on key user flows
    - Zero automatically detectable WCAG AA violations permitted to merge
    - Note: automated tools catch approximately 30–40% of accessibility issues;
      automated passing does not mean accessible — manual testing is also required

  - Manual testing requirements (required before any feature ships to production):
    - Keyboard-only navigation: all interactive elements reachable and operable without a mouse
    - Screen reader testing: primary user flows tested with at least one screen reader
      (NVDA + Firefox on Windows, VoiceOver + Safari on macOS/iOS, TalkBack on Android)
    - Zoom testing: all content readable and functional at 200% browser zoom
    - Focus management: focus is always visible and moves predictably during interactions
    - Forms: all form fields have associated labels; all errors are programmatically associated
      with their field; required fields are identified without relying on color alone

  - Color and visual requirements:
    - Color contrast: minimum 4.5:1 ratio for normal text, 3:1 for large text (18pt+ or 14pt+ bold)
    - Color must not be the only means of conveying information (errors, status, required fields)
    - No content that flashes more than 3 times per second
    - All non-decorative images have descriptive alt text; decorative images have empty alt (`alt=""`)

  - Interactive component requirements:
    - All interactive elements have visible focus indicators (not browser default only —
      custom focus styles must meet 3:1 contrast ratio against adjacent colors)
    - All functionality available via mouse is also available via keyboard
    - Modals and dialogs trap focus appropriately and return focus on close
    - Auto-playing media has a mechanism to pause, stop, or mute
    - Timeout warnings give users at least 20 seconds to extend their session

  - Content requirements:
    - Page language declared in the HTML `lang` attribute
    - Page titles are descriptive and unique across the application
    - Heading hierarchy is logical and not skipped (h1 → h2 → h3, never h1 → h3)
    - Error messages are specific and describe how to correct the problem
    - Link text is descriptive in context (not "click here" or "read more")

  - Release gate:
    - Accessibility review is a required gate in the release readiness checklist
    - Any known accessibility failures must be documented with a remediation timeline
      before release; known WCAG AA failures with no remediation plan block release

  - Ongoing responsibilities:
    - Accessibility review included in code review for any PR touching UI components
    - New component library components tested for accessibility before publishing to the library
    - Quarterly accessibility audit of the full application by a designated reviewer
    - Any user-reported accessibility issue triaged within 5 business days

---

## Phase 30 — Standards: Cost Management and FinOps

- [ ] Create `spec-driven-dev-sop/standards/infrastructure/finops-standards.md`
  - Metadata header
  - Philosophy: cost is a non-functional requirement, not an afterthought; unknown costs
    at scale are a delivery risk equal to unknown performance; cost visibility must be
    built into the system from day one, not added after the first billing shock

  - Cost tagging requirements:
    - Every cloud resource must carry the required tags from tagging-policy.md
    - The `cost-center` tag is how billing is attributed to teams and products
    - The `environment` tag is how production costs are separated from development costs
    - Untagged resources should be treated as a compliance violation, not a minor issue;
      implement automated alerting when untagged resources are created

  - Cost visibility requirements — must be operational before any production traffic:
    - Per-environment cost dashboard showing daily and monthly spend by service
    - Budget alerts at 80% and 100% of monthly approved budget
    - Cost anomaly detection enabled (cloud-native or third-party tool)
    - Cost-per-transaction or cost-per-user metric defined for the primary workload
      and tracked as a key operational metric alongside latency and error rate

  - Pre-deployment cost estimation:
    - Any infrastructure change must include a cost impact estimate in the PR description
    - Any resource costing more than `[CUSTOMIZE: threshold, e.g. $500/month]` requires
      approval from an engineering lead before provisioning
    - Cost projections at 10×, 100×, and 1000× current load must be documented
      before the architecture is finalized; cost-at-scale surprises are a design failure

  - Cost review cadence:
    - Weekly: automated cost anomaly report reviewed by on-call engineer
    - Monthly: cost review meeting attended by engineering and product leads;
      top 5 cost drivers reviewed; optimization opportunities identified
    - Quarterly: full rightsizing review — identify over-provisioned resources,
      unused reservations, and idle services

  - Rightsizing and optimization:
    - All compute resources reviewed for rightsizing 30 days after production launch
    - Reserved capacity or committed use discounts evaluated quarterly for any resource
      running continuously for more than 3 months
    - Unused or idle resources (< 5% utilization over 7 days) flagged for review weekly
    - Data transfer costs monitored separately; architecture reviewed if transfer costs
      exceed 20% of total infrastructure spend

  - Development environment cost controls:
    - Development and staging environments shut down automatically outside business hours
      unless a specific exception is approved
    - Development environment costs tracked against a separate budget with the same
      alert thresholds as production (smaller dollar amounts, same percentage rules)
    - Long-running development resources require justification after 30 days

  - Cost responsibility:
    - Every service has a designated cost owner responsible for monitoring and optimization `[CUSTOMIZE]`
    - Cost ownership is part of the on-call rotation responsibilities
    - Unexpected cost spikes are treated as incidents with the same response process

---

## Phase 31 — Templates: Compliance and Regulatory

- [ ] Create `spec-driven-dev-sop/templates/compliance/compliance-assessment.md`
  - Metadata header
  - Purpose: determine which regulations apply to this project and what they require
    before the system is designed; retrofitting compliance controls onto an existing
    system is significantly more expensive than building them in from the start

  - Assessment instructions: answer every question in this template before the SRS is finalized;
    if the answer to any question is "we don't know," that is a blocker until resolved;
    engage legal counsel for any regulation where the applicability is uncertain

  - Geographic scope:
    - In which countries or regions will this system operate or serve users?
    - In which countries or regions will data be stored or processed?
    - Are there any restrictions on cross-border data transfer for data this system handles?

  - Data type assessment:
    - Does this system collect, store, or process personal data of individuals in the EU or UK?
      → GDPR and/or UK GDPR likely applies
    - Does this system collect, store, or process personal data of California residents?
      → CCPA/CPRA likely applies
    - Does this system handle protected health information (PHI) for US individuals?
      → HIPAA likely applies
    - Does this system handle payment card data (card numbers, CVVs, expiry dates)?
      → PCI-DSS likely applies
    - Does this system handle financial data regulated by banking or securities regulators?
      → Consult legal for applicable regulations
    - Does this system serve government agencies or handle government data?
      → FedRAMP or equivalent may apply; consult legal

  - Per-applicable-regulation requirements block (repeat for each regulation that applies):
    - Regulation name and applicable version or tier
    - Key obligations this system must satisfy
    - Required technical controls (encryption, access logging, retention limits, deletion)
    - Required organizational controls (DPA, BAA, privacy notices, consent mechanisms)
    - Audit and evidence requirements (what must be logged, retained, and producible)
    - Right-to-erasure or data subject rights requirements and implementation approach
    - Incident notification obligations (timeline, content, authority notification)
    - Third-party processor requirements (vendor contracts, sub-processor lists)
    - Certification or attestation requirements (SOC 2, ISO 27001, etc.)

  - Compliance implementation checklist:
    - [ ] Legal review completed and sign-off obtained
    - [ ] Required contracts in place (DPA, BAA, sub-processor agreements)
    - [ ] Privacy notices or consent mechanisms implemented where required
    - [ ] Data subject rights workflows implemented (access, deletion, portability)
    - [ ] Required audit logging in place and retention period confirmed
    - [ ] Data retention and deletion policy implemented and tested
    - [ ] Incident response procedure includes regulatory notification obligations
    - [ ] Third-party vendors assessed for compliance with applicable regulations
    - [ ] Staff training completed for any regulation requiring it

  - Review cadence:
    - Compliance assessment reviewed annually or when the system's data handling changes materially
    - Regulation landscape reviewed annually (regulations change; new ones emerge)
    - `[CUSTOMIZE]` — designate a compliance owner and review schedule

---

## Phase 32 — Standards: Chaos Engineering and Game Days

- [ ] Create `spec-driven-dev-sop/standards/operations/chaos-engineering-standards.md`
  - Metadata header
  - Philosophy: if you have not deliberately failed your system and observed its behavior,
    you do not know how it actually fails; game days and chaos experiments are the only
    way to validate that resilience engineering works as designed; they are not optional
    for any system with an SLO commitment

  - When chaos engineering is required:
    - Any service with a production SLO must have a game day before the SLO goes live
    - Any major architecture change (new dependency, new data store, new deployment model)
      must be validated with targeted chaos experiments before production rollout
    - Any service that has not had a game day in 6 months must be scheduled for one
    - Post-incident: any failure mode discovered in a real incident must be added to
      the game day catalog and reproduced in a controlled environment

  - Game day types and when to use each:
    - **Tabletop exercise:** team walks through a failure scenario on paper without
      actually injecting faults; used for new systems, high-risk scenarios, or when
      production injection is not yet safe; minimum 90 minutes
    - **Staging chaos experiment:** fault injection against the staging environment
      with real load simulation; used to validate resilience before production rollout;
      no user impact
    - **Production chaos experiment:** controlled, scoped fault injection against
      production with real traffic; only conducted by teams with mature observability
      and established runbooks; requires explicit approval and a designated abort criteria

  - Pre-experiment requirements (all types):
    - Experiment hypothesis written before the experiment begins:
      "We believe that when [failure condition], the system will [expected behavior],
      and we will observe [specific metric or log pattern] as evidence"
    - Steady state defined: what does normal look like for each key metric before the experiment
    - Blast radius scoped: who is affected and what is the maximum acceptable impact
    - Abort criteria defined: what observation triggers an immediate experiment halt
    - Rollback procedure documented and tested
    - On-call team briefed; incident response ready to engage

  - Required experiment catalog — every production service must cover at minimum:
    - **Dependency failure:** primary external dependency becomes unavailable;
      expected behavior: degrade gracefully, serve cached data or reduced functionality,
      NOT cascade failure
    - **Database failure:** primary database becomes unreachable for 60 seconds;
      expected behavior: application queues writes or rejects new requests cleanly,
      NOT corrupt data or crash
    - **Slow dependency:** primary external dependency responds at 10× normal latency;
      expected behavior: timeout triggers correctly, circuit breaker opens,
      NOT unbounded latency propagating to users
    - **Resource exhaustion:** CPU or memory at 90% of limit for 5 minutes;
      expected behavior: autoscaling triggers or load shedding activates,
      NOT crash or data corruption
    - **Single instance failure:** one pod, container, or node becomes unavailable;
      expected behavior: traffic reroutes automatically, NO user-visible downtime
    - **Network partition:** service cannot reach its secret store or config source;
      expected behavior: service continues on cached config, NOT crash on startup

  - Game day execution procedure:
    - Designate a game day commander (different from on-call) responsible for running
      the experiment and making abort decisions
    - Start time: business hours only (except for teams with 24/7 on-call coverage)
    - Duration: no experiment runs longer than 4 hours; if not concluded, abort and reschedule
    - Observation period: equal to the experiment duration after faults are removed,
      to verify full recovery
    - Live documentation: notes taken throughout on what was observed vs expected

  - Post-game-day requirements:
    - Written report within 48 hours covering: what was tested, hypothesis vs actual outcome,
      metrics observed, gaps discovered, action items with owners and due dates
    - Any gap discovered (behavior that differed from the hypothesis) is treated as a finding
      with the same triage priority as a medium-severity bug
    - Game day catalog updated with the new experiment results
    - Runbooks updated to reflect any new failure mode understanding

  - Game day catalog format (maintain per service):
    - Experiment ID and name
    - Last run date
    - Hypothesis
    - Actual outcome
    - Open findings
    - Next scheduled date

  - Safety guardrails — these apply to all production experiments without exception:
    - Never inject faults affecting more than 10% of production traffic without explicit
      senior engineering and product approval
    - Always have a manual abort mechanism ready before the experiment starts
    - Never run a production experiment during peak traffic hours `[CUSTOMIZE]`
    - Never run a production experiment within 72 hours of a major deployment
    - Financial transactions, data deletion, and authentication systems are excluded from
      automated fault injection without explicit approval from engineering leadership

---

## Phase 33 — Final Verification for Addendum Items

- [ ] Verify all addendum documents have complete metadata headers
- [ ] Verify `spec-driven-dev-sop/checklists/implementation-readiness-checklist.md` has been
  updated to include:
  - [ ] SLO targets defined and approved (for any service with a production commitment)
  - [ ] Compliance assessment completed and legal sign-off obtained
  - [ ] Accessibility requirements reviewed for any UI-bearing feature
  - [ ] Feature flag registered with retirement date if this feature uses a flag
- [ ] Verify `spec-driven-dev-sop/checklists/release-readiness-checklist.md` has been
  updated to include:
  - [ ] Error budget policy in place and team briefed before first production deployment
  - [ ] First game day scheduled (for any service with an SLO)
  - [ ] Vendor risk assessments complete for all third-party integrations in this release
  - [ ] Cost projection reviewed and budget alert confirmed active
  - [ ] Accessibility gate passed (automated CI clean, manual screen reader test complete)
  - [ ] Deprecated API endpoints carrying correct Deprecation and Sunset headers
- [ ] Verify `spec-driven-dev-sop/new-project-protocol.md` references the new templates
  in the decision matrix section with appropriate conditional triggers:
  - SLO template: required for any service with users or a business SLA
  - Database migration standards: required before first migration is written
  - Feature flag standards: required before first feature flag is created
  - Deprecation policy: required before any versioned API is published externally
  - Vendor risk assessment: required before any third-party integration is built
  - Accessibility requirements: required for any project with a UI
  - FinOps standards: required before production infrastructure is provisioned
  - Compliance assessment: required before any data handling is implemented
  - Chaos engineering standards: required before SLO go-live
- [ ] Commit addendum additions:
  `git add -A && git commit -m "feat: add SLO, migration, flags, deprecation, vendor, a11y, finops, compliance, and chaos engineering standards"`

---

## Quality Bar

Every document in this repo must pass this test before the bootstrap is considered complete:

> A senior engineer on a brand new project should be able to pick up any template, fill in
> the `[CUSTOMIZE]` sections, and produce a real, reviewable artifact within one hour —
> without asking anyone questions and without needing to restructure the document.

If any file fails this test, it needs more substance before the bootstrap is done.