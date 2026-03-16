# Post-Release Knowledge Extractor

## When to Use

Use this skill after completing an implementation, during post-release reviews, or before archiving a project. It captures the knowledge gained during the implementation so it can be fed back into the team's standards and processes.

## What to Provide as Input

- **Completed implementation plan**: The full plan with checkboxes showing what was done.
- **Deviation notes**: Decisions that diverged from the original spec and why.
- **Surprises**: Unexpected complexity, dependencies, or issues encountered during implementation.
- **Patterns**: Approaches that worked particularly well or poorly during the project.

## How to Interpret Output

Each artifact produced is a candidate — not a final document. Review each one and decide what to backport into the SOP, knowledge base, or decision log. The summary list provides recommended next actions for each artifact to guide the review process.

## What to Do With Failures

If the generated artifacts are too generic, provide more specific deviation notes and re-run. The quality of the output depends directly on the specificity of the input. Vague input like "it was harder than expected" produces vague artifacts; specific input like "the OAuth token refresh required a retry queue we did not anticipate" produces actionable knowledge.

## Common Edge Cases

- **Projects with no deviations** may produce minimal output. This is expected for well-spec'd work and indicates the planning process is working.
- **Large projects** may produce many artifacts. Prioritize by impact and batch the backport work rather than trying to process everything at once.
- **Multi-team projects** should run extraction per team to capture team-specific learnings before combining into shared knowledge.
