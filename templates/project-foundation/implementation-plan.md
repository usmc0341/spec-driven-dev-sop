---
title: "Implementation Plan Template"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Draft
version: "0.1.0"
last_updated: "YYYY-MM-DD"
purpose: >
  Provide a structured, executable plan that Claude Code can follow step-by-step
  to implement features. Each step is atomic, verifiable, and includes the
  exact commands to confirm correctness before moving on.
---

# Implementation Plan — [CUSTOMIZE] Feature / Phase Name

> **REQUIRED: use superpowers:executing-plans**
>
> When executing this plan, operate in plan-execution mode. Follow each step
> sequentially. Do not skip steps. Do not combine steps. After each step,
> run the verification command and confirm it passes before proceeding.

---

## Plan Conventions

Every implementation plan in this project follows these rules:

### Step Format

```markdown
- [ ] **Step N: <Imperative verb> <what>**
  - Description: <What to do and why, in 1-3 sentences>
  - Files: <List of files to create or modify>
  - Verification: `<exact command to run>`
  - Expected: <What the verification command should output>
  - Commit: `git add <files> && git commit -m "<type>(<scope>): <description>"`
```

### Rules

1. **Imperative verbs only.** Start every step with a verb: Create, Add, Update, Remove, Refactor, Configure, Wire, Implement, Write, Extract.
2. **One concern per step.** If a step touches more than 3 files, it is too big. Split it.
3. **Test first when possible.** Write the test in one step, then implement to make it pass in the next step. This ensures requirements drive implementation.
4. **Verification is mandatory.** Every step must have a verification command that can be run in the terminal. Acceptable: `npm run test`, `npm run lint`, `npm run typecheck`, `curl` commands, `docker compose ps`, database queries.
5. **Commit after every step.** Each step ends with a git commit so progress is never lost and rollback is trivial.
6. **5-10 steps per phase.** If a phase has more than 10 steps, split it into sub-phases. This keeps execution focused and debuggable.
7. **No "and" in step names.** If you write "Create X and configure Y," that is two steps.
8. **Reference SRS requirements.** Each step should note which SRS requirement(s) it satisfies, linking back to the traceability matrix.

### Phase Structure

```markdown
## Phase N: <Phase Name>

**Objective:** <What is true when this phase is complete>
**SRS Requirements:** <FR-xxx, NFR-xxx>
**Prerequisites:** <Phase N-1 complete, external dependency available, etc.>
**Estimated Steps:** <count>

### Steps

- [ ] Step 1: ...
- [ ] Step 2: ...
...

### Phase Verification

<Command or checklist that proves the entire phase is working end-to-end>
```

---

## Example: Mini Implementation Plan

> The following is a **populated example** showing how a real plan looks.
> Use this as a reference when writing your own plans.

### Phase 1: Project Scaffolding

**Objective:** A running dev server with linting, type-checking, and an empty test suite that passes.
**SRS Requirements:** NFR-401, NFR-402
**Prerequisites:** Node.js 20+, pnpm installed
**Estimated Steps:** 5

#### Steps

- [ ] **Step 1: Initialize the project**
  - Description: Create the project directory, initialize package.json, and install core dependencies (TypeScript, Express, Vitest, ESLint, Prettier).
  - Files: `package.json`, `tsconfig.json`, `.eslintrc.cjs`, `.prettierrc`
  - Verification: `pnpm install && pnpm exec tsc --version`
  - Expected: TypeScript version printed without errors.
  - Commit: `git add -A && git commit -m "build: initialize project with TypeScript, Express, Vitest, ESLint"`

- [ ] **Step 2: Create the application entry point**
  - Description: Create `src/index.ts` with an Express server that listens on `PORT` (default 3000) and exposes `GET /health` returning `{ status: "ok" }`.
  - Files: `src/index.ts`
  - Verification: `pnpm dev & sleep 2 && curl -s http://localhost:3000/health | jq .status && kill %1`
  - Expected: `"ok"`
  - Commit: `git add src/index.ts && git commit -m "feat(api): add health check endpoint"`

- [ ] **Step 3: Write the health check test**
  - Description: Create an integration test that starts the server and asserts `GET /health` returns 200 with `{ status: "ok" }`. This validates our test infrastructure works before we write business logic.
  - Files: `src/index.test.ts`, `src/test-utils.ts` (server factory for tests)
  - Verification: `pnpm test -- --run`
  - Expected: 1 test passes, 0 failures.
  - Commit: `git add src/index.test.ts src/test-utils.ts && git commit -m "test(api): add health check integration test"`

- [ ] **Step 4: Configure CI-quality lint and typecheck scripts**
  - Description: Add `lint`, `typecheck`, and `format:check` scripts to package.json. Configure ESLint with strict TypeScript rules. Ensure all three pass on the current codebase.
  - Files: `package.json`, `.eslintrc.cjs`
  - Verification: `pnpm lint && pnpm typecheck && pnpm format:check`
  - Expected: All three commands exit 0.
  - Commit: `git add package.json .eslintrc.cjs && git commit -m "build: configure lint, typecheck, and format scripts"`

- [ ] **Step 5: Add pre-commit quality gate**
  - Description: Install `husky` and `lint-staged`. Configure pre-commit hook to run lint + typecheck + test on staged files. This prevents broken code from being committed.
  - Files: `package.json`, `.husky/pre-commit`, `.lintstagedrc.json`
  - Verification: `echo "// test" >> src/index.ts && git add src/index.ts && git commit --dry-run -m "test: verify hook" && git checkout src/index.ts`
  - Expected: Dry run succeeds (hook runs lint/typecheck/test and they pass).
  - Commit: `git add package.json .husky/ .lintstagedrc.json && git commit -m "build: add pre-commit quality gate with husky and lint-staged"`

#### Phase 1 Verification

```bash
# Full quality gate
pnpm lint && pnpm typecheck && pnpm test -- --run

# Dev server starts and responds
pnpm dev & sleep 2 && curl -sf http://localhost:3000/health && kill %1
```

If both commands succeed, Phase 1 is complete.

---

## [CUSTOMIZE] Your Implementation Plan Starts Here

### Phase 1: [CUSTOMIZE] Phase Name

**Objective:** [CUSTOMIZE] What is true when this phase is complete?
**SRS Requirements:** [CUSTOMIZE] FR-xxx, NFR-xxx
**Prerequisites:** [CUSTOMIZE] What must be done/available before starting?
**Estimated Steps:** [CUSTOMIZE]

#### Steps

- [ ] **Step 1: [CUSTOMIZE] Imperative verb + what**
  - Description: [CUSTOMIZE]
  - Files: [CUSTOMIZE]
  - Verification: `[CUSTOMIZE]`
  - Expected: [CUSTOMIZE]
  - Commit: `[CUSTOMIZE]`

- [ ] **Step 2: [CUSTOMIZE] Imperative verb + what**
  - Description: [CUSTOMIZE]
  - Files: [CUSTOMIZE]
  - Verification: `[CUSTOMIZE]`
  - Expected: [CUSTOMIZE]
  - Commit: `[CUSTOMIZE]`

<!-- Add steps 3-10 as needed. If you need more than 10, split into Phase 1a / Phase 1b. -->

#### Phase 1 Verification

```bash
[CUSTOMIZE] End-to-end command that proves Phase 1 works.
```

---

### Phase 2: [CUSTOMIZE] Phase Name

**Objective:** [CUSTOMIZE]
**SRS Requirements:** [CUSTOMIZE]
**Prerequisites:** Phase 1 complete
**Estimated Steps:** [CUSTOMIZE]

#### Steps

- [ ] **Step 1: [CUSTOMIZE]**
  - Description: [CUSTOMIZE]
  - Files: [CUSTOMIZE]
  - Verification: `[CUSTOMIZE]`
  - Expected: [CUSTOMIZE]
  - Commit: `[CUSTOMIZE]`

<!-- Continue adding phases as needed. -->

---

## Progress Tracker

Update this section as you execute the plan.

| Phase   | Status       | Started    | Completed  | Blocker         |
|---------|--------------|------------|------------|-----------------|
| Phase 1 | Not Started  |            |            |                 |
| Phase 2 | Not Started  |            |            |                 |

---

## Revision History

| Version | Date       | Author       | Changes                          |
|---------|------------|--------------|----------------------------------|
| 0.1.0   | YYYY-MM-DD | [CUSTOMIZE]  | Initial plan                     |
