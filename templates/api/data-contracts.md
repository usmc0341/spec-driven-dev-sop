---
title: Data Contracts
owner: "[CUSTOMIZE] Engineering Team Lead"
author: "[CUSTOMIZE] Data / Platform Architect"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Establishes the principles, inventory, versioning rules, and validation
  requirements for all data contracts and event contracts in the system.
  A data contract is a formal agreement between a data producer and its
  consumers about the schema, semantics, and quality of a data interface.
  Changes to any contract require architecture review.
---

# Data Contracts

## 1. Contract Principles

Every data interface in the system (API payloads, event schemas, shared database views, data pipeline outputs) is governed by an explicit contract. These principles apply universally:

### 1.1 Explicit Schema

Every data contract is expressed as a formal JSON Schema document. Implicit contracts (undocumented API responses, ad-hoc database queries across service boundaries) are prohibited.

**Why:** Implicit contracts are invisible. When a producer changes an undocumented field, consumers break silently. Explicit schemas make the contract visible, testable, and enforceable.

### 1.2 Immutable Versions

Once a schema version is released to production, it is never modified. The bits associated with version `1.2.0` of a schema today must produce the same validation result one year from now.

**Why:** Consumers depend on the exact shape of a version. If a released version is silently altered, consumers may fail in production without any deployment or code change, making the failure extremely difficult to diagnose.

### 1.3 Breaking Changes Require a Major Version

Any change that could cause an existing, correctly-implemented consumer to fail is a breaking change and requires a new major version. The producer publishes both versions during a migration period. The old version is not removed until all consumers have migrated.

**Why:** Producers and consumers deploy independently. A breaking change to a shared contract without a major version bump couples their deployment schedules and creates race conditions.

### 1.4 Ownership

Every contract has a single owning team. The owning team is responsible for the schema definition, versioning, migration guides, and consumer notification. Consumers propose changes via pull request; only the owning team merges.

**Why:** Shared ownership leads to uncoordinated changes and broken consumers. Single ownership provides a clear accountability chain.

### 1.5 Contracts Are Code

Contract schemas live in version-controlled repositories, are reviewed in pull requests, are validated in CI, and are deployed through the same pipeline as application code.

**Why:** Treating contracts as code provides auditability (who changed what, when, and why), reviewability (architecture review before merge), and automation (CI validates compatibility).

---

## 2. Data Contract Inventory

> **[CUSTOMIZE]** Add one row for every data contract in your system. A data contract
> covers API request/response schemas, shared data models, and data pipeline outputs.
> Update this table whenever a new contract is added or an existing one is versioned.

| Contract ID   | Name                     | Owner Team        | Current Version | Schema Location                              | Consumers                    | Status   |
| ------------- | ------------------------ | ----------------- | --------------- | -------------------------------------------- | ---------------------------- | -------- |
| `DC-001`      | `[CUSTOMIZE] Resource`   | `[CUSTOMIZE]`     | `1.0.0`         | `schemas/resource/v1/1.0.0.json`             | `[CUSTOMIZE] Service A, B`  | Active   |
| `DC-002`      | `[CUSTOMIZE] UserProfile`| `[CUSTOMIZE]`     | `1.0.0`         | `schemas/user-profile/v1/1.0.0.json`         | `[CUSTOMIZE] Service C`     | Active   |
| `DC-003`      | `[CUSTOMIZE] Report`     | `[CUSTOMIZE]`     | `1.0.0`         | `schemas/report/v1/1.0.0.json`               | `[CUSTOMIZE] Analytics`     | Active   |

### Inventory Rules

- Every schema must have a unique Contract ID (`DC-NNN` for data, `EC-NNN` for events).
- The Schema Location column must point to a version-controlled file path.
- The Consumers column lists all known consumers; unknown consumers are treated as a risk.
- Status values: `Draft`, `Active`, `Deprecated`, `Sunset`.

---

## 3. Event Contract Inventory

> **[CUSTOMIZE]** Add one row for every event contract in your system. Reference
> the full event contract definition in `event-contract-template.md`.

| Contract ID   | Event Type                  | Owner Team        | Current Version | Schema Location                                    | Topic / Channel                  | Consumers                   | Status   |
| ------------- | --------------------------- | ----------------- | --------------- | -------------------------------------------------- | -------------------------------- | --------------------------- | -------- |
| `EC-001`      | `[CUSTOMIZE] OrderPlaced.v1`| `[CUSTOMIZE]`     | `1.0.0`         | `schemas/events/order-placed/v1/1.0.0.json`        | `orders.order.placed.v1`         | `[CUSTOMIZE] Service X, Y` | Active   |
| `EC-002`      | `[CUSTOMIZE] UserRegistered.v1` | `[CUSTOMIZE]` | `1.0.0`         | `schemas/events/user-registered/v1/1.0.0.json`     | `users.user.registered.v1`       | `[CUSTOMIZE] Service Z`    | Active   |
| `EC-003`      | `[CUSTOMIZE] PaymentProcessed.v1` | `[CUSTOMIZE]`| `1.0.0`         | `schemas/events/payment-processed/v1/1.0.0.json`   | `payments.payment.processed.v1`  | `[CUSTOMIZE] Service W`    | Active   |

---

## 4. Compatibility Rules

### 4.1 Minor Changes (Backward Compatible)

The following changes increment the minor version. Existing consumers continue to work without modification.

| Change                                        | Example                                        | Consumer Impact        |
| --------------------------------------------- | ---------------------------------------------- | ---------------------- |
| Add optional field to schema                  | Add `nickname` (optional) to UserProfile       | Consumers ignore it    |
| Add new enum value to an existing field       | Add `"pending_review"` to `status` enum        | Consumers should handle unknown values gracefully |
| Relax a constraint (widen a range)            | Change `maxLength: 100` to `maxLength: 200`    | No impact              |
| Add documentation or examples                 | Improve field descriptions                     | No impact              |

### 4.2 Major Changes (Breaking)

The following changes require a new major version. Consumers must migrate explicitly.

| Change                                        | Example                                        | Why It Breaks          |
| --------------------------------------------- | ---------------------------------------------- | ---------------------- |
| Remove a field                                | Remove `legacy_id` from schema                 | Consumers reading it fail |
| Rename a field                                | `user_name` -> `username`                      | Consumers reading old name fail |
| Change a field's data type                    | `age: string` -> `age: integer`                | Deserialization fails  |
| Make an optional field required                | `nickname` becomes required                    | Producers not sending it fail validation |
| Tighten a constraint (narrow a range)         | Change `maxLength: 200` to `maxLength: 100`    | Previously valid data rejected |
| Remove an enum value                          | Remove `"active"` from `status` enum           | Producers still sending it fail |
| Change the semantic meaning of a field        | `total` changes from cents to dollars          | Consumer logic produces wrong results |

### 4.3 Decision Flowchart

```
Is any existing field removed, renamed, or type-changed?
  YES -> Major version (breaking)
  NO  -> Is any optional field now required?
    YES -> Major version (breaking)
    NO  -> Is any constraint tightened?
      YES -> Major version (breaking)
      NO  -> Is any enum value removed?
        YES -> Major version (breaking)
        NO  -> Minor version (compatible)
```

---

## 5. Validation Requirements

### 5.1 CI Pipeline Validation

Every pull request that modifies a contract schema must pass the following automated checks:

| Check                                        | Implementation                                    | Blocks Merge |
| -------------------------------------------- | ------------------------------------------------- | ------------ |
| JSON Schema syntax is valid                  | `ajv compile` or equivalent                       | Yes          |
| Schema version follows semver                | Regex check on `version` field                    | Yes          |
| No breaking changes without major bump       | Schema diff tool comparison against previous release | Yes       |
| All example payloads validate against schema | `ajv validate` examples against schema            | Yes          |
| Contract ID is unique in inventory           | Script checks inventory table for duplicates      | Yes          |
| Owner team is specified                      | Lint rule on metadata fields                      | Yes          |

### 5.2 Integration Test Validation

Beyond CI schema checks, integration tests must verify that producers and consumers actually conform to the contract at runtime:

| Test Type                           | What It Validates                                              | Required For   |
| ----------------------------------- | -------------------------------------------------------------- | -------------- |
| **Producer conformance test**       | The actual output of the producer matches the declared schema  | All contracts  |
| **Consumer conformance test**       | The consumer correctly processes a valid payload               | All contracts  |
| **Consumer resilience test**        | The consumer handles unknown fields gracefully (ignores them)  | All contracts  |
| **Round-trip test**                 | Producer output -> consumer input -> expected side effects     | Critical paths |

### 5.3 Architecture Review Requirements

The following contract changes require architecture review before merge, in addition to automated CI checks:

| Change                                              | Review Required By               |
| --------------------------------------------------- | -------------------------------- |
| New contract (new data interface between services)  | Architecture team + consuming team leads |
| Major version bump (breaking change)                | Architecture team + all consuming team leads |
| New consumer added to an existing contract          | Producing team lead              |
| Contract deprecation or sunset                      | Architecture team + all consuming team leads |
| Change to contract ownership                        | Architecture team                |

---

## 6. Contract Lifecycle

### 6.1 States

```
Draft -> Active -> Deprecated -> Sunset
```

| State          | Definition                                                     | Allowed Operations            |
| -------------- | -------------------------------------------------------------- | ----------------------------- |
| **Draft**      | Schema is under development, not yet used in production        | Any change                    |
| **Active**     | Schema is in production use by at least one consumer           | Minor/patch changes only      |
| **Deprecated** | A newer version exists; consumers should migrate               | No changes; read-only         |
| **Sunset**     | No consumers remain; contract is decommissioned                | Archived; may be deleted      |

### 6.2 Deprecation Process

1. Publish the new major version alongside the old version.
2. Mark the old version as `Deprecated` in the inventory.
3. Notify all consumers with a migration guide and sunset date.
4. Monitor consumer adoption of the new version.
5. After all consumers have migrated and the overlap period has elapsed, mark the old version as `Sunset`.

### 6.3 Overlap Period

> **[CUSTOMIZE]** Set the minimum overlap period based on your deployment cadence
> and consumer agreements.

| Contract Type         | Minimum Overlap Period |
| --------------------- | ---------------------- |
| API schema            | 90 days                |
| Event schema          | 30 days                |
| Data pipeline output  | 60 days                |

---

## 7. Schema Registry

> **[CUSTOMIZE]** If your organization uses a centralized schema registry (e.g.,
> Confluent Schema Registry, AWS Glue Schema Registry, custom solution), document
> its location and usage here.

| Attribute            | Value                                              |
| -------------------- | -------------------------------------------------- |
| Registry Type        | `[CUSTOMIZE] Confluent / Glue / Custom / None`     |
| Registry URL         | `[CUSTOMIZE] https://schema-registry.example.com`  |
| Registration Method  | `[CUSTOMIZE] CI pipeline auto-registers on merge`  |
| Compatibility Mode   | `[CUSTOMIZE] BACKWARD / FORWARD / FULL`            |

---

## 8. Reference Artifacts

| Artifact                      | Path                                                          | Description                         |
| ----------------------------- | ------------------------------------------------------------- | ----------------------------------- |
| Event Contract Template       | [`event-contract-template.md`](./event-contract-template.md)  | Full event schema specification     |
| API Contract Specification    | [`api-contract-spec.md`](./api-contract-spec.md)              | REST API contract and conventions   |
| OpenAPI Specification         | [`openapi-starter.yaml`](./openapi-starter.yaml)              | Machine-readable API definition     |
| Idempotency Requirements      | [`idempotency-requirements.md`](./idempotency-requirements.md)| Idempotency key specification       |
