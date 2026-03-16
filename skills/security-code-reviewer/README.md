# Security Code Reviewer

## When to Use

Use this skill during PR review for security-sensitive code and at security gates. Any change that touches authentication, token handling, data access, input validation, or external integration code should go through a security review.

## What to Provide as Input

- **Code diff or files**: The specific code changes or files to review.
- **Tech stack**: Languages, frameworks, and libraries in use so the review can apply stack-specific checks.
- **Data classification**: The sensitivity level of data handled by the code under review (e.g., public, internal, confidential, restricted).

## How to Interpret Output

- **Critical/High findings** must be addressed before merge. These represent exploitable vulnerabilities with significant impact.
- **Medium/Low findings** are recommended fixes. They represent defense-in-depth improvements or lower-risk issues that should be tracked and addressed.
- Each finding includes a specific remediation — apply it directly rather than inventing your own fix.

## What to Do With Failures

Apply the remediation guidance provided for each finding, then re-run the security review to confirm the issues are resolved. If a finding seems like a false positive, document the justification and flag it for discussion with the security team.

## Common Edge Cases

- **Code handling public-only data** may have lower severity ratings for the same vulnerability patterns, since the impact of exposure is reduced.
- **Third-party library updates** may surface findings in generated or vendored code that you do not control directly. Flag these for upstream reporting.
- **Test code** with hardcoded credentials or disabled validation should still be flagged if there is risk of the patterns leaking into production code.
