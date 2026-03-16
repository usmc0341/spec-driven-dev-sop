# ADR Generator

## When to Use

Use this skill when making architectural decisions that affect the project long-term. This includes selecting technologies, defining system boundaries, choosing communication patterns, or any decision that would be costly to reverse later.

## What to Provide as Input

- **Problem description**: What architectural question needs to be answered.
- **Constraints**: Budget, timeline, team expertise, compliance requirements, or other limiting factors.
- **Options considered**: The alternatives you have identified so far.
- **Chosen option**: The option you are leaning toward, or "help me decide" if you want a recommendation.
- **Related ADRs**: Any existing ADRs this decision relates to or supersedes.

## How to Interpret Output

The generated ADR is a starting point for human review, not a final document. It captures the decision context, alternatives, and consequences in a structured format. Review the decision statement for clarity, verify that the listed alternatives are complete, and confirm that the consequences (both positive and negative) are accurate.

## What to Do With Failures

If the decision statement is vague, refine it with the team. A good decision statement names the exact technology, approach, and scope. If the alternatives section is thin, provide more context about what was considered and why options were ruled out.

## Common Edge Cases

- **"Help me decide" mode**: The skill will present a recommendation with rationale but still requires human sign-off before the ADR status moves beyond Proposed.
- **Superseding an existing ADR**: Provide the ADR number being superseded so the relationship is captured in the output.
- **Multiple interrelated decisions**: Split into separate ADRs with cross-references rather than combining into one.
