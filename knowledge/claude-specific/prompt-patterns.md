---
title: "Prompt Patterns for Claude Code"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Catalog of prompt patterns that produce reliable, high-quality output from
  Claude Code across the spec-driven development workflow. Covers implementation
  plan syntax, directive patterns, spec structure patterns, and failure recovery
  patterns. Use these patterns as building blocks when writing CLAUDE.md files,
  implementation plans, and phase-gated prompts.
---

# Prompt Patterns for Claude Code

> **Audience:** Engineers writing specs, implementation plans, and CLAUDE.md
> files for use with Claude Code.
>
> **Principle:** Claude Code works best when given unambiguous structure,
> explicit quality bars, and verifiable completion criteria. Vague instructions
> produce vague output. These patterns encode the structures that consistently
> produce good results.

---

## 1. Implementation Plan Checkbox Syntax

Implementation plans use markdown checkboxes as executable task lists. Each
checkbox item must follow a specific format to be reliably executed by Claude
Code.

### Format

```markdown
- [ ] [Imperative verb] [specific action] [in specific location]
  - Verification: [how to confirm this step is complete]
  - Commit: [commit message if this step produces a committable unit of work]
```

### Rules

1. **Start with an imperative verb.** Use: Create, Add, Update, Remove, Rename, Refactor, Configure, Implement, Extract, Move, Wire, Register, Validate, Test.
   - Do NOT use: "Make sure", "Consider", "Look into", "Try to", "Maybe".

2. **Be specific about the target.** Name the file, function, class, or configuration key.
   - Good: `Create src/lib/validation/schema.ts exporting a Zod schema for the User entity`
   - Bad: `Add validation`

3. **Include a verification step.** Every checkbox must have a way to confirm it was done correctly.
   - Good: `Verification: Run pnpm test -- --filter=validation and confirm all tests pass`
   - Bad: `Verification: Make sure it works`

4. **Include a commit instruction when the step produces a logical unit of work.**
   - Good: `Commit: "feat(validation): add User schema with email and role constraints"`
   - Bad: `Commit: "update stuff"`

5. **One action per checkbox.** If you write "and" in a checkbox, split it into two.
   - Bad: `- [ ] Create the schema and add tests for it`
   - Good:
     ```
     - [ ] Create src/lib/validation/user-schema.ts with Zod schema for User entity
       - Verification: File exists and exports UserSchema
     - [ ] Add tests in src/lib/validation/__tests__/user-schema.test.ts covering valid input, missing required fields, and invalid email format
       - Verification: pnpm test -- --filter=user-schema passes with 3 test cases
       - Commit: "feat(validation): add User schema with tests"
     ```

### Example: Complete Implementation Plan

```markdown
## Implementation Plan: Add User Profile Endpoint

### Phase 1: Data Layer
- [ ] Create src/db/schema/user-profile.ts defining the user_profiles table with columns: id (uuid, PK), user_id (uuid, FK to users), display_name (varchar 100), bio (text, nullable), avatar_url (varchar 500, nullable), created_at (timestamptz), updated_at (timestamptz)
  - Verification: drizzle-kit generate produces a valid migration file
  - Commit: "feat(db): add user_profiles table schema"
- [ ] Create migration file via drizzle-kit generate and apply it to the dev database
  - Verification: drizzle-kit push succeeds; SELECT * FROM user_profiles returns empty result set
  - Commit: "feat(db): apply user_profiles migration"

### Phase 2: Domain Logic
- [ ] Create src/domain/user-profile/user-profile.repository.ts implementing findByUserId(userId: string): Promise<UserProfile | null> and upsert(profile: UpsertUserProfile): Promise<UserProfile>
  - Verification: Unit tests pass for both methods with mock database
  - Commit: "feat(domain): add user profile repository"
- [ ] Create src/domain/user-profile/user-profile.service.ts implementing getProfile(userId: string) and updateProfile(userId: string, updates: UpdateProfileRequest) with input validation using the Zod schema from Phase 1
  - Verification: Unit tests pass for valid input, missing user, and validation failure cases
  - Commit: "feat(domain): add user profile service with validation"

### Phase 3: API Layer
- [ ] Create src/api/routes/user-profile.routes.ts with GET /api/users/:userId/profile and PUT /api/users/:userId/profile endpoints wired to the service layer
  - Verification: Integration tests confirm 200 for valid GET, 404 for missing profile, 200 for valid PUT, 400 for invalid PUT body
  - Commit: "feat(api): add user profile endpoints"
- [ ] Register the route in src/api/routes/index.ts
  - Verification: curl http://localhost:3000/api/users/test-id/profile returns 404 (not 405 or route-not-found)
  - Commit: "feat(api): register user profile routes"
```

---

## 2. Directive Patterns for Reliability

Directives are explicit instructions placed in CLAUDE.md, spec files, or
implementation plans that constrain Claude Code's behavior. They prevent common
failure modes.

### Pattern: Explicit Prohibition

Use when Claude Code tends to produce an unwanted behavior by default.

```markdown
**DO NOT** generate placeholder content. Every section must contain substantive,
production-ready content. If you cannot write real content for a section, stop
and ask for clarification rather than inserting "TODO" or "Lorem ipsum".
```

### Pattern: Quality Gate

Use when the output must meet a measurable standard.

```markdown
**Quality bar:** Every test file must contain at least:
- 1 happy-path test
- 1 validation/error test
- 1 edge-case test
If a test file has fewer than 3 test cases, add more before marking the
checkbox complete.
```

### Pattern: Output Format Specification

Use when the output format matters (e.g., structured documents, code style).

```markdown
**Output format:** Return the result as a JSON object with this exact structure:
{
  "status": "pass" | "fail",
  "findings": [
    {
      "severity": "critical" | "high" | "medium" | "low",
      "location": "file:line",
      "description": "one sentence",
      "recommendation": "one sentence"
    }
  ]
}
Do not wrap in markdown code fences. Do not add commentary before or after the JSON.
```

### Pattern: Scope Boundary

Use to prevent Claude Code from expanding scope beyond what was asked.

```markdown
**Scope:** This task covers ONLY the data validation layer. Do not modify:
- API routes (src/api/)
- Database migrations (src/db/migrations/)
- Frontend components (src/components/)
If changes to those layers are needed, note them as follow-up tasks at the end
of this file.
```

### Pattern: Decision Escalation

Use when Claude Code should not make certain decisions autonomously.

```markdown
**Decision escalation:** If any of the following situations arise, stop and ask
before proceeding:
- A library needs to be added to package.json
- A database schema change is required
- An existing public API contract would need to change
- A security-sensitive operation (auth, encryption, PII handling) is involved
```

### Pattern: Completion Signal

Use to make it unambiguous when a task is done.

```markdown
**Completion criteria:** This task is complete when:
1. All checkboxes in the implementation plan are checked
2. pnpm test passes with 0 failures
3. pnpm lint passes with 0 errors
4. A commit has been created with the format "feat(module): description"
Output the exact string "PHASE COMPLETE" as the last line when all criteria are met.
```

---

## 3. Spec Structure Patterns

These patterns govern how to structure specification documents (PRDs, SRS,
implementation plans) so that Claude Code can execute them reliably.

### Pattern: Context Before Constraints

Always provide context (the "why") before constraints (the "what" and "how").
Claude Code produces better output when it understands the purpose before
receiving the rules.

```markdown
## Context

We are building a notification service that sends transactional emails and
push notifications. The service must handle 10,000 notifications per minute
at peak and must not lose any notifications even if a downstream provider
is temporarily unavailable.

## Constraints

- All notifications must be persisted to a durable queue before being sent.
- Failed sends must be retried with exponential backoff (1s, 2s, 4s, 8s, max 60s).
- After 5 failed retries, the notification must be moved to a dead-letter queue.
- The service must expose a health endpoint that reports the queue depth.
```

NOT:

```markdown
## Constraints
- Use a durable queue
- Implement retry with exponential backoff
- Add a health endpoint

## Context
This is a notification service.
```

### Pattern: Explicit Quality Bar

Every spec must define what "good enough" looks like. Without this, Claude Code
will either over-engineer or under-deliver.

```markdown
## Quality Bar

- **Test coverage:** Every public function must have at least one test.
  Integration tests for every API endpoint. No mocks for database calls in
  integration tests (use a test database).
- **Documentation:** Every exported function must have a JSDoc comment with
  @param and @returns. No inline documentation beyond what is needed to
  explain non-obvious logic.
- **Error handling:** Every external call (database, HTTP, file system) must
  have explicit error handling. No unhandled promise rejections. All errors
  must be logged with structured context (request ID, user ID, operation name).
- **Performance:** API endpoints must respond in < 200ms at p95 under normal
  load. Any operation that might exceed this must be moved to a background job.
```

### Pattern: [CUSTOMIZE] Markers

Use `[CUSTOMIZE]` markers in templates to indicate values that must be replaced
with project-specific content. This prevents Claude Code from inventing values
and signals to the human reviewer exactly what needs attention.

```markdown
- Database host: [CUSTOMIZE] The hostname of the primary database
- API base URL: [CUSTOMIZE] The base URL for the service in production
- Alert threshold: [CUSTOMIZE] The error rate threshold that triggers a page
```

**Rules for [CUSTOMIZE] markers:**
1. Always follow the marker with a description of what value is expected.
2. Never use [CUSTOMIZE] for values that can be derived from the codebase.
3. Use [CUSTOMIZE] in templates; replace all markers with real values in project-specific documents.

### Pattern: Phase-Gated Prompts

Break large tasks into phases. Each phase must be completable independently and
verifiable before moving to the next phase. This prevents Claude Code from losing
context in long tasks and makes it easy to recover from failures.

```markdown
## Phase 1: Data Model [must be complete before starting Phase 2]

- [ ] Create the database schema
- [ ] Create the migration
- [ ] Verify: migration applies cleanly to a fresh database

## Phase 2: Repository Layer [must be complete before starting Phase 3]

- [ ] Implement the repository with CRUD operations
- [ ] Add unit tests for the repository
- [ ] Verify: all repository tests pass

## Phase 3: API Layer [depends on Phase 2]

- [ ] Implement the API routes
- [ ] Add integration tests
- [ ] Verify: all integration tests pass against a test database

## Phase 4: Documentation [can run in parallel with Phase 3]

- [ ] Add OpenAPI spec for the new endpoints
- [ ] Update the service README with the new endpoints
- [ ] Verify: openapi-lint passes with 0 errors
```

**Phase gate rules:**
1. Each phase lists its dependencies explicitly.
2. Each phase has a verification step that produces a binary pass/fail signal.
3. Phases that can run in parallel are explicitly marked as such.
4. If a phase fails, you can retry it without affecting completed phases.

---

## 4. Failure Recovery Patterns

These patterns help Claude Code recover when something goes wrong during
execution of an implementation plan.

### Pattern: Checkpoint and Resume

For long implementation plans, define explicit checkpoints that Claude Code can
resume from if the conversation is lost or the context becomes stale.

```markdown
## Checkpoints

After completing each phase, verify the checkpoint:

- **Checkpoint 1 (after Phase 1):** Run `pnpm db:migrate` — it should succeed.
  If starting from this checkpoint, assume Phase 1 is complete and begin Phase 2.
- **Checkpoint 2 (after Phase 2):** Run `pnpm test -- --filter=repository` —
  all tests should pass. If starting from this checkpoint, assume Phases 1-2 are
  complete and begin Phase 3.
- **Checkpoint 3 (after Phase 3):** Run `pnpm test` — all tests should pass.
  If starting from this checkpoint, assume Phases 1-3 are complete and begin
  Phase 4.
```

### Pattern: Rollback Instructions

For steps that modify shared state (database, configuration, deployed services),
provide explicit rollback instructions.

```markdown
- [ ] Apply the migration to add the notifications table
  - Verification: SELECT * FROM notifications returns empty result
  - Rollback: Run `pnpm db:rollback` to revert the migration
  - Commit: "feat(db): add notifications table"
```

### Pattern: Partial Completion Handling

Instruct Claude Code on what to do when it cannot complete a step.

```markdown
**If you cannot complete a step:**
1. Do NOT skip it silently.
2. Leave the checkbox unchecked.
3. Add a comment directly below the checkbox: `<!-- BLOCKED: [reason] -->`.
4. Continue with subsequent steps that do not depend on the blocked step.
5. At the end, produce a summary of all blocked steps with their reasons.
```

### Pattern: Conflict Resolution

Instruct Claude Code on how to handle conflicting instructions.

```markdown
**Conflict resolution priority (highest to lowest):**
1. Security constraints (never compromise on auth, encryption, or PII handling)
2. Explicit constraints in this spec
3. Coding standards in CLAUDE.md
4. Existing patterns in the codebase
5. General best practices

If two instructions conflict, follow the higher-priority one and note the
conflict in a comment.
```

---

## 5. Anti-Patterns to Avoid

These prompt patterns consistently produce poor results. Avoid them.

| Anti-Pattern | Why It Fails | Better Alternative |
|-------------|-------------|-------------------|
| "Make it production-ready" (with no quality bar) | "Production-ready" is subjective; Claude Code will guess at what you mean | Define the explicit quality bar (Section 3) |
| "Use best practices" | Too vague; there are often multiple conflicting "best practices" | Name the specific practices you want followed |
| "Add comprehensive tests" | "Comprehensive" is undefined; results in either 2 tests or 200 | Specify the test types and minimum counts |
| "Clean up the code" | No clear completion criteria; Claude Code may refactor things that should not change | List the specific files and the specific changes needed |
| "Do what makes sense" | Delegates a decision that the human should make | Make the decision explicitly or use the Decision Escalation pattern |
| Giant monolithic implementation plan (50+ checkboxes, no phases) | Claude Code loses context and quality degrades after ~20 steps | Use phase-gated prompts with checkpoints |
| Mixing specification and implementation in one prompt | Claude Code tries to design and build simultaneously, doing both poorly | Separate: first generate the spec, review it, then generate the implementation plan |

---

## 6. Pattern Composition Examples

### Composing Patterns for a Feature Implementation

```markdown
# Feature: User Notification Preferences

## Context [Context Before Constraints]
Users need to control which notifications they receive. Currently all
notifications are sent to all users, generating complaints and unsubscribes.

## Constraints [Explicit Constraints]
- Preferences stored per-user in the database
- Default: all notifications enabled (opt-out model)
- API must support bulk update (set multiple preferences in one request)
- Changes must take effect within 60 seconds (eventual consistency acceptable)

## Quality Bar [Explicit Quality Bar]
- 100% of public functions have tests
- Integration test for every API endpoint
- No N+1 queries (verified by query count assertion in integration tests)

## Implementation Plan [Phase-Gated with Checkboxes]

### Phase 1: Data Model
- [ ] Create notification_preferences table schema in src/db/schema/notification-preferences.ts
  - Columns: id (uuid PK), user_id (uuid FK, unique), email_enabled (bool, default true), push_enabled (bool, default true), sms_enabled (bool, default true), marketing_enabled (bool, default false), created_at, updated_at
  - Verification: drizzle-kit generate produces migration; drizzle-kit push succeeds
  - Commit: "feat(db): add notification_preferences schema"

### Phase 2: Repository + Service [Depends on Phase 1]
- [ ] Implement NotificationPreferencesRepository with getByUserId and upsert methods
  - Verification: unit tests pass for existing user, new user (creates defaults), and update
- [ ] Implement NotificationPreferencesService with getPreferences and updatePreferences
  - Verification: unit tests pass including validation of invalid preference keys
  - Commit: "feat(domain): add notification preferences service"

**DO NOT** add caching in this phase. Caching will be addressed in a follow-up task. [Explicit Prohibition]

### Phase 3: API [Depends on Phase 2]
- [ ] Add GET /api/users/:userId/notification-preferences
- [ ] Add PUT /api/users/:userId/notification-preferences (accepts partial update)
  - Verification: integration tests pass for GET (existing), GET (new user, returns defaults), PUT (valid), PUT (invalid body returns 400)
  - Commit: "feat(api): add notification preferences endpoints"

## Checkpoints [Checkpoint and Resume]
- After Phase 1: pnpm db:push succeeds
- After Phase 2: pnpm test -- --filter=notification-preferences passes
- After Phase 3: pnpm test passes (all tests)
```

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
