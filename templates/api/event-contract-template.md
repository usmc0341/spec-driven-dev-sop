---
title: Event Contract Template
owner: "[CUSTOMIZE] Engineering Team Lead"
author: "[CUSTOMIZE] Platform / Integration Architect"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Defines the standard structure, versioning policy, naming conventions, and
  validation requirements for all asynchronous event contracts in the system.
  Every event emitted by any service must conform to this specification.
  Use this template as the starting point when defining new event schemas.
---

# Event Contract Template

## 1. When to Use Event Contracts

Event contracts are required whenever a service communicates asynchronously with another service or system component. Specifically:

| Scenario                    | Example                                               | Contract Required |
| --------------------------- | ----------------------------------------------------- | ----------------- |
| **Domain events**           | `OrderPlaced`, `UserRegistered`, `PaymentProcessed`   | Yes               |
| **Integration events**      | Service A notifies Service B of a state change        | Yes               |
| **Audit events**            | Security-relevant actions logged for compliance       | Yes               |
| **Notification triggers**   | Events that trigger emails, SMS, or push notifications| Yes               |
| **Internal process events** | Saga/workflow step completions                        | Yes               |
| **Metrics/analytics events**| User behavior tracking, feature usage                 | Yes               |

**Rule:** If a consumer exists (or may exist) outside the producing service's codebase, a formal event contract is mandatory. Even internal events benefit from contracts because they prevent silent schema drift over time.

---

## 2. Event Schema Structure

Every event in the system conforms to the following envelope structure. The envelope fields are owned by the platform; the `payload` field is owned by the producing domain.

```json
{
  "schema_version": "1.0.0",
  "event_type": "OrderPlaced.v1",
  "event_id": "evt_01HQXYZ1234567890ABCDEF",
  "occurred_at": "2026-03-16T14:30:00.000Z",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "source": "order-service",
  "payload": {
    "order_id": "ord_01HQXYZ1234567890ABCDEF",
    "customer_id": "cust_01HQXYZ1234567890ABCDEF",
    "total_cents": 4999,
    "currency": "USD"
  }
}
```

### 2.1 Envelope Field Reference

| Field              | Type     | Required | Description                                                                                   |
| ------------------ | -------- | -------- | --------------------------------------------------------------------------------------------- |
| `schema_version`   | string   | Yes      | Semantic version of this event schema (e.g., `"1.0.0"`). Used by consumers to select the correct deserializer. |
| `event_type`       | string   | Yes      | PascalCase event name with version suffix (e.g., `"OrderPlaced.v1"`). See naming conventions below. |
| `event_id`         | string   | Yes      | Globally unique identifier for this specific event instance. Used for deduplication by consumers. |
| `occurred_at`      | string   | Yes      | ISO 8601 timestamp (UTC, millisecond precision) of when the domain event actually occurred (not when it was published). |
| `correlation_id`   | string   | Yes      | UUID propagated from the originating API request or workflow. Enables end-to-end distributed tracing. |
| `source`           | string   | Yes      | Identifier of the producing service (e.g., `"order-service"`). Used for routing, filtering, and debugging. |
| `payload`          | object   | Yes      | Domain-specific event data. Structure is defined per event type and governed by its own schema version. |

### 2.2 Envelope Rules

- **`event_id` must be unique.** Producers generate a new ID for every event instance. Consumers use this for idempotent processing.
- **`occurred_at` is the domain timestamp**, not the publish timestamp. If an order was placed at 14:30:00 but the event is published at 14:30:02, `occurred_at` is `14:30:00.000Z`.
- **`correlation_id` is propagated**, not generated. It comes from the originating HTTP request's `x-correlation-id` header or the workflow's initial correlation ID.
- **`source` is the service name**, matching the value in the service registry or deployment configuration.

---

## 3. Naming Conventions

### 3.1 Event Type Format

```
{Entity}{Action}.v{MajorVersion}
```

| Component        | Rule                            | Examples                                    |
| ---------------- | ------------------------------- | ------------------------------------------- |
| `Entity`         | PascalCase noun                 | `Order`, `User`, `Payment`, `Shipment`      |
| `Action`         | PascalCase past-tense verb      | `Placed`, `Created`, `Updated`, `Cancelled` |
| `MajorVersion`   | Integer, incremented on breaking change | `v1`, `v2`, `v3`                    |

**Valid examples:**

- `OrderPlaced.v1`
- `UserRegistered.v1`
- `PaymentProcessed.v2`
- `ShipmentDelivered.v1`
- `InventoryAdjusted.v1`
- `AccountSuspended.v1`

**Invalid examples:**

| Invalid Name                | Problem                                         |
| --------------------------- | ----------------------------------------------- |
| `order_placed.v1`           | Must be PascalCase, not snake_case               |
| `OrderPlaced`               | Missing version suffix                           |
| `OrderPlace.v1`             | Action must be past tense                        |
| `PlaceOrder.v1`             | Entity must come before action                   |
| `ORDER_PLACED.v1`           | Must be PascalCase, not SCREAMING_SNAKE_CASE     |
| `OrderPlaced.v1.2`          | Only major version in the type name              |

### 3.2 Topic / Channel Naming

> **[CUSTOMIZE]** Adapt to your message broker (Kafka, SNS, EventBridge, etc.).

```
{domain}.{entity}.{action}.v{major}
```

**Examples:**

- `orders.order.placed.v1`
- `users.user.registered.v1`
- `payments.payment.processed.v2`

---

## 4. Versioning Rules

### 4.1 Core Principle: Immutability

Once an event schema version is released to production, it is **immutable**. The schema for `OrderPlaced.v1` at version `1.0.0` will never change in a way that breaks existing consumers. If a breaking change is needed, a new major version is created (`OrderPlaced.v2`).

### 4.2 Version Increment Rules

| Change Type                                    | Version Impact | Action Required                    |
| ---------------------------------------------- | -------------- | ---------------------------------- |
| Add optional field to payload                  | Minor (1.0 -> 1.1)  | Update schema, notify consumers |
| Add new enum value to an existing field        | Minor (1.0 -> 1.1)  | Update schema, notify consumers |
| Expand documentation or examples               | Patch (1.0.0 -> 1.0.1) | Update schema only           |
| Remove a field from payload                    | **Major (v1 -> v2)** | New event type version          |
| Rename a field                                 | **Major (v1 -> v2)** | New event type version          |
| Change a field's data type                     | **Major (v1 -> v2)** | New event type version          |
| Make an optional field required                | **Major (v1 -> v2)** | New event type version          |
| Change the semantic meaning of a field         | **Major (v1 -> v2)** | New event type version          |
| Remove an enum value                           | **Major (v1 -> v2)** | New event type version          |

### 4.3 Compatibility Matrix

| Producer Version | Consumer Version | Compatible | Behavior                                         |
| ---------------- | ---------------- | ---------- | ------------------------------------------------ |
| 1.0              | 1.0              | Yes        | Exact match                                       |
| 1.1              | 1.0              | Yes        | Consumer ignores new optional fields              |
| 1.0              | 1.1              | Yes        | New optional fields are absent; consumer uses defaults |
| 2.0              | 1.0              | **No**     | Consumer must upgrade or subscribe to v2 topic    |
| 1.0              | 2.0              | **No**     | Consumer expects fields that do not exist         |

### 4.4 Migration Policy for Major Versions

1. **Dual-publish period:** The producer publishes both the old and new version simultaneously for a minimum of 30 days.
2. **Consumer migration:** All consumers migrate to the new version during the dual-publish period.
3. **Old version sunset:** After all consumers have migrated and the overlap period expires, the old version is decommissioned.
4. **Monitoring:** Track consumer lag on old-version topics; do not sunset until all consumers have zero lag.

---

## 5. CI Validation Requirements

Every event schema must pass automated validation in the CI pipeline. The following checks are mandatory:

| Check                              | Tool / Method                      | Blocks Merge |
| ---------------------------------- | ---------------------------------- | ------------ |
| Schema is valid JSON Schema        | JSON Schema validator (e.g., ajv)  | Yes          |
| All required envelope fields present| Custom lint rule                  | Yes          |
| Event type follows naming convention| Regex check on `event_type`       | Yes          |
| Schema version is semver-compliant | Semver validation                  | Yes          |
| No breaking changes vs. previous version | Schema diff tool (e.g., json-schema-diff) | Yes |
| Example payload validates against schema | JSON Schema validation        | Yes          |
| Schema is registered in schema registry | Registry API check              | Yes          |

### 5.1 CI Pipeline Integration

```
[Commit] -> [Lint Schema] -> [Validate Examples] -> [Check Compatibility] -> [Register Schema] -> [Merge]
```

- **Lint Schema:** Validate JSON Schema syntax, required envelope fields, naming conventions.
- **Validate Examples:** Run all example payloads through the schema validator.
- **Check Compatibility:** Compare against the previously released version using schema diff. Reject if breaking changes detected without a major version bump.
- **Register Schema:** Push the validated schema to the schema registry (if applicable).

---

## 6. Event Schema Template

Use this template when defining a new event contract. Copy and fill in all sections.

### 6.1 Event Metadata

> **[CUSTOMIZE]** Fill in the table below for each new event.

| Field                | Value                                              |
| -------------------- | -------------------------------------------------- |
| Event Type           | `[CUSTOMIZE] EntityAction.v1`                      |
| Schema Version       | `1.0.0`                                            |
| Source Service       | `[CUSTOMIZE] service-name`                         |
| Topic / Channel      | `[CUSTOMIZE] domain.entity.action.v1`              |
| Trigger Condition    | `[CUSTOMIZE] When the entity action occurs`        |
| Consumers            | `[CUSTOMIZE] List known consumers`                 |
| Retention Period     | `[CUSTOMIZE] 7 days / 30 days / indefinite`        |
| Ordering Guarantee   | `[CUSTOMIZE] Per-partition by entity ID / none`     |

### 6.2 Payload Schema (JSON Schema)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "[CUSTOMIZE] https://schemas.example.com/events/entity-action/v1/1.0.0.json",
  "title": "[CUSTOMIZE] EntityAction.v1",
  "description": "[CUSTOMIZE] Emitted when the entity action occurs.",
  "type": "object",
  "required": [
    "schema_version",
    "event_type",
    "event_id",
    "occurred_at",
    "correlation_id",
    "source",
    "payload"
  ],
  "properties": {
    "schema_version": {
      "type": "string",
      "const": "1.0.0"
    },
    "event_type": {
      "type": "string",
      "const": "[CUSTOMIZE] EntityAction.v1"
    },
    "event_id": {
      "type": "string",
      "description": "Globally unique event instance identifier.",
      "pattern": "^evt_[a-zA-Z0-9]{26}$"
    },
    "occurred_at": {
      "type": "string",
      "format": "date-time",
      "description": "UTC timestamp of when the domain event occurred."
    },
    "correlation_id": {
      "type": "string",
      "format": "uuid",
      "description": "Trace identifier propagated from the originating request."
    },
    "source": {
      "type": "string",
      "description": "Producing service identifier."
    },
    "payload": {
      "type": "object",
      "required": [
        "[CUSTOMIZE] required_field_1",
        "[CUSTOMIZE] required_field_2"
      ],
      "properties": {
        "[CUSTOMIZE] required_field_1": {
          "type": "string",
          "description": "[CUSTOMIZE] Description of this field."
        },
        "[CUSTOMIZE] required_field_2": {
          "type": "string",
          "description": "[CUSTOMIZE] Description of this field."
        }
      },
      "additionalProperties": false
    }
  },
  "additionalProperties": false
}
```

### 6.3 Example Event

```json
{
  "schema_version": "1.0.0",
  "event_type": "OrderPlaced.v1",
  "event_id": "evt_01HQXYZ1234567890ABCDEF",
  "occurred_at": "2026-03-16T14:30:00.000Z",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "source": "order-service",
  "payload": {
    "order_id": "ord_01HQXYZ1234567890ABCDEF",
    "customer_id": "cust_01HQXYZ1234567890ABCDEF",
    "total_cents": 4999,
    "currency": "USD",
    "line_item_count": 3
  }
}
```

---

## 7. Consumer Contract

Consumers must adhere to the following rules when processing events:

| Rule                                          | Rationale                                                  |
| --------------------------------------------- | ---------------------------------------------------------- |
| Ignore unknown fields                         | Allows producers to add optional fields without breaking consumers |
| Use `event_id` for deduplication              | At-least-once delivery means duplicates will occur         |
| Handle out-of-order delivery                  | Message brokers do not guarantee global ordering           |
| Process idempotently                          | Same event processed twice must produce the same result    |
| Log `correlation_id` in all processing logs   | Enables end-to-end tracing across the event chain          |
| Validate against the declared `schema_version`| Ensures the consumer is processing a known schema          |
| Alert on unknown `event_type` or `schema_version` | Detect producer upgrades that the consumer has not adopted |

---

## 8. Dead Letter Queue (DLQ) Policy

Events that fail processing after the configured retry attempts are routed to a dead letter queue.

| Parameter               | Value                                              |
| ----------------------- | -------------------------------------------------- |
| Max retry attempts      | `[CUSTOMIZE] 3 / 5`                               |
| Retry backoff strategy  | Exponential with jitter                            |
| DLQ retention period    | `[CUSTOMIZE] 14 days`                              |
| DLQ alert threshold     | `[CUSTOMIZE] > 0 messages triggers alert`          |
| DLQ review cadence      | `[CUSTOMIZE] Daily / Weekly`                       |

**DLQ processing procedure:**

1. Alert fires when messages land in the DLQ.
2. On-call engineer inspects the message, identifies the failure reason.
3. Fix the consumer bug or data issue.
4. Replay the DLQ messages through the consumer.
5. Document the root cause in the incident log.
