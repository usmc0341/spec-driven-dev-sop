# Order Processing Feature — Specification

## Project Context

This feature is being **added to an existing codebase**. The project already has a functioning user management service, an established directory structure (`src/`, `tests/`, `alembic/`), a running PostgreSQL database, and CI/CD pipelines. We are extending the system with order processing capabilities.

**Tech Stack:**
- Language/Framework: Python 3.12, FastAPI
- Database: PostgreSQL 16
- ORM: SQLAlchemy 2.0 (async)
- Background Jobs: Celery 5.3 with Redis as broker
- Testing: pytest, pytest-asyncio, httpx, celery pytest plugin
- Migrations: Alembic

## Software Design Document (SDD)

### Component: OrderService

The `OrderService` class manages the full lifecycle of orders. It enforces a strict state machine for order status transitions and implements idempotency for write operations using client-supplied idempotency keys.

**State Machine:**

```
pending -> confirmed -> shipped -> delivered
pending -> cancelled
confirmed -> cancelled
```

Invalid transitions (e.g., `shipped -> pending`, `cancelled -> confirmed`) must raise `InvalidStateTransitionError`.

**Idempotency:** Every call to `create_order` must include an `idempotency_key`. If a request arrives with an idempotency key that was already used, the service returns the previously created order instead of creating a duplicate. This is implemented via a UNIQUE constraint on `idempotency_key` in the orders table and a try/insert/catch-unique-violation pattern.

### Component: OrderRepository

The `OrderRepository` class provides async data access for the `orders` table. Methods include `create`, `get_by_id`, `get_by_idempotency_key`, `update_status`, and `get_expired_pending_orders(threshold_minutes: int)`.

### Component: OrderExpiryWorker

A Celery beat task registered as `expire_stale_orders` that runs every 5 minutes. It queries the orders table for all orders in `pending` status with `created_at` older than 30 minutes, transitions them to `cancelled` status, and triggers a webhook notification for each expired order.

### Component: WebhookNotifier

The `WebhookNotifier` class sends POST requests to a configured external URL whenever an order changes status. Payload includes `order_id`, `old_status`, `new_status`, and `timestamp`. Retry logic: up to 3 attempts with exponential backoff (1s, 2s, 4s). If all retries fail, log the failure and enqueue a Celery task for a final retry after 10 minutes.

### Database Schema: `orders` Table

| Column           | Type                     | Constraints                                  |
|------------------|--------------------------|----------------------------------------------|
| id               | UUID                     | PRIMARY KEY, DEFAULT gen_random_uuid()       |
| user_id          | UUID                     | NOT NULL, FOREIGN KEY -> users.id            |
| status           | VARCHAR(20)              | NOT NULL, DEFAULT 'pending'                  |
| items            | JSONB                    | NOT NULL                                     |
| idempotency_key  | VARCHAR(255)             | NOT NULL, UNIQUE                             |
| total_amount     | NUMERIC(10,2)            | NOT NULL                                     |
| created_at       | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT now()                      |
| updated_at       | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT now()                      |

**Indexes:**
- `ix_orders_user_id` on `user_id`
- `ix_orders_status_created_at` on `(status, created_at)` — supports the expiry worker query
- `ix_orders_idempotency_key` (covered by UNIQUE constraint)

**Status Enum Values:** `pending`, `confirmed`, `shipped`, `delivered`, `cancelled`

## Software Requirements Specification (SRS)

### FR-010: Create Order

The system shall accept a POST request to `/api/v1/orders` with a JSON body containing `user_id` (UUID), `items` (array of objects with `product_id`, `quantity`, `unit_price`), and `idempotency_key` (string). The system shall compute `total_amount` as the sum of `quantity * unit_price` across all items. On success, return HTTP 201 with the full order object. If the `idempotency_key` was already used, return HTTP 200 with the existing order.

### FR-011: Get Order by ID

The system shall accept a GET request to `/api/v1/orders/{order_id}`. On success, return HTTP 200 with the full order object. If not found, return HTTP 404.

### FR-012: Cancel Order

The system shall accept a POST request to `/api/v1/orders/{order_id}/cancel`. The system shall validate the state transition: only orders in `pending` or `confirmed` status may be cancelled. On success, return HTTP 200 with the updated order. If the transition is invalid, return HTTP 409 with an error message describing the invalid transition. If not found, return HTTP 404.

### FR-013: Confirm Order

The system shall accept a POST request to `/api/v1/orders/{order_id}/confirm`. Only orders in `pending` status may be confirmed. On success, return HTTP 200. Invalid transition returns HTTP 409. Not found returns HTTP 404.

### FR-014: Ship Order

The system shall accept a POST request to `/api/v1/orders/{order_id}/ship`. Only orders in `confirmed` status may be shipped. On success, return HTTP 200. Invalid transition returns HTTP 409. Not found returns HTTP 404.

### FR-015: Deliver Order

The system shall accept a POST request to `/api/v1/orders/{order_id}/deliver`. Only orders in `shipped` status may be delivered. On success, return HTTP 200. Invalid transition returns HTTP 409. Not found returns HTTP 404.

### FR-016: Expire Pending Orders

The system shall automatically cancel all orders that have been in `pending` status for longer than 30 minutes. This check shall run every 5 minutes via a background job.

### FR-017: Webhook on Status Change

The system shall send a POST request to the configured webhook URL whenever an order's status changes. The webhook payload shall include `order_id`, `old_status`, `new_status`, and `timestamp`. The system shall retry failed webhooks up to 3 times with exponential backoff.

### FR-018: Idempotent Order Creation

The system shall guarantee that multiple requests with the same `idempotency_key` result in exactly one order being created. Subsequent requests with a duplicate key shall return the existing order with HTTP 200 instead of HTTP 201.

## Architecture Decision Records

### ADR-005: Require Idempotency Keys for All Write Operations

**Status:** Accepted

**Context:** In distributed systems, clients may retry requests due to network failures or timeouts. Without idempotency, retried write operations can create duplicate resources.

**Decision:** All write endpoints that create resources must accept an `idempotency_key` parameter. The key is stored in the database with a UNIQUE constraint. On conflict, the existing resource is returned.

**Consequences:**
- Clients must generate and supply unique idempotency keys (recommended: UUID v4).
- Database size increases slightly due to the stored keys.
- Retry-safety is guaranteed at the API level.
- The implementation uses PostgreSQL's `ON CONFLICT` behavior rather than application-level locking.
