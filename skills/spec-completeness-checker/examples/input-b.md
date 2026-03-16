---
title: Order Management System — Phase 2
owner: Commerce Platform Team
author: Priya Kapoor
status: In Review
version: 2.0
last_updated: 2026-03-10
purpose: Redesign the order management backend to reduce processing latency, support real-time visibility for operations staff, and enable self-service order modifications for customers.
---

# Order Management System — Phase 2 PRD

## Overview

Phase 2 of the Order Management System (OMS) replaces the legacy batch-processing order pipeline with a real-time, event-driven architecture. The current system processes orders in 15-minute batch cycles, resulting in 45-second average end-to-end latency and no real-time visibility for operations teams. This redesign targets sub-10-second processing, live dashboards, and customer self-service capabilities.

## Goals

1. **Reduce order processing time** from an average of 45 seconds to under 10 seconds (p95), measured from order submission to warehouse receipt confirmation.
2. **Enable real-time order visibility** for operations staff, with dashboard refresh latency under 2 seconds and no manual data pulls required.
3. **Launch customer self-service order modifications** — customers can cancel or edit orders within a 15-minute window post-submission, targeting a 30% reduction in support ticket volume for order changes.
4. **Achieve 99.97% order processing accuracy** (defined as orders routed to the correct fulfillment center with correct item quantities), up from the current 99.4%.

## Personas

- **Sarah Okafor — Operations Manager** — needs real-time order visibility across all fulfillment centers to identify bottlenecks, reassign capacity, and respond to SLA breaches within minutes instead of waiting for the next batch report.
- **James Whitfield — Customer Support Lead** — needs a unified order timeline view showing every state change, so he can resolve customer inquiries in a single interaction without switching between three legacy tools.
- **Lina Torres — End Customer (frequent buyer)** — needs the ability to modify or cancel an order shortly after placing it, without calling support, so she can correct mistakes quickly on her own.
- **Raj Mehta — Backend Engineer (OMS team)** — needs well-documented event schemas and idempotent processing guarantees so he can extend the pipeline without introducing duplicate or dropped orders.

## User Stories

1. As Sarah (Operations Manager), I want a live dashboard showing order volume, processing latency, and error rates per fulfillment center so I can reallocate capacity before SLAs are breached.
2. As James (Customer Support Lead), I want a single timeline view of an order's lifecycle so I can answer customer questions in one interaction without switching tools.
3. As Lina (End Customer), I want to cancel or edit my order within 15 minutes of placing it through the app so I don't have to call support for simple corrections.
4. As Raj (Backend Engineer), I want every event in the order pipeline to be idempotent and schema-versioned so I can safely replay events during incident recovery.

## Scope

### In-Scope

- Event-driven order pipeline replacing the batch processor (Kafka-based, exactly-once semantics).
- Real-time operations dashboard (WebSocket-powered, per-center and aggregate views).
- Customer self-service API and UI for order cancellation and line-item edits (within 15-minute modification window).
- Order state machine with auditable transition log.
- Migration tooling to backfill historical orders into the new event store.

### Out-of-Scope

- Changes to the payment processing system (handled by the Payments team in a separate initiative, PROJECT-4521).
- International shipping rule engine (scheduled for Phase 3, Q4 2026).
- Loyalty points integration (dependent on Loyalty Platform v3 which is not yet in development).
- Warehouse management system (WMS) internal logic — OMS sends events to WMS but does not modify WMS behavior.

## Non-Goals

- This project will **not** replace the existing returns/refunds pipeline. Returns remain on the legacy system until Phase 3.
- This project will **not** build a public-facing order API for third-party marketplace integrators. Third-party access is deferred pending the API Platform team's gateway rollout in Q3 2026.
- This project will **not** change fulfillment center assignment logic. The existing routing algorithm is retained as-is; only the transport layer changes.

## Requirements

### Functional Requirements

| ID    | Requirement                                                                                     | Priority |
|-------|-------------------------------------------------------------------------------------------------|----------|
| FR-01 | System shall process an order from submission to warehouse receipt confirmation in under 10 seconds (p95). | P0       |
| FR-02 | Operations dashboard shall display order volume, latency percentiles (p50/p95/p99), and error rates with a refresh interval of 2 seconds or less. | P0       |
| FR-03 | Customers shall be able to cancel an order via the app or website within 15 minutes of submission. | P0       |
| FR-04 | Customers shall be able to edit line items (quantity change, item removal) within the 15-minute modification window. | P1       |
| FR-05 | Every order state transition shall be recorded in an append-only audit log with timestamp, actor, and previous/new state. | P0       |
| FR-06 | Migration tooling shall backfill the previous 24 months of historical orders into the new event store without data loss. | P1       |

### Non-Functional Requirements

| ID     | Requirement                                                                              | Priority |
|--------|------------------------------------------------------------------------------------------|----------|
| NFR-01 | Order pipeline shall sustain 5,000 orders per second at peak load without degradation.    | P0       |
| NFR-02 | System shall maintain 99.97% uptime measured monthly (no more than 13 minutes downtime).  | P0       |
| NFR-03 | All PII fields in the order event store shall be encrypted at rest (AES-256) and in transit (TLS 1.3). | P0       |
| NFR-04 | Dashboard page load time shall be under 1.5 seconds on a standard corporate network.      | P1       |

## Success Metrics

| Metric                                    | Baseline         | Target                        |
|-------------------------------------------|------------------|-------------------------------|
| Order processing latency (p95)            | 45 seconds       | < 10 seconds                  |
| Order processing accuracy                 | 99.4%            | >= 99.97%                     |
| Operations dashboard refresh latency      | 15-minute batch   | < 2 seconds (real-time)       |
| Support tickets for order modifications   | 1,200/week       | < 840/week (30% reduction)    |
| Customer self-service adoption rate       | 0% (not available)| > 50% of eligible modifications within 90 days |
| Pipeline uptime (monthly)                 | 99.6%            | >= 99.97%                     |

## Dependencies

- **Internal Auth Service (v3.1)** — user identity and role-based access control for the operations dashboard and customer self-service endpoints.
- **Apache Kafka (v3.7, managed cluster)** — event backbone for the order pipeline; cluster provisioned by the Infrastructure team, topic creation managed by OMS team.
- **PostgreSQL 16 (RDS)** — primary data store for order state and audit log; provisioned in us-east-1 and us-west-2 with cross-region replication.
- **Fulfillment Center WMS API (v2.8)** — OMS publishes order-routed events; WMS consumes them. Contract defined in shared schema registry (Confluent Schema Registry v7.5).
- **Frontend Design System (Polaris v4.2)** — UI components for the customer self-service flow and operations dashboard.
- **DataDog APM (Enterprise plan)** — distributed tracing and alerting for pipeline health; agent version 7.50+.

## Timeline

| Milestone                          | Target Date  |
|------------------------------------|-------------|
| Architecture review complete       | 2026-03-20  |
| Event pipeline alpha               | 2026-04-25  |
| Dashboard beta (internal)          | 2026-05-15  |
| Customer self-service beta (10% rollout) | 2026-06-01  |
| Migration tooling validated        | 2026-06-15  |
| GA release (full rollout)          | 2026-07-01  |

## Risks

| Risk                                              | Likelihood | Impact | Mitigation                                                  |
|---------------------------------------------------|-----------|--------|-------------------------------------------------------------|
| Kafka cluster latency spikes during peak sales events | Medium | High   | Pre-provision additional partitions; load test at 2x projected peak before GA. |
| Historical order migration causes event store bloat | Low      | Medium | Compress events older than 6 months; set retention policy at 24 months. |
| Customer self-service abuse (rapid cancel/re-order for price manipulation) | Low | Medium | Rate-limit modifications to 3 per order; flag anomalies for fraud review. |
| WMS API v2.8 deprecation before Phase 2 GA       | Low       | High   | Confirmed with WMS team: v2.8 supported through Q1 2027. Documented in shared decision log. |

## Approval

This PRD requires sign-off from the following individuals before development begins:

- **Dana Park — VP of Engineering** — architecture and resourcing approval.
- **Priya Kapoor — Senior Product Manager** — scope and requirements approval.
- **Tom Nguyen — Security Lead** — data handling and encryption compliance approval.
- **Elena Vasquez — Head of Operations** — dashboard requirements and rollout plan approval.
