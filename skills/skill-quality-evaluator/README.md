# Skill Quality Evaluator

## When to Use

- After building or modifying any skill
- During quarterly reviews
- When a skill produces unexpected results

## What to Provide as Input

- The target SKILL.md
- Sample inputs (from evals/ or directly)
- Optionally reference outputs

## How to Interpret Output

- **High (>= 4.0):** Ready for production use.
- **Medium (3.0-3.9):** Usable but needs improvement.
- **Low (< 3.0):** Not reliable enough for use.

## What to Do With Failures

Apply the specific SKILL.md improvements listed in the output, then re-evaluate.

## Common Edge Cases

- Skills with subjective outputs (like ADR generation) may score lower on format consistency — this is expected.
- Regression scoring requires reference outputs to be meaningful.
