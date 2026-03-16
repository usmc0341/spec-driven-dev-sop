# Implementation Plan Generator

## When to Use

- After specs (SDD and SRS) are complete and before writing any code.
- When the implementation planning step of `new-project-protocol.md` is reached.
- When a large feature needs to be broken down into executable, verifiable work units.
- When a user requests "generate an implementation plan for [feature]."

## What to Provide as Input

- **SDD** — Component descriptions for the feature or system being built.
- **SRS requirements** — Relevant requirement IDs and their full text.
- **ADRs** — Any architecture decision records governing this feature.
- **Tech stack** — Language, framework, database, and test framework.
- **Project context** — Whether this is a new project (greenfield) or adding to an existing codebase.

## How to Interpret Output

- The output is a complete markdown plan file, intended to be saved as `docs/plans/{feature-name}-plan.md`.
- Follow chunks **top-to-bottom**, checking each checkbox as the task is completed.
- Each task includes a verification step — run the specified command and confirm the expected output before moving on.
- Each chunk ends with a quality gate (linter, type checker, test suite) — do not proceed to the next chunk until the gate passes.
- Commit after each chunk using the provided conventional commit message.

## What to Do With Failures

- If a task is too large to complete in a single session, split it into smaller tasks that each touch fewer than 3 files and require fewer than 100 lines of change.
- If a verification step fails, fix the issue before proceeding — do not skip verification.
- If the quality gate at the end of a chunk fails, resolve all issues before moving to the next chunk.
- If the generated plan references files or paths that do not exist in the current codebase, update the plan to reflect the actual file structure.

## Common Edge Cases

- **Existing codebases** — May need extra context about the current file structure, naming conventions, and existing patterns. Provide a summary of the relevant directory structure when generating the plan.
- **Very large features** — May produce plans with many chunks. This is expected. If the plan exceeds what can be tracked in a single document, consider splitting by subsystem.
- **Cross-cutting concerns** — Features that touch many layers simultaneously (e.g., adding auth across all endpoints) may need tasks reordered. Verify the generated order makes sense for your specific codebase.
- **Missing specs** — If the SDD or SRS is incomplete, run the Spec Completeness Checker first. Generating a plan from incomplete specs will produce incomplete or incorrect tasks.
