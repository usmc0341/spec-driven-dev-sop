# User Management Feature — Specification

## Project Context

This is a **new project** — greenfield, no existing codebase. We are building a user management microservice from scratch.

**Tech Stack:**
- Language/Framework: Python 3.12, FastAPI
- Database: PostgreSQL 16
- ORM: SQLAlchemy 2.0 (async)
- Testing: pytest, pytest-asyncio, httpx (for async test client)
- Migrations: Alembic

## Software Design Document (SDD)

### Component: UserService

The `UserService` class encapsulates all business logic for user lifecycle management. It acts as the intermediary between the API layer and the data access layer. Responsibilities include input validation beyond schema-level checks (e.g., duplicate email detection), orchestrating repository calls, and raising domain-specific exceptions when invariants are violated.

### Component: UserRepository

The `UserRepository` class provides a data access abstraction over the `users` table. It exposes async methods for CRUD operations and handles SQLAlchemy session management. All database queries are isolated here — no raw SQL leaks into the service layer.

### Database Schema: `users` Table

| Column       | Type                     | Constraints                        |
|--------------|--------------------------|------------------------------------|
| id           | UUID                     | PRIMARY KEY, DEFAULT gen_random_uuid() |
| email        | VARCHAR(255)             | NOT NULL, UNIQUE                   |
| name         | VARCHAR(255)             | NOT NULL                           |
| created_at   | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT now()            |
| updated_at   | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT now()            |

## Software Requirements Specification (SRS)

### FR-001: Create User

The system shall accept a POST request to `/api/v1/users` with a JSON body containing `email` (string, valid email format) and `name` (string, 1-255 characters). On success, the system shall return HTTP 201 with the full user object including the generated `id`, `created_at`, and `updated_at` fields. If the email already exists, the system shall return HTTP 409 Conflict.

### FR-002: Get User

The system shall accept a GET request to `/api/v1/users/{user_id}` where `user_id` is a valid UUID. On success, the system shall return HTTP 200 with the full user object. If the user does not exist, the system shall return HTTP 404 Not Found.

### FR-003: Update User

The system shall accept a PATCH request to `/api/v1/users/{user_id}` with a JSON body containing optional fields `email` and `name`. On success, the system shall return HTTP 200 with the updated user object and a refreshed `updated_at` timestamp. If the user does not exist, return HTTP 404. If the new email conflicts with an existing user, return HTTP 409.

### FR-004: Delete User

The system shall accept a DELETE request to `/api/v1/users/{user_id}`. On success, the system shall return HTTP 204 No Content. If the user does not exist, the system shall return HTTP 404 Not Found. Deletion is a hard delete — the row is removed from the database.

## Architecture Decision Records

### ADR-001: Use UUID for User IDs

**Status:** Accepted

**Context:** We need a primary key strategy for the users table. Options considered: auto-incrementing integers, UUIDs (v4), and ULIDs.

**Decision:** Use UUID v4 as the primary key for all user records. UUIDs are generated via PostgreSQL's `gen_random_uuid()` function.

**Consequences:**
- IDs are not sequential, preventing enumeration attacks.
- Slightly larger storage footprint than integers (16 bytes vs 4 bytes).
- No application-level ID generation needed — the database handles it.
- Indexes on UUID columns are slightly less performant than integer indexes, but acceptable at our expected scale.
