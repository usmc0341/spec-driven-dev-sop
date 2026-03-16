REQUIRED: use superpowers:executing-plans

# Implementation Plan: User Management Feature

## Metadata

| Field          | Value                                          |
|----------------|------------------------------------------------|
| Feature        | User Management CRUD                           |
| Date           | 2026-03-16                                     |
| Tech Stack     | Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy 2.0, Alembic, pytest |
| Source Specs   | SDD (UserService, UserRepository, users table), SRS (FR-001 through FR-004), ADR-001 |
| Project Status | New (greenfield)                               |

---

## Chunk 1: Database Migration

**Goal:** Create the `users` table with UUID primary key, email uniqueness constraint, and timestamp columns. Implements the schema from the SDD and satisfies ADR-001.

**Source refs:** SDD — users table schema, ADR-001

### Task 1.1 — Create Alembic migration for `users` table

- [ ] Create `alembic/versions/001_create_users_table.py` with an `upgrade()` function that creates the `users` table with columns: `id` (UUID, primary key, server_default=`gen_random_uuid()`), `email` (VARCHAR(255), NOT NULL, UNIQUE), `name` (VARCHAR(255), NOT NULL), `created_at` (TIMESTAMP WITH TIME ZONE, NOT NULL, server_default=`now()`), `updated_at` (TIMESTAMP WITH TIME ZONE, NOT NULL, server_default=`now()`).
- **Files to create:** `alembic/versions/001_create_users_table.py`
- **Verification:**
  ```bash
  alembic upgrade head
  ```
  Expected output: migration applies without errors, message includes `Running upgrade  -> 001, create users table`.
- **Commit:** `feat(db): add users table migration with UUID primary key`

### Task 1.2 — Add rollback function to migration

- [ ] In `alembic/versions/001_create_users_table.py`, implement the `downgrade()` function that drops the `users` table.
- **Files to modify:** `alembic/versions/001_create_users_table.py`
- **Verification:**
  ```bash
  alembic downgrade -1 && alembic upgrade head
  ```
  Expected output: downgrade succeeds with `Running downgrade 001 ->`, then upgrade reapplies cleanly.
- **Commit:** `feat(db): add rollback support to users table migration`

### Quality Gate — Chunk 1

- [ ] Run `alembic upgrade head` — migration applies cleanly.
- [ ] Run `alembic downgrade base && alembic upgrade head` — full round-trip succeeds.

---

## Chunk 2: Domain Models and Service Layer

**Goal:** Build the Pydantic request/response models, the repository for data access, the service for business logic, and the FastAPI router exposing all four CRUD endpoints. Implements FR-001 through FR-004.

**Source refs:** SDD — UserService, UserRepository; SRS — FR-001, FR-002, FR-003, FR-004

### Task 2.1 — Write unit tests for UserService

- [ ] Create `tests/test_user_service.py` with pytest test cases covering: (1) `create_user` returns a user with a UUID id and correct email/name, (2) `create_user` raises `DuplicateEmailError` when email exists, (3) `get_user` returns user when found, (4) `get_user` raises `UserNotFoundError` when not found, (5) `update_user` returns updated fields, (6) `update_user` raises `UserNotFoundError` for missing user, (7) `delete_user` succeeds for existing user, (8) `delete_user` raises `UserNotFoundError` for missing user. Use `unittest.mock.AsyncMock` to mock the repository.
- **Files to create:** `tests/test_user_service.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_user_service.py -v 2>&1 | tail -5
  ```
  Expected output: all 8 tests listed, all show `FAILED` (red) because the service module does not exist yet. This confirms tests are correctly written and will catch implementation issues.
- **Commit:** `test(user): add unit tests for UserService`

### Task 2.2 — Create Pydantic models

- [ ] Create `src/models/user.py` with three Pydantic models: `UserCreate` (fields: `email` as EmailStr, `name` as str with max_length=255), `UserUpdate` (fields: `email` as Optional[EmailStr], `name` as Optional[str]), and `UserResponse` (fields: `id` as UUID, `email` as str, `name` as str, `created_at` as datetime, `updated_at` as datetime; use `model_config = ConfigDict(from_attributes=True)`). Also define `UserDB` as a SQLAlchemy declarative model mapped to the `users` table.
- **Files to create:** `src/models/user.py`, `src/models/__init__.py`, `src/__init__.py`
- **Verification:**
  ```bash
  python -c "from src.models.user import UserCreate, UserResponse, UserUpdate, UserDB; print('Models imported successfully')"
  ```
  Expected output: `Models imported successfully`
- **Commit:** `feat(models): add Pydantic and SQLAlchemy user models`

### Task 2.3 — Implement UserRepository

- [ ] Create `src/repositories/user_repository.py` with class `UserRepository` that accepts an async SQLAlchemy `AsyncSession`. Methods: `create(user_data: UserCreate) -> UserDB`, `get_by_id(user_id: UUID) -> UserDB | None`, `get_by_email(email: str) -> UserDB | None`, `update(user_id: UUID, user_data: UserUpdate) -> UserDB | None`, `delete(user_id: UUID) -> bool`. All methods use async/await with the session.
- **Files to create:** `src/repositories/user_repository.py`, `src/repositories/__init__.py`
- **Verification:**
  ```bash
  python -c "from src.repositories.user_repository import UserRepository; print('Repository imported successfully')"
  ```
  Expected output: `Repository imported successfully`
- **Commit:** `feat(repo): add UserRepository with async CRUD operations`

### Task 2.4 — Implement UserService

- [ ] Create `src/services/user_service.py` with class `UserService` that accepts a `UserRepository` instance. Methods: `create_user(data: UserCreate) -> UserResponse` (checks for duplicate email via repository, raises `DuplicateEmailError` if found), `get_user(user_id: UUID) -> UserResponse` (raises `UserNotFoundError` if not found), `update_user(user_id: UUID, data: UserUpdate) -> UserResponse` (raises `UserNotFoundError` or `DuplicateEmailError`), `delete_user(user_id: UUID) -> None` (raises `UserNotFoundError` if not found). Define custom exceptions in `src/services/exceptions.py`.
- **Files to create:** `src/services/user_service.py`, `src/services/exceptions.py`, `src/services/__init__.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_user_service.py -v 2>&1 | tail -3
  ```
  Expected output: `8 passed` — all unit tests now pass with the real service implementation.
- **Commit:** `feat(service): add UserService with business logic and custom exceptions`

### Task 2.5 — Implement FastAPI router

- [ ] Create `src/api/v1/users.py` with a FastAPI `APIRouter` prefixed at `/api/v1/users`. Endpoints: `POST /` returns 201 with `UserResponse` (FR-001), `GET /{user_id}` returns 200 with `UserResponse` (FR-002), `PATCH /{user_id}` returns 200 with `UserResponse` (FR-003), `DELETE /{user_id}` returns 204 (FR-004). Add exception handlers that convert `UserNotFoundError` to 404 and `DuplicateEmailError` to 409. Register the router in `src/api/app.py`.
- **Files to create:** `src/api/v1/users.py`, `src/api/v1/__init__.py`, `src/api/__init__.py`, `src/api/app.py`
- **Verification:**
  ```bash
  python -c "from src.api.app import app; print([r.path for r in app.routes])"
  ```
  Expected output: list includes `'/api/v1/users'`, `'/api/v1/users/{user_id}'`.
- **Commit:** `feat(api): add FastAPI user CRUD endpoints`

### Quality Gate — Chunk 2

- [ ] Run `python -m pytest tests/test_user_service.py -v` — all 8 unit tests pass.
- [ ] Run `python -c "from src.api.app import app; print('App OK')"` — app assembles without import errors.

---

## Chunk 3: Integration Tests and Quality Gate

**Goal:** Add integration tests that exercise the full HTTP request/response cycle against a real test database, then run the complete quality gate.

**Source refs:** SRS — FR-001, FR-002, FR-003, FR-004

### Task 3.1 — Write integration tests for API endpoints

- [ ] Create `tests/test_api_users.py` with integration tests using `httpx.AsyncClient` and a test PostgreSQL database. Tests: (1) POST `/api/v1/users` returns 201 and a valid UUID in the response body, (2) POST with duplicate email returns 409, (3) GET `/api/v1/users/{id}` returns 200 with correct data, (4) GET with nonexistent UUID returns 404, (5) PATCH updates fields and returns 200, (6) PATCH with nonexistent UUID returns 404, (7) DELETE returns 204, (8) DELETE with nonexistent UUID returns 404. Create `tests/conftest.py` with fixtures for async client, test database session, and test user factory.
- **Files to create:** `tests/test_api_users.py`, `tests/conftest.py`
- **Verification:**
  ```bash
  python -m pytest tests/test_api_users.py -v 2>&1 | tail -3
  ```
  Expected output: `8 passed` — all integration tests pass.
- **Commit:** `test(api): add integration tests for user CRUD endpoints`

### Task 3.2 — Add database fixture teardown

- [ ] In `tests/conftest.py`, ensure the test database fixture applies migrations via `alembic upgrade head` at session start and runs `alembic downgrade base` at session teardown. Each test function should run inside a transaction that is rolled back after the test.
- **Files to modify:** `tests/conftest.py`
- **Verification:**
  ```bash
  python -m pytest tests/ -v --tb=short 2>&1 | tail -5
  ```
  Expected output: `16 passed` — all unit and integration tests pass with clean DB state.
- **Commit:** `test(fixtures): add transactional test isolation with alembic migrations`

### Task 3.3 — Run full quality gate

- [ ] Run the linter, type checker, and full test suite. Fix any issues found.
- **Files to modify:** (any files with lint/type errors)
- **Verification:**
  ```bash
  ruff check src/ tests/ && mypy src/ --strict && python -m pytest tests/ -v --tb=short
  ```
  Expected output: ruff reports no issues, mypy reports `Success: no issues found`, pytest reports `16 passed`.
- **Commit:** `chore(quality): pass full lint, type check, and test suite`

### Quality Gate — Chunk 3

- [ ] `ruff check src/ tests/` — zero violations.
- [ ] `mypy src/ --strict` — zero errors.
- [ ] `python -m pytest tests/ -v` — 16 tests, all passing.
- [ ] `alembic downgrade base && alembic upgrade head` — migration round-trip clean.
