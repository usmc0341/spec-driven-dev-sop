---
title: "Claude Code Failure Modes and Corrections"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Catalog of known failure modes when using Claude Code for spec-driven
  development, with triggers that indicate the failure is occurring and
  corrective actions to get back on track. Use this document to diagnose
  why Claude Code output quality has degraded and to apply targeted fixes.
  Update this document whenever a new failure mode is identified.
---

# Claude Code Failure Modes and Corrections

> **Audience:** Engineers using Claude Code for spec-driven development.
>
> **How to use this document:** When Claude Code output is not meeting
> expectations, scan the "How to Spot It" column for the symptom you are
> observing, then apply the corresponding correction. Most failures are caused
> by insufficient specification, not by Claude Code limitations.

---

## Failure Mode Index

| # | Failure Mode | Severity | Frequency |
|---|-------------|----------|-----------|
| FM-01 | Thin placeholder content | High | Very common |
| FM-02 | Skipping SKILL.md instructions | High | Common |
| FM-03 | Losing progress in long plans | Medium | Common |
| FM-04 | Broad unfinished scope | High | Common |
| FM-05 | Project-specific examples that do not generalize | Medium | Occasional |
| FM-06 | Silent assumption-making | High | Common |
| FM-07 | Test-shaped files without real assertions | Medium | Occasional |
| FM-08 | Over-engineering simple tasks | Low | Occasional |
| FM-09 | Inconsistent naming across files | Medium | Occasional |
| FM-10 | Ignoring existing codebase patterns | Medium | Occasional |

---

## FM-01: Thin Placeholder Content

### Description

Claude Code generates files or sections that contain structural scaffolding
(headings, boilerplate, comments) but lack substantive content. Sections are
filled with generic text like "Add your content here", "TODO: implement",
"Lorem ipsum", or one-sentence descriptions where paragraphs are needed.

### How to Spot It

- Files have correct structure but each section is 1-2 sentences long.
- Comments say "TODO" or "implement this" instead of containing actual logic.
- Document sections contain descriptions of what should be there rather than the actual content (e.g., "This section should describe the authentication flow" instead of describing the authentication flow).
- Functions have correct signatures but return hardcoded values, empty arrays, or `throw new Error("Not implemented")`.
- Template files contain only the template markers with no example content or instructions.

### Root Cause

The prompt did not define a quality bar for content depth, or the task scope was
so large that Claude Code "spread thin" to cover everything at a shallow level
rather than covering less at a deeper level.

### Correction

1. **Add an explicit depth directive to the prompt:**
   ```markdown
   **Content depth requirement:** Every section must contain substantive,
   production-ready content. The minimum acceptable depth is:
   - Narrative sections: at least one full paragraph (4-6 sentences) per heading
   - Code files: complete, working implementations (no TODOs, no hardcoded returns)
   - Configuration files: all fields populated with real or realistic values
   - Templates: include at least 2 worked examples demonstrating proper use

   If you cannot produce substantive content for a section, state what
   information you need rather than inserting a placeholder.
   ```

2. **Reduce scope per prompt.** If the task asks for 10 files, split it into
   batches of 3-4 files per prompt. Depth improves when scope narrows.

3. **Provide reference content.** Show Claude Code an example of one completed
   section at the desired depth, then ask it to produce the rest at the same level.

4. **Review and reject immediately.** If the first file in a batch is thin, stop
   and correct the prompt before proceeding. Do not accept thin output and plan
   to "fix it later" — the same thinness will propagate to all remaining files.

### Prevention

- Always include a quality bar in specs and implementation plans (see `prompt-patterns.md`, Section 3).
- Use the "one file at a time" approach for complex documents rather than asking for many files in a single prompt.
- Include word count or sentence count minimums for documentation tasks.

---

## FM-02: Skipping SKILL.md Instructions

### Description

Claude Code ignores or partially follows the instructions in a SKILL.md file,
producing output that does not conform to the skill's specified format,
conventions, or quality requirements.

### How to Spot It

- Output does not match the format specified in the SKILL.md (e.g., wrong file format, missing required sections, incorrect naming convention).
- The skill's validation criteria are not met (e.g., a document skill specifies required metadata fields and they are missing).
- Claude Code uses a generic approach instead of the skill-specific approach (e.g., generating a plain markdown file when the skill specifies a .docx output).
- Claude Code acknowledges the skill exists but then proceeds as if it did not read it.

### Root Cause

The SKILL.md file is not being loaded into context, or it is loaded but the
prompt instructions override or conflict with the skill instructions. This often
happens when the user prompt is very specific and Claude Code prioritizes the
user's instructions over the skill file's instructions.

### Correction

1. **Explicitly reference the skill in the prompt:**
   ```markdown
   Use the [skill-name] skill for this task. Follow all instructions in
   SKILL.md exactly. If any instruction in this prompt conflicts with
   SKILL.md, the SKILL.md instruction takes precedence.
   ```

2. **Verify the skill is loaded.** Before starting the task, ask Claude Code to
   summarize the SKILL.md contents. If it cannot, the skill is not in context.

3. **Include a checklist of skill requirements in the prompt:**
   ```markdown
   Before submitting the output, verify:
   - [ ] Output format matches SKILL.md specification: [format]
   - [ ] Required metadata fields present: [list them]
   - [ ] Naming convention followed: [convention]
   - [ ] Validation command passes: [command]
   ```

4. **Move skill-specific constraints into the implementation plan** rather than
   relying on Claude Code to cross-reference two documents simultaneously.

### Prevention

- When invoking a skill, always include a one-line reference to the key requirements from SKILL.md directly in the prompt.
- Design SKILL.md files with a "Quick Reference" section at the top that lists the 5 most critical requirements.
- After skill output is generated, run the skill's validation step before accepting the output.

---

## FM-03: Losing Progress in Long Plans

### Description

During execution of a long implementation plan (20+ checkboxes), Claude Code
begins repeating work already completed, skips steps it previously completed,
contradicts decisions made earlier in the same session, or produces decreasing
quality in later phases.

### How to Spot It

- Claude Code re-creates a file it already created earlier in the session.
- Later phases reference functions or variables with different names than what was created in earlier phases.
- Quality of output is noticeably higher in Phase 1 than in Phase 4.
- Claude Code asks about a decision that was already resolved earlier in the conversation.
- Files created in later phases do not import from or reference files created in earlier phases, even though the plan specifies a dependency.

### Root Cause

Claude Code has a finite context window. As the conversation grows, earlier
context (including completed work and decisions made) can be pushed out of the
effective working memory. Long plans also increase the chance of attention
dilution, where the model pays less attention to each individual step.

### Correction

1. **Break the plan into separate conversations.** Each phase should be its own
   conversation with a fresh context. At the start of each new conversation,
   provide a checkpoint summary:
   ```markdown
   ## Completed Work (do not redo)
   - Phase 1 complete: src/db/schema/users.ts created, migration applied
   - Phase 2 complete: src/domain/user/user.repository.ts and user.service.ts created, all tests pass

   ## Current Phase: Phase 3 — API Layer
   [Phase 3 checkboxes here]

   ## Key Decisions Made
   - User ID format: UUID v4, stored as text in PostgreSQL
   - Validation library: Zod
   - Error format: RFC 7807 Problem Details
   ```

2. **Use smaller phases.** Each phase should have 5-8 checkboxes maximum. If a
   phase has more, split it.

3. **Include a "Current State" snapshot at phase transitions:**
   ```markdown
   ## Current State (as of Phase 2 completion)
   Files created:
   - src/db/schema/users.ts (exports: usersTable, UserInsert, UserSelect)
   - src/domain/user/user.repository.ts (exports: UserRepository class)
   - src/domain/user/user.service.ts (exports: UserService class)

   Test status: 12 tests passing, 0 failing

   Next: Phase 3 — API routes that wire to UserService
   ```

4. **Verify at phase boundaries.** After each phase, ask Claude Code to list
   what it created and confirm it matches the expected output before starting
   the next phase.

### Prevention

- Design implementation plans with 5-8 checkboxes per phase maximum.
- Include explicit checkpoint summaries between phases (see `prompt-patterns.md`, Section 4).
- For plans with more than 3 phases, use separate conversations per phase.
- At the start of each new conversation, provide the completed work summary and key decisions.

---

## FM-04: Broad Unfinished Scope

### Description

Claude Code starts many tasks but finishes none of them to the required depth.
Instead of completing 3 files at full quality, it produces 10 files at 30%
quality, or begins implementing a feature and then pivots to the next feature
before the first is complete.

### How to Spot It

- Multiple files are created but none of them pass their verification criteria.
- Functions are defined but not wired to their callers.
- Tests are written but do not actually run (missing imports, wrong test framework configuration).
- The implementation plan shows progress across many phases but completion in none.
- Files reference other files that do not yet exist.

### Root Cause

The prompt scope is too large for a single execution, or the implementation plan
does not enforce sequential completion. Claude Code attempts to "make progress"
on everything rather than completing one thing before moving to the next.

### Correction

1. **Add a sequential completion directive:**
   ```markdown
   **Execution rule:** Complete each phase entirely before starting the next.
   A phase is complete ONLY when all its checkboxes are checked AND the
   verification step passes. Do not open files for a later phase until the
   current phase's verification passes.
   ```

2. **Reduce scope to one deliverable per prompt.** Instead of "implement the
   user management feature", ask for "implement the user repository with tests".

3. **Make dependencies explicit and blocking:**
   ```markdown
   Phase 2 BLOCKED until Phase 1 verification passes:
   - [ ] Run: pnpm test -- --filter=user-schema
   - [ ] Expected: 5 tests passing, 0 failing
   - [ ] If this fails, fix Phase 1 before proceeding
   ```

4. **Use a "definition of done" for each file:**
   ```markdown
   A file is DONE when:
   1. It compiles/lints without errors
   2. Its tests pass
   3. Its exports are imported by at least one consumer (or it is a leaf node)
   4. It has been committed
   ```

### Prevention

- Scope each prompt to produce at most 3-5 files.
- Use phase-gated plans with explicit blocking dependencies.
- Include "definition of done" criteria at the file level, not just the phase level.
- Review and accept each phase before issuing the next prompt.

---

## FM-05: Project-Specific Examples That Do Not Generalize

### Description

When asked to create templates, patterns, or reusable documentation, Claude Code
produces content that is too specific to a particular project (e.g., using
"Acme Corp" throughout, referencing specific technologies that are not
universal) instead of producing genuinely reusable content with appropriate
customization markers.

### How to Spot It

- A "template" file contains hardcoded values that should be [CUSTOMIZE] markers.
- Examples use a specific tech stack (e.g., "React + Express + PostgreSQL") when the template should be technology-agnostic.
- The document reads like a completed instance rather than a template that guides completion.
- Other teams or projects would need to rewrite more than 30% of the content to use the template.
- Variable names, endpoint paths, or database table names from a specific project appear in a document meant to be generic.

### Root Cause

Claude Code extrapolates from the most specific context available (the current
project, the most recent conversation) rather than abstracting to the general
case. This is especially common when the conversation history contains many
references to a specific project.

### Correction

1. **Explicitly state the abstraction level:**
   ```markdown
   **Abstraction requirement:** This template must be usable by any team in
   the organization regardless of their technology stack. Use [CUSTOMIZE]
   markers for any value that varies between projects. Include technology-
   agnostic examples. Where technology-specific examples are needed for
   clarity, provide examples for at least 2 different stacks.
   ```

2. **Provide the "template-ness" criteria:**
   ```markdown
   A template is well-generalized when:
   - Another team can use it without knowing anything about our project
   - All project-specific values are marked with [CUSTOMIZE]
   - Examples illustrate the pattern, not a specific implementation
   - The instructional text explains *what* to fill in, not *what we filled in*
   ```

3. **Review pass: search for specifics.** After generation, search the output
   for project-specific terms (service names, endpoints, team names) and
   replace them with [CUSTOMIZE] markers.

4. **Use a clean-context conversation.** When generating templates, start a new
   conversation that does not include project-specific context. Provide only the
   template requirements.

### Prevention

- When requesting templates, always include the abstraction requirement directive.
- Do not generate templates in the same conversation where project-specific work was done.
- Include a "generalization checklist" in the template spec:
  ```markdown
  Before finalizing, verify:
  - [ ] No hardcoded project names, service names, or endpoint paths
  - [ ] All variable values use [CUSTOMIZE] markers with descriptions
  - [ ] Examples work for at least 2 different technology stacks
  - [ ] Instructional text is imperative ("Add your...") not declarative ("Our...")
  ```

---

## FM-06: Silent Assumption-Making

### Description

Claude Code encounters an ambiguity or missing specification and resolves it by
making an assumption without flagging it. The assumption may be reasonable or
unreasonable, but in either case, the human is not informed that a decision was
made on their behalf.

### How to Spot It

- The output includes design decisions that were not specified in the prompt or implementation plan.
- The code uses a specific library, pattern, or approach that was not mentioned in the spec.
- Reviewing the output reveals a constraint that seems reasonable but was never stated (e.g., "I added rate limiting to the API" when rate limiting was not requested).
- The output works but makes choices the team would not have made.

### Root Cause

Claude Code is trained to be helpful and to produce complete outputs. When
information is missing, it fills in the gaps rather than stopping to ask. This
is often the desired behavior for trivial decisions but problematic for
consequential ones.

### Correction

1. **Add the Decision Escalation directive** (see `prompt-patterns.md`, Section 2):
   ```markdown
   If you need to make a decision that is not specified in this plan, STOP
   and list the decision, the options you see, and your recommendation.
   Do not proceed until the decision is confirmed.
   ```

2. **Require an assumptions section in the output:**
   ```markdown
   At the end of your output, include a section titled "## Assumptions Made"
   listing every decision you made that was not explicitly specified in the
   prompt. For each assumption, state what you assumed and why.
   ```

3. **Be more specific in the spec.** If Claude Code is making assumptions, the
   spec likely has gaps. Review the assumptions it made and add the missing
   specifications.

### Prevention

- Use the Decision Escalation directive in all non-trivial implementation plans.
- Require an "Assumptions Made" section in all Claude Code output for tasks that involve design decisions.
- During spec review (before implementation), have a second engineer review for completeness.

---

## FM-07: Test-Shaped Files Without Real Assertions

### Description

Claude Code generates test files that have the correct structure (describe
blocks, it blocks, setup/teardown) but the assertions are trivial, tautological,
or do not actually verify the behavior under test.

### How to Spot It

- Tests that assert `expect(result).toBeDefined()` without checking the value.
- Tests that assert `expect(fn).not.toThrow()` as the only assertion.
- Tests that test the mock instead of the implementation (e.g., verifying that a mock was called, but not that the return value is correct).
- Tests that have descriptive names but whose implementations do not match the description.
- Tests that all pass even when you intentionally break the implementation.

### Root Cause

The prompt asked for "tests" without specifying what the tests should verify.
Claude Code generated the structure because it is easy to generate, but the
meaningful assertions require understanding the business logic, which was not
provided.

### Correction

1. **Specify the test cases, not just "add tests":**
   ```markdown
   - [ ] Add tests for UserService.createUser:
     - Valid input: returns user with generated UUID, email normalized to lowercase
     - Duplicate email: throws ConflictError with code "EMAIL_EXISTS"
     - Missing required field (email): throws ValidationError listing the field
     - Email format invalid: throws ValidationError with message containing "email"
   ```

2. **Require assertion depth:**
   ```markdown
   **Test quality bar:** Every test must have at least one assertion that
   verifies a specific VALUE, not just existence or type. The assertion must
   FAIL if the implementation is wrong. Tests with only toBeDefined(),
   toBeTruthy(), or not.toThrow() do not count.
   ```

3. **Mutation test check:** After tests are generated, intentionally break the
   implementation and verify that the tests catch the breakage.

### Prevention

- Always specify test cases by name and expected behavior in the implementation plan.
- Include the "assertion depth" requirement in the quality bar.
- Include a verification step: "Temporarily change the return value of [function] and confirm at least one test fails."

---

## FM-08 Through FM-10: Additional Failure Modes

### FM-08: Over-Engineering Simple Tasks

**How to Spot It:** Claude Code adds abstraction layers, design patterns, or configuration options that were not requested. A simple CRUD endpoint gets a full repository pattern, factory, strategy, and dependency injection container.

**Correction:** Add a simplicity constraint: "Implement the simplest solution that meets the requirements. Do not add abstractions, patterns, or extensibility points unless they are explicitly requested."

### FM-09: Inconsistent Naming Across Files

**How to Spot It:** The same concept is named differently in different files (e.g., `userId` in the service, `user_id` in the route handler, `uid` in the test). Or file naming conventions vary (camelCase in one directory, kebab-case in another).

**Correction:** Include a naming reference table in the spec:
```markdown
| Concept | Variable Name | Database Column | URL Parameter | File Name |
|---------|--------------|-----------------|---------------|-----------|
| User ID | userId | user_id | userId | user-id |
```

### FM-10: Ignoring Existing Codebase Patterns

**How to Spot It:** Claude Code introduces a new pattern when the codebase already has an established pattern for the same concern. For example, adding a new error handling approach when there is already a consistent error handling pattern in place.

**Correction:** Add a codebase conformance directive: "Before implementing, check how existing files in [directory] handle [concern]. Follow the same pattern. If you believe the existing pattern is wrong, flag it rather than introducing a different one."

---

## Reporting New Failure Modes

When you encounter a failure mode not documented here:

1. Add it to this document following the format above (Description, How to Spot It, Root Cause, Correction, Prevention).
2. Assign it the next sequential FM number.
3. Update the Failure Mode Index table at the top.
4. Cross-reference with `prompt-patterns.md` if the correction involves a new prompt pattern.
5. Share the finding with the team so everyone benefits.

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
