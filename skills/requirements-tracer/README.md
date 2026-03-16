# Requirements Tracer

## When to Use

Use this skill before releases, at testing plan gates, or when auditing requirement coverage. It answers the question "what requirements are untested?" and identifies orphaned tests.

## What to Provide as Input

Provide the SRS requirements list (with IDs and descriptions) and test file contents or a test name inventory.

## How to Interpret Output

- **Uncovered** means the requirement needs tests written for it.
- **Orphaned** means tests reference requirement IDs not found in the SRS. This may indicate stale tests that should be removed or missing requirements that should be added to the SRS.

## What to Do With Failures

Write tests for uncovered requirements. Investigate orphaned tests to determine whether they correspond to missing SRS entries or are outdated and should be removed.

## Common Edge Cases

- Implicit coverage (a test covers a requirement without referencing its ID) will show as uncovered. Consider adding requirement ID annotations to test names, docstrings, or comments to improve traceability.
