# Reviewer Onboarding Guide

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Template**   | Code Reviewer Onboarding                           |
| **Version**    | 1.0.0                                              |
| **Updated**    | 2026-03-16                                         |
| **Owner**      | `[CUSTOMIZE]` Engineering Lead                     |
| **Audience**   | Engineers granted code review responsibilities      |
| **Status**     | Template                                           |

---

## 1. Reviewer Expectations

### What Reviewing Means

Code review is a **quality gate and knowledge-sharing mechanism**. When you approve a pull request, you are asserting:

- **Correctness** -- The code does what the PR description and linked ticket claim it does. Edge cases are handled.
- **Security** -- No credentials are hardcoded, no injection vectors are introduced, authentication and authorization boundaries are respected.
- **Contract compliance** -- API changes match the spec (OpenAPI, protobuf, GraphQL schema). Breaking changes follow the versioning policy.
- **Architectural alignment** -- The change follows established patterns documented in ADRs. If it departs from them, a new ADR is drafted or referenced.
- **Testability** -- Adequate tests exist. New behavior has corresponding test coverage. Existing tests are not disabled without justification.
- **Operability** -- Logs, metrics, and error messages are meaningful. Failure modes degrade gracefully. Rollback is possible.
- **Readability** -- A developer unfamiliar with this module can understand the code within a reasonable time.

### What Reviewing Does Not Mean

- **You wrote this code.** Approval does not transfer ownership or blame. The author remains accountable.
- **You verified it runs.** Unless the checklist requires it, you are reviewing the diff, not executing it locally. CI/CD is the execution verification layer.
- **You agree with the product decision.** If you disagree with the feature itself, raise that in the ticket or design review, not in the PR.
- **You caught every possible bug.** Reviews reduce defect rates; they do not eliminate them. The goal is reasonable diligence, not perfection.
- **Nit-picking is required.** Style issues should be caught by linters and formatters, not humans. Reserve your review energy for logic, security, and design.

---

## 2. Required Review Steps

Every pull request review must follow these steps in order. Do not approve until all steps are complete.

### Step 1 -- Understand the Context

1. Read the PR title and description. Confirm they explain the **why**, not just the **what**.
2. Open the linked ticket or issue. Verify the PR scope matches the acceptance criteria.
3. Check if an ADR is referenced. If the change introduces a new pattern or departs from an existing one, an ADR must exist.

### Step 2 -- Evaluate Against the Review Rubric

Use the project review rubric (see [Key Review Artifacts](#3-key-review-artifacts) below) to systematically evaluate the change. The rubric covers:

| Rubric Category        | Key Questions                                                                                     |
|------------------------|---------------------------------------------------------------------------------------------------|
| Functional correctness | Does the code implement the requirements? Are edge cases handled? Are error paths explicit?       |
| Security posture       | Are inputs validated? Are auth checks present? Are secrets absent from the diff?                  |
| API contract           | Does the change match the OpenAPI/proto spec? Are breaking changes versioned?                     |
| Test coverage          | Are new behaviors tested? Are existing tests updated (not deleted)? Is coverage sufficient?        |
| Performance            | Are there N+1 queries, unbounded loops, missing pagination, or missing caching?                   |
| Observability          | Are log levels appropriate? Are metrics emitted for new operations? Are errors traceable?          |
| Documentation          | Are public APIs documented? Are complex algorithms commented? Is the README updated if needed?    |
| ADR alignment          | Does the change follow established architectural decisions? Is a new ADR needed?                  |

Mark each rubric category as PASS, CONCERN (non-blocking), or BLOCK (must fix before merge).

### Step 3 -- Walk Through the PR Checklist

Use the project PR checklist (see [Key Review Artifacts](#3-key-review-artifacts) below) as a final sweep. The checklist includes items that are easy to miss in a diff review:

- [ ] No secrets, credentials, or PII in the diff.
- [ ] Database migrations are backward-compatible (can roll back without data loss).
- [ ] Feature flags wrap new behavior if it is behind a gradual rollout.
- [ ] Breaking API changes include a migration guide or deprecation notice.
- [ ] Dependency additions are justified, licensed appropriately, and pinned to a version.
- [ ] CI pipeline passes (all checks green).

### Step 4 -- Leave Actionable Feedback

- **Be specific.** Point to the exact line and explain the concern.
- **Suggest alternatives.** Do not just say "this is wrong"; propose a better approach or ask a clarifying question.
- **Distinguish severity.** Prefix comments with `[BLOCK]`, `[CONCERN]`, or `[NIT]` so the author knows what must be addressed versus what is optional.
- **Acknowledge good work.** Call out clever solutions, thorough tests, or clear documentation.

### Step 5 -- Render a Verdict

| Verdict              | When to Use                                                                   |
|----------------------|-------------------------------------------------------------------------------|
| **Approve**          | All rubric categories pass. No blocking comments remain.                      |
| **Request Changes**  | One or more rubric categories are BLOCK. Author must address before re-review.|
| **Comment**          | You have questions or concerns but are not the required reviewer.             |

---

## 3. Key Review Artifacts

These are the documents and checklists you will reference during every review. Familiarize yourself with their locations and contents.

<!-- [CUSTOMIZE] Replace all paths with your actual repository paths. -->

| Artifact                    | Path                                                  | Purpose                                                        |
|-----------------------------|-------------------------------------------------------|----------------------------------------------------------------|
| Review Rubric               | `[CUSTOMIZE]` `standards/review-rubric.md`            | Systematic evaluation criteria for every PR                    |
| PR Checklist                | `[CUSTOMIZE]` `checklists/pr-checklist.md`            | Pre-merge verification checklist                               |
| ADR Index                   | `[CUSTOMIZE]` `knowledge/adr/`                        | Architectural Decision Records for pattern compliance          |
| API Specification           | `[CUSTOMIZE]` `specs/openapi.yaml`                    | Source of truth for API contracts                              |
| Security Policy             | `[CUSTOMIZE]` `standards/security-policy.md`          | Auth, authz, and data-handling rules                           |
| Testing Standards           | `[CUSTOMIZE]` `standards/testing-standards.md`        | Coverage expectations, test naming, fixture rules              |
| Branching and Merge Policy  | `[CUSTOMIZE]` `standards/branching-policy.md`         | Branch naming, merge strategy, release cadence                 |
| Coding Standards            | `[CUSTOMIZE]` `standards/coding-standards.md`         | Style, naming, error-handling conventions                      |
| Infrastructure Templates    | `[CUSTOMIZE]` `infrastructure/`                       | IaC templates for infra changes                                |

---

## 4. Common Pitfalls

These are the mistakes most frequently made by new reviewers. Study them and guard against them in every review.

### Pitfall 1: Approving Without a Security Check

**What happens:** The reviewer reads the code for correctness and style but skips the security section of the rubric. A hardcoded API key, an unvalidated user input, or a missing authorization check slips into production.

**How to avoid it:**

- Always scan the diff for strings that look like secrets (high-entropy strings, `Bearer`, `sk_live_`, `AKIA`).
- For any endpoint change, verify that the auth middleware is applied and that the correct permission is checked.
- If the PR touches user input, confirm that validation and sanitization are present at the boundary.
- When in doubt, request a second review from a security-minded engineer.

### Pitfall 2: Skipping Contract Review

**What happens:** The reviewer focuses on internal logic but does not check whether API request/response shapes match the specification. A field is renamed, a required field becomes optional, or a new field is added without updating the spec. Consumers break silently or after deployment.

**How to avoid it:**

- Open the API specification file side-by-side with the diff.
- If the PR changes a controller, handler, or route, verify the spec is updated in the same PR.
- Check that generated client code (if any) is regenerated from the updated spec.
- Look for breaking changes: removed fields, changed types, tightened validation. These require versioning per the project's API versioning policy.

### Pitfall 3: Missing ADR Reference

**What happens:** The PR introduces a new technology, pattern, or architectural boundary without an accompanying ADR. Future developers will not understand *why* the decision was made, leading to inconsistent patterns or costly reversals.

**How to avoid it:**

- If the PR introduces something you have not seen before in the codebase (a new library, a new communication pattern, a new data store), ask: "Is there an ADR for this?"
- Check the ADR index. If no ADR exists, request that the author create one before the PR is merged.
- An ADR does not need to be long. The minimum viable ADR contains: context, decision, consequences.

### Pitfall 4: Approving Disabled or Weakened Tests

**What happens:** The reviewer sees green CI but does not notice that the author disabled a failing test with `.skip`, `@Ignore`, or `xit` instead of fixing it. Test coverage silently erodes.

**How to avoid it:**

- Search the diff for test-disabling patterns: `.skip`, `.only`, `@Disabled`, `@Ignore`, `xit`, `xdescribe`, `pending`.
- If a test is intentionally disabled, require a follow-up ticket linked in a code comment.
- Check coverage reports if available. A drop in coverage should be justified.

### Pitfall 5: Rubber-Stamping Large PRs

**What happens:** The PR is 1,000+ lines. The reviewer feels pressure to approve quickly and skims rather than reads. Critical issues hide in the volume.

**How to avoid it:**

- If a PR is too large to review carefully in one sitting, ask the author to break it up.
- If it cannot be broken up (e.g., a migration), allocate dedicated time and review in multiple passes: first pass for structure, second for logic, third for security.
- Leave a comment noting that a large-PR review carries higher risk, and suggest additional reviewers.

### Pitfall 6: Ignoring Rollback Safety

**What happens:** The reviewer approves a database migration or config change that cannot be reversed without data loss. When a rollback is needed in production, the team discovers they are trapped.

**How to avoid it:**

- For every migration, ask: "Can we roll this back after data has been written under the new schema?"
- Additive changes (add column, add table) are safe. Destructive changes (drop column, rename column, change type) require a multi-step migration strategy.
- For feature flags, verify that the "off" state is the safe default.

---

## 5. Getting Started as a Reviewer

1. **Shadow first.** Before reviewing independently, shadow 3-5 reviews by an experienced reviewer. Observe their process and the types of comments they leave.
2. **Start small.** Begin with small, well-scoped PRs (< 200 lines). Graduate to larger or more complex PRs as your confidence grows.
3. **Use the rubric every time.** It feels slow at first. After 10-15 reviews, it becomes second nature.
4. **Ask questions freely.** If you do not understand something in the code, ask. A good question is never a sign of weakness; it is often the most valuable review comment.
5. **Track your reviews.** Keep a log of PRs you have reviewed and any lessons learned. Review this log monthly to identify your own blind spots.

---

*Once you have shadowed at least three reviews and completed one independent review using the full rubric and checklist, you are ready to be added as a required reviewer. Welcome to the review team.*
