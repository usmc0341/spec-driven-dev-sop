# Developer Onboarding Guide

| Field          | Value                                             |
|----------------|---------------------------------------------------|
| **Template**   | Developer Onboarding                              |
| **Version**    | 1.0.0                                             |
| **Updated**    | 2026-03-16                                        |
| **Owner**      | `[CUSTOMIZE]` Engineering Lead                    |
| **Audience**   | New developers joining the project                |
| **Status**     | Template                                          |

---

## 1. Prerequisites

Ensure the following tools are installed and meet minimum version requirements before proceeding.

<!-- [CUSTOMIZE] Replace tool names, versions, and links with your project's actual toolchain. -->

| Tool            | Min Version | Install Link                                         | Verify Command           |
|-----------------|-------------|------------------------------------------------------|--------------------------|
| Git             | 2.40+       | https://git-scm.com/downloads                        | `git --version`          |
| Node.js         | 20 LTS      | https://nodejs.org/                                   | `node --version`         |
| npm / pnpm      | 9+ / 8+     | Bundled with Node / https://pnpm.io/installation      | `npm --version`          |
| Docker Desktop  | 25+         | https://www.docker.com/products/docker-desktop        | `docker --version`       |
| Docker Compose  | 2.24+       | Bundled with Docker Desktop                           | `docker compose version` |
| PostgreSQL CLI  | 16+         | https://www.postgresql.org/download/                  | `psql --version`         |
| Redis CLI       | 7+          | https://redis.io/download                             | `redis-cli --version`    |
| AWS CLI         | 2.15+       | https://aws.amazon.com/cli/                           | `aws --version`          |
| Terraform       | 1.7+        | https://developer.hashicorp.com/terraform/install     | `terraform --version`    |
| Your IDE        | Latest      | `[CUSTOMIZE]` IDE download link                       | N/A                      |

<!-- [CUSTOMIZE] Add language-specific runtimes (Go, Python, Java, etc.) and any proprietary CLI tools your org requires. -->

---

## 2. One-Time Setup

Complete these steps exactly once when you first join the project.

<!-- [CUSTOMIZE] Adjust every step to match your project's repository layout, secrets management, and team conventions. -->

### 2.1 Clone the Repository

```bash
# [CUSTOMIZE] Replace with your org's repo URL
git clone git@github.com:your-org/your-project.git
cd your-project
```

### 2.2 Install Dependencies

```bash
# [CUSTOMIZE] Replace with your package manager command
npm ci
```

### 2.3 Configure Environment Variables

```bash
# Copy the example env file; never commit .env
cp .env.example .env
```

Edit `.env` and fill in the required values:

<!-- [CUSTOMIZE] List every env var that must be set for local development. -->

| Variable             | Description                        | How to Obtain                        |
|----------------------|------------------------------------|--------------------------------------|
| `DATABASE_URL`       | PostgreSQL connection string       | Auto-set by Docker; override if bare |
| `REDIS_URL`          | Redis connection string            | Auto-set by Docker; override if bare |
| `AUTH_SECRET`        | JWT signing key (local dev only)   | Generate: `openssl rand -hex 32`     |
| `EXTERNAL_API_KEY`   | `[CUSTOMIZE]` Third-party API key  | Request from team lead               |
| `LOG_LEVEL`          | Logging verbosity                  | Default: `debug` for local dev       |

### 2.4 Generate Local Certificates (if applicable)

```bash
# [CUSTOMIZE] Remove this section if your local dev does not use HTTPS
mkcert -install
mkcert localhost 127.0.0.1 ::1
```

### 2.5 Set Up Git Hooks

```bash
# [CUSTOMIZE] Replace with your hook manager (husky, lefthook, pre-commit, etc.)
npx husky install
```

### 2.6 Seed the Database

```bash
# [CUSTOMIZE] Replace with your migration and seed commands
npm run db:migrate
npm run db:seed
```

---

## 3. Run with Docker (Recommended)

<!-- [CUSTOMIZE] Replace all service names, ports, and profiles with your actual docker-compose configuration. -->

### 3.1 Start All Services

```bash
docker compose up -d
```

This brings up:

| Service       | Container Name      | Host Port | Container Port | Notes                    |
|---------------|---------------------|-----------|----------------|--------------------------|
| App (API)     | `project-api`       | 3000      | 3000           | Hot-reload enabled       |
| PostgreSQL    | `project-db`        | 5432      | 5432           | Data persisted in volume |
| Redis         | `project-cache`     | 6379      | 6379           | Ephemeral by default     |
| Localstack    | `project-aws`       | 4566      | 4566           | S3, SQS emulation        |

<!-- [CUSTOMIZE] Add or remove services to match your docker-compose.yml. -->

### 3.2 Verify Health

```bash
# All services should report "healthy"
docker compose ps

# Smoke test the API
curl -s http://localhost:3000/health | jq .
```

### 3.3 View Logs

```bash
# Tail all service logs
docker compose logs -f

# Tail a single service
docker compose logs -f project-api
```

### 3.4 Stop Services

```bash
docker compose down        # Stop and remove containers
docker compose down -v     # Also remove volumes (full reset)
```

---

## 4. Run without Docker

<!-- [CUSTOMIZE] Provide bare-metal instructions for developers who prefer or need to run outside containers. -->

### 4.1 Start Infrastructure Dependencies

```bash
# [CUSTOMIZE] Start database and cache natively
pg_ctl -D /usr/local/var/postgres start
redis-server --daemonize yes
```

### 4.2 Apply Migrations

```bash
# [CUSTOMIZE] Replace with your migration tool
npm run db:migrate
```

### 4.3 Start the Application

```bash
# [CUSTOMIZE] Replace with your start command
npm run dev
```

### 4.4 Verify

```bash
curl -s http://localhost:3000/health | jq .
```

---

## 5. Local Runtime Defaults

<!-- [CUSTOMIZE] Update this table to reflect every service and its default local port, protocol, and override mechanism. -->

| Service          | Default Port | Protocol | Override Env Var      | Notes                        |
|------------------|-------------|----------|-----------------------|------------------------------|
| API Server       | 3000        | HTTP     | `PORT`                | `[CUSTOMIZE]`                |
| Debug Inspector  | 9229        | TCP      | `DEBUG_PORT`          | Node.js inspector            |
| PostgreSQL       | 5432        | TCP      | `DATABASE_URL`        | `[CUSTOMIZE]`                |
| Redis            | 6379        | TCP      | `REDIS_URL`           | `[CUSTOMIZE]`                |
| Localstack       | 4566        | HTTP     | `AWS_ENDPOINT`        | S3, SQS, SNS emulation       |
| Storybook        | 6006        | HTTP     | `STORYBOOK_PORT`      | Frontend only; `[CUSTOMIZE]` |
| OpenAPI Docs     | 3000/docs   | HTTP     | N/A                   | Swagger UI                   |

### Port Override Instructions

Any port can be overridden via its corresponding environment variable. Set the value in your `.env` file or export it in your shell before starting the service:

```bash
# Example: run the API on port 8080 instead of 3000
export PORT=8080
npm run dev
```

When overriding ports, ensure no other local process is bound to the same port. Use `lsof -i :<port>` (macOS/Linux) or `netstat -ano | findstr :<port>` (Windows) to check.

---

## 6. Day-to-Day Commands

<!-- [CUSTOMIZE] Replace every command with your project's actual scripts from package.json, Makefile, or Taskfile. -->

| Task                        | Command                          | Notes                                     |
|-----------------------------|----------------------------------|-------------------------------------------|
| Start dev server            | `npm run dev`                    | Hot-reload enabled                        |
| Run all tests               | `npm test`                       | Unit + integration                        |
| Run unit tests only         | `npm run test:unit`              | Fast; no external deps                    |
| Run integration tests       | `npm run test:integration`       | Requires running DB                       |
| Run e2e tests               | `npm run test:e2e`               | Requires full stack via Docker            |
| Lint code                   | `npm run lint`                   | ESLint + Prettier                         |
| Lint and auto-fix           | `npm run lint:fix`               | Safe to run before committing             |
| Type check                  | `npm run typecheck`              | TypeScript strict mode                    |
| Generate API client         | `npm run codegen`                | From OpenAPI spec                         |
| Build for production        | `npm run build`                  | Output in `dist/`                         |
| Database migration (up)     | `npm run db:migrate`             | Applies pending migrations                |
| Database migration (create) | `npm run db:migrate:create`      | Scaffolds a new migration file            |
| Database seed               | `npm run db:seed`                | Idempotent; safe to re-run                |
| Database reset              | `npm run db:reset`               | Drops, recreates, migrates, seeds         |

---

## 7. Common Failure Signatures

When something goes wrong locally, check this table first before escalating.

<!-- [CUSTOMIZE] Replace with the actual errors your team encounters. Add rows as new failure modes are discovered. -->

| # | Error / Symptom                                         | Likely Cause                                    | Resolution                                                                 |
|---|---------------------------------------------------------|-------------------------------------------------|----------------------------------------------------------------------------|
| 1 | `ECONNREFUSED 127.0.0.1:5432`                          | PostgreSQL is not running                       | `docker compose up -d project-db` or start it natively                     |
| 2 | `ECONNREFUSED 127.0.0.1:6379`                          | Redis is not running                            | `docker compose up -d project-cache` or `redis-server --daemonize yes`     |
| 3 | `error: relation "entities" does not exist`             | Migrations have not been applied                | Run `npm run db:migrate`                                                   |
| 4 | `JsonWebTokenError: invalid signature`                  | `AUTH_SECRET` mismatch between services         | Ensure `.env` has a consistent `AUTH_SECRET`; restart the API              |
| 5 | `EADDRINUSE :::3000`                                    | Port 3000 already in use                        | Kill the stale process: `lsof -ti :3000 \| xargs kill` or override `PORT` |
| 6 | `npm ERR! code ERESOLVE`                                | Dependency conflict after branch switch         | Delete `node_modules` and run `npm ci`                                     |
| 7 | `docker: Error response ... no space left on device`    | Docker disk full                                | `docker system prune -af --volumes` (WARNING: removes all unused data)     |
| 8 | `TimeoutError: connect ETIMEDOUT` to external API       | VPN not connected or external service is down   | Connect to VPN; check external service status page                         |
| 9 | `SyntaxError: Cannot use import statement outside ...`  | Running TypeScript source without transpilation  | Use `npm run dev` (which invokes ts-node) instead of `node src/index.ts`   |
| 10| `Permission denied (publickey)` on `git clone`          | SSH key not added to GitHub / GitLab            | Run `ssh-add` or add your key to your Git hosting profile                  |

### Troubleshooting Flow

If your error is not listed above, follow this escalation path:

1. **Search the codebase** -- `grep -r "ERROR_CODE" src/` for any custom error constants.
2. **Check recent changes** -- `git log --oneline -10` to see if a recent commit introduced the breakage.
3. **Reset to a known state** -- `docker compose down -v && docker compose up -d && npm run db:reset`.
4. **Ask in the team channel** -- Post the full error with stack trace in `#dev-help` (or your equivalent).
5. **File an issue** -- If unresolved after 30 minutes, create a bug ticket with reproduction steps.

---

## 8. Auth Boundary Note

<!-- [CUSTOMIZE] Replace this section with your project's actual authentication and authorization architecture. This must be accurate for developers to reason about security boundaries correctly. -->

**Authentication** is handled by `[CUSTOMIZE: your auth provider, e.g., Auth0, Cognito, Keycloak, in-house]`. In local development:

- The API expects a valid JWT in the `Authorization: Bearer <token>` header on every request except `/health` and `/docs`.
- A dev-only token endpoint is available at `POST /auth/dev-token` that mints a short-lived token for any user in the seed data. This endpoint is disabled outside `NODE_ENV=development`.
- Token claims include: `sub` (user ID), `role` (RBAC role), `scope` (OAuth scopes), and `tenant` (if multi-tenant).

**Authorization** is enforced at two layers:

1. **API Gateway / Middleware** -- Verifies the token is present, valid, and not expired. Returns `401` on failure.
2. **Service Layer** -- Evaluates fine-grained permissions using `[CUSTOMIZE: your policy engine, e.g., CASL, Casbin, OPA]`. Returns `403` on failure.

**Important boundaries:**

- Service-to-service calls within the cluster use `[CUSTOMIZE: mTLS / internal JWT / shared secret]`.
- Background workers inherit the identity of the event publisher, not the system account.
- Audit log writes are exempt from user-level auth but require a valid service identity.

---

## 9. First Contribution Checklist

Use this checklist for your first pull request to ensure you have exercised every part of the local workflow.

- [ ] Cloned the repo and can see the latest `main` branch.
- [ ] Ran `npm ci` (or equivalent) without errors.
- [ ] Started all services via Docker and verified health endpoints.
- [ ] Ran the full test suite (`npm test`) and all tests pass.
- [ ] Created a feature branch following the naming convention: `[CUSTOMIZE: e.g., feat/TICKET-123-short-description]`.
- [ ] Made a small, well-scoped change (fix a typo, add a log line, improve a test).
- [ ] Ran the linter (`npm run lint`) and fixed all warnings.
- [ ] Ran the type checker (`npm run typecheck`) with zero errors.
- [ ] Wrote or updated at least one test covering the change.
- [ ] Committed with a conventional commit message: `[CUSTOMIZE: e.g., feat(module): add widget validation]`.
- [ ] Pushed the branch and opened a pull request against `main`.
- [ ] Verified that CI passes on the pull request.
- [ ] Requested a review from your onboarding buddy.
- [ ] Addressed review feedback and merged (or confirmed merge process).

---

*Once you have completed this guide, you are ready to contribute. Welcome to the team.*
