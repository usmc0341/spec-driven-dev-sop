REQUIRED: use superpowers:executing-plans

# Implementation Plan: Order Processing Feature

## Metadata

| Field          | Value                                          |
|----------------|------------------------------------------------|
| Feature        | Order Processing (create, cancel, status transitions, expiry, webhooks) |
| Date           | 2026-03-16                                     |
| Tech Stack     | Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy 2.0, Alembic, Celery 5.3, Redis, pytest |
| Source Specs   | SDD (OrderService, OrderRepository, OrderExpiryWorker, WebhookNotifier, orders table), SRS (FR-010 through FR-018), ADR-005 |
| Project Status | Existing codebase (extending)                  |

---

## Chunk 1: Database Migration

**Goal:** Create the `orders` table with status field, JSONB items column, idempotency key unique constraint, and supporting indexes. Ensure safe migration with rollback.

**Source refs:** SDD — orders table schema, ADR-005

### Task 1.1 — Create Alembic migration for `orders` table

- [ ] Create `alembic/versions/002_create_orders_table.py` with an `upgrade()` function that creates the `orders` table with columns: `id` (UUID, primary key, server_default=`gen_random_uuid()`), `user_id` (UUID, NOT NULL, ForeignKey to `users.id`), `status` (VARCHAR(20), NOT NULL, server_default=`'pending'`), `items` (JSONB, NOT NULL), `idempotency_key` (VARCHAR(255), NOT NULL, UNIQUE), `total_amount` (NUMERIC(10,2), NOT NULL), `created_at` (TIMESTAMP WITH TIME ZONE, NOT NULL, server_default=`now()`), `updated_at` (TIMESTAMP WITH TIME ZONE, NOT NULL, server_default=`now()`). Add indexes: `ix_orders_user_id` on `user_id`, `ix_orders_status_created_at` on `(status, created_at)`.
- **Files to create:** `alembic/versions/002_create_orders_table.py`
- **Verification:**
  ```bash
  alembic upgrade head
  ```
  Expected output: migration applies without errors, message includes `Running upgrade 001 -> 002, create orders table`.
- **Commit:** `feat(db): add orders table migration with idempotency key constraint`

### Task 1.2 — Add rollback function and review migration safety

- [ ] In `alembic/versions/002_create_orders_table.py`, implement the `downgrade()` function that drops the indexes first, then drops the `orders` table. Verify the migration does not modify any existing tables.
- **Files to modify:** `alembic/versions/002_create_orders_table.py`
- **Verification:**
  ```bash
  alembic downgrade -1 && alembic upgrade head
  ```
  Expected output: downgrade succeeds with `Running downgrade 002 -> 001`, then upgrade reapplies cleanly. Existing `users` table is untouched.
- **Commit:** `feat(db): add rollback support to orders migration`

### Task 1.3 — Review migration for safety (DB migration safety check)

- [ ] Manually review `alembic/versions/002_create_orders_table.py` for the following safety criteria: (1) no `DROP TABLE` on existing tables, (2) no `ALTER TABLE` on existing tables without backward compatibility, (3) new indexes use `CREATE INDEX CONCURRENTLY` if the table will have existing data (not applicable here since table is new, but verify), (4) foreign key constraint references valid existing table, (5) downgrade is safe and reversible.
- **Files to review:** `alembic/versions/002_create_orders_table.py`
- **Verification:**
  ```bash
  python -c "
  import ast, sys
  with open('alembic/versions/002_create_orders_table.py') as f:
      source = f.read()
  tree = ast.parse(source)
  funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
  assert 'upgrade' in funcs, 'Missing upgrade function'
  assert 'downgrade' in funcs, 'Missing downgrade function'
  print('Migration structure: OK')
  print('Has upgrade: YES')
  print('Has downgrade: YES')
  "
  ```
  Expected output: `Migration structure: OK`, `Has upgrade: YES`, `Has downgrade: YES`.
- **Commit:** `chore(db): verify orders migration safety review`

### Quality Gate — Chunk 1

- [ ] Run `alembic upgrade head` — migration applies cleanly on top of existing migrations.
- [ ] Run `alembic downgrade -1 && alembic upgrade head` — round-trip succeeds without affecting existing tables.
- [ ] Existing user tests still pass: `python -m pytest tests/test_user_service.py -v` — no regressions.

---

## Chunk 2: Domain Models and Repository

**Goal:** Define the OrderStatus enum, Pydantic models for request/response, the SQLAlchemy ORM model, and the OrderRepository for data access.

**Source refs:** SDD — OrderRepository, orders table schema; SRS — FR-018 (idempotency)

### Task 2.1 — Write unit tests for OrderRepository

- [ ] Create `tests/test_order_repository.py` with test cases covering: (1) `create` inserts a new order and returns it with a UUID, (2) `create` with duplicate idempotency key raises `IntegrityError`, (3) `get_by_id` returns the order when found, (4) `get_by_id` returns `None` when not found, (5) `get_by_idempotency_key` returns existing order, (6) `update_status` changes the status and updates `updated_at`, (7) `get_expired_pending_orders` returns only pending orders older than threshold. Use a test database session fixture.
- **Files to create:** `tests/test_order_repository.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_repository.py -v 2>&1 | tail -5
  ```
  Expected output: 7 tests collected, all show `FAILED` or `ERROR` because repository module does not exist yet.
- **Commit:** `test(order): add unit tests for OrderRepository`

### Task 2.2 — Create OrderStatus enum and Pydantic models

- [ ] Create `src/models/order.py` with: (1) `OrderStatus` enum with values `pending`, `confirmed`, `shipped`, `delivered`, `cancelled`. (2) `OrderItemSchema` Pydantic model with `product_id` (UUID), `quantity` (int, gt=0), `unit_price` (Decimal). (3) `OrderCreate` with `user_id` (UUID), `items` (list[OrderItemSchema]), `idempotency_key` (str). (4) `OrderResponse` with all order fields including `id`, `status`, `items`, `total_amount`, `created_at`, `updated_at`, using `model_config = ConfigDict(from_attributes=True)`. (5) `OrderDB` SQLAlchemy model mapped to the `orders` table with all columns and a relationship to `UserDB`.
- **Files to create:** `src/models/order.py`
- **Files to modify:** `src/models/__init__.py`
- **Verification:**
  ```bash
  python -c "from src.models.order import OrderStatus, OrderCreate, OrderResponse, OrderDB; print('Order models imported successfully'); print('Statuses:', [s.value for s in OrderStatus])"
  ```
  Expected output: `Order models imported successfully` and `Statuses: ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']`.
- **Commit:** `feat(models): add Order domain models with status enum and Pydantic schemas`

### Task 2.3 — Implement OrderRepository

- [ ] Create `src/repositories/order_repository.py` with class `OrderRepository` accepting an async `AsyncSession`. Methods: `create(order_data: OrderCreate, total_amount: Decimal) -> OrderDB`, `get_by_id(order_id: UUID) -> OrderDB | None`, `get_by_idempotency_key(key: str) -> OrderDB | None`, `update_status(order_id: UUID, new_status: OrderStatus) -> OrderDB | None` (also updates `updated_at`), `get_expired_pending_orders(threshold_minutes: int) -> list[OrderDB]` (queries for `status == 'pending'` AND `created_at < now() - threshold_minutes`).
- **Files to create:** `src/repositories/order_repository.py`
- **Files to modify:** `src/repositories/__init__.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_repository.py -v 2>&1 | tail -3
  ```
  Expected output: `7 passed` — all repository tests now pass.
- **Commit:** `feat(repo): add OrderRepository with idempotency key lookup and expiry query`

### Quality Gate — Chunk 2

- [ ] Run `python -m pytest tests/test_order_repository.py -v` — all 7 tests pass.
- [ ] Run `python -c "from src.models.order import OrderStatus; print(OrderStatus.pending.value)"` — prints `pending`.

---

## Chunk 3: Service Layer and API

**Goal:** Build the OrderService with state machine validation and idempotent creation, then expose all endpoints via FastAPI router.

**Source refs:** SDD — OrderService state machine, idempotency; SRS — FR-010 through FR-015, FR-018; ADR-005

### Task 3.1 — Write unit tests for OrderService

- [ ] Create `tests/test_order_service.py` with test cases: (1) `create_order` computes `total_amount` correctly, (2) `create_order` with duplicate `idempotency_key` returns existing order (not error), (3) `cancel_order` from `pending` succeeds, (4) `cancel_order` from `confirmed` succeeds, (5) `cancel_order` from `shipped` raises `InvalidStateTransitionError`, (6) `cancel_order` from `cancelled` raises `InvalidStateTransitionError`, (7) `confirm_order` from `pending` succeeds, (8) `confirm_order` from `confirmed` raises `InvalidStateTransitionError`, (9) `ship_order` from `confirmed` succeeds, (10) `deliver_order` from `shipped` succeeds, (11) `get_order` returns order when found, (12) `get_order` raises `OrderNotFoundError` when not found. Mock the repository.
- **Files to create:** `tests/test_order_service.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_service.py -v 2>&1 | tail -5
  ```
  Expected output: 12 tests collected, all `FAILED` because service module does not exist yet.
- **Commit:** `test(order): add unit tests for OrderService with state machine coverage`

### Task 3.2 — Implement OrderService with state machine and idempotency

- [ ] Create `src/services/order_service.py` with class `OrderService` accepting `OrderRepository`. Define `VALID_TRANSITIONS` as a dict mapping `OrderStatus` to a set of allowed next statuses: `{pending: {confirmed, cancelled}, confirmed: {shipped, cancelled}, shipped: {delivered}}`. Methods: `create_order(data: OrderCreate) -> OrderResponse` (computes total, attempts insert, catches unique violation on idempotency_key and returns existing order per ADR-005), `get_order(order_id: UUID) -> OrderResponse`, `cancel_order(order_id: UUID) -> OrderResponse`, `confirm_order(order_id: UUID) -> OrderResponse`, `ship_order(order_id: UUID) -> OrderResponse`, `deliver_order(order_id: UUID) -> OrderResponse`. Private method `_transition(order_id: UUID, target_status: OrderStatus) -> OrderResponse` validates against `VALID_TRANSITIONS`. Add `InvalidStateTransitionError` and `OrderNotFoundError` to `src/services/exceptions.py`.
- **Files to create:** `src/services/order_service.py`
- **Files to modify:** `src/services/exceptions.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_service.py -v 2>&1 | tail -3
  ```
  Expected output: `12 passed` — all service tests pass including state machine and idempotency tests.
- **Commit:** `feat(service): add OrderService with state machine validation and idempotent creation`

### Task 3.3 — Write integration tests for order API endpoints

- [ ] Create `tests/test_api_orders.py` with integration tests using `httpx.AsyncClient`: (1) POST `/api/v1/orders` returns 201 with valid order, (2) POST with same idempotency_key returns 200 with same order (FR-018), (3) GET `/api/v1/orders/{id}` returns 200, (4) GET nonexistent returns 404, (5) POST `/api/v1/orders/{id}/cancel` from pending returns 200, (6) POST `/api/v1/orders/{id}/cancel` from shipped returns 409, (7) POST `/api/v1/orders/{id}/confirm` from pending returns 200, (8) POST `/api/v1/orders/{id}/ship` from confirmed returns 200, (9) POST `/api/v1/orders/{id}/deliver` from shipped returns 200.
- **Files to create:** `tests/test_api_orders.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_api_orders.py -v 2>&1 | tail -5
  ```
  Expected output: 9 tests collected, all `FAILED` because the router does not exist yet.
- **Commit:** `test(api): add integration tests for order endpoints`

### Task 3.4 — Implement FastAPI order router

- [ ] Create `src/api/v1/orders.py` with a FastAPI `APIRouter` prefixed at `/api/v1/orders`. Endpoints: `POST /` (FR-010, returns 201 or 200 for idempotent hit), `GET /{order_id}` (FR-011), `POST /{order_id}/cancel` (FR-012), `POST /{order_id}/confirm` (FR-013), `POST /{order_id}/ship` (FR-014), `POST /{order_id}/deliver` (FR-015). Exception handlers: `OrderNotFoundError` -> 404, `InvalidStateTransitionError` -> 409. Register the router in `src/api/app.py`.
- **Files to create:** `src/api/v1/orders.py`
- **Files to modify:** `src/api/app.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_api_orders.py -v 2>&1 | tail -3
  ```
  Expected output: `9 passed` — all integration tests pass.
- **Commit:** `feat(api): add order endpoints with idempotent creation and state transitions`

### Quality Gate — Chunk 3

- [ ] Run `python -m pytest tests/test_order_service.py tests/test_api_orders.py -v` — all 21 tests pass.
- [ ] Run `python -m pytest tests/ -v --tb=short` — no regressions in existing user tests.

---

## Chunk 4: Background Jobs and Webhook Notifications

**Goal:** Implement the OrderExpiryWorker as a Celery beat task and the WebhookNotifier with retry logic. These are the async/background components of the order processing system.

**Source refs:** SDD — OrderExpiryWorker, WebhookNotifier; SRS — FR-016, FR-017

### Task 4.1 — Write tests for WebhookNotifier

- [ ] Create `tests/test_webhook_notifier.py` with test cases: (1) successful webhook sends POST with correct payload (`order_id`, `old_status`, `new_status`, `timestamp`), (2) webhook retries on HTTP 500 up to 3 times with exponential backoff, (3) webhook logs failure after all retries exhausted, (4) webhook enqueues final retry Celery task after all immediate retries fail, (5) webhook does not retry on HTTP 4xx errors (except 429). Use `unittest.mock.patch` to mock `httpx.AsyncClient`.
- **Files to create:** `tests/test_webhook_notifier.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_webhook_notifier.py -v 2>&1 | tail -5
  ```
  Expected output: 5 tests collected, all `FAILED` because notifier module does not exist yet.
- **Commit:** `test(webhook): add tests for WebhookNotifier with retry scenarios`

### Task 4.2 — Implement WebhookNotifier

- [ ] Create `src/services/webhook_notifier.py` with class `WebhookNotifier`. Constructor accepts `webhook_url: str` and optional `max_retries: int = 3`. Method `notify(order_id: UUID, old_status: str, new_status: str) -> bool`: builds JSON payload with `order_id`, `old_status`, `new_status`, `timestamp` (ISO 8601), sends POST via `httpx.AsyncClient`. On failure, retries with exponential backoff (1s, 2s, 4s). After all retries fail, logs the error and calls `enqueue_final_retry.delay(order_id, old_status, new_status)`. Do not retry on 4xx errors (except 429).
- **Files to create:** `src/services/webhook_notifier.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_webhook_notifier.py -v 2>&1 | tail -3
  ```
  Expected output: `5 passed` — all webhook tests pass.
- **Commit:** `feat(webhook): add WebhookNotifier with exponential backoff retry`

### Task 4.3 — Write tests for OrderExpiryWorker

- [ ] Create `tests/test_order_expiry_worker.py` with test cases: (1) worker queries for pending orders older than 30 minutes, (2) worker transitions each expired order to `cancelled`, (3) worker calls `WebhookNotifier.notify` for each expired order, (4) worker handles empty result set gracefully (no errors, no webhook calls), (5) worker handles database errors gracefully (logs error, does not crash). Mock the repository and notifier.
- **Files to create:** `tests/test_order_expiry_worker.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_expiry_worker.py -v 2>&1 | tail -5
  ```
  Expected output: 5 tests collected, all `FAILED` because worker module does not exist yet.
- **Commit:** `test(worker): add tests for OrderExpiryWorker`

### Task 4.4 — Implement OrderExpiryWorker as Celery beat task

- [ ] Create `src/workers/order_expiry.py` with a Celery task `expire_stale_orders` decorated with `@celery_app.task`. The task: (1) queries `OrderRepository.get_expired_pending_orders(threshold_minutes=30)`, (2) for each expired order, calls `OrderRepository.update_status(order.id, OrderStatus.cancelled)`, (3) calls `WebhookNotifier.notify(order.id, 'pending', 'cancelled')` for each, (4) logs the count of expired orders. Create `src/workers/__init__.py`. Configure Celery beat schedule in `src/workers/celery_config.py` with `expire_stale_orders` running every 300 seconds (5 minutes).
- **Files to create:** `src/workers/order_expiry.py`, `src/workers/__init__.py`, `src/workers/celery_config.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_expiry_worker.py -v 2>&1 | tail -3
  ```
  Expected output: `5 passed` — all worker tests pass.
- **Commit:** `feat(worker): add OrderExpiryWorker Celery beat task with 5-minute schedule`

### Task 4.5 — Implement final retry Celery task for webhooks

- [ ] Create `src/workers/webhook_retry.py` with a Celery task `enqueue_final_retry` that accepts `order_id`, `old_status`, `new_status` and makes one final attempt to send the webhook. If this also fails, log at ERROR level with full context. This task is called by `WebhookNotifier` after all immediate retries are exhausted.
- **Files to create:** `src/workers/webhook_retry.py`
- **Files to modify:** `src/workers/celery_config.py` (register the task)
- **Verification:**
  ```bash
  python -c "from src.workers.webhook_retry import enqueue_final_retry; print('Final retry task imported successfully')"
  ```
  Expected output: `Final retry task imported successfully`.
- **Commit:** `feat(worker): add webhook final retry Celery task`

### Task 4.6 — Integrate WebhookNotifier into OrderService

- [ ] Modify `src/services/order_service.py` to accept a `WebhookNotifier` instance. After every successful status transition in `_transition()`, call `notifier.notify(order_id, old_status, new_status)`. The notification is fire-and-forget — failures in the notifier must not cause the status transition to fail or roll back.
- **Files to modify:** `src/services/order_service.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_service.py -v 2>&1 | tail -3
  ```
  Expected output: `12 passed` — existing service tests still pass (notifier is mocked or optional).
- **Commit:** `feat(service): integrate WebhookNotifier into OrderService status transitions`

### Quality Gate — Chunk 4

- [ ] Run `python -m pytest tests/test_webhook_notifier.py tests/test_order_expiry_worker.py -v` — all 10 tests pass.
- [ ] Run `python -m pytest tests/test_order_service.py -v` — no regressions, 12 tests pass.
- [ ] Run `python -c "from src.workers.celery_config import celery_app; print(celery_app.conf.beat_schedule)"` — shows `expire_stale_orders` with 300-second interval.

---

## Chunk 5: End-to-End Integration Tests and Final Quality Gate

**Goal:** Validate the complete order processing flow end-to-end, including webhook delivery and background job execution. Run the full quality suite.

**Source refs:** SRS — FR-010 through FR-018 (all)

### Task 5.1 — Write end-to-end order lifecycle test

- [ ] Create `tests/test_order_lifecycle_e2e.py` with a single comprehensive test that exercises the full order lifecycle: (1) create a user, (2) create an order (POST, 201), (3) repeat with same idempotency key (POST, 200, same order returned), (4) confirm the order (POST confirm, 200), (5) attempt to cancel confirmed order (POST cancel, expect 200 since confirmed->cancelled is valid), (6) create another order, (7) confirm it, (8) ship it, (9) deliver it, (10) attempt to cancel delivered order (expect 409). Assert correct status at each step.
- **Files to create:** `tests/test_order_lifecycle_e2e.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_lifecycle_e2e.py -v 2>&1 | tail -5
  ```
  Expected output: `1 passed` — full lifecycle test passes.
- **Commit:** `test(e2e): add end-to-end order lifecycle test`

### Task 5.2 — Write webhook integration test with mock server

- [ ] Create `tests/test_webhook_integration.py` with tests using a mock HTTP server (via `pytest-httpserver` or `respx`): (1) create an order and confirm it — verify webhook was called with correct payload containing `old_status: pending, new_status: confirmed`, (2) simulate webhook server returning 500 — verify retry happens 3 times, (3) simulate webhook server returning 500 on all retries — verify final retry Celery task is enqueued.
- **Files to create:** `tests/test_webhook_integration.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_webhook_integration.py -v 2>&1 | tail -3
  ```
  Expected output: `3 passed` — all webhook integration tests pass.
- **Commit:** `test(webhook): add webhook integration tests with mock server`

### Task 5.3 — Write background job integration test

- [ ] Create `tests/test_order_expiry_integration.py` with tests: (1) insert 3 orders in `pending` status with `created_at` set to 35 minutes ago, insert 2 orders in `pending` with `created_at` set to 10 minutes ago, run `expire_stale_orders` task synchronously — verify only the 3 old orders are cancelled, (2) verify webhook notifications were sent for each of the 3 expired orders, (3) run `expire_stale_orders` again — verify 0 orders are expired (idempotent).
- **Files to create:** `tests/test_order_expiry_integration.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_order_expiry_integration.py -v 2>&1 | tail -3
  ```
  Expected output: `3 passed` — all expiry integration tests pass.
- **Commit:** `test(worker): add order expiry integration tests`

### Task 5.4 — Run full quality gate

- [ ] Run the linter, type checker, and complete test suite across the entire project. Fix any issues found.
- **Files to modify:** (any files with lint/type errors)
- **Verification:**
  ```bash
  ruff check src/ tests/ && mypy src/ --strict && python -m pytest tests/ -v --tb=short 2>&1 | tail -10
  ```
  Expected output: ruff reports no issues, mypy reports `Success: no issues found`, pytest reports all tests pass. Expected total: approximately 55-60 tests across all test files.
- **Commit:** `chore(quality): pass full lint, type check, and test suite for order processing`

### Quality Gate — Chunk 5

- [ ] `ruff check src/ tests/` — zero violations.
- [ ] `mypy src/ --strict` — zero errors.
- [ ] `python -m pytest tests/ -v` — all tests pass (expect ~55-60 total).
- [ ] `alembic downgrade base && alembic upgrade head` — full migration round-trip clean.
- [ ] `python -c "from src.workers.celery_config import celery_app; print('Celery app OK')"` — Celery app initializes.
- [ ] All SRS requirements FR-010 through FR-018 covered by at least one test.
