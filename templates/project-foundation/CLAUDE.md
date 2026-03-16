---
title: "CLAUDE.md Project Configuration Template"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Draft
version: "1.0.0"
last_updated: "YYYY-MM-DD"
purpose: >
  Provide Claude Code with persistent project context so every session starts
  with accurate knowledge of the codebase, conventions, and toolchain.
sop_version: "1.0.0"
---

# CLAUDE.md

> This file is the **single source of truth** that Claude Code reads at the
> start of every session. Keep it accurate, keep it current.

---

## Project Overview

<!-- [CUSTOMIZE] Replace this entire block with your project's elevator pitch. -->

**Name:** [CUSTOMIZE] project-name
**Repository:** [CUSTOMIZE] https://github.com/org/project-name
**Language / Runtime:** [CUSTOMIZE] e.g., TypeScript 5.x / Node 20 LTS
**Framework:** [CUSTOMIZE] e.g., Next.js 14 (App Router)
**Primary Database:** [CUSTOMIZE] e.g., PostgreSQL 16 via Prisma ORM
**Hosting:** [CUSTOMIZE] e.g., AWS ECS Fargate behind ALB

One-liner: [CUSTOMIZE] "A brief sentence describing what this system does and for whom."

---

## Commands

### Project Setup

```bash
# [CUSTOMIZE] Clone and bootstrap
git clone <repo-url> && cd <project-name>
cp .env.example .env.local          # then fill in secrets
npm install                          # or: pnpm install / yarn
npx prisma migrate dev               # [CUSTOMIZE] database setup command
npm run dev                          # start local dev server
```

### Quality Gates

```bash
# Lint
npm run lint                         # [CUSTOMIZE] your lint command

# Type-check
npm run typecheck                    # [CUSTOMIZE] your typecheck command

# Unit tests
npm run test                         # [CUSTOMIZE] your unit test command

# All quality gates (run before every PR)
npm run lint && npm run typecheck && npm run test
```

### Run a Single Test

```bash
# [CUSTOMIZE] Adjust for your test runner (Jest, Vitest, pytest, go test, etc.)
npm run test -- --testPathPattern="path/to/file"   # Jest
npx vitest run src/module/file.test.ts             # Vitest
```

### Integration / E2E Tests

```bash
# [CUSTOMIZE] Integration tests that hit real services (DB, APIs)
npm run test:integration

# [CUSTOMIZE] End-to-end browser tests
npm run test:e2e                     # e.g., Playwright, Cypress
```

### Docker

```bash
# [CUSTOMIZE] Local containerized development
docker compose up -d                 # start all services
docker compose down                  # stop all services
docker compose logs -f app           # tail application logs
docker compose exec app sh           # shell into the running container
```

### Database

```bash
# [CUSTOMIZE] Adjust for your ORM / migration tool
npx prisma migrate dev               # apply migrations in dev
npx prisma migrate deploy            # apply migrations in prod
npx prisma studio                    # visual data browser
npx prisma db seed                   # seed development data
```

### Frontend

```bash
# [CUSTOMIZE] Frontend-specific commands
npm run dev                          # dev server with HMR
npm run build                        # production build
npm run storybook                    # component explorer
```

---

## Architecture

<!-- [CUSTOMIZE] Describe high-level architecture. Reference your SDD for details. -->

```
[CUSTOMIZE] ASCII or Mermaid diagram of your system architecture.

Example:
┌──────────┐    ┌───────────┐    ┌──────────┐
│  Client   │───▶│  API GW   │───▶│  Service │
│ (Next.js) │    │ (Express) │    │  Layer   │
└──────────┘    └───────────┘    └────┬─────┘
                                      │
                                 ┌────▼─────┐
                                 │ Postgres  │
                                 └──────────┘
```

### Key Directories

```
[CUSTOMIZE]
src/
├── app/              # Next.js App Router pages and layouts
├── components/       # Shared React components
├── lib/              # Core business logic, utilities
├── server/           # Server-side modules (API routes, services)
├── db/               # Database schema, migrations, seeds
└── test/             # Test utilities, fixtures, factories
```

---

## Key Patterns

<!-- [CUSTOMIZE] List the architectural and coding patterns this project follows. -->

1. **Repository Pattern** — All database access goes through repository modules in `src/server/repositories/`. Never call the ORM directly from route handlers.
2. **Service Layer** — Business logic lives in `src/server/services/`. Services call repositories; route handlers call services.
3. **Result Types** — Functions that can fail return `{ success: true, data } | { success: false, error }` instead of throwing.
4. **Dependency Injection** — Services accept their dependencies as constructor arguments for testability.
5. **Feature Flags** — All new user-facing features are gated behind feature flags evaluated at runtime.

[CUSTOMIZE] Add or remove patterns to match your project.

---

## Code Style

### General Rules

- **Max line length:** 100 characters (enforced by Prettier/formatter).
- **Indentation:** 2 spaces (no tabs).
- **Imports:** Absolute imports using `@/` alias from project root.
- **File naming:** `kebab-case.ts` for modules, `PascalCase.tsx` for React components.
- **No default exports** except for Next.js pages/layouts that require them.
- **Explicit return types** on all exported functions.
- **No `any`** — use `unknown` and narrow with type guards.

### Commit Conventions (Conventional Commits)

Every commit message MUST follow [Conventional Commits v1.0.0](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

**Types:**
| Type       | When to use                                      |
|------------|--------------------------------------------------|
| `feat`     | A new feature visible to users                   |
| `fix`      | A bug fix                                        |
| `docs`     | Documentation only changes                       |
| `style`    | Formatting, missing semicolons (no logic change) |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf`     | Performance improvement                          |
| `test`     | Adding or correcting tests                       |
| `build`    | Build system or external dependency changes      |
| `ci`       | CI configuration changes                         |
| `chore`    | Other changes that don't modify src or test      |

**Breaking changes:** Add `!` after scope — `feat(api)!: remove deprecated endpoint` — and include a `BREAKING CHANGE:` footer.

**Scope:** Use the top-level domain area: `auth`, `billing`, `api`, `ui`, `db`, `infra`, `ci`.

### Testing Conventions

- **File co-location:** Tests live next to the module they test: `widget.ts` / `widget.test.ts`.
- **Naming:** `describe('ModuleName')` → `it('should <expected behavior> when <condition>')`.
- **Arrange-Act-Assert:** Every test follows AAA structure with blank-line separators.
- **Factories over fixtures:** Use factory functions (`createUser()`, `createOrder()`) to generate test data with sensible defaults. Override only what the test cares about.
- **No test interdependence:** Each test must pass in isolation and in any order.
- **Mock boundaries, not internals:** Mock at the repository/HTTP boundary, never mock private functions.
- **Coverage thresholds:** [CUSTOMIZE] e.g., 80% line coverage, 70% branch coverage.

### Logging Requirements

- Use structured JSON logging via [CUSTOMIZE] e.g., `pino`, `winston`, `slog`.
- Every log line MUST include: `timestamp`, `level`, `message`, `correlationId`.
- **Levels:**
  - `error` — unrecoverable failures requiring operator attention.
  - `warn` — recoverable anomalies (retries, fallbacks).
  - `info` — significant business events (user signup, order placed).
  - `debug` — developer-only detail; never enable in production.
- **Never log:** PII, secrets, tokens, passwords, full credit card numbers.

---

## Environment Setup

### Required Tooling

| Tool         | Version  | Install                               |
|--------------|----------|---------------------------------------|
| [CUSTOMIZE]  | [CUSTOMIZE] | [CUSTOMIZE]                        |
| Node.js      | >= 20    | `nvm install 20`                      |
| pnpm         | >= 8     | `corepack enable`                     |
| Docker       | >= 24    | https://docs.docker.com/get-docker/   |
| PostgreSQL   | 16       | Via Docker or `brew install postgresql@16` |

### Environment Variables

All variables are documented in `.env.example`. Required secrets for local dev:

| Variable              | Description                          | Where to get it          |
|-----------------------|--------------------------------------|--------------------------|
| `DATABASE_URL`        | Postgres connection string           | Local Docker instance    |
| [CUSTOMIZE]           | [CUSTOMIZE]                          | [CUSTOMIZE]              |

> **Important:** Never commit `.env` files. The `.gitignore` already excludes them.

---

## Project-Specific Gotchas

<!-- [CUSTOMIZE] Document the sharp edges. These save hours of debugging. -->

1. **[CUSTOMIZE]** e.g., "The `users` table uses soft deletes. Always filter on `deleted_at IS NULL` unless you explicitly need deleted records."
2. **[CUSTOMIZE]** e.g., "Next.js middleware runs on the Edge runtime — no Node.js APIs (fs, crypto.randomBytes). Use the Web Crypto API instead."
3. **[CUSTOMIZE]** e.g., "The Stripe webhook endpoint must receive the raw body. Do not apply JSON body parsing middleware to `/api/webhooks/stripe`."
4. **[CUSTOMIZE]** e.g., "CI runs on Ubuntu; file paths are case-sensitive. Importing `MyComponent` when the file is `myComponent.tsx` will pass locally on macOS but break in CI."

---

## SOP Version Tracking

This project was bootstrapped using the **Spec-Driven Development SOP**.

| Field                  | Value                                |
|------------------------|--------------------------------------|
| SOP Version            | [CUSTOMIZE] e.g., 1.0.0             |
| Bootstrap Date         | [CUSTOMIZE] YYYY-MM-DD              |
| Last SOP Sync          | [CUSTOMIZE] YYYY-MM-DD              |
| Deviations from SOP    | [CUSTOMIZE] List any intentional deviations or "None" |

> When the SOP is updated, review the changelog and update this section. Record
> any deviations so future contributors understand why this project differs.

---

## References

- [SDD](./SDD.md) — detailed system design
- [SRS](./SRS.md) — software requirements
- [PRD](./PRD.md) — product requirements
- [Implementation Plan](./implementation-plan.md) — current execution plan
