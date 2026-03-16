# Terraform Reviewer

## When to Use

Use this skill during PR review of Terraform changes or at infrastructure launch gates. It checks tagging, naming, state management, and security standards.

## What to Provide as Input

Provide Terraform file contents (main.tf, variables.tf, outputs.tf, versions.tf), the target cloud provider, and the environment (dev/staging/prod).

## How to Interpret Output

Each finding includes the file, line number, and the exact fix to apply. The summary table shows pass/fail for every check that was evaluated.

## What to Do With Failures

Apply the suggested fixes from the findings and re-run the review to confirm all checks pass.

## Common Edge Cases

- Dev environments may have relaxed requirements for some checks (e.g., public endpoints used for testing may be acceptable with a justification comment).
- Terraform modules may need separate review from root configurations, as they have different structural expectations.
