---
title: "Coding Standards"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the baseline coding practices that apply to all services, libraries,
  and tools in the organization. These standards ensure consistency, readability,
  maintainability, and auditability across every codebase regardless of language
  or framework.
---

# Coding Standards

> **Scope:** All production services, shared libraries, internal tools, and scripts
> committed to version control. These rules apply regardless of programming language
> unless a language-specific addendum explicitly overrides a section.

---

## 1. General Rules

### 1.1 Type Annotations on Public Functions

Every public function, method, or exported symbol **must** include explicit type
annotations for all parameters and the return value. This applies at a minimum to:

- All exported / public module functions.
- All class methods that are part of the public API (i.e., not prefixed with `_`
  or marked private by the language's convention).
- All callback signatures passed across module boundaries.

**Rationale:** Explicit types serve as machine-verifiable documentation, catch
misuse at compile time (or static analysis time), and make code review faster.

```python
# Good
def calculate_invoice_total(line_items: list[LineItem], tax_rate: Decimal) -> Decimal:
    ...

# Bad — reviewer cannot verify correctness without reading the body
def calculate_invoice_total(line_items, tax_rate):
    ...
```

```typescript
// Good
export function calculateInvoiceTotal(lineItems: LineItem[], taxRate: number): number {
  ...
}

// Bad
export function calculateInvoiceTotal(lineItems: any, taxRate: any) {
  ...
}
```

### 1.2 Module Header Docstrings

Every source file that contains business logic or shared utilities **must** begin
with a header docstring containing:

| Field       | Description                                            |
|-------------|--------------------------------------------------------|
| Author      | Name or team responsible for the module                |
| Purpose     | One to three sentences describing what this module does |
| Created     | Date the module was first committed                    |
| Modified    | Date of the last substantive change                    |

```python
"""
Author:  Payments Team
Purpose: Calculates tax-inclusive totals for invoices, applying jurisdiction-
         specific tax rules. Used by the billing service and the admin dashboard.
Created: 2025-09-14
Modified: 2026-01-20
"""
```

```typescript
/**
 * @author Payments Team
 * @purpose Calculates tax-inclusive totals for invoices, applying jurisdiction-
 *          specific tax rules. Used by the billing service and the admin dashboard.
 * @created 2025-09-14
 * @modified 2026-01-20
 */
```

### 1.3 Inline Comments for Complex Logic

Any block of code that meets one or more of the following criteria **must** have
an inline comment explaining **why** the code exists, not what it does:

- Non-obvious business rules (e.g., regulatory rounding logic).
- Performance optimizations that sacrifice readability.
- Workarounds for known bugs in dependencies.
- Conditional branches based on external system behavior.
- Any use of bitwise operations, concurrency primitives, or pointer arithmetic.

```python
# Stripe requires amounts in the smallest currency unit (cents for USD).
# We multiply by 100 here rather than at the boundary because the tax
# calculation must operate on cent-precision values to avoid rounding drift.
amount_cents = int(amount * 100)
```

### 1.4 Structured Logging

All runtime logging **must** use structured logging (JSON or key-value format).
Plain `print()` or `console.log()` statements are prohibited in production code.

Every log entry **must** include the fields defined in
[logging-requirements.md](./logging-requirements.md). Refer to that document
for the complete field specification, level guidelines, and safety rules.

### 1.5 Contract Tests for Public Interfaces

Every public interface — defined as any API endpoint, shared library function, event
schema, or message contract consumed by another service or team — **must** have at
least one contract test that verifies:

- The shape of the input accepted.
- The shape of the output produced.
- The error contract for invalid inputs.

Contract tests run in CI on every pull request. Breaking a contract test without a
corresponding version bump and migration plan is a release blocker.

### 1.6 No Hidden Side Effects

Functions and methods **must not** produce side effects that are not evident from
their name and signature. Specifically:

- A function named `get_*` or `find_*` must not modify state.
- A function that writes to a database, sends a message, or calls an external
  service must make that clear in its name (e.g., `save_`, `publish_`, `notify_`).
- Constructors and initializers must not perform I/O. Use explicit factory methods
  or initialization functions for operations that can fail.

### 1.7 Prefer Explicit Dependencies

Every module must declare its dependencies explicitly rather than relying on global
state, ambient singletons, or implicit imports.

- Use constructor injection, function parameters, or a dependency injection
  container — never module-level mutable globals.
- Configuration values must be read from a typed config object passed at
  initialization, not accessed directly from environment variables deep in
  business logic.
- Database connections, HTTP clients, and loggers are dependencies and must be
  injected or provided through a factory.

### 1.8 Deterministic Behavior

Functions that perform computation (as opposed to I/O) **must** be deterministic:
the same input must always produce the same output.

- Do not depend on the system clock inside pure computation functions. Pass
  timestamps as parameters.
- Do not depend on random number generation inside business logic. Accept a
  seed or pre-generated value as input.
- Sort collections before comparing or serializing them to avoid order-dependent
  behavior.

---

## 2. Code Documentation Requirements

### 2.1 Documentation Philosophy

**Err on the side of over-documentation.** Comments are cheap; debugging
under-documented code is expensive. The target audience for comments is a
developer who has never seen this module and needs to fix a production incident
at 2 AM.

### 2.2 Function Documentation

Every function — public or private — **must** include documentation covering:

| Element      | Description                                                    |
|--------------|----------------------------------------------------------------|
| What         | A one-sentence summary of what the function does               |
| Parameters   | Each parameter: name, type, purpose, valid ranges or formats   |
| Return value | What is returned on success; what is returned on partial success |
| Exceptions   | Every exception the function may raise directly (not transitive) |
| Side effects | Any state changes, I/O, or messages produced                   |

```python
def revoke_api_key(
    key_id: str,
    actor_id: str,
    reason: str,
    *,
    notify: bool = True,
) -> RevocationResult:
    """Permanently revoke an API key and record the revocation in the audit log.

    Args:
        key_id: The unique identifier of the API key to revoke. Must be a valid
            UUID v4 string. Raises ValueError if the format is invalid.
        actor_id: The user or service account performing the revocation. Used for
            audit trail attribution.
        reason: A human-readable explanation for why the key is being revoked.
            Stored in the audit log and displayed in the admin dashboard.
        notify: If True (default), send a notification to the key owner via the
            configured notification channel.

    Returns:
        RevocationResult with status=SUCCESS if the key was revoked, or
        status=ALREADY_REVOKED if the key was previously revoked (idempotent).

    Raises:
        KeyNotFoundError: If no API key exists with the given key_id.
        AuthorizationError: If the actor does not have the `keys:revoke` permission.
        NotificationError: If notify=True and the notification delivery fails.
            The key is still revoked in this case; only the notification is lost.
    """
```

### 2.3 Class Documentation

Every class **must** include documentation covering:

| Element      | Description                                                    |
|--------------|----------------------------------------------------------------|
| Purpose      | What this class represents and when to use it                  |
| Invariants   | Conditions that are always true for a valid instance           |
| Ownership    | What resources this class owns and its lifecycle expectations  |
| Thread safety | Whether instances can be shared across threads/tasks          |

```python
class InvoiceCalculator:
    """Calculates tax-inclusive totals for invoices.

    Invariants:
        - tax_rate is always a non-negative Decimal.
        - currency is a valid ISO 4217 currency code.
        - Once constructed, the calculator is immutable and safe for concurrent use.

    Ownership:
        - Does not own any external resources.
        - The tax_rules dependency is borrowed (not owned); the caller must ensure
          it outlives this calculator.

    Thread safety:
        - Immutable after construction; safe to share across threads.
    """
```

---

## 3. Style and Tooling

> **[CUSTOMIZE]** Replace the table below with the specific linting, formatting,
> and static analysis tools used in your project. Add one row per tool.

| Tool                  | Purpose                | Config file          | CI enforced? |
|-----------------------|------------------------|----------------------|:------------:|
| `[CUSTOMIZE]`        | Linter                 | `[CUSTOMIZE]`       | Yes          |
| `[CUSTOMIZE]`        | Formatter              | `[CUSTOMIZE]`       | Yes          |
| `[CUSTOMIZE]`        | Type checker           | `[CUSTOMIZE]`       | Yes          |
| `[CUSTOMIZE]`        | Security scanner       | `[CUSTOMIZE]`       | Yes          |
| `[CUSTOMIZE]`        | Import sorter          | `[CUSTOMIZE]`       | Yes          |

### 3.1 Formatting Rules

- **[CUSTOMIZE]** Maximum line length: `[CUSTOMIZE]` characters.
- **[CUSTOMIZE]** Indentation: `[CUSTOMIZE]` spaces (no tabs).
- **[CUSTOMIZE]** Trailing commas: `[CUSTOMIZE]` (always / ES5 / never).
- **[CUSTOMIZE]** Quote style: `[CUSTOMIZE]` (single / double).
- All formatting is enforced by the formatter. Manual formatting overrides are
  prohibited except where the formatter cannot produce a readable result, in which
  case a `// fmt:off` / `// fmt:on` block with a justification comment is required.

### 3.2 Linting Rules

- Zero lint warnings in CI. Warnings are treated as errors in the CI pipeline.
- Lint rule overrides (`// eslint-disable`, `# noqa`, `#[allow(...)]`) require a
  comment explaining why the rule does not apply.
- New lint suppressions in pull requests must be explicitly approved by a reviewer.

### 3.3 Pre-commit Hooks

All repositories **must** use pre-commit hooks that run at minimum:

1. Formatter check (fail if files would be reformatted).
2. Lint check.
3. Type check.
4. Secret detection scan (e.g., `detect-secrets`, `gitleaks`, `trufflehog`).

Hooks must not be skippable without `--no-verify`, and `--no-verify` usage is
flagged in code review.

---

## 4. Design Rules

### 4.1 Business Logic Separated from Transport

Business logic **must not** depend on transport-layer concerns (HTTP, gRPC, message
queue specifics). Enforce this separation by architecture:

```
┌─────────────────────────────────────────────────┐
│  Transport Layer (HTTP handlers, gRPC services)  │
│  - Parse request                                 │
│  - Validate input schema                         │
│  - Call service layer                            │
│  - Format response                               │
└────────────────────┬────────────────────────────┘
                     │ calls
┌────────────────────▼────────────────────────────┐
│  Service Layer (business logic)                  │
│  - Orchestrate domain operations                 │
│  - Enforce business rules                        │
│  - Emit domain events                            │
│  - Return typed result objects                   │
└────────────────────┬────────────────────────────┘
                     │ calls
┌────────────────────▼────────────────────────────┐
│  Data Layer (repositories, external clients)     │
│  - Database queries                              │
│  - External API calls                            │
│  - Message publishing                            │
└─────────────────────────────────────────────────┘
```

**Verification:** The service layer must be importable and testable without
starting an HTTP server, connecting to a message broker, or binding to a port.

### 4.2 Domain Models in Shared Packages

Domain models (entities, value objects, enums, and type definitions) that are
referenced by more than one module **must** live in a dedicated shared package
(e.g., `src/domain/`, `pkg/models/`, `lib/types/`).

- Domain models must not import from transport or infrastructure layers.
- Domain models must be serialization-agnostic (no JSON annotations on the core
  model; use separate serialization adapters).
- Changes to shared domain models require contract test updates before merge.

### 4.3 Avoid Tight Coupling Between Layers

Layers communicate through well-defined interfaces (abstract base classes,
protocols, traits, or interface types). Concrete implementations are resolved
at composition time (application startup), not at import time.

**Signs of tight coupling (code review red flags):**

- A service layer function imports an HTTP request or response type.
- A repository function returns a transport-layer DTO instead of a domain model.
- A handler directly instantiates a database connection instead of using an
  injected repository.
- A module depends on another module's internal (non-exported) types.
- Circular imports between packages.

### 4.4 Error Handling Strategy

- Use typed error/result types rather than catching generic exceptions at every
  layer. Let errors propagate to the layer responsible for handling them.
- Transport layer: catch all errors and map them to the standard error envelope
  defined in [api-design-standards.md](./api-design-standards.md).
- Service layer: raise domain-specific exceptions or return result types.
  Never catch-and-silence errors.
- Data layer: wrap infrastructure errors (connection failures, timeouts) in
  domain-specific error types so the service layer does not depend on
  infrastructure exception hierarchies.

### 4.5 Configuration Management

- All configuration values are read from a single, typed configuration object
  constructed at application startup.
- Environment variable access is confined to the configuration loading module.
  No other module reads `os.environ`, `process.env`, or equivalent directly.
- Every configuration value has a documented default, valid range, and what
  happens when it is missing.
- Secrets are never stored in configuration files. They are loaded from a secret
  manager at runtime. See [security-requirements.md](../security/security-requirements.md).

---

## 5. Compliance Verification

### 5.1 Automated Checks

| Check                          | Enforcement point | Blocking? |
|--------------------------------|-------------------|:---------:|
| Type annotations present       | CI lint step      | Yes       |
| Module header docstrings       | CI lint step      | Yes       |
| Function/class documentation   | CI lint step      | Yes       |
| Structured logging usage       | CI lint step      | Yes       |
| Contract tests pass            | CI test step      | Yes       |
| No lint suppressions w/o comment | Code review     | Yes       |
| Formatter check                | Pre-commit + CI   | Yes       |
| Secret detection               | Pre-commit + CI   | Yes       |

### 5.2 Code Review Checklist

Every pull request reviewer must verify:

- [ ] Public functions have type annotations and documentation.
- [ ] Complex logic has inline comments explaining **why**.
- [ ] No hidden side effects in getter/finder functions.
- [ ] Dependencies are explicitly injected, not globally resolved.
- [ ] Business logic does not import transport-layer types.
- [ ] Errors are handled with typed results or domain exceptions, not bare catch-all.
- [ ] Structured logging is used for all runtime output.
- [ ] Contract tests are updated if a public interface changed.
- [ ] No new lint suppressions without justification.
- [ ] No secrets, tokens, or PII in log statements or error messages.

---

## 6. References

- [Logging Requirements](./logging-requirements.md)
- [Testing Requirements](./testing-requirements.md)
- [API Design Standards](./api-design-standards.md)
- [Dependency Management Policy](./dependency-management-policy.md)
- [Security Requirements](../security/security-requirements.md)
- [Secure Coding Standards](../security/secure-coding-standards.md)
