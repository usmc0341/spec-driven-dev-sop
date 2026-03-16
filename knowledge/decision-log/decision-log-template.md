---
title: "Decision Log Template"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Lightweight template for recording non-obvious engineering decisions that do
  not warrant a full Architecture Decision Record (ADR). One entry per decision.
  The goal is to capture *why* a choice was made so that future engineers do not
  reverse it without understanding the context, and do not waste time relitigating
  decisions that were already carefully considered.
---

# Decision Log

> **When to use this log vs. a full ADR:**
>
> | Use a Decision Log Entry | Use a Full ADR |
> |--------------------------|----------------|
> | Library or framework selection | System architecture changes |
> | Default configuration values | Persistence layer choices (database, cache, queue) |
> | Naming conventions | Authentication and authorization design |
> | Code organization decisions | Service communication patterns (sync vs. async, REST vs. gRPC) |
> | CI/CD pipeline configuration | Data model design for core domain entities |
> | Logging and error handling patterns | Multi-region / availability architecture |
> | Test strategy for a specific component | Security architecture decisions |
> | Build tool selection | API versioning strategy |
> | Linter or formatter configuration | Deployment topology changes |
>
> **Rule of thumb:** If the decision affects how services communicate, where data
> lives, how users authenticate, or how the system scales, write an ADR. If the
> decision affects how a single team works within one service, use this log.
>
> **Requirement:** Record one entry per non-obvious decision. If you asked yourself
> "why did we do it this way?" or someone else will ask that question within
> 6 months, it belongs here.

---

## Template: Single Decision Entry

Copy the block below for each new decision. Keep entries in reverse
chronological order (newest first) within the log file.

---

### DL-[NNN]: [One-Line Decision Title]

| Field | Value |
|-------|-------|
| **Date** | YYYY-MM-DD |
| **Author** | [Name and role] |
| **Status** | [Active / Superseded by DL-NNN / Revisit by YYYY-MM-DD] |

**Context:**

[One paragraph. Describe the situation that required a decision. What problem
were you solving? What constraints existed? What was the triggering event?
Include enough context that someone unfamiliar with the project understands
why this decision was needed.]

**Decision:**

[One sentence. State the decision clearly and unambiguously. Example: "We will
use Zod for runtime schema validation in all TypeScript services."]

**Alternatives considered:**

- **[Alternative A]:** [One sentence describing this alternative and why it was rejected.]
- **[Alternative B]:** [One sentence describing this alternative and why it was rejected.]
- **[Alternative C]:** [One sentence describing this alternative and why it was rejected.]

**Tradeoffs accepted:**

- [Tradeoff 1: What downside are we accepting by choosing this option? Example: "Zod has a larger bundle size than io-ts, which adds ~12KB to the client bundle."]
- [Tradeoff 2: Example: "Zod does not support recursive types as elegantly as io-ts, so we will need a workaround for tree-structured data."]

**Outcome:**

[Fill this in after the decision has been in practice for at least 2 weeks. Was
the decision correct? Did the tradeoffs materialize? Would you make the same
choice again? If the decision was later reversed, note that here and link to the
superseding decision.]

---

## Example Entries

The following are example entries to demonstrate the expected level of detail.

---

### DL-003: Use pnpm Instead of npm for Package Management

| Field | Value |
|-------|-------|
| **Date** | 2026-03-01 |
| **Author** | Alex Chen, Platform Engineer |
| **Status** | Active |

**Context:**

Our monorepo has grown to 12 packages, and `npm install` takes over 4 minutes
in CI due to duplicated dependencies across workspaces. We also experienced two
incidents where different packages resolved different versions of the same
transitive dependency, leading to runtime type mismatches. We need a package
manager that handles workspaces efficiently and enforces strict dependency
resolution.

**Decision:**

We will use pnpm as the package manager for all JavaScript/TypeScript projects
in the monorepo.

**Alternatives considered:**

- **npm workspaces:** Already in use; performance and phantom dependency issues
  are the reason we are making this change.
- **Yarn (Berry / PnP):** Plug'n'Play mode breaks compatibility with several of
  our tools (Jest, Storybook) without additional configuration, and the team has
  no prior Yarn PnP experience.
- **Bun:** Package management is fast but the runtime is not yet mature enough
  for production use in our compliance-regulated environment; we can revisit when
  Bun reaches 1.x stability.

**Tradeoffs accepted:**

- Engineers must install pnpm globally or use corepack, adding one setup step for new contributors.
- Some community guides and Stack Overflow answers assume npm, requiring mental translation.
- pnpm's strict node_modules structure (content-addressable store with symlinks) occasionally confuses tools that traverse `node_modules` naively; we will document known workarounds.

**Outcome:**

CI install time dropped from 4m 12s to 1m 03s. No phantom dependency issues
since migration. Two tools (a legacy Webpack plugin and a code generator)
required `shamefully-hoist` for specific packages, documented in the monorepo
README. Overall positive; would make the same choice again.

---

### DL-002: Default Log Level to "info" in Production

| Field | Value |
|-------|-------|
| **Date** | 2026-02-15 |
| **Author** | Jordan Lee, SRE |
| **Status** | Active |

**Context:**

Several services were deployed with `debug` log level in production, generating
over 50GB/day of logs per service and causing log pipeline throttling during peak
hours. We needed a consistent default that balances observability with cost and
pipeline capacity.

**Decision:**

All production services will default to log level "info"; debug logging will
only be enabled temporarily via feature flag for specific investigations.

**Alternatives considered:**

- **Default to "warn":** Would reduce volume further but would miss important
  operational signals (request start/end, external call timing) that are logged
  at "info" level.
- **Per-service decision:** Would lead to inconsistency and make it harder to
  set pipeline capacity expectations.

**Tradeoffs accepted:**

- Some diagnostic information only available at "debug" level will require a feature flag toggle and a few minutes of delay before it appears in logs.
- Services with very high request volume may still generate significant log volume at "info"; those services should implement sampling.

**Outcome:**

Log volume dropped 78% across all services. Pipeline throttling incidents
dropped to zero. The feature flag for temporary debug logging has been used
6 times in 4 weeks with no issues. Correct decision.

---

### DL-001: Use Snake_Case for All Database Column Names

| Field | Value |
|-------|-------|
| **Date** | 2026-02-01 |
| **Author** | Sam Patel, Backend Lead |
| **Status** | Active |

**Context:**

The team includes engineers with backgrounds in different ORMs and databases.
Some prefer camelCase (JavaScript convention), others prefer snake_case (SQL
convention). Inconsistency across tables was causing confusion and bugs in
hand-written SQL queries, especially in join conditions where column name
mismatches produced silent null results.

**Decision:**

All database column names will use snake_case; ORM mapping will handle
translation to camelCase in application code.

**Alternatives considered:**

- **camelCase everywhere:** Would be natural for JavaScript but non-idiomatic for
  SQL, making raw queries and database administration tools harder to use.
- **Let each team decide:** Would perpetuate the inconsistency that caused the
  problem in the first place.

**Tradeoffs accepted:**

- ORM configuration must include explicit column name mapping, adding a small amount of boilerplate.
- Engineers writing raw SQL in application code must remember to use snake_case, not the camelCase property names from the application models.

**Outcome:**

No further incidents related to column name mismatches. The ORM mapping
boilerplate is minimal (one configuration line). Correct decision.

---

## Maintenance Instructions

1. **Add new entries** at the top of the log (reverse chronological order).
2. **Number entries** sequentially (DL-001, DL-002, ...).
3. **Fill in the Outcome section** after 2-4 weeks of living with the decision.
4. **Mark entries as Superseded** when a new decision replaces an old one. Do not delete old entries — they provide historical context.
5. **Review the log quarterly** to identify decisions that should be revisited (e.g., the tradeoffs are no longer acceptable, or the context has changed).
6. **Escalate to ADR** if a decision log entry grows beyond one page or affects multiple services. Convert the entry to a full ADR and link from the log entry.
